"""Thin HTTP routes — validate input, delegate to services/domain."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates

from ..config import (
    DEFAULT_MODEL,
    SAMPLE_VIDEO,
    TEMPLATES_DIR,
    UPLOAD_DIR,
)
from ..services import uploads
from ..services.jobs import registry
from ..services.runner import run_job

router = APIRouter()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

MJPEG_BOUNDARY = "frame"


def _clamp_stride(value: int) -> int:
    return max(1, min(int(value), 5))


def _clamp_conf(value: float) -> float:
    return max(0.05, min(float(value), 0.95))


@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"model": DEFAULT_MODEL},
    )


@router.get("/health")
def health():
    return {"status": "ok", "model": DEFAULT_MODEL}


@router.post("/upload")
async def upload(
    background: BackgroundTasks,
    file: UploadFile = File(...),
    stride: int = 2,
    conf: float = 0.35,
):
    try:
        ext = uploads.validate_extension(file.filename)
    except uploads.UnsupportedFileType as exc:
        raise HTTPException(400, str(exc)) from exc

    stride = _clamp_stride(stride)
    conf = _clamp_conf(conf)

    job_id = registry.create(file.filename or "video", "upload")
    dest = UPLOAD_DIR / f"{job_id}{ext}"

    try:
        size = await uploads.stream_to_file(file, dest)
    except uploads.UploadTooLarge as exc:
        raise HTTPException(413, str(exc)) from exc
    except uploads.EmptyUpload as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(500, "Upload failed") from exc

    registry.update(job_id, size_bytes=size)
    background.add_task(run_job, job_id, dest, stride, conf)
    return {"job_id": job_id, "filename": file.filename, "size_bytes": size}


@router.post("/sample")
def run_sample(background: BackgroundTasks, stride: int = 2, conf: float = 0.35):
    if not SAMPLE_VIDEO.exists():
        raise HTTPException(404, "Sample video not found")
    stride = _clamp_stride(stride)
    conf = _clamp_conf(conf)
    job_id = registry.create(SAMPLE_VIDEO.name, "sample")
    background.add_task(run_job, job_id, SAMPLE_VIDEO, stride, conf)
    return {"job_id": job_id, "filename": SAMPLE_VIDEO.name}


@router.get("/status/{job_id}")
def status(job_id: str):
    payload = registry.public_status(job_id)
    if payload is None:
        raise HTTPException(404, "Unknown job")
    return payload


@router.get("/stream/{job_id}")
def stream(job_id: str):
    if not registry.exists(job_id):
        raise HTTPException(404, "Unknown job")

    def frames():
        import time

        last_seq = -1
        while True:
            jpeg, seq, state = registry.live_snapshot(job_id)

            if jpeg is not None and seq != last_seq:
                last_seq = seq
                yield (
                    f"--{MJPEG_BOUNDARY}\r\n"
                    "Content-Type: image/jpeg\r\n"
                    f"Content-Length: {len(jpeg)}\r\n\r\n"
                ).encode() + jpeg + b"\r\n"

            if state in ("done", "error") and (jpeg is None or seq == last_seq):
                break
            time.sleep(0.08)

    return StreamingResponse(
        frames(),
        media_type=f"multipart/x-mixed-replace; boundary={MJPEG_BOUNDARY}",
        headers={"Cache-Control": "no-cache"},
    )


@router.get("/result/{job_id}")
def result(job_id: str):
    job_status, report = registry.get_result(job_id)
    if job_status is None:
        raise HTTPException(404, "Unknown job")
    if job_status != "done":
        raise HTTPException(409, f"Job not finished (status: {job_status})")
    return report


@router.get("/video/{job_id}")
def video(job_id: str, download: int = 0):
    output_path = registry.get_output_path(job_id)
    if not output_path or not Path(output_path).exists():
        raise HTTPException(404, "Video not ready")
    filename = f"vehicle_count_{job_id}.mp4"
    return FileResponse(
        output_path,
        media_type="video/mp4",
        filename=filename if download else None,
    )
