# Desk review — premarket-2026-12-21 (final, reader-only)

**Verdict: FAIL** — the post cannot be published as rendered. Facts and copy check out; mechanical/visual gates do not. No edits made in this stage (desk and freshness records only).

## Mandatory (block)

| # | Slide / gate | Finding | Owner |
|---|---|---|---|
| 1 | s1 Cover moves | Cover is a still; the brief requires the cover loop (`poster.py loop`, clip on slide 1, ≥ 6% of frame moving). | poster-artist |
| 2 | s1 Type ladder + Spacing | Headline lines overlap (−12 px, lines "The Nasdaq/rose 1.92%/for a third" all 100 px) and heading→dek gap 18 px < 32; no hero ≥ 118 px. | poster-artist / composer |
| 3 | s3 Follow accent | "Follow The Rupee Magazine" footer not found on the slide 3 render; the copy string is a raw Python list literal (`['Follow The Rupee Magazine …', 'own']`) — a formatting leak the cold reader flagged. | storyteller + composer |
| 4 | s2 Reader clarity (market desk) | GIFT Nifty row missing: notes list an indicative GIFT Nifty ≈25,800 (F03, 06:56 IST, single broker quote) with no independent previous-close baseline (NSE 403). It cannot be cited as "vs previous close", so it is omitted — a verified source gap, not a copy error. Slide 2 rows themselves (Nifty 50 +0.27% 25,728.55, Bank +0.52%, IT +1.35%, baseline prior close, NSE+Yahoo) are correct. | planner/storyteller (needs a second source) |
| 5 | s6 Body block | Bullets block has 2 items (want 3–5): add a third cited Micron/Nike point or fold to a para. | storyteller |
| 6 | s2–s7 Same artist | Slides 2–7 carry no `medium` field, so the gate reads `None`; the picture plans do keep the cover's medium (daylight photo + white chalk doodle + lime marker trail), so this is a metadata/carousel.json declaration gap to verify against rendered pixels. | planner |

## Optional (taste / audit, for done note)

- Layout rotation: slides 5–6 and 7–8 share layouts; `layout`/`medium` fields missing/unknown on all slides.
- Cold-read (sonnet, 3/5, twice) residual: "Nifty investors" phrasing; "vs prior close" rows lack a date; s4 generic rupee line and undefined comparison base; s4/s5 say "18 Dec" while other slides say Friday; Brent "climbs" on +0.4%; PCE slide gives no expected level.
- Follow line repeats on s3 and s8.

## Freshness

`sameness.md` written (PASS, provisional): 12 new elements recorded (E931–E942), `sameness.py resting` empty, Fresh build ✓, Composition echo ✓ (closest evening-2026-12-11 0.696). **Not viewed as pixels** — judged from the picture plans and measured checks; a picture-seeing reviewer should confirm on contact.jpg.

## Figures check (notes.md)

Nasdaq +1.92%, S&P 7,302.03 +1.48%, Dow 49,581.44 +1.24%, USDINR 92.3050 (18 Dec), Brent $90.01 +0.4% (18 Dec), Nifty 50 25,728.55 +0.27% vs prior close 25,660.25 — all match notes and two sources; no stale festival or past event. Caption matches.
