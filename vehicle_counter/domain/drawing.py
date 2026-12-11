"""Drawing helpers for annotated frames."""

from __future__ import annotations

import cv2
import numpy as np

from .geometry import Line


def draw_counting_lines(frame: np.ndarray, out_line: Line, in_line: Line) -> None:
    # Blue = OUT
    cv2.line(frame, out_line[0], out_line[1], (255, 0, 0), 3)
    cv2.putText(
        frame, "OUT", (out_line[0][0], max(out_line[0][1] - 10, 20)),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2,
    )

    # Green = IN
    cv2.line(frame, in_line[0], in_line[1], (0, 255, 0), 3)
    cv2.putText(
        frame, "IN", (in_line[0][0], max(in_line[0][1] - 10, 20)),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2,
    )


def draw_counters(frame: np.ndarray, unique: int, in_count: int, out_count: int) -> None:
    cv2.putText(frame, f"Unique: {unique}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
    cv2.putText(frame, f"IN: {in_count}", (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
    cv2.putText(frame, f"OUT: {out_count}", (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)


def draw_vehicle(
    frame: np.ndarray,
    box: tuple[int, int, int, int],
    center: tuple[int, int],
    label: str,
) -> None:
    x1, y1, x2, y2 = box
    color = (255, 255, 0)
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
    cv2.circle(frame, center, 4, (0, 255, 255), -1)
    cv2.putText(frame, label, (x1, max(y1 - 8, 12)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
