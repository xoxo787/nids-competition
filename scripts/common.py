"""Shared preprocessing, model, calibration, and metric helpers for E08-E12."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import StratifiedGroupKFold, StratifiedShuffleSplit, train_test_split


def patch_lightgbm_ctypes() -> None:
    """Fix Windows 64-bit pointer truncation in LightGBM ctypes bindings."""
    try:
        import ctypes
        import lightgbm.basic as lgb_basic
        _lib = lgb_basic._LIB
        _lib.LGBM_DatasetSetField.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_void_p,
            ctypes.c_int32,
            ctypes.c_int32,
        ]
        _lib.LGBM_DatasetSetField.restype = ctypes.c_int32
    except Exception:
        pass


patch_lightgbm_ctypes()



# This copy lives at <workspace>/antigravity_nids_project/scripts/common.py.
ROOT = Path(__file__).resolve().parents[2]
VALIDATION_DIR = ROOT / "experiments" / "2026-08-13" / "validation-strengthening"
DATA_DIR = VALIDATION_DIR / "data"
OUT_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = OUT_DIR / "results"
PREDICTION_DIR = OUT_DIR / "predictions"

LABEL_ORDER = ["Benign", "Brute Force", "DDOS", "DoS", "Infilteration"]
LABEL_TO_ID = {label: index for index, label in enumerate(LABEL_ORDER)}
ATTACK_LABELS = ["Brute Force", "DDOS", "DoS", "Infilteration"]
ALL_ALLOWED_LABELS = frozenset(LABEL_ORDER)
CATEGORICAL_COLUMNS = ["Dst Port", "Protocol"]
DST_PORT_TO_ID = {letter: index for index, letter in enumerate("ABCDEFG")}
SPLITS = ["random", "group", "temporal"]
WEIGHTS = [10, 20]
SEEDS = [3, 42, 2024]
THRESHOLD_GRID = np.round(np.arange(0.01, 0.5001, 0.005), 3)
FIXED_THRESHOLD = 0.10

# Project default: use the local NVIDIA GPU for all XGBoost experiments.
# LightGBM remains CPU-based because the installed Windows wheel has no GPU learner.
XGB_DEVICE = "cuda"
XGB_N_JOBS = 8


def compute_official_score(y_true: pd.Series | np.ndarray | list, y_pred: pd.Series | np.ndarray | list) -> float:
    """Official competition evaluation metric: Weighted F1 excluding 'Benign'.

    Uses sklearn.metrics.f1_score with:
      labels = ['Brute Force', 'DDOS', 'DoS', 'Infilteration']
      average = 'weighted'
      zero_division = 0
    """
    y_true_s = pd.Series(y_true).astype(str)
    y_pred_s = pd.Series(y_pred).astype(str)

    unrecognized_true = set(y_true_s) - ALL_ALLOWED_LABELS
    unrecognized_pred = set(y_pred_s) - ALL_ALLOWED_LABELS
    if unrecognized_true or unrecognized_pred:
        raise ValueError(
            f"Unrecognized labels detected. Allowed: {sorted(ALL_ALLOWED_LABELS)}, "
            f"found true: {sorted(unrecognized_true)}, pred: {sorted(unrecognized_pred)}"
        )

    return float(
        f1_score(
            y_true_s,
            y_pred_s,
            labels=ATTACK_LABELS,
            average="weighted",
            zero_division=0,
        )
    )


def diagnostic_macro_f1(y_true: pd.Series | np.ndarray | list, y_pred: pd.Series | np.ndarray | list) -> float:
    """Diagnostic metric only: 5-class Macro F1 across all classes including Benign."""
    y_true_s = pd.Series(y_true).astype(str)
    y_pred_s = pd.Series(y_pred).astype(str)
    return float(
        f1_score(
            y_true_s,
            y_pred_s,
            labels=LABEL_ORDER,
            average="macro",
            zero_division=0,
        )
    )


FEATURE_COLUMNS = [
    "Dst Port",
    "Protocol",
    "Flow Duration",
    "Tot Fwd Pkts",
    "Tot Bwd Pkts",
    "TotLen Fwd Pkts",
    "TotLen Bwd Pkts",
    "Flow Byts/s",
    "Flow Pkts/s",
    "Flow IAT Mean",
    "Flow IAT Std",
    "Flow IAT Max",
    "Flow IAT Min",
    "Pkt Len Min",
    "Pkt Len Max",
    "Pkt Len Mean",
    "Pkt Len Std",
    "FIN Flag Cnt",
    "SYN Flag Cnt",
    "RST Flag Cnt",
    "PSH Flag Cnt",
    "ACK Flag Cnt",
    "URG Flag Cnt",
    "CWE Flag Count",
    "ECE Flag Cnt",
    "Down/Up Ratio",
    "Pkt Size Avg",
    "Active Mean",
    "Active Std",
    "Active Max",
    "Active Min",
    "Idle Mean",
    "Idle Std",
    "Idle Max",
    "Idle Min",
]


def ensure_output_dirs() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    PREDICTION_DIR.mkdir(parents=True, exist_ok=True)


def load_split(split: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    dtype = {column: "string" for column in CATEGORICAL_COLUMNS}
    train = pd.read_csv(DATA_DIR / f"dedup_{split}_train.csv", dtype=dtype, low_memory=False)
    valid = pd.read_csv(DATA_DIR / f"dedup_{split}_valid.csv", dtype=dtype, low_memory=False)
    y_train = train.pop("Label").astype(str)
    y_valid = valid.pop("Label").astype(str)
    train = train[FEATURE_COLUMNS].copy()
    valid = valid[FEATURE_COLUMNS].copy()
    return train, valid, y_train, y_valid


def preprocess_xgb(train: pd.DataFrame, valid: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    train = train.copy()
    valid = valid.copy()
    for frame in (train, valid):
        frame["Dst Port"] = frame["Dst Port"].astype("string").map(DST_PORT_TO_ID)
        frame["Protocol"] = pd.to_numeric(frame["Protocol"], errors="coerce")
        for column in FEATURE_COLUMNS[2:]:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
        frame.replace([np.inf, -np.inf], np.nan, inplace=True)
    medians = train.median(numeric_only=True)
    train = train.fillna(medians).fillna(0).astype(np.float32)
    valid = valid.fillna(medians).fillna(0).astype(np.float32)
    return train, valid


def preprocess_lgbm(train: pd.DataFrame, valid: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    train = train.copy()
    valid = valid.copy()
    for frame in (train, valid):
        for column in FEATURE_COLUMNS[2:]:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
        frame.replace([np.inf, -np.inf], np.nan, inplace=True)
    medians = train[FEATURE_COLUMNS[2:]].median()
    train[FEATURE_COLUMNS[2:]] = train[FEATURE_COLUMNS[2:]].fillna(medians).fillna(0)
    valid[FEATURE_COLUMNS[2:]] = valid[FEATURE_COLUMNS[2:]].fillna(medians).fillna(0)
    for column in CATEGORICAL_COLUMNS:
        categories = sorted(
            set(train[column].astype(str).unique()) | set(valid[column].astype(str).unique())
        )
        train[column] = pd.Categorical(train[column].astype(str), categories=categories)
        valid[column] = pd.Categorical(valid[column].astype(str), categories=categories)
    return train, valid


def group_ids(features: pd.DataFrame) -> np.ndarray:
    normalized = features.copy()
    for column in CATEGORICAL_COLUMNS:
        if column in normalized:
            normalized[column] = normalized[column].astype(str)
    return pd.util.hash_pandas_object(normalized[FEATURE_COLUMNS], index=False).to_numpy(dtype=np.uint64)


def calibration_indices(split: str, features: pd.DataFrame, labels: pd.Series) -> tuple[np.ndarray, np.ndarray, dict]:
    n_rows = len(features)
    if split == "random":
        fit_idx, calibration_idx = train_test_split(
            np.arange(n_rows), test_size=0.20, stratify=labels, random_state=42
        )
        metadata = {"method": "stratified random 80/20", "group_overlap": None}
    elif split == "group":
        groups = group_ids(features)
        splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
        candidates = []
        for fold, (fit_idx, calibration_idx) in enumerate(splitter.split(features, labels, groups)):
            valid_labels = set(labels.iloc[calibration_idx])
            candidates.append(
                {
                    "fold": fold,
                    "fit_idx": fit_idx,
                    "calibration_idx": calibration_idx,
                    "all_labels": set(LABEL_ORDER).issubset(valid_labels),
                    "size_gap": abs(len(calibration_idx) / n_rows - 0.20),
                }
            )
        candidates.sort(key=lambda item: (not item["all_labels"], item["size_gap"]))
        selected = candidates[0]
        fit_idx = selected["fit_idx"]
        calibration_idx = selected["calibration_idx"]
        fit_groups = set(groups[fit_idx])
        calibration_groups = set(groups[calibration_idx])
        metadata = {
            "method": "StratifiedGroupKFold(n_splits=5) inside outer train",
            "selected_fold": int(selected["fold"]),
            "group_overlap": int(len(fit_groups & calibration_groups)),
        }
    elif split == "temporal":
        cut = int(n_rows * 0.80)
        fit_idx = np.arange(cut)
        calibration_idx = np.arange(cut, n_rows)
        metadata = {"method": "last 20% of outer train order", "cut_index": cut}
    else:
        raise ValueError(split)
    return np.asarray(fit_idx), np.asarray(calibration_idx), metadata


def make_xgb(weight: int, seed: int):
    from xgboost import XGBClassifier

    return XGBClassifier(
        objective="multi:softprob",
        num_class=5,
        n_estimators={10: 116, 20: 155}[weight],
        learning_rate=0.075,
        max_depth=6,
        min_child_weight=1,
        subsample=1.0,
        colsample_bytree=1.0,
        random_state=seed,
        n_jobs=XGB_N_JOBS,
        tree_method="hist",
        device=XGB_DEVICE,
        eval_metric="mlogloss",
        verbosity=0,
    )


def make_lgbm(weight: int, seed: int):
    import lightgbm as lgb

    return lgb.LGBMClassifier(
        objective="multiclass",
        num_class=5,
        n_estimators=300,
        learning_rate=0.05,
        num_leaves=31,
        max_depth=-1,
        min_child_samples=20,
        subsample=1.0,
        colsample_bytree=1.0,
        reg_alpha=0.0,
        reg_lambda=0.0,
        random_state=seed,
        n_jobs=-1,
        verbosity=-1,
        force_col_wise=True,
    )


def sample_weights(labels: pd.Series, weight: int) -> np.ndarray:
    return np.where(labels.to_numpy() == "Infilteration", float(weight), 1.0)


def fit_xgb(features: pd.DataFrame, labels: pd.Series, weight: int, seed: int):
    model = make_xgb(weight, seed)
    observed_classes = sorted(labels.map(LABEL_TO_ID).unique().tolist())
    local_class_map = {global_id: local_id for local_id, global_id in enumerate(observed_classes)}
    model.fit(
        features,
        labels.map(LABEL_TO_ID).map(local_class_map).to_numpy(),
        sample_weight=sample_weights(labels, weight),
    )
    model._global_class_ids = np.asarray(observed_classes, dtype=int)
    return model


def fit_lgbm(features: pd.DataFrame, labels: pd.Series, weight: int, seed: int):
    model = make_lgbm(weight, seed)
    observed_classes = sorted(labels.map(LABEL_TO_ID).unique().tolist())
    local_class_map = {global_id: local_id for local_id, global_id in enumerate(observed_classes)}
    model.fit(
        features,
        labels.map(LABEL_TO_ID).map(local_class_map).to_numpy(),
        categorical_feature=[column for column in CATEGORICAL_COLUMNS if column in features.columns],
        sample_weight=sample_weights(labels, weight),
    )
    model._global_class_ids = np.asarray(observed_classes, dtype=int)
    return model


def predict_proba_full(model, features: pd.DataFrame) -> np.ndarray:
    probabilities = np.asarray(model.predict_proba(features), dtype=np.float64)
    classes = np.asarray(
        getattr(model, "_global_class_ids", getattr(model, "classes_", np.arange(probabilities.shape[1]))),
        dtype=int,
    )
    if probabilities.shape[1] == len(LABEL_ORDER) and np.array_equal(classes, np.arange(len(LABEL_ORDER))):
        return probabilities
    aligned = np.zeros((len(probabilities), len(LABEL_ORDER)), dtype=np.float64)
    for column, class_id in enumerate(classes):
        if 0 <= int(class_id) < len(LABEL_ORDER) and column < probabilities.shape[1]:
            aligned[:, int(class_id)] = probabilities[:, column]
    row_sums = aligned.sum(axis=1, keepdims=True)
    nonzero = row_sums[:, 0] > 0
    aligned[nonzero] /= row_sums[nonzero]
    return aligned


def apply_inf_threshold(probabilities: np.ndarray, threshold: float) -> np.ndarray:
    predictions = probabilities.argmax(axis=1)
    infiltration_id = LABEL_TO_ID["Infilteration"]
    non_infiltration = [index for index in range(len(LABEL_ORDER)) if index != infiltration_id]
    below_threshold = probabilities[:, infiltration_id] < threshold
    predictions[below_threshold] = probabilities[below_threshold][:, non_infiltration].argmax(axis=1)
    predictions[below_threshold] = np.asarray(non_infiltration)[predictions[below_threshold]]
    predictions[~below_threshold] = infiltration_id
    return predictions.astype(int)


def prediction_labels(predictions: np.ndarray) -> pd.Series:
    return pd.Series([LABEL_ORDER[int(index)] for index in predictions])


def evaluate_predictions(y_true: pd.Series, predictions: np.ndarray) -> dict:
    y_true = y_true.astype(str).reset_index(drop=True)
    y_pred = prediction_labels(predictions)
    report = classification_report(y_true, y_pred, labels=LABEL_ORDER, output_dict=True, zero_division=0)
    observed = [label for label in LABEL_ORDER if label in set(y_true)]
    matrix = confusion_matrix(y_true, y_pred, labels=LABEL_ORDER)
    official_f1 = compute_official_score(y_true, y_pred)
    macro_f1 = diagnostic_macro_f1(y_true, y_pred)
    return {
        "official_weighted_f1": official_f1,
        "diagnostic_macro_f1": macro_f1,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": macro_f1,
        "observed_macro_f1": float(f1_score(y_true, y_pred, labels=observed, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, y_pred, labels=LABEL_ORDER, average="weighted", zero_division=0)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "observed_labels": observed,
        "per_class_support": {label: int(report[label]["support"]) for label in LABEL_ORDER},
        "per_class_f1": {label: float(report[label]["f1-score"]) for label in LABEL_ORDER},
        "per_class_recall": {label: float(report[label]["recall"]) for label in LABEL_ORDER},
        "prediction_distribution": y_pred.value_counts().to_dict(),
        "confusion_matrix": matrix.tolist(),
    }


def threshold_candidates(y_true: pd.Series, probabilities: np.ndarray) -> dict:
    baseline = evaluate_predictions(y_true, probabilities.argmax(axis=1))
    rows = []
    for threshold in THRESHOLD_GRID:
        predictions = apply_inf_threshold(probabilities, float(threshold))
        y_true_ids = y_true.astype(str).map(LABEL_TO_ID).to_numpy()
        observed_ids = sorted(set(y_true_ids.tolist()))
        inf_id = LABEL_TO_ID["Infilteration"]
        metrics = {
            "macro_f1": float(
                f1_score(y_true_ids, predictions, labels=list(range(len(LABEL_ORDER))), average="macro", zero_division=0)
            ),
            "observed_macro_f1": float(
                f1_score(y_true_ids, predictions, labels=observed_ids, average="macro", zero_division=0)
            ),
            "infilteration_f1": float(
                f1_score(y_true_ids, predictions, labels=[inf_id], average="macro", zero_division=0)
            ),
            "infilteration_recall": float(
                (predictions[y_true_ids == inf_id] == inf_id).sum() / max(1, (y_true_ids == inf_id).sum())
            ),
            "infilteration_pred_count": int((predictions == inf_id).sum()),
        }
        rows.append(
            {
                "threshold": float(threshold),
                **metrics,
            }
        )
    candidates = pd.DataFrame(rows)
    macro_row = candidates.sort_values(
        ["macro_f1", "infilteration_recall", "threshold"], ascending=[False, False, True]
    ).iloc[0]
    recall_row = candidates.sort_values(
        ["infilteration_recall", "macro_f1", "threshold"], ascending=[False, False, True]
    ).iloc[0]
    hybrid_pool = candidates[candidates["macro_f1"] >= baseline["macro_f1"] - 0.01]
    if hybrid_pool.empty:
        hybrid_pool = candidates.iloc[[int(candidates["macro_f1"].idxmax())]]
    hybrid_row = hybrid_pool.sort_values(
        ["infilteration_recall", "macro_f1", "infilteration_pred_count"], ascending=[False, False, True]
    ).iloc[0]
    result = {"argmax": {"threshold": None, **baseline}}
    for name, row in (
        ("fixed_0.10", candidates.loc[candidates["threshold"] == FIXED_THRESHOLD].iloc[0]),
        ("macro_f1_opt", macro_row),
        ("recall_priority", recall_row),
        ("hybrid", hybrid_row),
    ):
        threshold = float(row["threshold"])
        result[name] = {
            "threshold": threshold,
            **evaluate_predictions(y_true, apply_inf_threshold(probabilities, threshold)),
        }
    result["grid"] = candidates.to_dict(orient="records")
    return result


def json_safe(value):
    if isinstance(value, (np.integer, np.floating)):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [json_safe(item) for item in value]
    return value


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(json_safe(value), ensure_ascii=False, indent=2), encoding="utf-8")
