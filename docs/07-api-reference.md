# Feature 7 — HTTP API reference

Base URL when running locally: `http://127.0.0.1:8000`

## `GET /`
Returns the dashboard HTML.

## `GET /health`
```json
{ "status": "ok", "model": "yolo26n.pt" }
```

## `POST /upload`
Multipart upload. Starts a background job.

**Form fields**
- `file` (required) — video file; extension must be one of `.mp4 .avi .mov .mkv .webm .m4v`
- `stride` (query, int, default 2) — 1–5
- `conf` (query, float, default 0.35) — 0.05–0.95

**Response**
```json
{ "job_id": "9eb9...", "filename": "traffic.mp4", "size_bytes": 14426804 }
```

## `POST /sample`
Runs the bundled `video_data/traffic.mp4`. Same `stride` / `conf` query params.
```json
{ "job_id": "9eb9...", "filename": "traffic.mp4" }
```

## `GET /status/{job_id}`
```json
{
  "id": "9eb9...",
  "status": "processing",      // queued | processing | done | error
  "progress": 41.3,
  "frames_processed": 156,
  "frames_total": 378,
  "error": null,
  "live": {
    "unique_total": 103,
    "in_total": 5,
    "out_total": 31,
    "by_class": { "car": 83, "motorcycle": 0, "bus": 16, "truck": 4 },
    "in_by_class": { "car": 0, "motorcycle": 0, "bus": 4, "truck": 1 },
    "out_by_class": { "car": 26, "motorcycle": 0, "bus": 4, "truck": 1 },
    "frames_processed": 182,
    "frames_total": 1888
  }
}
```
`live` is `null` until the first frame is processed.

## `GET /stream/{job_id}`
Live MJPEG stream of the annotated frames while a job is processing
(`multipart/x-mixed-replace; boundary=frame`). Ends when the job finishes or errors.
Used by the dashboard's live view via `<img src="/stream/{job_id}">`.

## `GET /result/{job_id}`
Available only when status is `done` (otherwise `409`).
```json
{
  "video": "traffic.mp4",
  "output_video": "9eb9....mp4",
  "width": 848, "height": 478,
  "source_fps": 30.0,
  "processing_fps": 5.52,
  "processing_seconds": 68.51,
  "duration_seconds": 62.94,
  "frames_total": 1888,
  "frames_processed": 378,
  "unique_total": 207,
  "by_class": { "car": 172, "motorcycle": 1, "bus": 23, "truck": 11 },
  "in_total": 9,
  "in_by_class": { "car": 0, "motorcycle": 0, "bus": 8, "truck": 1 },
  "out_total": 64,
  "out_by_class": { "car": 54, "motorcycle": 0, "bus": 7, "truck": 3 },
  "line_in_y": 191, "line_out_y": 334,
  "min_track_hits": 3,
  "model": "yolo26n.pt",
  "video_url": "/video/9eb9...",
  "download_url": "/video/9eb9...?download=1",
  "job_id": "9eb9..."
}
```

## `GET /video/{job_id}`
Streams the annotated MP4. Add `?download=1` to send it as an attachment.

## Errors
| Code | Meaning |
|---|---|
| 400 | unsupported file type / empty file |
| 404 | unknown job or sample missing |
| 409 | result requested before the job is done |
| 500 | upload failure |
