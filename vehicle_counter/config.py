"""Single source of settings. Values may be overridden from the environment."""

from __future__ import annotations

import os
from pathlib import Path

# Project root is one level above this package.
BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = Path(os.getenv("VC_UPLOAD_DIR", BASE_DIR / "uploads"))
OUTPUT_DIR = Path(os.getenv("VC_OUTPUT_DIR", BASE_DIR / "outputs"))
TEMPLATES_DIR = BASE_DIR / "templates"
SAMPLE_VIDEO = BASE_DIR / "video_data" / "traffic.mp4"

ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".m4v"}
MAX_UPLOAD_BYTES = int(os.getenv("VC_MAX_UPLOAD_MB", "500")) * 1024 * 1024
UPLOAD_CHUNK_SIZE = 1024 * 1024

# Detection / tracking
DEFAULT_MODEL = os.getenv("VC_MODEL", "yolo26n.pt")
TRACKER_CFG = "bytetrack.yaml"
DEFAULT_CONF = 0.25
DEFAULT_VID_STRIDE = 1
MIN_TRACK_HITS = 3

# Vehicle classes (COCO ids) tracked by the counter.
VEHICLE_CLASSES: dict[int, str] = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}
CLASS_IDS = list(VEHICLE_CLASSES.keys())

# Live preview
LIVE_JPEG_QUALITY = 70

# Counting lines defined on a reference frame, scaled to the real resolution.
REFERENCE_WIDTH = 848
REFERENCE_HEIGHT = 477

# LEFT ROAD: blue line = OUT
OUT_LINE = ((60, 277), (382, 269))
# RIGHT ROAD: green line = IN
IN_LINE = ((450, 260), (815, 300))


def ensure_directories() -> None:
    """Create runtime directories (uploads, outputs) if missing."""

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
