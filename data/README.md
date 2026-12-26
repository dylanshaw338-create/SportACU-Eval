# SportACU annotations · v2.0.0

This release contains annotations for 1,500 edited sports videos and
2,938 Diagnostic QA items. It includes neither the underlying videos nor
permission to redistribute them.

**English edition.** All 2,938 questions and 11,752 options were translated
from Chinese using Codex. The IDs, option order, answer keys and classification
labels are unchanged. The paper evaluated the Chinese questions. Report
results on this edition as **SportACU v2.0.0 (English)**.

| File | Rows | Content |
| --- | ---: | --- |
| [classification.jsonl](classification.jsonl) | 1,500 | Video ID and primary category |
| [questions.jsonl](questions.jsonl) | 2,938 | Question ID, video ID, question and four options |
| [qa.jsonl](qa.jsonl) | 2,938 | Question ID, video ID, category and correct option |
| [SHA256SUMS](SHA256SUMS) | 3 | SHA-256 digests of the UTF-8 JSON Lines files |

## Joining records

Use `classification.id = questions.video_id` to group one to four questions by
video. Use `questions.id = qa.id` to connect a question to its answer. IDs
are benchmark-specific strings, not platform identifiers. Do not renumber
them when filtering a subset. Keep the classification and QA references
out of inference prompts. Only `questions.jsonl` is an input for Diagnostic QA.
Each question has exactly one correct option (A, B, C or D).

The standalone ZIP contains the annotations only. For the tools, follow the
[quick start](https://github.com/dylanshaw338-create/SportACU-Eval#quick-start)
and run the following commands from the repository root. The first verifies
checksums, alignment and constant baselines. The others score your predictions
in the [documented format](https://github.com/dylanshaw338-create/SportACU-Eval#run-the-scorer).
None of these checks require videos.

```bash
python tools/verify_data.py
python evaluation/score.py classification data/classification.jsonl cls.jsonl
python evaluation/score.py qa data/qa.jsonl qa.jsonl
```

## Media access

For the TikTok videos described in the paper,
[request access to SportACU Media](https://huggingface.co/datasets/DylanShawssyq/SportACU-Media)
on Hugging Face. Once approved, download the archives directly and match
files to the [public annotations](https://huggingface.co/datasets/DylanShawssyq/SportACU)
by video ID. You do not need individual post links. Media are not
licensed under CC BY-NC 4.0 and may not be redistributed or sent to external
model providers without separate permission.

The three original video ZIPs and the three subtitle-removed frame ZIPs
cover matching groups of 500 video IDs. Each ZIP extracts independently.
See the media dataset card for ID ranges and checksums, and the
[inference guide](https://github.com/dylanshaw338-create/SportACU-Eval/blob/main/docs/inference.md)
for both input formats.

For an authorized subset, filter both references and predictions to the same
IDs and report coverage. Do not present subset scores as full-set results.
The paper's aggregate results are provided for reference; the annotations
alone are insufficient to reproduce visual inference.

## Attribution

The annotations, including the English translation, are distributed under
[Creative Commons Attribution-NonCommercial 4.0 International](https://creativecommons.org/licenses/by-nc/4.0/)
([legal code](LICENSE.txt)). For reuse, give appropriate credit, reference
the license, and indicate any changes. Commercial use is not covered.

Suggested credit: SportACU contributors, *SportACU: Benchmarking Abstract
Concept Understanding in Sports*, annotations v2.0.0 (English),
[SportACU annotations](https://huggingface.co/datasets/DylanShawssyq/SportACU),
CC BY-NC 4.0.

For annotation corrections or rights concerns, contact the maintainers through
the repository with the relevant benchmark ID. Do not post source footage,
personal information or confidential documents in public issues.
