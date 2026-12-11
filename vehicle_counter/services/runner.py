"""Background job runner: drives the pipeline and records job state."""

from __future__ import annotations

from pathlib import Path

from ..config import DEFAULT_MODEL, OUTPUT_DIR, SAMPLE_VIDEO
from ..domain.pipeline import process_video
from .jobs import registry


def run_job(job_id: str, input_path: Path, stride: int, conf: float) -> None:
    input_path = Path(input_path)
    output_path = OUTPUT_DIR / f"{job_id}.mp4"

    def on_progress(processed: int, total: int) -> None:
        effective_total = max(1, (total + stride - 1) // stride) if total else 0
        pct = round(processed / effective_total * 100, 1) if effective_total else 0.0
        registry.update(
            job_id,
            status="processing",
            progress=min(pct, 99.0),
            frames_processed=processed,
            frames_total=effective_total,
        )

    def on_frame(jpeg: bytes, stats: dict) -> None:
        registry.set_live_frame(job_id, jpeg, stats)

    try:
        registry.update(job_id, status="processing", progress=0.0)
        report = process_video(
            input_path,
            output_path,
            model_path=DEFAULT_MODEL,
            conf=conf,
            vid_stride=stride,
            progress_cb=on_progress,
            frame_cb=on_frame,
        )
        report["video_url"] = f"/video/{job_id}"
        report["download_url"] = f"/video/{job_id}?download=1"
        report["job_id"] = job_id
        registry.update(
            job_id,
            status="done",
            progress=100.0,
            result=report,
            output_path=str(output_path),
        )
    except Exception as exc:  # noqa: BLE001 - surface any failure to the client
        registry.update(job_id, status="error", error=str(exc), progress=100.0)
    finally:
        if input_path != SAMPLE_VIDEO and input_path.exists():
            try:
                input_path.unlink()
            except OSError:
                pass
