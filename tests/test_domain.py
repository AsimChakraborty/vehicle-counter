"""Unit tests for domain rules. Run: `python tests/test_domain.py` (no pytest needed)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vehicle_counter.config import IN_LINE, MIN_TRACK_HITS, OUT_LINE  # noqa: E402
from vehicle_counter.domain.counters import VehicleCounter  # noqa: E402
from vehicle_counter.domain.geometry import check_crossing, segments_intersect  # noqa: E402


def test_geometry_crossings() -> None:
    assert check_crossing((200, 250), (200, 300), OUT_LINE) is True
    assert check_crossing((200, 300), (200, 250), OUT_LINE) is True
    assert check_crossing((100, 200), (300, 200), OUT_LINE) is False
    assert check_crossing((50, 300), (50, 350), OUT_LINE) is False
    assert check_crossing((600, 240), (600, 320), IN_LINE) is True
    assert check_crossing((500, 200), (700, 200), IN_LINE) is False
    # A crossing of the right line must not count as the left line.
    assert check_crossing((600, 240), (600, 320), OUT_LINE) is False
    # Identical points never cross.
    assert segments_intersect((5, 5), (5, 5), OUT_LINE[0], OUT_LINE[1]) is False


def test_unique_counted_once_after_min_hits() -> None:
    counter = VehicleCounter(in_line=IN_LINE, out_line=OUT_LINE, min_hits=MIN_TRACK_HITS)
    for i in range(MIN_TRACK_HITS - 1):
        counter.update(1, "car", (100, 100 + i))
    assert counter.unique_total == 0
    counter.update(1, "car", (100, 100 + MIN_TRACK_HITS))
    assert counter.unique_total == 1
    # Further frames must not increment unique again.
    counter.update(1, "car", (100, 120))
    counter.update(1, "car", (100, 130))
    assert counter.unique_total == 1
    assert counter.by_class["car"] == 1


def test_out_counted_once_per_track() -> None:
    counter = VehicleCounter(in_line=IN_LINE, out_line=OUT_LINE, min_hits=MIN_TRACK_HITS)
    # Cross the OUT line upward then back downward: still a single OUT.
    counter.update(7, "truck", (200, 320))
    counter.update(7, "truck", (200, 250))  # crosses OUT
    counter.update(7, "truck", (200, 320))  # re-crosses, must be ignored
    assert counter.out_total == 1
    assert counter.out_by_class["truck"] == 1
    assert counter.in_total == 0


def test_in_counted_once_per_track() -> None:
    counter = VehicleCounter(in_line=IN_LINE, out_line=OUT_LINE, min_hits=MIN_TRACK_HITS)
    counter.update(3, "bus", (600, 200))
    counter.update(3, "bus", (600, 340))  # crosses IN
    counter.update(3, "bus", (600, 200))  # re-crosses, ignored
    assert counter.in_total == 1
    assert counter.in_by_class["bus"] == 1
    assert counter.out_total == 0


def test_in_out_are_separate_buckets() -> None:
    counter = VehicleCounter(in_line=IN_LINE, out_line=OUT_LINE, min_hits=1)
    counter.update(11, "car", (200, 320))
    counter.update(11, "car", (200, 250))  # OUT
    counter.update(22, "car", (600, 200))
    counter.update(22, "car", (600, 340))  # IN
    assert (counter.in_total, counter.out_total) == (1, 1)
    assert counter.unique_total == 2


def _run_all() -> None:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"\n{len(tests)} tests passed")


if __name__ == "__main__":
    _run_all()
