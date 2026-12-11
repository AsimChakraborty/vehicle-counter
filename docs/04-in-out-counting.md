# Feature 4 — IN / OUT line-crossing counting

## What it does
Draws two horizontal "gate" lines across the video and counts vehicles crossing them:

- **IN line** (green, default 40% of frame height)
- **OUT line** (red, default 70% of frame height)

Movement is tracked using the vehicle's bounding-box centre (`cy`).

## Rule
For each track id the previous centre `prev_cy` is stored.

- **IN:** `prev_cy < line_in_y <= cy` → vehicle moved downward across the IN line.
  Increments `in_total` and `in_by_class[class]`.
- **OUT:** `prev_cy > line_out_y >= cy` → vehicle moved upward across the OUT line.
  Increments `out_total` and `out_by_class[class]`.

Each direction is flagged per track (`in`, `out`) so a vehicle is counted **at most once**
per line, even if it hovers around the threshold.

## Configuration
Set by ratios in `process_video(...)`:

```python
line_in_ratio=0.40   # IN line at 40% of height
line_out_ratio=0.70  # OUT line at 70% of height
```

The chosen pixel rows are returned as `line_in_y` / `line_out_y`. Extract a frame from
the video to help pick line coordinates for a new camera angle.

## Data returned
```json
{
  "in_total": 9,
  "in_by_class":  { "car": 0, "motorcycle": 0, "bus": 8, "truck": 1 },
  "out_total": 64,
  "out_by_class": { "car": 54, "motorcycle": 0, "bus": 7, "truck": 3 },
  "line_in_y": 191,
  "line_out_y": 334
}
```

## Note on direction vs. scene
The IN/OUT meaning depends on camera orientation. If your camera is flipped, swap the
ratios or invert the comparison conditions.
