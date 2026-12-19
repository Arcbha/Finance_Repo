# nvidia-huang-comeback — 15 s launch-trailer cut (editor request 2026-11-23)

Brief: 15 s, Jensen Huang / Nvidia comeback, kinetic motion graphics, launch-video format from a capital-markets view
(share value up), neon green graph on black. Reference: @anugrahthegoat's "Launch videos should look like Netflix
Trailers" (X, 22 Nov 2026, 1920×1080, 13.4 s). Learned, not copied: cold-open punch type, glitch hand-offs, a lock-on
bracket around the subject, a glowing line with a lit head, a dark product-reveal end. Ours: 9:16, data-driven, one neon.

Build: standalone deterministic HTML (`index.html`, every frame = `R(t)`), `node render.cjs frames` (Playwright, 30 fps,
450 frames, ~30 s on 3 workers) → ffmpeg with music. Not the engine pipeline: no VO, so no word anchors or captions.
Output: `renders/nvidia-huang-comeback.mp4` (1080×1920, 15.0 s, −14 LUFS).

## Beats
| t (s) | beat | on screen |
|---|---|---|
| 0–1.1 | hook (flash-forward) | "+32%" · NVDA · Monday, 23 Nov · faint intraday line rising · "First, the fall." → glitch |
| 1.1–3.7 | the fall | daily closes Oct 6 → Nov 20 (white), counter steps through real closes, "CEO steps down" marker, "−48% from the Oct 6 peak" |
| 3.7–6.0 | the turn | Huang duotone portrait, neon bracket locks on, "Monday morning, / the board brought him back." · "Unanimous vote" (music: one-bar drop + riser) |
| 6.0–10.4 | the launch | flash; Friday close $125.53 dashed; the gap streaks up with sparks, 5-min bars draw, counter → $166.22, "+32% by midday Monday" (beat drops at 6.0) |
| 10.4–12.9 | value | bars $3.02 trn (Fri) → $4.00 trn (midday); "$979 bn" added; "≈ ₹91 lakh crore, in one morning" |
| 12.9–15.0 | end | NVIDIA mark · "He's back." · "Still 31% below its October peak." · Rupee Mechanics |

## Facts (two sources each)
| on screen | value | source 1 | source 2 |
|---|---|---|---|
| Friday close $125.53 | 20 Nov 2026 close | Nasdaq.com historical | Yahoo Finance chart |
| $166.22 at 12:37 PM ET, "+32%" | 166.22 / 125.53 − 1 = +32.4 % (computed) | Yahoo 166.22 | Nasdaq.com 166.255 (+32.44 %), gap 0.02 % |
| Oct 6 peak $239.24, "−48%" | 125.53 / 239.24 − 1 = −47.5 % → −48 % | Nasdaq.com historical (close 239.24, high 243.37) | Yahoo (close 239.24) |
| "31% below its October peak" | 1 − 166.22 / 239.24 = 30.5 % → 31 % | as above | as above |
| all daily closes Oct 6 – Nov 20 | `DAILY` in index.html | Nasdaq.com | Yahoo (`yahoo-daily.txt`) — identical to the cent |
| 5-min bars | `intraday.json` (Yahoo, 9:30–12:35 ET) + 12:37 print | Yahoo | Nasdaq.com day range 156.93–171.50 agrees |
| $4.00 trn now / $3.02 trn Fri / $979 bn added | Nasdaq.com market cap $3,998.672 bn at $166.255 → 24.05 bn shares; × prices | Nasdaq.com summary | WCVB: market cap "more than $4 trillion" |
| ≈ ₹91 lakh crore | $979 bn × ₹92.8 | USD/INR Yahoo 92.90 | open.er-api 92.75 (both round to ₹91 lakh crore) |
| Board reinstated Huang Monday, unanimous vote | 23 Nov 2026 | WCVB ("voted unanimously … as president and CEO") | Yahoo Finance (board "reinstated Jensen Huang as CEO and president") |
| "CEO steps down" marker at 12 Nov | resigned 12 Nov | Yahoo Finance ("resigned … on Nov. 12") | Yahoo live blog: reinstated "12 days after accepting his resignation" (≈ 11 Nov) — marker sits on the 12 Nov session; no date is shown on screen |

Prices are frozen at 12:37 PM ET (session still open at render); the tag says so. No allegation details on screen; the
story is the market move. Source outlet never shown (T36). Educational, no buy/sell call.

## Assets
- `assets/huang.jpg` → `huang-duo.jpg` (green duotone, background darkened): Wikimedia Commons,
  "Jensen Huang Stanford 2026-04-30 010 (cropped).jpg", https://commons.wikimedia.org/wiki/File:Jensen_Huang_Stanford_2026-04-30_010_(cropped).jpg
- `assets/logo-nvidia.svg` (+ white-text copy): https://commons.wikimedia.org/wiki/File:NVIDIA_logo.svg
- Music: `studio/music/nvidia-comeback` — original, composed in code (`engine/synthwave.py --bpm 128 --key E --bars 24 --seed 23`), CC0;
  window 25.88–40.88 s so the lift (drop + riser) sits under the portrait and full2 lands at t = 6.0.

## Type
Anton (hero 260 · heading 88) for figures and the title; Inter 600 52 (statements), Inter 500 28 (tags). Sentence case.

## v2 (editor 2026-11-23: "pacing, kinetic graphics, typography, easing, camera angles need fixing… better b-roll… lighting looks like AI slop… two font styles")
- `index.html` (v1 kept as `v1.html` + `render-v1.cjs`). Output `renders/nvidia-huang-comeback-v2.mp4`. Audit vs reference: `audit/ref-compare.md`.
- Type: Inter Tight 600 lowercase (upper line) + Zodiak Variable Italic (lower line, mint #7dffa8; loss in rose #ff9a96). Instrument Serif dropped: no ₹ glyph.
- Ten shots, cuts on the 128 bpm grid; drop at 6.30 (music window 25.575–40.575 s).
- B-roll footage (cdn.coverr.co, trimmed/cropped/graded by `prep.sh` → `assets/clips/`):
  fall = coverr-a-trader-appearing-upset-while-analyzing-a-candlestick-chart-3403 (1.1–2.5 s) ·
  rise = coverr-a-man-analyzing-the-stock-market-5128 (14.0–15.9 s) · city = coverr-manhattan-skyline-7479 (4.0–5.9 s)
  — https://coverr.co/videos/<slug>
- Stills (Wikimedia Commons, `assets/stills/`): ces-arena = "Jensen Huang Nvidia Keynote CES 2025.jpg" · huang-blackwell = "Jensen Huang - RTX Blackwell - Nvidia Keynote - CES 2025 Las Vegas (3).jpg" ·
  h100-cards = "NVIDIA H100 (极客湾Geekerwan) 004.png" (watermark cropped out of frame) · gtc-building = "NVIDIA GTC 2025.jpg" (unused).
- Re-render: `./prep.sh <dir with the coverr mp4s>` (or `./prep.sh` to only re-explode frames) → `node render.cjs frames build/frames 0,450` → ffmpeg (command in audit/ref-compare.md history / this file's v1 section).

## v3 (editor 2026-11-23: "Do all 7, then audit with the reference again")
1. **One grade** for the whole film at encode — `grade.sh` (RGB chain: cool/mint shadows, warm highlights, soft roll-off, −7 % saturation,
   highlight halation, no grain). Lesson: `eq` silently converts to YUV; a screen blend then mixes YUV with RGB planes → purple. Pin `format=gbrp`.
2. **Footage clarity**: Coverr's 4K originals are login-only (`original.mp4` 404 from here), so the 608×1080 crops are upscaled ×4 with
   Real-ESRGAN General x4v3 (ONNX, huggingface.co/tamnvcc/Real-ESRGAN-General-x4v3_float, `tools/sr.py`, ~9 s/frame on 4 CPUs) and Lanczos'd to 1080×1920.
   `assets/clips/*.mp4` now hold the upscaled sequences.
3. **Real 3D charts** — `gl.js` (three.js r180, vendored): glass ribbon (tube + glow tube), area curtain fading to the floor, mirrored
   reflection under a semi-glossy floor, point light at the head lighting the floor, exponential fog, depth of field (focus = camera→target),
   bloom. Fall: the camera orbits while tracking the head, lands on a 3/4 view of the whole seven weeks. Launch: low grazing angle on Friday's
   close, the gap fires, crane up + dolly back. Labels are HTML (Inter Tight) placed by projecting the 3D points.
4. **Depth type + grid**: magazine-cover shot — `assets/stills/huang-plate.jpg` (blurred, darkened background only) → "him back." →
   `huang-cut.png` (rembg u2net cutout) → upper line + bracket; plate, type and person scale at different rates (parallax).
   Every other type block sits on the grid: TOP block starts at y 300, BOTTOM block ends at y 1480, x 70.
5. **Motion blur**: `render.cjs` averages 8 sub-frames over a 180° shutter inside `window.FAST` (slam-zoom, push-through, stage insert,
   gap firing, dolly, whip, wipe). Pages are served over a local HTTP server (ES modules don't load from file://).
6. **Hero chip** end card (three.js): substrate, steel stiffener ring, two clear-coated dies with an emissive circuit texture that powers on
   as "back." lands, 8 HBM stacks, gold edge pads; RoomEnvironment reflections, rim + key + mint accent light; slow turn.
7. **Sound design** — `tools/mix.py` → `audio/master.wav` (−14 LUFS, −1 dBTP), cue sheet `audio/sfx.json` (13 hits + 12 counter ticks).
   All CC0 via Openverse/Freesound (`audio/library.json`): Swipe Whoosh + Swosh (qubodup), Deep Whoosh #1 (Kinoton), SUB A# (uzerx),
   Soft Cinematic Impact + Riser (Rizzard), Metronome weak pulse (unfa), Glitch 01 (JacksonMiller0), Woosh_Low_02 (moogy73).
Build: `./prep.sh <coverr dir> <x4v3.onnx>` (or `./prep.sh` to re-explode frames) → `node render.cjs frames build/frames 0,450`
(4 workers on ranges) → `python3 tools/mix.py` → `./grade.sh build/frames audio/master.wav renders/nvidia-huang-comeback-v3.mp4`.

## v4 (editor 2026-11-24: three more references — "re-do… learn music taste… launch trailer vibe")
References (learned, not copied): @Ankush_Visuals Anthropic-IPO finance trailer (55 s) · @_ganimate_ "Launches can also look like Netflix
Trailers" (38 s) · @mnowakdesign studio showreel as a movie trailer (47 s). Downloaded via api.fxtwitter.com → video.twimg.com.
**Picture grammar:** real-news / archival montage with hard cuts on the music (15–26 cuts vs our 1), small centred lines and black
intertitle cards, one accent colour on a monochrome world (ganimate: B&W + yellow), number punches with overshoot (ankush: 31 % of moves).
**Music taste (librosa, tools in the session):** tempo 108–144 · 3–5 hits/s (ours 7.7) · sub < 80 Hz 8–48 % (ours 59 %) · loudness swing
~11 dB p90–p10 (ours 3.5 dB std) · arc: quiet open → peak at 60–75 % → a dip / hard silence before the last push → a final hit ringing into
silence · all four carry narration (voice-over) over the bed.
**v4 changes:** original trailer cue `tools/trailer_cue.py` → `studio/music/nvidia-trailer/` (CC0): sting · drone + ticking clock + falling
solo piano + a sub "downer" under the fall · hush, heartbeat, riser · 0.25 s true silence (−240 dB) · braam + impact on the drop · syncopated
toms + 8th-note ostinato + rising arpeggio with the rocket · string ostinato build · hits on the cuts · a −35 dB dip for the honest line ·
black beat · the last hit on "back." ringing out. Swing 10.7 dB p90–p10. Picture: intertitle "monday morning." · B&W past (shots 1–5) with
rose as the only accent, mint "him back." as the first colour back, colour floods in on the drop · hard cuts on beats (value → city → GTC
insert → H100 → black → last hit at 13.80) · overshoot pops on +32 % / −48 % / $979 billion / back. · SFX trimmed to the edit (`tools/mix.py`).
Not done: voice-over (every reference has one) — ElevenLabs is paid; ask the editor first.
