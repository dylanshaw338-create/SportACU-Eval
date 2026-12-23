"""Appendix diagnostic: video-weighted QA error after correct A3 recognition."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from .score import read_rows, score


def conditional_errors(labels, categories, questions, answers):
    selected = {vid for vid, row in labels.items() if row["category"] == "A3"
                and categories.get(vid, {}).get("prediction") == "A3"}
    if not selected:
        raise ValueError("No correctly classified A3 videos")
    errors = defaultdict(list)
    for uid, q in questions.items():
        vid = q["video_id"]
        if vid not in labels or labels[vid]["category"] != q["category"]:
            raise ValueError(f"{uid}: inconsistent video/category")
        if vid in selected:
            errors[vid].append(q["answer"] != answers[uid]["prediction"])
    if set(errors) != selected:
        raise ValueError("Missing QA for correctly classified A3 videos")
    return [sum(errors[v]) / len(errors[v]) for v in sorted(selected)], sum(map(len, errors.values()))


def summarize(errors, count):
    import numpy as np

    rng = np.random.default_rng(20261012)
    bootstrap = rng.choice(errors, size=(10000, len(errors))).mean(axis=1)
    return {"videos": len(errors), "questions": count,
            "video_weighted_error_pct": round(100 * float(np.mean(errors)), 2),
            "ci95_pct": np.percentile(bootstrap * 100, [2.5, 97.5]).round(2).tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("classification_predictions", type=Path)
    parser.add_argument("qa_predictions", type=Path)
    args = parser.parse_args()
    cls = args.annotations / "classification.jsonl"
    qa = args.annotations / "qa.jsonl"
    score("classification", cls, args.classification_predictions, allow_partial=True)
    score("qa", qa, args.qa_predictions)
    errors, count = conditional_errors(
        read_rows(cls, ("id", "category")),
        read_rows(args.classification_predictions, ("id", "prediction")),
        read_rows(qa, ("id", "video_id", "category", "answer")),
        read_rows(args.qa_predictions, ("id", "prediction")),
    )
    print(json.dumps(summarize(errors, count), indent=2))
