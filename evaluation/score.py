"""Score SportACU predictions from an ID-keyed JSONL file. Python 3.10+."""

import argparse
import json
from collections import Counter
from pathlib import Path

CATEGORIES = ("A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2")
OPTIONS = ("A", "B", "C", "D")
LOCAL = frozenset(("A1", "A2", "A3", "B1"))


def read_rows(path, fields):
    rows = {}
    with Path(path).open(encoding="utf-8-sig") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            location = f"{path}:{line_number}"
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise ValueError(f"{location}: invalid JSON") from exc
            if not isinstance(row, dict) or not all(
                isinstance(row.get(k), str) and row[k] and row[k].strip() == row[k]
                for k in fields
            ):
                raise ValueError(f"{location}: expected nonempty strings for {fields}")
            if row["id"] in rows:
                raise ValueError(f"{location}: duplicate id {row['id']}")
            rows[row["id"]] = row
    if not rows:
        raise ValueError(f"{path}: no records")
    return rows


def accuracy(correct, n):
    return {"n": n, "correct": correct, "accuracy_pct": round(100 * correct / n, 2) if n else None}


def score(task, reference_path, prediction_path, allow_partial=False):
    if task not in ("classification", "qa"):
        raise ValueError("unknown task")
    classification = task == "classification"
    if allow_partial and not classification:
        raise ValueError("QA requires all question IDs")
    fields = ("id", "category") if classification else ("id", "category", "answer")
    refs = read_rows(reference_path, fields)
    preds = read_rows(prediction_path, ("id", "prediction"))
    extra = preds.keys() - refs.keys()
    missing = refs.keys() - preds.keys()
    if extra:
        raise ValueError(f"unknown prediction id: {min(extra)}")
    if missing and not allow_partial:
        raise ValueError(f"missing {len(missing)} predictions, e.g. {min(missing)}")

    total, hits, predicted = Counter(), Counter(), Counter()
    crossings = Counter()
    for uid, row in refs.items():
        category = row["category"]
        if category not in CATEGORIES or (not classification and row["answer"] not in OPTIONS):
            raise ValueError(f"{uid}: invalid reference")
        if uid in missing:
            continue
        choice = preds[uid]["prediction"]
        if choice not in (CATEGORIES if classification else OPTIONS):
            raise ValueError(f"{uid}: invalid prediction {choice!r}")
        total[category] += 1
        predicted[choice] += 1
        if classification and (category in LOCAL) != (choice in LOCAL):
            crossings["L_to_C" if category in LOCAL else "C_to_L"] += 1
        if choice == (category if classification else row["answer"]):
            hits[category] += 1

    report = {
        "task": task,
        "expected": len(refs),
        "missing": len(missing),
        "coverage_pct": round(100 * len(preds) / len(refs), 2),
        "overall": accuracy(sum(hits.values()), len(preds)),
        "pillars": {},
        "categories": {c: accuracy(hits[c], total[c]) for c in CATEGORIES},
    }
    for pillar in "ABC":
        cats = [c for c in CATEGORIES if c.startswith(pillar)]
        report["pillars"][pillar] = accuracy(sum(hits[c] for c in cats), sum(total[c] for c in cats))
    if classification:
        local_n = sum(total[c] for c in LOCAL)
        report["directional_errors"] = {}
        for direction, n in [("L_to_C", local_n), ("C_to_L", len(preds) - local_n)]:
            count = crossings[direction]
            report["directional_errors"][direction] = {
                "n": n, "errors": count, "error_pct": round(100 * count / n, 2) if n else None
            }
        # 2 TP / (support + predicted count); zero for an absent class.
        f1 = [2 * hits[c] / max(1, total[c] + predicted[c]) for c in CATEGORIES]
        report["macro_f1_pct"] = round(100 * sum(f1) / len(CATEGORIES), 2)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["classification", "qa"])
    parser.add_argument("reference")
    parser.add_argument("predictions")
    parser.add_argument("--allow-partial", action="store_true", help="Score valid classification IDs only")
    args = parser.parse_args()
    try:
        print(json.dumps(score(args.task, args.reference, args.predictions, args.allow_partial), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
