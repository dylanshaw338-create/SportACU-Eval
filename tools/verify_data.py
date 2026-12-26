"""Validate the published SportACU annotations and exercise the offline scorer."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evaluation.score import CATEGORIES, OPTIONS, read_rows, score

DATA = ROOT / "data"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify():
    files = {"classification.jsonl", "questions.jsonl", "qa.jsonl"}
    for line in (DATA / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split()
        require(name in files, f"Unexpected checksum entry: {name}")
        files.remove(name)
        require(hashlib.sha256((DATA / name).read_bytes()).hexdigest() == digest,
                f"Checksum mismatch: {name}")
    require(not files, f"Missing checksums: {files}")

    videos = read_rows(DATA / "classification.jsonl", ("id", "category"))
    questions = read_rows(DATA / "questions.jsonl", ("id", "video_id", "question"))
    keys = read_rows(DATA / "qa.jsonl", ("id", "video_id", "category", "answer"))
    require(len(videos) == 1500 and len(questions) == 2938, "Unexpected record counts")
    require(questions.keys() == keys.keys(), "Answer key coverage differs from questions")
    counts = Counter(q["video_id"] for q in questions.values())
    require(set(counts) == set(videos) and max(counts.values()) <= 4, "Video coverage mismatch")
    for vid, v in videos.items():
        require(re.fullmatch(r"v[0-9]{6}", vid) and set(v) == {"id", "category"}
                and v["category"] in CATEGORIES, f"Invalid label: {vid}")
    for uid, q in questions.items():
        key = keys[uid]
        require(re.fullmatch(r"q[0-9]{6}", uid) and
                set(q) == {"id", "video_id", "question", "options"} and
                set(key) == {"id", "video_id", "answer", "category"}, f"Invalid fields: {uid}")
        require(q["video_id"] == key["video_id"] and
                videos[q["video_id"]]["category"] == key["category"], f"Bad mapping: {uid}")
        require(list(q["options"]) == list("ABCD") and key["answer"] in OPTIONS
                and all(isinstance(s, str) and s.strip() for s in q["options"].values())
                and len({s.strip() for s in q["options"].values()}) == 4, f"Bad options: {uid}")
        for text in (q["question"], *q["options"].values()):
            require(isinstance(text, str) and text.strip() and
                    not re.search(r"[\u3400-\u9fff\uf900-\ufaff\ufffd]", text),
                    f"Missing or untranslated QA text: {uid}")

    print(f"Verified {len(videos)} videos and {len(questions)} English QA items.")
    with tempfile.TemporaryDirectory() as tmp:
        for task, rows, choice, expected in [
                ("classification", videos, "A3", 206), ("qa", keys, "A", 759)]:
            path = Path(tmp) / f"{task}.jsonl"
            with path.open("w", encoding="utf-8") as stream:
                for uid in rows:
                    print(json.dumps({"id": uid, "prediction": choice}), file=stream)
            result = score(task, DATA / path.name, path)["overall"]
            require(result["correct"] == expected, f"Unexpected baseline: {task}")
            print(f"{task} / constant {choice}: {expected}/{len(rows)} ({result['accuracy_pct']:.2f}%)")


if __name__ == "__main__":
    verify()
