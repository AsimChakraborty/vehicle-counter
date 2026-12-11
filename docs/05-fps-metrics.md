# Feature 5 — FPS & performance metrics

## What it does
The dashboard shows a performance panel so the user knows how fresh/fast the processing
is, and the annotated video has a live scoreboard overlay.

## Metrics reported
| Field | Meaning |
|---|---|
| `source_fps` | Native frame rate of the uploaded video (e.g. 30.0) |
| `processing_fps` | Frames actually analysed per second (wall-clock, CPU) |
| `processing_seconds` | Total processing time |
| `duration_seconds` | Length of the source video |
| `frames_total` | Raw frame count in the video |
| `frames_processed` | Frames actually analysed (affected by `stride`) |
| `width`, `height` | Resolution |

## How it is measured
`processing_fps = frames_processed / (time.perf_counter() end − start)`.

Frame counting starts after the model is loaded, so model load is excluded.

## Typical values on CPU
On a laptop CPU with `yolo26n.pt` at 848×478:
- ~5–6 processed FPS with `stride=1`
- proportionally faster with a higher stride (fewer frames analysed)

## Speed controls
- **stride** — skip frames (Balanced = 2 is the app default).
- **conf** — not a speed lever, accuracy only.
- Model size — `yolo26n` is fastest; larger variants trade speed for recall.

## Live overlay
The annotated video shows `Unique`, `IN`, `OUT` counters burned into each frame, plus the
gate lines and per-vehicle ids.
