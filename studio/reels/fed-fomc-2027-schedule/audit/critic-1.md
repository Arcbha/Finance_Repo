# critic 1/2 · fed-fomc-2027-schedule · FIX · 9 blockers · 5 fixes

Judged from style.txt (3 x FAIL), style-sheet.jpg, golden sheets, shotlist, timeline, timings, notes, and 14 stills (including the HeadlineProof shot at 12.6, 15.0, 15.72 and the Warsh close-up photo itself). PREVIEW stamp and estimated word times ignored except for rough timing.

## Blockers

Machine checks
1. GAP 1.65 s from 2.32 s. Shot 0 sits under the presser B-roll (0 to 3.974); its `in` anchor is t:0, so nothing new happens between "rate-vote" (2.32) and "and" (3.97). The first on-screen event after the cut is "votes" at 4.62.
2. SAFE ZONE, 94 hits. Not only the FED VOTES tab (right edge 1009 px, limit 887). Stills show display text starting at x 16 to 50 (limit 70) in OutflowRiver ("PULLED OUT", "₹3"), NiftyWire ("−12.2%"), VoteTable ("HOLD 10 HIKE 2"); and MeetingHall's near panels are sliced by both frame edges ("JAN" reads "UAN", "MAR" reads "MAF", dates "6–27", "16–1").
3. HOOK T16: the only pattern interrupt is the B-roll ending at 3.974 (a dissolve). The checker finds none in 2.5 to 5 s.

Visual / rules
4. T15 STAKE: frame 0 to 2 s is a press-podium photo with the caption "The US Fed is changing its". Nothing says money, SIP or Nifty until "your SIP" at about 5.6 s. A muted viewer cannot read the stake by 0.5 s. Warsh at a podium is the Discovery side of the Netflix table (people row), not a hook.
5. CROP: Warsh close-up (broll 2, focus 76% 30%) shows an ear and half a face; the right eye is cut by the frame edge at 15.0 to 15.72. Subject lost.
6. COLLISION, OutflowRiver 28.3 s: the "US FED RATE · 16 SEP" card wraps ("16 / SEP", "3.75– / 4.00%") and sits on top of the "FOREIGN FUNDS" label ("FU N D S" hidden). Stacked clutter, two subjects.
7. COLLISION, NiftyWire 31.6 s: the "FED HIKE · 16 SEP" pill wraps to two lines and the dashed plumb line runs through "SEP". MeetingHall 10.6 s: the bracket label "ONE OF THESE · NOT NAMED YET" is printed over the carved "2027" and over the dropping STRATEGY ONLY panel.
8. V1 FAILURE, HeadlineProof 12.6 s: chips "FOMC 2027" and "29 Oct" are template labels that repeat what the screenshot already says (headline plus "Updated: 29 Oct 2026"). The screenshot also keeps "Listen To This Article" (cropped at the top edge) and "Follow" buttons: UI chrome, not proof.
9. MeetingHall (signature) at 9.5 and 10.6 s reads as crowded: eight overlapping glass panels plus a gold panel plus bracket plus caption leaf. Hero size is fine, but "one subject" is borderline until the edge clipping (3) is fixed.

## Per-shot table (same material / same calm / one subject)

| shot | material | calm | subject | note |
|---|---|---|---|---|
| 0 DeskCalendar (sip) + B-roll presser, 0 to 6.2 | pass | pass | FAIL | FED VOTES tab out of safe zone (1009 px); hook gap; no stake frame 0 |
| 1 MeetingHall first, 6.8 to 11.3 | pass (night marble, brass) | pass | FAIL | near panels clipped by edges, bracket text over "2027" |
| 2 HeadlineProof, 11.25 to 18.70 (visible ~3 s before Warsh close-up covers it) | pass | pass | FAIL | template chips, UI chrome in screenshot; highlight on "2027 meeting schedule" lands on "paperwork", good |
| B-roll Warsh close, 14.2 to 18.7 | pass | pass | FAIL | face half-cropped; lone "Fed Chair" chip |
| 3 OutflowRiver, 18.7 to ~32 | pass | pass | FAIL | card on label, wrapped lines, hero at x 16 |
| 4 NiftyWire | pass | pass | FAIL | pill wrap, line through text, hero at x 45; chart itself is good |
| B-roll Fed facade 32.9 to 35.6 | pass (duotone) | pass | pass | not scrubbed in detail |
| 5 VoteTable, ~36 to 40 | pass | pass | pass | hero at x 50 (safe zone); "Cleveland Fed" 22 px grey on blurred wood is faint |
| 6 MeetingHall return | pass | pass | pass | same edge clipping risk as shot 1 |
| 7 DeskCalendar date | pass | pass | pass | calm and clear; the red circle from the novelty note is not on screen at 44.9, check once the voice lands |
| 8 EndBrand | pass | pass | pass | matches golden |

## Whole-reel read
- Netflix-or-Discovery table: ground dark and lit (Netflix), colour restrained blue and brass (Netflix), signature a full-frame world (Netflix, cinema 4.36), subtitle calendar leaf (title design, not chips), people: one podium photo as the hook is the Discovery row. Not a blocker alone, but it is the swipe risk: I would leave in the first 2 s, because nothing asks for my money yet.
- Signature: MeetingHall is the most graphic idea, returns 2x, 7.2 s. Mix is proof (Mint) / price (Nifty wire) / comparison (hold 10 vs hike 2) / signature / B-roll. No slideshow.
- Pattern breaks every 3 to 5 s: yes from 4 s on.
- Script (T19): hook says "calendar" before the stake. The rest is strong: specific, BUT/THEREFORE chain, quote faithful to the Fed transcript (notes table), payoff 9 December closes the QUESTION, one CTA. No buy/sell call. "twelve percent" spoken vs "−12.2%" on screen is acceptable (computed), but the leaf shows "12% since January", so the hero and the caption say the same number twice: minor.
- Freshness/novelty: five reel-own devices, 81% own shots, no stale cards. Reads as a new reel, not the Vodafone Idea template.
- Minor, not counted: headline.png crop; "Fed Chair" chip shows no name.

## Fixes

- shot 0 (DeskCalendar) + broll[0] · `broll[0].out` → "word:calendar," (cut to the desk at 2.91 s instead of 3.97 s), `anchors.in` → "word:calendar,", `anchors.votes` → "word:those" · because T16 (cut lands at 2.9 s, inside 2.5 to 5 s) and the gap check (events at 2.32, 2.91, 4.23, 5.02: longest gap 1.3 s). B-roll share falls 23% to about 21%, still in 20 to 28%. ENGINE: if the T16 check still says "no cut/B-roll in 2.5 to 5 s" after this, it is not counting a B-roll `out` as the interrupt; make it count B-roll in/out and shot changes, not only B-roll starts.
- SHOT: DeskCalendar, MeetingHall, OutflowRiver, NiftyWire, VoteTable · keep all display text and the tab inside x 70 to 887 at the camera's scale: DeskCalendar FED VOTES tab must end at x ≤ 880 (tuck it on the sheet's right edge, not past it); left-align heroes ("₹3", "−12.2%", "HOLD 10 HIKE 2", the eyebrow lines) at x = 70, not 16 to 50; MeetingHall near panels narrower or set further back so JAN and MAR are whole (date text fully inside 70 to 887), because the safe-zone check.
- SHOT: OutflowRiver + NiftyWire + MeetingHall · (a) OutflowRiver: rate card at x 470 to 887, y about 640 to 830, wide enough that "US FED RATE · 16 SEP" and "3.75–4.00%" each stay on one line; put "FOREIGN FUNDS →" along the stream left of the card, never under it. (b) NiftyWire: widen the "FED HIKE · 16 SEP" pill to one line and stop the dashed line at the pill's bottom edge. (c) MeetingHall: print "ONE OF THESE · NOT NAMED YET" above the bracket at y ≤ 520, clear of the carved 2027, and fade the carved 2027 while the bracket is on · because one subject, T8 (visuals talk, text collisions).
- shot 2 (HeadlineProof) + broll[1] · `props.tags` → [] and remove `anchors.tags`; `broll[1].focus` → "92% 30%" (frame the whole face; 76% 30% leaves half a face) · because v1 template labels (chips repeat the screenshot) and crop of the single subject. Optionally re-crop `assets/headline.png` to the headline and byline only (drop "Listen To This Article" and "Follow").
- DIRECTOR: T15 stake in the first 2 s. Line 1 of script.md, now "The US Fed is changing its rate-vote calendar, and those votes move your SIP." → "Your SIP follows the US Fed's rate votes, and the Fed is changing their calendar." Voice is still estimated, so this costs nothing. Also burn "YOUR SIP · FED VOTES" as the frame-0 title over the presser photo (readable muted at 0.5 s). After the rewrite, re-resolve DeskCalendar anchors (`votes`, `move`, `your`, `sip`, and fix 1's `votes` → a word at about 4.2 s) and `broll[0].out` ("word:calendar,") to the new words, and re-run the style audit.

## Loop
Loop 1 of 2. If the same blockers remain after loop 2: ESCALATE to the editor.
