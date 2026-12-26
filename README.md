# SportACU: Benchmarking Abstract Concept Understanding in Sports

**1,500 videos across 42 sports · 2,938 expert-designed questions · 8 categories in 3 pillars**

[Annotations](data/) · [Results](#main-results) · [Evaluation](#run-the-scorer) · [Inference](docs/inference.md) · [Prompts](prompts/) · [Licensing](#licensing)

What makes a routine graceful? Recognizing a movement and explaining its
aesthetic qualities are different tasks. SportACU asks models to identify the
primary abstract concept in an edited sports video and, independently, answer
questions about the details that convey it.

**Release v1.0.0 · Code and original annotations.** The three data files
contain the [classification labels](data/classification.jsonl), [Chinese
questions and options](data/questions.jsonl), and [QA answer keys](data/qa.jsonl).
You can also [browse the annotations on Hugging Face](https://huggingface.co/datasets/DylanShawssyq/SportACU).
Verification and scoring work offline without video files.

**Video inputs.** [Request access to SportACU Media](https://huggingface.co/datasets/DylanShawssyq/SportACU-Media)
for the original MP4s and subtitle-removed frames. Requests are reviewed
individually. Media and source links are not included in this GitHub repository.
See [data formats and media access](data/README.md).

```bash
python tools/verify_data.py
```

## Main results

Accuracy (%) from Tables 1 and 2. The first two columns are eight-way
classification under different subtitle conditions. Diagnostic QA is scored
by question. N/A means the paper does not report that experiment.

<!-- scores:start -->
| Model | Original | Subtitle-removed | Diagnostic QA |
| :--- | ---: | ---: | ---: |
| Qwen3-VL-8B | 57.73 | 53.60 | N/A |
| Qwen3-VL-32B-Thinking | 63.07 | 59.93 | N/A |
| Qwen3-VL-32B-Instruct | 63.84 | 59.44 | 58.41 |
| DeepSeek-V4.1-Flash | 63.93 | 58.77 | 67.80 |
| GPT-4o | 60.40 | 55.87 | N/A |
| Gemini-2.5-Flash | 62.13 | 59.73 | N/A |
| GPT-5.6 Sol | 67.00 | 64.73 | N/A |
| GPT-5.6 Terra | 67.40 | 65.80 | 64.84 |
| Gemini-3.1-Pro | 68.13 | 65.73 | N/A |
| Gemini-3-Flash | 69.47 | 66.73 | 71.51 |
<!-- scores:end -->

[Full results by pillar, valid counts and macro-F1](docs/results.md)

### What the benchmark reveals

- **Recognition and understanding.** Aesthetics ranks fourth by mean classification
  accuracy but last in Diagnostic QA. Even on A3 videos that Gemini-3-Flash
  classified correctly, its mean within-video QA error was 45.17%.
- **Context matters.** On original frames, mean classification accuracy declines
  from 80.7% for perception to 57.3% for emotional and social signals and 49.8%
  for narrative and rhetoric.
- **Subtitle cues.** On a selected diagnostic subset of 239 videos, subtitle-only
  predictions reproduced an average of 49.1% of the models' original-frame
  classification errors. This is a subset result, not a benchmark-wide rate.

## Benchmark

Each of the **1,500 videos** has one primary category. The **2,938 diagnostic
questions** are written in Chinese, with four answer options and one correct
option per question. There are one to four questions per video.

| Pillar | ID | Category | Videos | Questions |
| :--- | :--- | :--- | ---: | ---: |
| A. Perception Understanding | A1 | Intent | 181 | 392 |
| | A2 | Situation | 183 | 361 |
| | A3 | Aesthetics | 206 | 460 |
| B. Emotions and Social Signals | B1 | Emotion | 180 | 371 |
| | B2 | Social Relations | 187 | 356 |
| | B3 | Norms & Ethics | 182 | 339 |
| C. Narrative and Rhetoric Analysis | C1 | Identity & Narrative | 181 | 299 |
| | C2 | Rhetoric & Non-literal | 200 | 360 |
| **Total** | | | **1,500** | **2,938** |

## Run the scorer

Python 3.10 or later is sufficient. The examples contain invented IDs and
predictions. No video downloads, API keys, or third-party packages are required.

```bash
python evaluation/score.py classification examples/classification.jsonl examples/classification_predictions.jsonl
python evaluation/score.py qa examples/qa.jsonl examples/qa_predictions.jsonl
python -m unittest discover -s tests -v
```

The examples should give **50.00%** classification accuracy and **66.67%** QA
accuracy. These are smoke tests, not model results.

## Evaluating predictions

Use UTF-8 JSON Lines, one record per video for classification or per question
for QA. Predictions are matched to references by ID, not by line number.

| Task | Reference record | Prediction record |
| :--- | :--- | :--- |
| Classification | `{"id":"demo01","category":"A1"}` | `{"id":"demo01","prediction":"A1"}` |
| Diagnostic QA | `{"id":"q01","video_id":"demo01","category":"A1","answer":"C"}` | `{"id":"q01","prediction":"C"}` |

- **Classification:** exact eight-way accuracy and macro-F1 over all eight categories. A wrong category in the right pillar is still incorrect. A class with no reference or predicted examples contributes zero to macro-F1.
- **Diagnostic QA:** exact option accuracy, weighted by question. Do not provide the classification result, gold category, or answer key to the QA model.
- **Coverage:** missing, duplicate, unknown, and invalid predictions are rejected by default. To score only available classification predictions, pass `--allow-partial` and report the resulting denominator. QA requires every reference question.

The scorer reports overall, per-pillar, and per-category accuracy in percent.
Run each input condition separately. To compare two modes on the same items,
use identical reference IDs and complete predictions for both.

### Full-set scoring checks

These constant predictions reproduce two reference points on the frozen
benchmark. They are independent of model inference.

| Task | Constant prediction | Correct / total | Accuracy |
| :--- | :--- | ---: | ---: |
| Classification | A3 | 206 / 1,500 | 13.73% |
| Diagnostic QA | A | 759 / 2,938 | 25.83% |

## Licensing

- The software is licensed under [Apache-2.0](LICENSE).
- The original dataset annotations in `data/*.jsonl` are licensed under
  [CC BY-NC 4.0](data/LICENSE.txt). [Attribution and terms](data/README.md#attribution).
- Neither license grants rights to third-party media. The software license
  does not remove the noncommercial restriction on the annotations.
