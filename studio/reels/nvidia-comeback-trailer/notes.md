# nvidia-comeback-trailer — the Nvidia comeback, rebuilt from scratch on the "launch trailer vibe" blueprint (2026-11-24)

Editor: "redo the nvidia video using this blueprint · make the typography more aesthetic like the reference video · work on new B-rolls ·
start from scratch" + "make colour grading bright and attractive for viewing, not dull, pale".
Category spec: `studio/categories/launch-trailer-vibe/README.md` (News-trailer flavour: B-roll-led, captions on every scene).

## The cut — 19 scenes in 15 s (38 per 30 s), every cut on the 128 bpm grid, drop at 6.30
| # | t | class | picture | words |
|---|---|---|---|---|
| 1 | 0.00 | A | CES keynote arena (slam zoom) | Nvidia added |
| 2 | 0.68 | B | coins under a studio light | **$951 billion** |
| 3 | 1.14 | B | Times Square, red ticker | in one day. |
| 4 | 1.61 | A | the GH200 board Jensen Huang signed | It came down to one name. |
| 5 | 2.55 | B | archival WALL ST. sign (B&W) | Earlier this month, |
| 6 | 3.02 | A | Huang portrait (B&W) | Nvidia's CEO stepped down. |
| 7 | 3.96 | B | archival crowd (B&W) | The stock kept falling. |
| 8 | 4.43 | B | ticker screen (B&W) | **−48%** from its October peak. |
| 9 | 5.36 | B | trader, hand to his face (B&W) | Then, |
| 10 | 5.83 | K | black + cursor (music falls silent at 6.05) | Monday morning. |
| 11 | 6.30 | O | 3D chart: the gap fires, crane + dolly | $125.53 → $165.05 · **+31%** |
| 12 | 8.18 | A | the green GTC building | The board voted |
| 13 | 8.64 | A | Huang in colour, type behind his head | him back. |
| 14 | 9.11 | B | data-centre cabling | Unanimously. |
| 15 | 9.58 | A | Grace Hopper board | **₹88 lakh crore** That's the value it added. |
| 16 | 10.52 | B | a trader's screen climbs | But zoom out. |
| 17 | 11.46 | K | full-frame 31% (rose) | still below its October peak. |
| 18 | 12.39 | B | the city at night | He's back. |
| 19 | 13.33 | O | black → last hit 13.80: the chip powers on, logo | The stock? Not yet. |
Mix: B-roll 9 · A-roll 6 · kinetic 2 · other 2 (blueprint for 15 s: ~8 / ~4 / ~2 / ~2). Words on 19 of 19.

## Type (the references' system, not the old italic pair)
One sans (Inter Tight), centred, sentence case: captions 54 px weight 500 landing word by word on the cut (soft focus → sharp,
55 ms stagger); number punches 118–230 px weight 600 with one overshoot; a small line + cursor on black (mnowak); a full-frame
600 px number (ganimate's "now."); "him back." 210 px weight 800 behind Huang's head (rembg cutout in front).

## Grade (bright, not pale)
`grade.sh`: true blacks, brighter mid-tones, +22 % saturation + vibrance, warm highlights / teal shadows, CAS sharpening, a light
halation; page vignette 0.28 (was 0.5); no darkening filters on photos. The past (5–9) stays black and white, with more contrast.

## Facts (two sources each)
| figure | value | source 1 | source 2 |
|---|---|---|---|
| Friday 20 Nov close | $125.53 | Nasdaq.com historical | Yahoo Finance |
| Monday 23 Nov close | $165.05 | Nasdaq.com historical (+ summary PreviousClose) | Yahoo Finance |
| +31 % | 165.05 / 125.53 − 1 = 31.5 % (computed) | — | — |
| $951 billion added | 24.05 bn shares × $39.52; shares = Nasdaq.com market cap $3,998.672 bn ÷ $166.255 (23 Nov, 12:37 PM ET) | Nasdaq.com | consistent with "more than $4 trillion" market value (WCVB, 23 Nov) |
| ₹88 lakh crore | $950.5 bn × 92.95 | USD/INR Yahoo 92.90 | open.er-api 92.995 |
| −48 % from the October peak | 125.53 / 239.24 − 1 (Oct 6 close) | Nasdaq.com | Yahoo |
| 31 % below the October peak | 1 − 165.05 / 239.24 | Nasdaq.com | Yahoo |
| CEO stepped down earlier this month | 12 Nov | Yahoo Finance | Yahoo live blog / WCVB (resignation, then reinstatement) |
| board voted him back, unanimously, Monday | 23 Nov | WCVB | Yahoo Finance |
| chart: Monday's 5-minute bars | `intraday-mon.json` (78 bars, Yahoo) + the official close | Yahoo | close agrees with Nasdaq.com |
Source outlets never on screen. No buy/sell call.

## Assets
- Footage (9:16 crops, Real-ESRGAN ×4 — `prep.sh`, `tools/sr.py`):
  - Coverr: coverr-a-heap-of-old-money-illuminated-in-studio-lighting-9527 · coverr-times-square-billboards-8783 ·
    coverr-a-screen-showing-financial-analysis-of-a-cryptocurrency-3490 · (from the earlier cut) coverr-a-trader-appearing-upset-while-analyzing-a-candlestick-chart-3403 ·
    coverr-a-man-analyzing-the-stock-market-5128 · coverr-manhattan-skyline-7479 — https://coverr.co/videos/<slug>
  - Internet Archive: "THE GOLDEN TWENTIES" 1920s documentary excerpt, 1929 Wall Street crash (Periscope Film) —
    https://archive.org/details/Ct02HOrAPFjh97krFiH7oUnUWxhNv4 (9:20 WALL ST. sign, 9:23 crowd; burned-in timecode scaled out of frame)
  - Wikimedia Commons: "QCT shows Nvidia Grace Hopper Arm with Nvidia GPU Server.webm" (0:09 board, 0:30 the signed board) ·
    "Data Center Tour & Technical Deep Dive into the Power, Data and Cooling Infrastructure!.webm" (12:04 cabling)
- Stills: Commons "Jensen Huang Nvidia Keynote CES 2025.jpg" · "Jensen Huang Stanford 2026-04-30 010 (cropped).jpg" (+ plate / rembg cutout) ·
  "NVIDIA GTC 2025.jpg" · NVIDIA logo.
- Music: `studio/music/nvidia-trailer-v5` (CC0, `tools/trailer_cue.py`, re-scored to this cut). SFX: Glitch 01 (JacksonMiller0), Metronome weak pulse (unfa), CC0.

## Build
`./prep.sh <sources dir> <x4v3.onnx>` → `node render.cjs frames build/frames 0,450` (4 workers) → `python3 tools/trailer_cue.py` →
`python3 tools/mix.py` → `./grade.sh build/frames audio/master.wav renders/nvidia-comeback-trailer.mp4`.

## v6 (editor 2026-11-24: "fix the pacing — the text comes and it shifts to the next screen (eg 951 billion) · when you show Jensen's
photo, after a few seconds colour-zap and blink it · work only in USD · refine the pacing and bring more visually striking scenes")
- **Two tracks.** Pictures still cut on the 128 bpm grid underneath; the words now live on their own track (`LINES`) and HOLD until
  they're read: every line ≥ 0.9 s, numbers ≥ 1.2 s, exits on a beat. A line carries across cuts ("Then its CEO stepped down." over the
  WALL ST. sign → Huang; "−48% from its October peak." over the ticker → the crowd; "Unanimously." over cabling → the Grace Hopper board).
  "$951 billion" now holds 1.41 s (was 0.23 s).
- **Striking scenes:** the opener's GRID montage (six tiles fly in and keep swapping footage on the 8th notes under the figure — R2's
  opening grammar, ours) · the COLOUR ZAP on Huang (B&W hold → colour with a red/cyan channel split → white flash → B&W → wide split →
  an inverted blink → colour settles, frame-scripted at 30 fps, SVG channel filters) · the giant 31 % with Times Square's red tickers
  playing inside the letters (R3's letters-as-windows, ours).
- **USD only:** the ₹ line is gone; the Grace Hopper board now sits under "Unanimously.".
- Scenes: 18 (36 per 30 s) — B-roll 7 + the 6-tile grid · A-roll 6 · kinetic 2 · other 2. Music re-timed (dip from 12.63; a hit on the
  zap and on the giant 31 %; glitch SFX on the zap frames).

## v7 (editor 2026-11-24: "mnowak transitions between images · Epidemic transition SFX · text stays at an easy speed while the pictures move
· larger-than-life B-roll (nebula, space, big industry) · a meaningful colour journey to a colourful end · more script, narrate a great
event · colourful portfolio-app end screens" + "take the colorist's help, SaaS-level premium")
- **30 s, 26 scenes (26 per 30 s)**, 128 bpm, drop on beat 35 (16.41 s). Cold open (cosmic, larger than life): Orion nebula · Webb deep
  field · CES arena · aurora from orbit · six-tile grid ($951 billion) · Artemis II launch · grinder sparks · Grace Hopper · the signed board →
  the past in B&W: Wall St · Huang · crowd · ticker (−48%) · trader · Earth at night · black card "Then, on Monday morning…" (music silent) →
  the drop: GTC · Huang colour zap ("him back.") · cabling · 3D chart (+31%) · rise screen · giant 31% with footage inside → the end: three
  portfolio-app screens (NVDA $165.05 ▲ +31.48% · portfolio +4.60% today · tiles + price alert) · NVIDIA logo + "He's back.".
- **Narration track (11 lines, ~60 words, ×4 v6):** words arrive at ~8 a second and hold until read, carried across cuts.
- **Transitions (mnowak's kit, one per cut):** colour-bar wipe with the incoming shot tinted · negative blink · halftone dot ring → white flash
  · datamosh smear · light-leak through black · defocus-in · shockwave rings · UI pushes · white drop flash.
- **SFX:** 32 Epidemic Sound cues (14 files, ids in `audio/es/manifest.json`; the MP3s are not committed), one sound family per transition type
  and aligned by each file's measured transient peak (`tools/mix7.py`). Cue: `tools/trailer_cue7.py` → `studio/music/nvidia-trailer-v7` (CC0):
  E minor cosmic open → the past (clock, falling piano) → silence → drop drive → **G major** resolve under the app screens → the last hit.
- **Colour (by the colorist — color.md/color.json, `chosen_by: colorist`):** cold cosmic blue → B&W past → colour floods back at the drop →
  a premium midnight-indigo glass UI; one mint (#6df2a6) owns "up" from the chart to the sparkline, one apricot counter (#ff9f7a) for the
  negatives and the dawn glow; the pink and the five-hue gradient are gone. Grade eases to saturation 1.08 / vibrance .16 from 24.6 s.
- **Illustrative portfolio:** the end screens' portfolio is labelled illustrative ($128,460, 15.3 % in NVDA, the rest flat on the day);
  the NVDA figures are the real close. Our own generic app design, no broker branding.
- **Iron gate (E-043):** this reel was first built with Claude Code's own colours; `engine/color_gate.py` now blocks the encode unless every
  colour is in the colorist's color.json.

## v8 (editor 2026-11-24: full spoken sentences in the voice AND the subtitles · no AI English ("your portfolio felt it / bled") · the last
10 s close on a Rupee Mechanics follow screen, "very sexy coloured" · a creative way into "He's back." · ElevenLabs voice · "more trendy
synthwave, 2049-inspired")
- **Script:** `script.md` (Status: locked, golden-rulebook structure map). 110 spoken words; hook "In one day, Nvidia added $951 billion." ·
  lock-in (contrast) "Not for a new chip. Not for a product. For one man." · body 1 the fall + "If you held Nvidia, your portfolio bled for
  weeks." · rehook "Then, on Monday morning, the board voted him back." · body 2 "+31% … But zoom out, and you'll notice it's still 31% below
  its October peak." · closing "He's back." · CTA "Follow Rupee Mechanics, and catch the next big market story before the crowd does."
- **Voice:** ElevenLabs, house voice Lucan Rook (15CVCzDByBinCIoCblXo), Multilingual v2, one continuous take, via the ElevenLabs connector (no
  API key in this container). The connector can't set voice_settings, so the house speed 1.09 was applied afterwards (ffmpeg atempo, pitch
  kept); stability/similarity/style are the voice's defaults. Two takes (2 × 838 credits); take A garbled one phrase ("it's still up to you"),
  take B is word-perfect → `audio/vo-source-takeB.mp3` → `audio/vo-full.wav` (45.8 s). Word times: faster-whisper (base.en) on the take
  (`audio/vo-words.json`); subtitles `tools/captions8.py` → `audio/captions8.json` (17 full-sentence cues, every word on its spoken moment).
- **Edit:** 24 scenes cut on the spoken words (snapped to 16ths of 128 bpm); the voice starts at 0.45 s so "the board voted him back" lands on
  the drop (beat 49, 22.97 s). New scenes: the bleeding portfolio (apricot line through the B&W, illustrative), "zoom out" as a pull-back, the
  31% that snaps into letters on the word "31", a zoom into the portfolio line's glowing head that blooms into Huang + "He's back.", and the
  Rupee Mechanics follow screen (wordmark, Follow → Following ✓ tap, next-story cards, a neon synthwave floor under a sodium horizon).
- **Illustrative portfolio (computed in the page):** $128,460 on Monday, 15.3 % NVDA at Friday's weight, the rest flat; back-solved to the 6 Oct
  peak → "bled" −12.2 % to Friday, +4.60 % on Monday, −7.9 % since the peak. NVDA figures are the real closes.
- **Colour:** the colorist's v8 tokens (color.json "v8"; gate ✓ 34 tokens).
- **Score:** `tools/synth8.py` → `studio/music/nvidia-synth-v8` (CC0, original): CS-80-style brass swells and sub foghorns in a neo-noir
  mood (no material from any film) → the past (drone, clock, piano) → silence → an 80s synthwave drive at the drop (4-on-the-floor, gated
  snare, 16th bass, ping-pong arps) → a breath on "zoom out" → G major for the app → a brass bloom on "He's back." → the full groove under the
  follow screen. Mix `tools/mix8.py`: voice −16 LUFS, music sidechain-ducked under it, 32 Epidemic SFX; master −14.1 LUFS, −2.2 dBFS.
