# Vehicle Counter

Upload a traffic video, and it detects, tracks and counts every vehicle on a CPU-only
machine, then shows a TMC-style dashboard with per-class counts (`car`, `motorcycle`,
`bus`, `truck`), separate IN/OUT crossings, a live feed and FPS.

![YOLO26n](https://img.shields.io/badge/detection-YOLO26n-4f7cff)
![ByteTrack](https://img.shields.io/badge/tracking-ByteTrack-2fd27a)
![FastAPI](https://img.shields.io/badge/api-FastAPI-ffb020)
![CPU only](https://img.shields.io/badge/runtime-CPU%20only-b06bff)

## At a glance

- **Detect** — YOLO26n finds cars, motorcycles, buses and trucks.
- **Track** — ByteTrack assigns a stable ID to each vehicle across frames.
- **Count** — unique vehicles counted once; separate IN/OUT totals from line crossings on two roads.
- **Watch** — live annotated MJPEG stream while the job runs.
- **Measure** — source FPS, processing FPS, duration and resolution in the result.
- **Dashboard** — live feed, current counts, IN/OUT split, constraint alerts, live flow chart, FPS gauge and class breakdown.

<!-- Dashboard mockup/screenshot: drop an image here, e.g. ![Dashboard](docs/dashboard.png) -->

### Example result

```json
{
  "unique_total": 207,
  "by_class": { "car": 172, "motorcycle": 1, "bus": 23, "truck": 11 },
  "in_total": 9,
  "in_by_class": { "car": 0, "motorcycle": 0, "bus": 8, "truck": 1 },
  "out_total": 64,
  "out_by_class": { "car": 54, "motorcycle": 0, "bus": 7, "truck": 3 },
  "source_fps": 30.0,
  "processing_fps": 5.52,
  "frames_processed": 378,
  "frames_total": 1888
}
```

## Run

```powershell
uv sync

# option 1 — dev launcher
.\.venv\Scripts\python.exe main.py

# option 2 — uvicorn directly
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>.

## Configuration

Settings live in `vehicle_counter/config.py` and can be overridden from the environment:

| Variable | Default | Purpose |
|---|---|---|
| `VC_MODEL` | `yolo26n.pt` | YOLO weights file |
| `VC_MAX_UPLOAD_MB` | `500` | Maximum upload size |
| `VC_UPLOAD_DIR` | `uploads/` | Temporary upload directory |
| `VC_OUTPUT_DIR` | `outputs/` | Annotated video output directory |

Counting-line coordinates and class IDs are also defined in that module.


## Stack

- **YOLO26n** (`yolo26n.pt`) for detection — CPU-optimized.
- **ByteTrack** for tracking unique vehicles across frames.
- **FastAPI + Jinja2** for the API and dashboard.
- **OpenCV** for annotated video output.
- **Chart.js** (CDN) for the live flow and class charts.

## Docs

Feature-wise documentation lives in [`docs/`](docs/README.md):

- [Video upload & jobs](docs/01-video-upload.md)
- [Vehicle detection](docs/02-vehicle-detection.md)
- [Unique counting](docs/03-unique-counting.md)
- [IN/OUT counting](docs/04-in-out-counting.md)
- [FPS metrics](docs/05-fps-metrics.md)
- [Dashboard](docs/06-dashboard.md)
- [API reference](docs/07-api-reference.md)

## Layout

Layered, one responsibility per module. Dependencies flow one way:
`config → domain → services → api → main`.

```
app.py                       ASGI shim (keeps `uvicorn app:app` working)
main.py                      Dev launcher (python main.py)
detector.py                  Compatibility re-exports (legacy import path)

vehicle_counter/
  config.py                  Settings + counting-line definitions (env-overridable)
  main.py                    App factory + lifespan (model warmup, dirs)
  api/
    routes.py                Thin HTTP routes (validate → delegate)
  services/
    jobs.py                  Thread-safe job + live-frame registry
    uploads.py               Upload validation and streaming
    runner.py                Background job orchestration
  domain/
    geometry.py              Line-crossing math (pure)
    counters.py              Unique + per-direction counting rules
    detection.py             YOLO model cache
    drawing.py               Frame annotation helpers
    pipeline.py              Detect → track → count → annotate

tests/
  test_domain.py             Geometry + counting unit tests
templates/                   Dashboard HTML
docs/                        Feature-wise documentation
video_data/                  Sample traffic.mp4
```


## Test

```powershell
.\.venv\Scripts\python.exe tests\test_domain.py
```

