"""Validation tests for the AG-001 evaluation contract.

Tests invariants:
1. Pure Benign True Positives (correct Benign predictions) do not alter the official attack-weighted F1 score.
2. Benign False Positives (Benign mispredicted as an attack class) reduce precision of that attack class, lowering the official score.
3. Official scorer exactly matches direct sklearn f1_score(..., labels=ATTACK_LABELS, average='weighted', zero_division=0).
4. 5-class Macro F1 and official attack-weighted F1 produce distinct values on a known reference example.
5. Invalid/misspelled/unexpected labels raise ValueError rather than being silently ignored.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

# Add scripts directory to sys.path
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from common import (
    ALL_ALLOWED_LABELS,
    ATTACK_LABELS,
    LABEL_ORDER,
    compute_official_score,
    diagnostic_macro_f1,
    evaluate_predictions,
)


class TestEvaluationContract(unittest.TestCase):
    """Rigorous invariant checks for official scorer."""

    def setUp(self):
        # Base realistic small multi-class dataset
        self.y_true_base = [
            "Benign", "Benign", "Benign", "Benign",
            "Brute Force", "Brute Force",
            "DDOS", "DDOS", "DDOS",
            "DoS", "DoS", "DoS", "DoS",
            "Infilteration",
        ]
        self.y_pred_base = [
            "Benign", "Benign", "Benign", "Benign",
            "Brute Force", "Benign",          # 1 FN for Brute Force
            "DDOS", "DDOS", "DoS",            # 1 misclass DDOS -> DoS
            "DoS", "DoS", "DoS", "DoS",       # 4 TP for DoS
            "Benign",                         # 1 FN for Infilteration
        ]

    def test_invariant_1_benign_true_positives_do_not_alter_score(self):
        """Test 1: Adding correct Benign predictions (Benign TP) does not change official attack score."""
        base_score = compute_official_score(self.y_true_base, self.y_pred_base)

        # Add 1,000 correct Benign instances
        y_true_extended = self.y_true_base + ["Benign"] * 1000
        y_pred_extended = self.y_pred_base + ["Benign"] * 1000

        extended_score = compute_official_score(y_true_extended, y_pred_extended)
        self.assertAlmostEqual(
            base_score,
            extended_score,
            places=9,
            msg=f"Score changed after adding Benign TPs: {base_score} vs {extended_score}",
        )

    def test_invariant_2_benign_false_positives_lower_official_score(self):
        """Test 2: Mispredicting true Benign as an attack class (FP) lowers the official score."""
        base_score = compute_official_score(self.y_true_base, self.y_pred_base)

        # Introduce a False Positive: true Benign predicted as DoS
        y_true_corrupted = list(self.y_true_base)
        y_pred_corrupted = list(self.y_pred_base)
        # Find a true Benign predicted as Benign and change pred to DoS
        for i in range(len(y_true_corrupted)):
            if y_true_corrupted[i] == "Benign" and y_pred_corrupted[i] == "Benign":
                y_pred_corrupted[i] = "DoS"
                break

        corrupted_score = compute_official_score(y_true_corrupted, y_pred_corrupted)
        self.assertLess(
            corrupted_score,
            base_score,
            msg=f"False positive on DoS did not reduce score: base={base_score}, corrupted={corrupted_score}",
        )

    def test_invariant_3_matches_direct_sklearn_call(self):
        """Test 3: Official scorer exactly matches direct sklearn f1_score."""
        official = compute_official_score(self.y_true_base, self.y_pred_base)
        direct = float(
            f1_score(
                self.y_true_base,
                self.y_pred_base,
                labels=ATTACK_LABELS,
                average="weighted",
                zero_division=0,
            )
        )
        self.assertAlmostEqual(official, direct, places=9)

    def test_invariant_4_macro_f1_and_official_score_diverge(self):
        """Test 4: 5-class Macro F1 and official attack-weighted F1 produce distinct values."""
        official = compute_official_score(self.y_true_base, self.y_pred_base)
        macro = diagnostic_macro_f1(self.y_true_base, self.y_pred_base)

        self.assertNotAlmostEqual(
            official,
            macro,
            places=3,
            msg=f"Official ({official}) and Macro F1 ({macro}) should diverge on imbalanced datasets",
        )

    def test_invariant_5_invalid_labels_raise_error(self):
        """Test 5: Misspelled/unrecognized labels raise ValueError."""
        # Misspelled label (e.g. Infiltration instead of Infilteration)
        y_true_bad = list(self.y_true_base) + ["Infiltration"]
        y_pred_bad = list(self.y_pred_base) + ["Infiltration"]

        with self.assertRaises(ValueError):
            compute_official_score(y_true_bad, y_pred_bad)

        # Empty/garbage label
        with self.assertRaises(ValueError):
            compute_official_score(["Benign", "UNKNOWN_ATTACK"], ["Benign", "DoS"])


def run_all_tests() -> dict:
    suite = unittest.TestLoader().loadTestsFromTestCase(TestEvaluationContract)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return {
        "tests_run": result.testsRun,
        "was_successful": result.wasSuccessful(),
        "errors": len(result.errors),
        "failures": len(result.failures),
    }


if __name__ == "__main__":
    res = run_all_tests()
    if not res["was_successful"]:
        sys.exit(1)
    print("ALL EVALUATION CONTRACT INVARIANTS PASSED SUCCESSFULLY.")
