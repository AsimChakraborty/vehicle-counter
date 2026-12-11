# Feature 3 — Unique per-class counting

## What it does
Reports how many distinct vehicles appeared in the video, split by class — the numbers
shown as cards on the dashboard (`Car 21`, `Bus 20`, …).

## Rule
A vehicle is counted **once**, using its ByteTrack id:

1. The first time a track id is seen, it is recorded with `hits = 1`.
2. Each following frame that the same id appears, `hits` increments.
3. Once `hits >= MIN_TRACK_HITS` (default **3**) the track is counted exactly once and
   marked `counted = true`.
4. Later frames for the same id never increment the count again.

## Why the minimum-hits gate
The detector occasionally fires a one- or two-frame false positive. Requiring a track to
survive 3 frames removes most of these before they reach the totals.

## Data returned
```json
{
  "unique_total": 207,
  "by_class": { "car": 172, "motorcycle": 1, "bus": 23, "truck": 11 }
}
```

## Known limitation
If ByteTrack loses and re-creates an id for the same physical vehicle (occlusion, fast
motion, crossing another vehicle), that vehicle can be counted twice. This inflates the
unique total in dense traffic.

Mitigations (future work):
- Raise `MIN_TRACK_HITS` to 5–8.
- Use a stronger tracker (e.g. BoT-SORT) with re-identification.
- Deduplicate by track trajectory similarity.
