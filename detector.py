"""Backwards-compatible re-exports for the old `detector` module.

New code should import from `vehicle_counter.domain.*`.
"""

from vehicle_counter.config import (
    DEFAULT_CONF,
    DEFAULT_MODEL,
    DEFAULT_VID_STRIDE,
    MIN_TRACK_HITS,
)
from vehicle_counter.domain.detection import get_model
from vehicle_counter.domain.pipeline import process_video

__all__ = [
    "DEFAULT_CONF",
    "DEFAULT_MODEL",
    "DEFAULT_VID_STRIDE",
    "MIN_TRACK_HITS",
    "get_model",
    "process_video",
]
