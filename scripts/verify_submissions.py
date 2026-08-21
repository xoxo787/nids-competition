"""E11/E12 submission QA and candidate comparison."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import DATA_DIR, LABEL_ORDER, OUT_DIR, RESULTS_DIR, ROOT, write_json


EXPECTED_TEST_ROWS = 1_159_701
SUBMISSION_DIR = OUT_DIR / "submissions"
FIXED_DIR = ROOT / "experiments/2026-08-14/fixed-xgboost"

SUBMISSIONS = {
    "fixed_xgb_weight10": FIXED_DIR / "submissions/submission_fixed_xgb_dedup_weight_10.csv",
    "fixed_xgb_weight20": FIXED_DIR / "submissions/submission_fixed_xgb_dedup_weight_20.csv",
    "lgbm_argmax_weight10": SUBMISSION_DIR / "submission_lgbm_argmax_weight_10.csv",
    "ensemble_0.5_argmax_weight20": SUBMISSION_DIR / "submission_ensemble_0.5_argmax_weight_20.csv",
}

PROBABILITY_FILES = {
    "lgbm_argmax_weight10": RESULTS_DIR / "test_probabilities_lgbm_argmax_weight_10.npz",
    "ensemble_0.5_argmax_weight20": RESULTS_DIR / "test_probabilities_ensemble_0.5_argmax_weight_20.npz",
}

METADATA_FILES = {
    "lgbm_argmax_weight10": RESULTS_DIR / "full_lgbm_argmax_weight_10.json",
    "ensemble_0.5_argmax_weight20": RESULTS_DIR / "full_ensemble_0.5_argmax_weight_20.json",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def bool_all(checks: dict) -> bool:
    return all(bool(value) for value in checks.values())


def probability_qa(name: str, expected_rows: int) -> dict:
    path = PROBABILITY_FILES[name]
    result = {"path": str(path), "exists": path.exists()}
    if not path.exists():
        return {**result, "passed": False}
    with np.load(path) as payload:
        probabilities = payload["probabilities"]
    row_sum_error = float(np.max(np.abs(probabilities.sum(axis=1) - 1.0)))
    checks = {
        "rows_match_test": probabilities.shape[0] == expected_rows,
        "five_class_columns": probabilities.shape[1] == len(LABEL_ORDER),
        "finite": bool(np.isfinite(probabilities).all()),
        "row_sums_near_one": row_sum_error <= 1e-5,
    }
    return {
        **result,
        "shape": list(probabilities.shape),
        "row_sum_max_error": row_sum_error,
        "checks": checks,
        "passed": bool_all(checks),
    }


def load_e12_metrics() -> pd.DataFrame:
    """Combine the common-split metrics used for E12's comparison table."""
    fixed = pd.read_csv(FIXED_DIR / "results/fixed_xgb_validation_comparison.csv")
    rows = []
    for weight in (10, 20):
        part = fixed[fixed["weight"] == weight]
        row = {"candidate": f"fixed_xgb_weight{weight}"}
        for split in ("random", "group"):
            item = part[part["split"] == split].iloc[0]
            row[f"{split}_macro_f1"] = float(item["macro_f1"])
            row[f"{split}_infilteration_recall"] = float(item["infilteration_recall"])
        row["temporal_macro_f1"] = np.nan
        row["temporal_infilteration_recall"] = np.nan
        rows.append(row)

    stability = pd.read_csv(RESULTS_DIR / "stability_summary.csv")
    for candidate in stability["candidate"].unique():
        part = stability[stability["candidate"] == candidate]
        row = {"candidate": candidate}
        for split in ("random", "group", "temporal"):
            item = part[part["split"] == split].iloc[0]
            row[f"{split}_macro_f1"] = float(item["mean_macro_f1"])
            row[f"{split}_infilteration_recall"] = float(item["mean_infilteration_recall"])
        rows.append(row)

    result = pd.DataFrame(rows)
    result["internal_macro_f1_mean"] = result[
        ["random_macro_f1", "group_macro_f1", "temporal_macro_f1"]
    ].mean(axis=1, skipna=True)
    result["group_f1"] = result["group_macro_f1"]
    result["temporal_f1"] = result["temporal_macro_f1"]
    result["infilteration_recall_mean"] = result[
        [
            "random_infilteration_recall",
            "group_infilteration_recall",
            "temporal_infilteration_recall",
        ]
    ].mean(axis=1, skipna=True)
    result["public_score"] = np.nan
    result["judgement"] = "ready_for_manual_public_submission"
    return result[
        [
            "candidate",
            "internal_macro_f1_mean",
            "group_f1",
            "temporal_f1",
            "infilteration_recall_mean",
            "public_score",
            "judgement",
        ]
    ]


def main() -> None:
    test_ids = pd.read_csv(
        ROOT / "data/test.csv",
        usecols=["unique_id"],
        dtype={"unique_id": "string"},
    )["unique_id"].astype(str).reset_index(drop=True)
    expected_rows = len(test_ids)
    rows = []

    fixed_qa_path = FIXED_DIR / "results/fixed_xgb_qa.json"
    fixed_qa = json.loads(fixed_qa_path.read_text(encoding="utf-8"))
    fixed_by_name = {
        f"fixed_xgb_weight{item['weight']}": item for item in fixed_qa["candidates"]
    }

    for name, path in SUBMISSIONS.items():
        checks = {
            "file_exists": path.exists(),
            "columns_exact": False,
            "row_count_matches_test": False,
            "id_order_matches_test": False,
            "ids_unique": False,
            "labels_non_null": False,
            "labels_allowed": False,
        }
        labels = pd.Series(dtype="string")
        if path.exists():
            submission = pd.read_csv(path, dtype={"unique_id": "string", "Label": "string"})
            checks["columns_exact"] = list(submission.columns) == ["unique_id", "Label"]
            if "unique_id" in submission and "Label" in submission:
                ids = submission["unique_id"].astype(str).reset_index(drop=True)
                labels = submission["Label"]
                checks["row_count_matches_test"] = len(submission) == expected_rows == EXPECTED_TEST_ROWS
                checks["id_order_matches_test"] = bool(ids.equals(test_ids))
                checks["ids_unique"] = bool(ids.is_unique)
                checks["labels_non_null"] = bool(labels.notna().all())
                checks["labels_allowed"] = bool(labels.isin(LABEL_ORDER).all())

        metadata = {}
        if name in METADATA_FILES and METADATA_FILES[name].exists():
            metadata = json.loads(METADATA_FILES[name].read_text(encoding="utf-8"))
            checks["feature_count_35"] = metadata.get("feature_count") == 35
            checks["timestamp_excluded"] = metadata.get("timestamp_in_model") is False
        elif name in fixed_by_name:
            fixed_checks = fixed_by_name[name].get("checks", {})
            checks["feature_count_35"] = bool(fixed_checks.get("feature_count_35"))
            checks["timestamp_excluded"] = bool(fixed_checks.get("timestamp_excluded"))

        probabilities = probability_qa(name, expected_rows) if name in PROBABILITY_FILES else None
        row = {
            "candidate": name,
            "submission_path": str(path),
            "rows": int(len(labels)),
            "sha256": sha256(path) if path.exists() else None,
            "prediction_label_distribution": labels.value_counts().to_dict(),
            "checks": checks,
            "probability_qa": probabilities,
            "passed": bool_all(checks) and (probabilities is None or probabilities["passed"]),
        }
        rows.append(row)

    qa = {
        "status": "passed" if all(item["passed"] for item in rows) else "failed",
        "expected_test_rows": expected_rows,
        "allowed_labels": LABEL_ORDER,
        "candidates": rows,
    }
    write_json(RESULTS_DIR / "e11_submission_qa.json", qa)
    load_e12_metrics().to_csv(RESULTS_DIR / "e11_submission_comparison.csv", index=False, encoding="utf-8")
    print(json.dumps({"status": qa["status"], "candidates": len(rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
