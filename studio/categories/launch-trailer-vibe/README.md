# Category: Launch trailer vibe

> **The bar (2026-11-24):** `nvidia-comeback-trailer` v8, editor: "This is the level we wanted to achieve." How to make one:
> `studio/TRAILER-PLAYBOOK.md`. Metaphorical B-roll: `studio/BROLL.md` + the broll-artist agent.

A story told like a film trailer: fast real-world montage, words that land on the music's hits, a held breath before the drop,
a reveal at the end. Created 2026-11-24 from the editor's three references (learned, never copied — CLAUDE.md "References"):

| ref | what | length | link |
|---|---|---|---|
| **R2 · Ankush** | Anthropic IPO finance trailer (news story) | 55.5 s | https://x.com/Ankush_Visuals/status/2125071367183995185 |
| **R3 · ganimate** | "Launches can also look like Netflix Trailers" (AI app launch) | 37.8 s | https://x.com/_ganimate_/status/2124375141673271431 |
| **R4 · mnowak** | design-studio showreel as a movie trailer (product UI) | 47.1 s | https://x.com/mnowakdesign/status/2120228276321046705 |

Measured with `engine/scene_breakdown.py` (scene detection + by-eye classification of every scene; data in `refs/<name>/labels.json`,
sheets in `refs/<name>/sheet-*.jpg`, totals in `refs/stats.json`).

## What counts as what
- **A-roll** — the story's own subject: its people, its events, its offices and objects, its product UI (R2: Anthropic's executives,
  the Nasdaq listing; R4: the app's screens).
- **B-roll** — cutaways that set mood or context: cities, crowds, traders, machines, archival film, nature, abstract light.
- **Kinetic type** — type IS the scene: a word or line on a plain or abstract field (title cards, full-frame words, intertitles).
- **Other** — data (charts, tickers, diagrams), documents (headline / filing crops), the logo / end card.
- Separate from the class: **text on screen** — a caption or word sitting over a shot (R2 and R3 caption almost every shot,
  word by word with the voice-over).

## The numbers — per 30 seconds
| | R2 Ankush | R3 ganimate | R4 mnowak | **mean (the category)** |
|---|---|---|---|---|
| **scenes per 30 s** | 39.5 | 30.2 | 29.9 | **33** (one cut every 0.9 s) |
| average scene | 0.76 s | 0.99 s | 1.00 s | **0.9 s** |
| **B-roll** | 22.7 (58 % of scenes · 51 % of time) | 19.0 (63 % · 53 %) | 10.2 (34 % · 29 %) | **17 per 30 s · 52 % of scenes · 44 % of time** |
| **A-roll** | 9.2 (23 % · 19 %) | 1.6 (5 % · 5 %) | 11.5 (38 % · 32 %) | **7 per 30 s · 22 % · 19 %** |
| **Kinetic type** (cards) | 0.5 (1 % · 6 %) | 7.9 (26 % · 32 %) | 4.5 (15 % · 22 %) | **4 per 30 s · 14 % · 20 %** |
| **Other** (data · docs · logo) | 7.0 (18 % · 23 %) | 1.6 (5 % · 10 %) | 3.8 (13 % · 17 %) | **4 per 30 s · 12 % · 17 %** |
| text on screen (any) | 92 % of scenes | 97 % | 57 % | **82 %** |
| voice-over | yes | yes | no (lines on screen) | 2 of 3 |

Read it as: **of ~33 scenes in 30 s → ~17 B-roll, ~7 A-roll, ~4 kinetic cards, ~4 data / document / logo** — and words on screen in
four of every five scenes. Kinetic cards are few but long (14 % of scenes hold 20 % of the time): they are the reads.

Three flavours inside the category (pick one per post):
- **News trailer (R2)** — B-roll-heavy with captions on everything, A-roll of the company's people, data + headline crops as proof,
  almost no kinetic cards. Fastest cut (40 per 30 s). → our default for a market-news story.
- **Manifesto trailer (R3)** — archival B-roll + big kinetic words, no people on camera, the product only at the end. → a theme or thesis post.
- **Product trailer (R4)** — moody B-roll + blueprint diagrams first, then a burst of product UI, kinetic lines on black. → a launch / IPO / product story.

## Where things sit (opening · middle · close — scenes per third, A / B / K / Other)
| | opening third | middle third | closing third |
|---|---|---|---|
| R2 | 9 / 14 / 0 / 3 | 5 / 17 / 0 / 4 | 3 / 11 / 1 / 6 |
| R3 | 0 / 11 / 4 / 0 | 1 / 9 / 5 / 0 | 1 / 4 / 1 / 2 |
| R4 | 0 / 12 / 2 / 4 | 3 / 4 / 4 / 1 | 15 / 0 / 1 / 1 |

The arc they share: **open on B-roll and mystery** (who / what is withheld) → **the middle trades B-roll for words** (kinetic cards and
the thesis) → **the close reveals the subject** (A-roll / product / proof) and ends on the logo or a typed last line.

## Blueprint
**30-second post (≈ 33 scenes)**
| section | time | scenes | mix |
|---|---|---|---|
| Cold open | 0–6 s | 7–8 | B-roll + one A-roll flash; caption words on the beat; the hook number as a punch |
| The setup | 6–15 s | 10–11 | B-roll-led with captions; 1–2 kinetic cards; 1 data or headline proof |
| The turn | 15–17 s | 1–2 | a kinetic card on black + a held breath (the music's silence) |
| The drop | 17–26 s | 10–11 | A-roll / product / chart reveal; cuts on every hit; 1 kinetic card |
| The close | 26–30 s | 2–3 | the last line typed or a full-frame word → logo |

**15-second post (≈ 16–17 scenes)** — same arc at half the scene count: open 4 · setup 5 · turn 1 · drop 5 · close 1–2.
Mix: ~8 B-roll · ~4 A-roll · ~2 kinetic cards · ~2 data / document / logo. Words on ≥ 4 of every 5 scenes.

House rules still apply on top: two-source data for every figure, the news source never shown (so R2's headline crops become
primary-document crops — a filing, an exchange notice), sentence case, the grid (`studio/reels/nvidia-huang-comeback` v3+).

## Music for the category (librosa, same references)
Tempo 108–144 · 3–5 hits per second · sub (< 80 Hz) under ~45 % · loudness swing ~8–19 dB · quiet open → peak at 60–75 % → a dip or a
hard silence before the last push → one final hit ringing into silence. Score the cue to the shot clock. Worked example:
`studio/reels/nvidia-huang-comeback/tools/trailer_cue.py` (→ `studio/music/nvidia-trailer`). More in `studio/music/README.md`.

## Our first post in the category — nvidia-huang-comeback v4 (15 s) against the blueprint
| | v4 | blueprint (15 s) |
|---|---|---|
| scenes | 12 (24 per 30 s) | 16–17 (33 per 30 s) |
| B-roll | 3 (trader ×2, city) | ~8 |
| A-roll | 5 (keynote, portrait, stage, GTC, H100) | ~4 |
| kinetic cards | 1 ("monday morning.") | ~2 |
| other | 3 (two 3D charts, end card) | ~2 |
| text on screen | 11 of 12 | ≥ 13 of 16 |
Next cut: four or five more B-roll scenes at ~0.6 s (traders, the exchange, chips, data centres), one more kinetic card in the setup,
and a voice-over (2 of 3 references use one — paid, ask first).

## Measure a new reference
```
python3 engine/scene_breakdown.py detect <video.mp4> studio/categories/launch-trailer-vibe/refs/<name> [--thresh 0.12 for dark, soft cuts]
#   look at refs/<name>/sheet-*.jpg, write refs/<name>/labels.json (classes above; split scenes the detector merged)
python3 engine/scene_breakdown.py stats studio/categories/launch-trailer-vibe/refs/*/labels.json --json studio/categories/launch-trailer-vibe/refs/stats.json
```
