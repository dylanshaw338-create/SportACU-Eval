# Visual evaluation

This is a reference implementation of the visual protocol in Section 4.1
and the appendix. It does not claim to recreate provider-specific decoding,
video preprocessing or historical API responses bit for bit.

## Inputs

Install the optional dependencies with
`python -m pip install -r inference/requirements.txt`. The offline scorer needs
only Python. Use the original videos for Diagnostic QA and run classification
separately on the original and subtitle-removed inputs. The original ZIPs
from [SportACU Media](https://huggingface.co/datasets/DylanShawssyq/SportACU-Media)
extract to `original/v000001.mp4`, etc. The loader also accepts
`original/000001/video.mp4`.

The subtitle-removed ZIPs contain pre-sampled 1 fps JPEG sequences, not
MP4s. Use the frame-reading example in the media dataset card for those
archives. The MP4 loader below does not read JPEG directories or remove
subtitles.

Each run samples at 1 fps, starting at time zero. The reference loader uses
the nominal frame rate and the nearest frame to each sampled second. If more
than 100 samples remain, it selects 100 uniformly spaced indices including
the endpoints. Use constant-frame-rate inputs for this implementation;
variable-frame-rate timestamps may differ. The model receives ordered JPEG
frames and task instructions, without audio, web search or source metadata.

## Offline preview

These commands decode one video and assemble its messages locally. No model
is contacted. The QA input is the questions file, never the answer key.

```bash
python inference/run.py classification --videos original --ids v000001
python inference/run.py qa --videos original --questions data/questions.jsonl --ids v000001
```

The runner replaces the classification frame marker with image inputs. For
QA it groups the questions for a video into one request with neutral IDs.
The eight files under [prompts](../prompts/) are the listings from Appendix F.
Only the four visual prompts and the question block are used by this runner.
The text-only and subtitle controls are supplied as templates, not complete
diagnostic pipelines.

## Optional model calls

Only send inputs that you have permission to share with the named service.
Set `SPORTACU_API_KEY` in the environment, and replace the example URL and
model with a trusted multimodal chat-completions endpoint and model ID.
Adding `--send` transmits the frames and may incur charges. Start with one
video. Without `--ids`, the runner processes the entire supplied input set.

```bash
python inference/run.py classification --videos original --ids v000001 --send --endpoint https://example.invalid/v1/chat/completions --model MODEL --output cls-one.jsonl
python inference/run.py qa --videos original --questions data/questions.jsonl --ids v000001 --send --endpoint https://example.invalid/v1/chat/completions --model MODEL --output qa-one.jsonl
```

The adapter requests temperature 0. Use a model that supports greedy decoding
with this setting. Each task runs independently. Only the category or answer
letters are saved. Invalid outputs stop the run; there are no automatic
retries. An existing output file is never overwritten. Check completed IDs
before explicitly running any remaining videos to a new file.

## Scoring and diagnostics

With a full set of predictions, use:

```bash
python evaluation/score.py classification data/classification.jsonl cls.jsonl
python evaluation/score.py qa data/qa.jsonl qa.jsonl
python -m evaluation.gap data cls.jsonl qa.jsonl
```

The last command requires NumPy. Use original-frame classification and QA
predictions from the same model. Among correctly classified A3 videos,
compute one QA error rate per video, then average videos equally. The 95%
interval uses 10,000 video-level bootstrap resamples with seed 20261012.
This differs from main-table QA accuracy, which weights questions equally.

Classification also reports directional errors. L = A1, A2, A3, B1 and
C = B2, B3, C1, C2. Each rate divides cross-group errors by valid predictions
in the source group. Average the model rates, not the underlying counts,
for cross-model summaries.

## Availability

The repository includes the annotations, not the matching video files.
The inference commands require a separate, authorized copy of the inputs.
The [data guide](../data/README.md) explains ID alignment and coverage.
