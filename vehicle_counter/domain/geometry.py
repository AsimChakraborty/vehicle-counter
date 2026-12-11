"""Line-crossing geometry. Pure functions — no framework or I/O dependencies."""

from __future__ import annotations

from typing import Sequence

Point = tuple[int, int]
Line = tuple[Point, Point]


def scale_line(
    line: Sequence[Sequence[int]],
    width: int,
    height: int,
    reference_width: int,
    reference_height: int,
) -> Line:
    """Scale a reference-frame line to the actual video resolution."""

    sx = width / reference_width
    sy = height / reference_height
    return (
        (int(line[0][0] * sx), int(line[0][1] * sy)),
        (int(line[1][0] * sx), int(line[1][1] * sy)),
    )


def orientation(a: Point, b: Point, c: Point) -> int:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def on_segment(a: Point, b: Point, p: Point) -> bool:
    return (
        min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
        and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    )


def segments_intersect(p1: Point, p2: Point, q1: Point, q2: Point) -> bool:
    """Return True if segment p1->p2 (movement) crosses q1->q2 (counting line)."""

    o1 = orientation(p1, p2, q1)
    o2 = orientation(p1, p2, q2)
    o3 = orientation(q1, q2, p1)
    o4 = orientation(q1, q2, p2)

    if (
        ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0))
        and ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0))
    ):
        return True

    if o1 == 0 and on_segment(p1, p2, q1):
        return True
    if o2 == 0 and on_segment(p1, p2, q2):
        return True
    if o3 == 0 and on_segment(q1, q2, p1):
        return True
    if o4 == 0 and on_segment(q1, q2, p2):
        return True

    return False


def check_crossing(previous: Point, current: Point, line: Line) -> bool:
    """Whether a vehicle moved from `previous` to `current` across `line`."""

    if previous == current:
        return False
    return segments_intersect(previous, current, line[0], line[1])
