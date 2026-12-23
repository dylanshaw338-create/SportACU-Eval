import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from evaluation.gap import conditional_errors
from inference.run import indices, messages, parse, read_inputs


class PipelineTests(unittest.TestCase):
    def test_sampling(self):
        self.assertEqual(indices(15, 30), [0])
        self.assertEqual(indices(91, 30), [0, 30, 60, 90])
        actual = indices(30 * 157, 30)
        self.assertEqual(len(set(actual)), 100)
        self.assertEqual((actual[0], actual[-1]), (0, 156 * 30))
        self.assertEqual(sorted(actual), actual)

    def test_visual_tasks_are_independent(self):
        q = {"id": "q000002", "question": "Why?", "options": dict(zip("ABCD", "1234"))}
        cls = messages("classification", ["dummy"], [])
        qa = messages("qa", ["dummy"], [q])
        self.assertIn("No audio", cls[0]["content"])
        self.assertNotIn("<SPORTS_VIDEO_FRAMES>", str(cls))
        self.assertEqual(cls[1]["content"][0], qa[1]["content"][0])
        self.assertNotIn("primary_category", str(qa))
        self.assertIn("Q1 [uid=q000002]", qa[1]["content"][-1]["text"])

    def test_qa_rejects_reference_and_old_uid(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "q.jsonl"
            q = {"id": "q000001", "question": "Why?", "video_id": "v000001",
                 "options": dict(zip("ABCD", "1234"))}
            for bad in [dict(q, answer="A"), dict(q, id="demo-category-Q01")]:
                path.write_text(json.dumps(bad), encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_inputs(path)

    def test_response_validation(self):
        q = [{"id": "q1"}]
        ans = {"uid": "q1", "option": "C"}
        self.assertEqual(parse("qa", "v1", q, json.dumps({"answers": [ans]})),
                         [{"id": "q1", "prediction": "C"}])
        for invalid in [[], [ans, ans], [dict(ans, uid="q2")], [dict(ans, option="E")]]:
            with self.assertRaises(ValueError):
                parse("qa", "v1", q, json.dumps({"answers": invalid}))
        with self.assertRaises(ValueError):
            parse("classification", "v1", [], '{"primary_category":"B4"}')

    def test_conditional_errors_equal_video_weight(self):
        labels = {v: {"category": "A3"} for v in "abc"}
        classes = {v: {"prediction": "A3" if v != "c" else "B1"} for v in labels}
        questions = {i: {"video_id": v, "answer": "A", "category": "A3"}
                     for i, v in enumerate("abbc")}
        preds = {i: {"prediction": c} for i, c in enumerate("BAAB")}
        errors, n = conditional_errors(labels, classes, questions, preds)
        self.assertEqual((errors, n), ([1, 0], 3))
