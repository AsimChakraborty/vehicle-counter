"""Video processing pipeline: detect → track → count → annotate."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Callable

import cv2

from ..config import (
    CLASS_IDS,
    DEFAULT_CONF,
    DEFAULT_MODEL,
    DEFAULT_VID_STRIDE,
    IN_LINE,
    LIVE_JPEG_QUALITY,
    MIN_TRACK_HITS,
    OUT_LINE,
    REFERENCE_HEIGHT,
    REFERENCE_WIDTH,
    TRACKER_CFG,
    VEHICLE_CLASSES,
)
from .counters import VehicleCounter
from .detection import get_model
from .drawing import draw_counters, draw_counting_lines, draw_vehicle
from .geometry import scale_line

ProgressCallback = Callable[[int, int], None]
FrameCallback = Callable[[bytes, dict], None]


def _open_video(video_path: Path) -> tuple[int, int, float, int]:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    source_fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    cap.release()

    if width <= 0 or height <= 0:
        raise ValueError("Invalid video resolution")
    return width, height, source_fps, total_frames


def _make_writer(output_path: Path, fps: float, width: int, height: int) -> cv2.VideoWriter:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
    if not writer.isOpened():
        raise ValueError(f"Cannot open video writer: {output_path}")
    return writer


def process_video(
    video_path: str | Path,
    output_path: str | Path,
    *,
    model_path: str = DEFAULT_MODEL,
    conf: float = DEFAULT_CONF,
    vid_stride: int = DEFAULT_VID_STRIDE,
    max_frames: int | None = None,
    progress_cb: ProgressCallback | None = None,
    frame_cb: FrameCallback | None = None,
) -> dict:
    """Detect, track and count vehicles; write an annotated video and return stats."""

    video_path = Path(video_path)
    output_path = Path(output_path)

    width, height, source_fps, total_frames = _open_video(video_path)

    out_line = scale_line(OUT_LINE, width, height, REFERENCE_WIDTH, REFERENCE_HEIGHT)
    in_line = scale_line(IN_LINE, width, height, REFERENCE_WIDTH, REFERENCE_HEIGHT)

    writer_fps = source_fps if source_fps > 1 else 25.0
    writer = _make_writer(output_path, writer_fps, width, height)

    model = get_model(model_path)
    counter = VehicleCounter(in_line=in_line, out_line=out_line, min_hits=MIN_TRACK_HITS)

    frames_processed = 0
    started = time.perf_counter()

    results = model.track(
        source=str(video_path),
        tracker=TRACKER_CFG,
        persist=False,
        classes=CLASS_IDS,
        conf=conf,
        stream=True,
        verbose=False,
        device="cpu",
        vid_stride=max(1, vid_stride),
    )

    try:
        for result in results:
            frame = result.orig_img.copy()
            draw_counting_lines(frame, out_line, in_line)

            boxes = result.boxes
            if boxes is not None and boxes.id is not None:
                for box in boxes:
                    track_id = int(box.id[0].item())
                    class_id = int(box.cls[0].item())
                    class_name = VEHICLE_CLASSES.get(class_id)
                    if class_name is None:
                        continue

                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    center = ((x1 + x2) // 2, (y1 + y2) // 2)

                    counter.update(track_id, class_name, center)
                    draw_vehicle(frame, (x1, y1, x2, y2), center, f"{class_name} #{track_id}")

            draw_counters(frame, counter.unique_total, counter.in_total, counter.out_total)
            writer.write(frame)
            frames_processed += 1

            if progress_cb is not None and total_frames > 0:
                progress_cb(frames_processed, total_frames)

            if frame_cb is not None:
                ok, buffer = cv2.imencode(
                    ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, LIVE_JPEG_QUALITY]
                )
                if ok:
                    frame_cb(buffer.tobytes(), counter.live_stats(frames_processed, total_frames))

            if max_frames is not None and frames_processed >= max_frames:
                break
    finally:
        writer.release()

    elapsed = time.perf_counter() - started
    processing_fps = frames_processed / elapsed if elapsed > 0 else 0.0

    report = {
        "video": video_path.name,
        "output_video": output_path.name,
        "width": width,
        "height": height,
        "source_fps": round(source_fps, 2),
        "processing_fps": round(processing_fps, 2),
        "processing_seconds": round(elapsed, 2),
        "duration_seconds": round(total_frames / source_fps, 2) if source_fps > 0 else None,
        "frames_total": total_frames,
        "frames_processed": frames_processed,
        "line_in": in_line,
        "line_out": out_line,
        "min_track_hits": MIN_TRACK_HITS,
        "confidence": conf,
        "vid_stride": vid_stride,
        "model": model_path,
    }
    report.update(counter.summary())
    return report
