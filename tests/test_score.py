import json
import tempfile
import unittest
from pathlib import Path

from evaluation.score import CATEGORIES, score


class ScoreTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.gold = Path(tmp.name) / "gold.jsonl"
        self.pred = Path(tmp.name) / "pred.jsonl"

    def run_score(self, labels, predictions, answers=None, partial=False):
        refs = [{"id": str(i), "category": c} for i, c in enumerate(labels)]
        if answers is not None:
            for row, answer in zip(refs, answers):
                row["answer"] = answer
        preds = [{"id": str(i), "prediction": v} for i, v in predictions]
        for path, rows in ((self.gold, refs), (self.pred, preds)):
            path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        return score("qa" if answers is not None else "classification", self.gold, self.pred, partial)

    def test_classification_matches_ids_not_order(self):
        out = self.run_score(CATEGORIES, list(reversed(list(enumerate(CATEGORIES)))))
        self.assertEqual(out["macro_f1_pct"], 100)
        self.assertEqual(out["overall"]["correct"], 8)

    def test_pillar_requires_exact_category(self):
        out = self.run_score(["A1", "A2"], [(0, "A1"), (1, "A1")])
        self.assertEqual(out["pillars"]["A"]["accuracy_pct"], 50)
        self.assertEqual(out["macro_f1_pct"], 8.33)

    def test_directional_source_denominators(self):
        out = self.run_score(["A1", "B1", "B3"], [(0, "A2"), (1, "C1"), (2, "B1")])
        self.assertEqual(out["directional_errors"]["L_to_C"]["error_pct"], 50)
        self.assertEqual(out["directional_errors"]["C_to_L"]["error_pct"], 100)

    def test_qa_weights_questions(self):
        out = self.run_score(["A1", "B3", "B3"], list(enumerate("AAA")), "BAA")
        self.assertEqual(out["overall"]["accuracy_pct"], 66.67)
        self.assertNotIn("macro_f1_pct", out)

    def test_invalid_predictions(self):
        for pairs, message in [([(0, "A1"), (0, "A1")], "duplicate"),
                               ([(1, "A1")], "unknown"), ([(0, "X")], "invalid")]:
            with self.subTest(pairs=pairs), self.assertRaisesRegex(ValueError, message):
                self.run_score(["A1"], pairs)

    def test_coverage(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            self.run_score(["A1", "B3"], [(0, "A1")])
        out = self.run_score(["A1", "B3"], [(0, "A1")], partial=True)
        self.assertEqual(out["coverage_pct"], 50)
        self.assertEqual(out["overall"]["n"], 1)
        with self.assertRaisesRegex(ValueError, "QA requires"):
            self.run_score(["A1", "B3"], [(0, "A")], "AB", True)
