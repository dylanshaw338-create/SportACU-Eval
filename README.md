# SportACU: Benchmarking Abstract Concept Understanding in Sports

[![Annotations on Hugging Face](https://img.shields.io/badge/Hugging%20Face-Annotations-ffcf40)](https://huggingface.co/datasets/DylanShawssyq/SportACU)
[![Request media access](https://img.shields.io/badge/Media-Request%20access-257779)](https://huggingface.co/datasets/DylanShawssyq/SportACU-Media)
[![Code license](https://img.shields.io/badge/Code-Apache--2.0-596caa)](LICENSE)
[![Annotation license](https://img.shields.io/badge/Annotations-CC%20BY--NC%204.0-a54d65)](data/LICENSE.txt)

[Quick start](#quick-start) · [Results](#main-results) · [Benchmark](#benchmark) · [Evaluation](#run-the-scorer) · [Inference](docs/inference.md) · [Prompts](prompts/) · [Citation](#citation)

**1,500 videos across 42 sports · 2,938 English diagnostic questions · 8 categories in 3 pillars**

What makes a dive graceful? SportACU tests whether a model can identify
the primary abstract concept in a sports video (**classification**) and
independently answer questions about the details that convey it (**Diagnostic QA**).

![SportACU benchmark construction, evaluation and examples of all eight categories across three pillars](assets/overview.png)

*Overview of SportACU. Eight abstract concepts in sports are organized into
three pillars. Classification serves as the primary task. Diagnostic QA
provides a complementary assessment for fine-grained understanding.*

## Quick start

**Annotations.** [Download the English annotations (ZIP)](https://github.com/dylanshaw338-create/SportACU-Eval/releases/download/v2.0.0/SportACU-annotations.zip)
or [browse the dataset on Hugging Face](https://huggingface.co/datasets/DylanShawssyq/SportACU).
Cloning this repository also gives you all three [data files](data/):
classification labels, questions with options, and QA answer keys.
Verify them offline with Python 3.10 or later:

```bash
git clone https://github.com/dylanshaw338-create/SportACU-Eval.git
cd SportACU-Eval
python tools/verify_data.py
```

**Videos.** For the TikTok videos described in the paper,
[request access on Hugging Face](https://huggingface.co/datasets/DylanShawssyq/SportACU-Media).
Once approved, download the MP4s or subtitle-removed frames directly by
video ID range. No individual post links are needed.

<details>
<summary>Download the first 500 videos and preview one input offline</summary>

Run from the repository root with an approved Hugging Face account.
The preview assembles model inputs locally without calling a model.

```bash
python -m pip install huggingface_hub -r inference/requirements.txt
hf auth login
hf download DylanShawssyq/SportACU-Media videos/videos_01.zip --repo-type dataset --revision v1.0.0 --local-dir media
python -m zipfile -e media/videos/videos_01.zip media
python inference/run.py classification --videos media/original --ids v000001
python inference/run.py qa --videos media/original --questions data/questions.jsonl --ids v000001
```

For the matching subtitle-removed classification inputs:

```bash
hf download DylanShawssyq/SportACU-Media subtitle_removed_frames/subtitle_removed_frames_01.zip --repo-type dataset --revision v1.0.0 --local-dir media
python -m zipfile -e media/subtitle_removed_frames/subtitle_removed_frames_01.zip media
python inference/run.py classification --frames media/subtitle_removed_frames --ids v000001
```

Parts `02` and `03` cover the next two groups of 500 videos. Extract each
ZIP independently to the same directory. See the [data guide](data/README.md)
for ID alignment and the [inference guide](docs/inference.md) for input conditions.

</details>

## Main results

Accuracy (%) from Tables 1 and 2. The first two columns are eight-way
classification under different subtitle conditions. Diagnostic QA is scored
by question. The paper's QA scores use the original Chinese questions, not
the English translation in v2.0.0. N/A means the paper does not report that experiment.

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

Each of the **1,500 videos** has one primary category and one to four
diagnostic questions. The **2,938 questions** and all four options per
question are in English. The translation preserves the original video IDs,
question IDs, option order and answer key. Video content is unchanged.

![Category distribution, video durations and sport coverage. Football accounts for 504 videos and basketball for 501.](assets/distribution.png)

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

## Citation

To cite the [evaluation software](CITATION.cff), use:

```bibtex
@software{sportacu2026,
  author  = {{SportACU contributors}},
  title   = {{SportACU}: Benchmarking Abstract Concept Understanding in Sports},
  year    = {2026},
  version = {2.0.0},
  url     = {https://github.com/dylanshaw338-create/SportACU-Eval/releases/tag/v2.0.0}
}
```

For the annotations, see [dataset attribution](data/README.md#attribution).

## Licensing

- The software is licensed under [Apache-2.0](LICENSE).
- The original dataset annotations in `data/*.jsonl` are licensed under
  [CC BY-NC 4.0](data/LICENSE.txt). [Attribution and terms](data/README.md#attribution).
- Neither license grants rights to third-party media. The software license
  does not remove the noncommercial restriction on the annotations.
