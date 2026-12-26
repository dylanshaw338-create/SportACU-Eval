# SportACU results

Values are transcribed from the paper, not fresh model runs. Accuracy and macro-F1 are percentages. N counts valid predictions. Pillar accuracy requires the exact category, not just the correct pillar.

Diagnostic QA scores below use the original Chinese questions. They are not scores on the English translation released in v2.0.0.

## Classification: original frames

| Model | N | A | B | C | Overall | Macro-F1 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-VL-8B | 1500 | 75.79 | 55.56 | 33.86 | 57.73 | 56.85 |
| Qwen3-VL-32B-Thinking | 1500 | 76.84 | 59.56 | 47.51 | 63.07 | 62.73 |
| Qwen3-VL-32B-Instruct | 1499 | 75.09 | 59.49 | 53.28 | 63.84 | 63.82 |
| DeepSeek-V4.1-Flash | 1500 | 81.40 | 55.56 | 49.87 | 63.93 | 62.96 |
| GPT-4o | 1500 | 81.05 | 55.19 | 37.01 | 60.40 | 58.94 |
| Gemini-2.5-Flash | 1500 | 81.58 | 53.92 | 44.88 | 62.13 | 61.58 |
| GPT-5.6 Sol | 1500 | 83.51 | 60.29 | 51.97 | 67.00 | 66.46 |
| GPT-5.6 Terra | 1500 | 84.39 | 59.56 | 53.28 | 67.40 | 66.99 |
| Gemini-3.1-Pro | 1500 | 81.93 | 54.46 | 67.19 | 68.13 | 67.94 |
| Gemini-3-Flash | 1500 | 85.79 | 59.56 | 59.32 | 69.47 | 68.89 |

## Classification: subtitle-removed frames

| Model | N | A | B | C | Overall | Macro-F1 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-VL-8B | 1500 | 70.18 | 53.55 | 28.87 | 53.60 | 52.69 |
| Qwen3-VL-32B-Thinking | 1500 | 76.32 | 56.83 | 39.90 | 59.93 | 59.38 |
| Qwen3-VL-32B-Instruct | 1499 | 70.70 | 58.76 | 43.57 | 59.44 | 59.41 |
| DeepSeek-V4.1-Flash | 1499 | 78.38 | 50.09 | 41.99 | 58.77 | 57.46 |
| GPT-4o | 1500 | 75.44 | 52.09 | 32.02 | 55.87 | 54.40 |
| Gemini-2.5-Flash | 1500 | 80.18 | 53.01 | 38.85 | 59.73 | 59.20 |
| GPT-5.6 Sol | 1500 | 84.56 | 55.92 | 47.77 | 64.73 | 63.80 |
| GPT-5.6 Terra | 1500 | 84.39 | 59.02 | 47.77 | 65.80 | 65.09 |
| Gemini-3.1-Pro | 1500 | 79.82 | 54.28 | 61.15 | 65.73 | 65.69 |
| Gemini-3-Flash | 1500 | 85.09 | 56.47 | 54.07 | 66.73 | 65.98 |

## Diagnostic QA

All four models are scored over 2,938 questions.

| Model | A | B | C | Overall |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-VL-32B-Instruct | 54.16 | 63.98 | 57.21 | 58.41 |
| DeepSeek-V4.1-Flash | 62.49 | 74.02 | 67.53 | 67.80 |
| Gemini-3-Flash | 69.50 | 75.61 | 68.59 | 71.51 |
| GPT-5.6 Terra | 61.25 | 69.51 | 63.88 | 64.84 |

## Classification by category: original frames

| Model | A1 | A2 | A3 | B1 | B2 | B3 | C1 | C2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-VL-8B | 75.69 | 91.26 | 62.14 | 85.00 | 41.71 | 40.66 | 33.70 | 34.00 |
| Qwen3-VL-32B-Thinking | 82.87 | 85.79 | 63.59 | 72.78 | 55.61 | 50.55 | 37.02 | 57.00 |
| Qwen3-VL-32B-Instruct | 83.98 | 86.89 | 56.80 | 73.33 | 51.61 | 53.85 | 46.41 | 59.50 |
| DeepSeek-V4.1-Flash | 86.74 | 92.35 | 66.99 | 82.22 | 45.45 | 39.56 | 39.78 | 59.00 |
| GPT-4o | 65.75 | 93.44 | 83.50 | 84.44 | 40.64 | 41.21 | 25.97 | 47.00 |
| Gemini-2.5-Flash | 80.66 | 83.61 | 80.58 | 62.78 | 52.94 | 46.15 | 45.30 | 44.50 |
| GPT-5.6 Sol | 83.98 | 90.16 | 77.18 | 75.00 | 56.68 | 49.45 | 35.36 | 67.00 |
| GPT-5.6 Terra | 85.64 | 87.98 | 80.10 | 68.33 | 58.29 | 52.20 | 37.02 | 68.00 |
| Gemini-3.1-Pro | 86.74 | 85.79 | 74.27 | 65.00 | 53.48 | 45.05 | 54.70 | 78.50 |
| Gemini-3-Flash | 90.06 | 85.79 | 82.04 | 71.67 | 59.36 | 47.80 | 40.88 | 76.00 |

## Diagnostic QA by category

| Model | A1 | A2 | A3 | B1 | B2 | B3 | C1 | C2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-VL-32B-Instruct | 64.80 | 64.27 | 37.17 | 70.89 | 58.43 | 62.24 | 62.54 | 52.78 |
| DeepSeek-V4.1-Flash | 74.23 | 75.62 | 42.17 | 80.32 | 70.51 | 70.80 | 72.91 | 63.06 |
| Gemini-3-Flash | 80.87 | 79.78 | 51.74 | 83.29 | 71.35 | 71.68 | 72.58 | 65.28 |
| GPT-5.6 Terra | 71.68 | 73.41 | 42.83 | 76.82 | 61.80 | 69.62 | 69.57 | 59.17 |

## Directional classification errors

L = A1, A2, A3, B1. C = B2, B3, C1, C2. Rates use the source group as denominator.

| Model | C to L (%) | L to C (%) |
| :--- | ---: | ---: |
| Qwen3-VL-8B | 42.40 | 7.20 |
| Qwen3-VL-32B-Thinking | 32.00 | 14.00 |
| Qwen3-VL-32B-Instruct | 27.24 | 15.87 |
| DeepSeek-V4.1-Flash | 35.20 | 8.53 |
| GPT-4o | 45.87 | 5.20 |
| Gemini-2.5-Flash | 32.53 | 11.87 |
| GPT-5.6 Sol | 31.33 | 10.27 |
| GPT-5.6 Terra | 29.87 | 10.53 |
| Gemini-3.1-Pro | 20.13 | 14.93 |
| Gemini-3-Flash | 26.67 | 9.87 |
| Model mean | 32.32 | 10.83 |

## A3 QA errors after correct classification

Each model is evaluated on its own correctly classified A3 videos. QA errors are averaged within videos first, then across videos. Intervals use 10,000 video-level bootstrap samples.

| Model | Videos | Questions | QA error (%) | 95% CI (%) |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-VL-32B-Instruct | 117 | 258 | 61.04 | [54.63, 67.09] |
| DeepSeek-V4.1-Flash | 138 | 302 | 50.60 | [44.44, 56.76] |
| Gemini-3-Flash | 169 | 379 | 45.17 | [39.60, 50.69] |
| GPT-5.6 Terra | 165 | 359 | 54.09 | [48.33, 59.75] |
