# Sameness review · premarket-2026-12-22

## BLOCKER — I could not see the pictures
This reader stage has **no image-viewing capability** (no vision tool; no viewer binary — only `tesseract`). `contact.jpg`
(2682×425, 2.48 slides wide) and `recent.jpg` could not be looked at. Per the brief I did **not** decode or dump image bytes and did
not certify what I cannot see. The verdict below rests on **measured** evidence only (`sameness.py check`/`resting`), the recorded
`picture` plans and carousel.json fields — never on a claim that I saw the render.

## Elements recorded (named from the picture plans; blind picture review still owed)
cover: flat gouache editorial illustration of a stepwell with a rising waterline and floating brass pot (E973) · early-morning
financial-district skyline photo across the cover (E981, kept separate from E008 bar-skyline) · s2 reserves rows with two labelled
figures + note (E777) · split-vertical photo beside text rows (E887/E292 habit) · s3 single product still: gold bar on paper
currency notes (E974) · centered narrow photo below a full-width text block (E292) · s4 gold-loan counter with a clerk weighing a
necklace (E976) · s5 boardroom signing table with share certificates (E977) · diagonal split composition (E979) · s6 trading desk
with computer screens showing charts (E978) · frame-in-frame nested photo panel (E980) · s7 gold bangle on a brass balance scale
(E831) · s3 gold bars half-sunk in a rising pool of dollar notes (E975).

## Measured results (no words)
- Composition echo: **PASS** — closest evening-2026-12-11 **0.685** (top-3 mean < 0.75, no pair ≥ 0.86). Note it is the highest
  echo of recent runs and close to the 0.75 limit.
- Fresh build: **PASS** — no slide pages carried over from another post's build.
- Resting: **none** — `sameness.py resting` returns nothing; no recorded element is on the resting list or editor-flagged.

## Verdict
`Verdict: BLOCKED` — the two measured gates pass and nothing rests, but the brief requires a blind look at `contact.jpg` beside
`recent.jpg`, and this stage has no vision tool. The freshness gate "Sameness review" needs a reader that can actually see the
pictures (or a vision-capable agent) before a PASS is honest; the composition echo at 0.685 is also worth one more look then.

## Fix list for the planner (not mine to edit)
1. **Clip still (Cover moves)**: `carousel.json` slide 1 `clip` is `{"src": ".../loop.mp4", "frame": 0}`. `carousel.is_frame()`
   treats any slide holding a `frame` key as a still, so the poster loop reads as a still. Set `clip.src` to the existing
   `studio/posters/premarket-2026-12-22-cover/loop.mp4` and **delete the `frame` field** (a clip slide must carry no `frame`);
   no permanent `poster` slide type is needed.
2. **Poster loop strip visual check**: the measured motion gate passed; I could not view `loop-strip.jpg` to confirm no torn
   strips, holes or moving ground — the same vision-capable reader should check that alongside contact.jpg.
