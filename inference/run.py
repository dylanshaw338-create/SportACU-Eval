"""Prepare a single visual run. Network access is opt-in."""
import argparse
import base64
from collections import defaultdict
import json
import math
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

PROMPTS = Path(__file__).resolve().parents[1] / "prompts"


def template(name):
    return (PROMPTS / (name + ".txt")).read_text(encoding="utf-8").rstrip("\n")


def indices(count, fps):
    """Nearest frame to each integer second on the nominal frame clock."""
    if count < 1 or not math.isfinite(fps) or fps <= 0:
        raise ValueError("Invalid video duration or frame rate")
    samples = sorted({min(count - 1, round(i * fps)) for i in range(math.ceil(count / fps))})
    if len(samples) > 100:
        samples = [samples[round(i * (len(samples) - 1) / 99)] for i in range(100)]
    return samples


def frames(path):
    import cv2

    cap = cv2.VideoCapture(str(path))
    try:
        if not cap.isOpened():
            raise ValueError(f"Cannot open {path}")
        selected = indices(int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), cap.get(cv2.CAP_PROP_FPS))
        wanted = set(selected)
        images = []
        for i in range(selected[-1] + 1):
            if not cap.grab():
                raise ValueError(f"Missing frame {i} in {path}")
            if i not in wanted:
                continue
            ok, frame = cap.retrieve()
            if not ok:
                raise ValueError(f"Cannot decode frame {i} in {path}")
            ok, encoded = cv2.imencode(".jpg", frame)
            if not ok:
                raise ValueError(f"Cannot encode frame {i} in {path}")
            images.append(base64.b64encode(encoded).decode("ascii"))
        return images
    finally:
        cap.release()


def frame_paths(root, vid):
    """Validate a released 1 fps sequence before applying the frame cap."""
    if not re.fullmatch(r"v[0-9]{6}", vid):
        raise ValueError("Invalid video ID")
    paths = sorted((root / vid).glob("*.jpg"))
    if not paths or any(p.name != f"frame_{i:05d}.jpg" or not p.is_file()
                        for i, p in enumerate(paths, 1)):
        raise ValueError(f"Missing or misnumbered JPEG frames: {vid}")
    return [paths[i] for i in indices(len(paths), 1)]


def read_jpegs(paths):
    images = []
    for path in paths:
        data = path.read_bytes()
        if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
            raise ValueError(f"Invalid or truncated JPEG: {path}")
        images.append(base64.b64encode(data).decode("ascii"))
    return images


def read_inputs(path):
    groups = defaultdict(list)
    seen = set()
    with path.open(encoding="utf-8") as f:
        for line in f:
            q = json.loads(line)
            if (set(q) != {"id", "video_id", "question", "options"}
                    or not re.fullmatch(r"q[0-9]{6}", q["id"]) or q["id"] in seen
                    or not re.fullmatch(r"v[0-9]{6}", q["video_id"])
                    or set(q["options"]) != set("ABCD")):
                raise ValueError("Expected unique neutral IDs, four options and no answer fields")
            seen.add(q["id"])
            groups[q["video_id"]].append(q)
    return groups


def messages(task, images, questions):
    if not 1 <= len(images) <= 100:
        raise ValueError("Expected 1 to 100 images")
    user = template(task + "_user")
    if task == "qa":
        if not 1 <= len(questions) <= 4:
            raise ValueError("Expected one to four questions for this video")
        block = template("qa_question")
        blocks = [block.format(index=i, uid=q["id"], question=q["question"],
                               **{"option_" + k: q["options"][k] for k in "ABCD"})
                  for i, q in enumerate(questions, 1)]
        user = user.format(n_frames=len(images), max_frames=100, questions="\n\n".join(blocks))
    else:
        user = user.removeprefix("<SPORTS_VIDEO_FRAMES>").lstrip()
    content = [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + image}}
               for image in images]
    content.append({"type": "text", "text": user})
    return [{"role": "system", "content": template(task + "_system")},
            {"role": "user", "content": content}]


def parse(task, video_id, questions, response):
    obj = json.loads(response)
    if task == "classification":
        label = obj["primary_category"]
        if label not in ("A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2"):
            raise ValueError("Unexpected category")
        return [{"id": video_id, "prediction": label}]
    expected = [q["id"] for q in questions]
    answers = obj["answers"]
    choices = {a["uid"]: a["option"] for a in answers}
    if (set(choices) != set(expected) or len(answers) != len(expected)
            or any(c not in ("A", "B", "C", "D") for c in choices.values())):
        raise ValueError("Invalid, duplicate, missing or extra QA answers")
    return [{"id": uid, "prediction": choices[uid]} for uid in expected]


def video_path(root, vid):
    if not re.fullmatch(r"v[0-9]{6}", vid):
        raise ValueError("Invalid video ID")
    flat = root / (vid + ".mp4")
    return flat if flat.is_file() else root / vid[1:] / "video.mp4"


def run(args):
    if args.frames and args.task != "classification":
        raise ValueError("Diagnostic QA requires original videos via --videos")
    if (args.task == "qa") != bool(args.questions):
        raise ValueError("Pass --questions only and always for QA")
    groups = read_inputs(args.questions) if args.questions else {}
    if args.ids:
        ids = args.ids
    elif args.task == "qa":
        ids = sorted(groups)
    elif args.frames:
        ids = sorted(p.name for p in args.frames.glob("v*") if p.is_dir())
    else:
        ids = sorted([p.stem for p in args.videos.glob("v*.mp4")] +
                     ["v" + p.parent.name for p in args.videos.glob("[0-9]?????/video.mp4")])
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Expected a non-empty set of unique videos")
    sequences = {}
    for vid in ids:
        if args.frames:
            sequences[vid] = frame_paths(args.frames, vid)
        elif not video_path(args.videos, vid).is_file():
            raise ValueError(f"Invalid or missing video: {vid}")
        if args.task == "qa" and not 1 <= len(groups.get(vid, [])) <= 4:
            raise ValueError(f"Invalid question count for {vid}")
    if args.send:
        import requests

        endpoint = urlsplit(args.endpoint or "")
        if (endpoint.scheme != "https" or not endpoint.hostname or endpoint.username
                or endpoint.password or endpoint.query or endpoint.fragment):
            raise ValueError("Use a trusted HTTPS endpoint without embedded credentials")
        if not args.output or not args.model or not os.environ.get("SPORTACU_API_KEY"):
            raise ValueError("Sending requires --output, --model and SPORTACU_API_KEY")
    elif args.output or args.endpoint:
        raise ValueError("Dry runs take neither --output nor --endpoint")

    output = args.output.open("x", encoding="utf-8") if args.send else None
    try:
        for vid in ids:
            questions = groups.get(vid, [])
            images = (read_jpegs(sequences[vid]) if args.frames
                      else frames(video_path(args.videos, vid)))
            payload = messages(args.task, images, questions)
            print(f"{vid}: {len(images)} frames, {len(questions)} questions", flush=True)
            if output is None:
                continue
            result = requests.post(args.endpoint, timeout=(10, 180), allow_redirects=False,
                                   headers={"Authorization": "Bearer " + os.environ["SPORTACU_API_KEY"]},
                                   json={"model": args.model, "messages": payload, "temperature": 0})
            if result.status_code != 200:
                raise RuntimeError(f"{vid}: HTTP {result.status_code}; no retry")
            raw = result.json()["choices"][0]["message"]["content"]
            records = parse(args.task, vid, questions, raw)
            output.writelines(json.dumps(row) + "\n" for row in records)
            output.flush()
    finally:
        if output is not None:
            output.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["classification", "qa"])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--videos", type=Path, help="Original MP4 root")
    source.add_argument("--frames", type=Path,
                        help="Subtitle-removed 1 fps JPEG root (classification only)")
    parser.add_argument("--questions", type=Path)
    parser.add_argument("--ids", nargs="+", help="Video IDs; defaults to the entire input set")
    parser.add_argument("--send", action="store_true")
    parser.add_argument("--endpoint")
    parser.add_argument("--model")
    parser.add_argument("--output", type=Path)
    run(parser.parse_args())
