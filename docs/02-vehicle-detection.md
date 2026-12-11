# Feature 2 — Vehicle detection (YOLO26)

## What it does
Each frame is passed through the `yolo26n.pt` detector. Only vehicle classes are kept;
everything else (people, signs, etc.) is ignored.

## Model
- **Weights:** `yolo26n.pt` (auto-downloaded on first run, ~5 MB).
- **Family:** Ultralytics YOLO26, released January 2026. It is the CPU-friendly choice
  (up to ~43% faster CPU inference than YOLO11n) and exposes the same Python API.
- **Device:** CPU only — `model.track(..., device="cpu")`.
- Loaded once and cached (`get_model`) so later jobs do not reload weights.

## Classes counted
| COCO id | Class |
|---|---|
| 2 | car |
| 3 | motorcycle |
| 5 | bus |
| 7 | truck |

Configured in `vehicle_counter/config.py` as `VEHICLE_CLASSES` / `CLASS_IDS`.

## Tracking
Detection alone does not know that the car in frame 10 is the same car in frame 11.
ByteTrack assigns a stable **track id** so each vehicle is followed across frames.
- Tracker config: `bytetrack.yaml` (needs the `lap` package, installed).
- `persist=False` per job so each video starts a fresh tracker.

## Tuning
- `conf` (default 0.35): higher = fewer false positives, may miss distant vehicles.
- `vid_stride` (default in app: 2): process every Nth frame. Tracking still links
  across skipped frames, so counts stay stable while processing is faster.
- For crowded/distant scenes, try `yolo26s.pt` (larger, slower on CPU) for better recall.

## Output
The annotated video draws a box and `class #track_id` label for every tracked vehicle.
