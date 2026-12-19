# critic 2/2 · fed-fomc-2027-schedule · ESCALATE · 2 blockers · 3 fixes

Judged from style.txt (1 FAIL), style-sheet.jpg, fresh renders/fed-fomc-2027-schedule.mp4 (frames at 0.3, 0.5 to 1.1, 1.5, 3.0, 3.5, 4.6, 10, 12.8, 15.5, 21, 28.5, 31.8, 36.5, 38.5, 43.5, 45.2), shotlist, timeline, script.md. PREVIEW stamp and estimated word times ignored except for rough timing.

## Loop 1 blockers: status

| # | loop 1 blocker | now |
|---|---|---|
| 1 | gap 1.65 s | CLOSED, longest gap 1.46 s (from 21.9 s), check passes |
| 2 | safe zone, 94 hits | CLOSED, 0 hits at camera scale; JAN / MAR panels whole, hero at x ~60-70, rate card inside x 887 |
| 3 | hook T16 | CLOSED, B-roll cuts back at 3.92 s, re-hook check passes |
| 4 | T15 stake | CLOSED enough: caption "Your SIP follows" is on screen at 0.5 s and "...US Fed's rate votes" by 3.5 s; frame 0 moves. (The tag still shows only "Kevin Warsh · Fed Chair"; the podium alone is the Discovery row, but the stake caption carries it.) |
| 5 | Warsh crop | CLOSED, whole face, both eyes, 92% 30% |
| 6 | OutflowRiver collision | CLOSED, "FOREIGN FUNDS →" sits left of the card, card on one line each |
| 7 | NiftyWire pill / MeetingHall bracket | CLOSED, pill on one line, dashed line stops at the pill, bracket label above the faded 2027 |
| 8 | HeadlineProof chips | CLOSED, tags [] (screenshot still shows "Listen To This Article" and "Follow": minor) |
| 9 | MeetingHall crowded | CLOSED enough, back panels set back; fragments "8", "7" behind JAN / MAR are depth, not clutter |

## Blockers now

1. MACHINE, mean frame-to-frame motion 1.93 (target 2.0 to 4.0, golden 2.32). Miss of 0.07. Camera: 3 accents (punch 19.2, punch 31.5, pull 40.55) out of a cap of 4; the rest are steps. Quietest stretches: the 0 to 3.9 s presser, HeadlineProof 11.5 to 14.5 s, the MeetingHall dwell 8.3 to 11.5 s. There is room for exactly one more accent, and 9.73 s ("won't", the tile flips) is ≥ 5 s from all three.
2. COLLISION, VoteTable 38.5 s: the hero reads "HOLD 10HIKE 2" with no gap between "10" and "HIKE" (also on the sheet at 38.5 s). Two figures touching at hero size read as one word, so the 10 to 2 comparison is hard to read. Shot-local, so it goes to the director.

## Per-shot table (same material / same calm / one subject)

| shot | material | calm | subject | note |
|---|---|---|---|---|
| presser B-roll 0 to 3.92 | pass | pass | pass | stake caption from 0.5 s, calm, one face |
| 0 DeskCalendar (sip) 3.92 to 7.0 | pass | pass | pass | the sheet is blank paper until "their" (5.5 s) and the chart at 5.8 s; calm, not a defect (minor) |
| 1 MeetingHall first | pass | pass | pass | panels whole, label clear of 2027 |
| 2 HeadlineProof | pass | pass | pass | highlight on "paperwork" lands; UI chrome in the screenshot is minor |
| Warsh close-up 14.5 to 18.96 | pass | pass | pass | whole face |
| 3 OutflowRiver | pass | pass | pass | one hero (₹3), card clear of labels |
| 4 NiftyWire | pass | pass | pass | hero -12.2% and the caption "12% since January" repeat the number (minor, carried from loop 1) |
| facade B-roll 33.2 to 35.9 | pass | pass | pass | duotone |
| 5 VoteTable | pass | pass | FAIL | "HOLD 10HIKE 2" runs together; the blue "in October," karaoke chip at 36.5 s is a single chip, tolerable |
| 6 MeetingHall return | pass | pass | pass | |
| 7 DeskCalendar date | pass | pass | pass | SIP page then 9 DECEMBER, matches the line |
| 8 EndBrand | pass | pass | pass | matches golden |

## Whole-reel read
- Netflix or Discovery: ground dark and lit, colour restrained blue and brass, signature a full-frame hall (cinema 4.12), subtitle a calendar leaf (title design, not chips). People row: podium photo for 3.9 s, then the stake caption on it; acceptable.
- Signature returns 2x, 7.2 s. Mix: news photo, proof (Mint), price/graph (Nifty wire), comparison (vote table), signature, B-roll. Not a slideshow.
- Swipe risk: 0 to 2 s is the podium; the SIP stake caption saves it. I would stay to 20 s. Pattern break every 3 to 5 s: yes.
- Script (T19): hook now leads with the stake, one natural CTA, payoff 9 December closes the question, no buy/sell call. Pass.
- Freshness/novelty: 7 devices, 73% own shots, closest reel 0.27. Reads as new.

## Fixes

- reel-level `moves` · append `{"kind": "punch", "at": "word:won't", "amt": 0.07}` (4th accent, still ≤ 4 and ≥ 5 s from 19.2 / 31.5 / 40.55) · because mean motion 1.93 < 2.0. If the re-audit is still below 2.0, also raise `moves[1]` ("since") amt 0.06 → 0.07.
- SHOT: VoteTable · put a gap of at least 0.3 em (or a line break) between "HOLD 10" and "HIKE 2" in the hero line so the two figures read separately, and keep it inside x 70 to 887 · because one subject / text collision at 38.5 s.
- shot 0 (DeskCalendar) · `anchors.your` → "word:the" (the "Fed is" phrase, about 4.2 s) · because the sheet is blank paper for 1.5 s after the cut; optional, does not block.

## Escalate to the editor
Two blockers remain after loop 2 and both have literal fixes above (one `moves` entry, one VoteTable layout change). If the re-audit still reads below 2.0 after the extra punch, the target is calibrated on one golden reel (2.32) and this reel is deliberately calm (3 accents, 0 hard cuts, pan 2.9%); ENGINE: if the editor wants it solved structurally, add a slow push (about 1%/s) to the 0 to 3.9 s presser B-roll, the quietest stretch.
