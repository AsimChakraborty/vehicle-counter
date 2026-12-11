# Feature 1 — Video upload & job runner

## What it does
The user selects (or drags) a video in the dashboard. The browser streams it to the
server, the server stores it temporarily, creates a **job**, and processes it in the
background so the page stays responsive. The page polls job progress and renders the
result when finished.

## Flow
1. `POST /upload` (multipart) with file, optional `stride` and `conf`.
2. Server validates the extension, streams to `uploads/<job_id><ext>` in 1 MB chunks.
3. A job record is created in memory (`JOBS`) with status `queued`.
4. `BackgroundTasks` runs `_run_job(...)`:
   - status → `processing`, progress ticks via a callback
   - calls `detector.process_video(...)`
   - status → `done` with the report, or `error` with a message
   - deletes the temporary upload afterwards
5. Frontend polls `GET /status/{job_id}` until `done`, then calls `GET /result/{job_id}`.

## Supported formats
`.mp4 .avi .mov .mkv .webm .m4v` (validated by file extension).

## Settings
| Setting | Where | Default | Effect |
|---|---|---|---|
| Processing speed | dropdown | Balanced (stride 2) | Frames skipped between detections (`vid_stride`) |
| Confidence | number input | 0.35 | Minimum detection confidence |

`stride` is clamped to `1–5`, `conf` to `0.05–0.95`.

## Sample video
`POST /sample` runs the bundled `video_data/traffic.mp4` without an upload — used by
the **Try sample** button.

## Notes / limits
- Uploads are stored on disk temporarily and removed after processing.
- Job state is in memory, so restarting the server clears jobs.
- Only one video is processed at a time (shared CPU + model lock).
