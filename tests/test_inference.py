import argparse
import base64
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from evaluation.gap import conditional_errors
from inference.run import frame_paths, indices, messages, parse, read_inputs, read_jpegs, run


class PipelineTests(unittest.TestCase):
    def test_sampling(self):
        self.assertEqual(indices(15, 30), [0])
        self.assertEqual(indices(91, 30), [0, 30, 60, 90])
        actual = indices(30 * 157, 30)
        self.assertEqual(len(set(actual)), 100)
        self.assertEqual((actual[0], actual[-1]), (0, 156 * 30))
        self.assertEqual(sorted(actual), actual)

    def test_published_jpegs_keep_order_and_apply_cap_once(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "v000001"
            folder.mkdir()
            originals = []
            for i in range(1, 158):
                data = b"\xff\xd8" + bytes([i]) + b"\xff\xd9"
                (folder / f"frame_{i:05d}.jpg").write_bytes(data)
                originals.append(data)
                if i == 3:
                    self.assertEqual(len(frame_paths(root, folder.name)), 3)
            selected = read_jpegs(frame_paths(root, folder.name))
            self.assertEqual([base64.b64decode(s) for s in selected],
                             [originals[round(i * 156 / 99)] for i in range(100)])

    def test_invalid_frame_sequence(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "v000001"
            folder.mkdir()
            (folder / "frame_00002.jpg").touch()
            for vid in (folder.name, "v000002", "../v000001"):
                with self.assertRaises(ValueError):
                    frame_paths(root, vid)
            (folder / "frame_00001.jpg").touch()
            with self.assertRaisesRegex(ValueError, "truncated JPEG"):
                read_jpegs(frame_paths(root, folder.name))

    def test_qa_requires_original_videos(self):
        with self.assertRaisesRegex(ValueError, "original videos"):
            run(argparse.Namespace(task="qa", frames=Path("subtitle_removed_frames")))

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
