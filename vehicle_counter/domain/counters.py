"""Per-track state and counting rules.

Encapsulates the business rule that each vehicle is counted once as unique and at
most once per direction (IN / OUT). Kept free of I/O so it is unit-testable.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..config import MIN_TRACK_HITS, VEHICLE_CLASSES
from .geometry import Line, check_crossing

Point = tuple[int, int]


def empty_class_counts() -> dict[str, int]:
    return {name: 0 for name in VEHICLE_CLASSES.values()}


@dataclass
class TrackState:
    hits: int = 0
    counted: bool = False
    prev_center: Point | None = None
    passed_in: bool = False
    passed_out: bool = False


class VehicleCounter:
    """Accumulates unique and directional counts for a single video run."""

    def __init__(self, in_line: Line, out_line: Line, min_hits: int = MIN_TRACK_HITS) -> None:
        self.in_line = in_line
        self.out_line = out_line
        self.min_hits = min_hits
        self.tracks: dict[int, TrackState] = {}
        self.unique_total = 0
        self.by_class = empty_class_counts()
        self.in_total = 0
        self.out_total = 0
        self.in_by_class = empty_class_counts()
        self.out_by_class = empty_class_counts()

    def update(self, track_id: int, class_name: str, center: Point) -> TrackState:
        state = self.tracks.get(track_id)
        if state is None:
            state = TrackState(prev_center=center)
            self.tracks[track_id] = state

        state.hits += 1

        if not state.counted and state.hits >= self.min_hits:
            state.counted = True
            self.unique_total += 1
            self.by_class[class_name] += 1

        previous = state.prev_center

        if not state.passed_out and previous is not None and check_crossing(previous, center, self.out_line):
            state.passed_out = True
            self.out_total += 1
            self.out_by_class[class_name] += 1

        if not state.passed_in and previous is not None and check_crossing(previous, center, self.in_line):
            state.passed_in = True
            self.in_total += 1
            self.in_by_class[class_name] += 1

        state.prev_center = center
        return state

    def live_stats(self, frames_processed: int, frames_total: int) -> dict:
        return {
            "unique_total": self.unique_total,
            "in_total": self.in_total,
            "out_total": self.out_total,
            "by_class": dict(self.by_class),
            "in_by_class": dict(self.in_by_class),
            "out_by_class": dict(self.out_by_class),
            "frames_processed": frames_processed,
            "frames_total": frames_total,
        }

    def summary(self) -> dict:
        return {
            "unique_total": self.unique_total,
            "by_class": dict(self.by_class),
            "in_total": self.in_total,
            "in_by_class": dict(self.in_by_class),
            "out_total": self.out_total,
            "out_by_class": dict(self.out_by_class),
        }
