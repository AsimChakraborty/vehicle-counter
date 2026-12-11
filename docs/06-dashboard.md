# Feature 6 — Web dashboard

## What it does
A single page (`templates/index.html`, rendered at `/`) that lets the user upload a video
and read the results. No build step or JS framework — plain HTML/CSS/JS served by FastAPI.

## Sections
1. **Header** — title + model badge (`yolo26n.pt · CPU`).
2. **Upload** — drag-and-drop zone / click to browse; file name and size shown.
3. **Controls** — processing speed (stride) and confidence.
4. **Sample button** — runs the bundled `traffic.mp4`.
5. **Progress** — status line, frame counter, animated bar (polls `/status`).
6. **Live view** (shown while processing) — the annotated video streamed frame by frame
   from `/stream/{job_id}` (MJPEG) plus live counters: Total unique, IN, OUT and each
   class, updating every poll. Hidden automatically when the job finishes.
7. **Results** (hidden until done):
   - Summary: Total unique, Entered (IN), Exited (OUT)
   - Per-class cards: Car / Motorcycle / Bus / Truck, each with IN · OUT hint
   - FPS panel: source FPS, processing FPS, time, duration, frames, resolution
   - Annotated video player + download link
8. **Error** box — shows validation or processing failures.

## Behaviour
- `startBtn` is disabled until a file is chosen.
- On submit it `POST`s to `/upload` (or `/sample`), then polls `/status/{job_id}` every
  700 ms.
- On `done` it fetches `/result/{job_id}` and builds the cards/panels from the JSON.
- On `error` it shows the server message.

## Styling
Dark theme, CSS variables for colours; class colours defined in `CLASS_STYLE` in the
script (`car`, `motorcycle`, `bus`, `truck`). Fully responsive down to mobile width.

## Colour map
| Class | Colour |
|---|---|
| car | blue |
| motorcycle | green |
| bus | amber |
| truck | purple |
