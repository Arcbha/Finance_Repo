# varmora-granito-q2 · 2026-10-22 · published: no · rating: "Visuals are Ok. Incorporate the learning newly introduced."

Visual preview on estimated timings (stamped); visuals signed off by the editor. First reel on camera grammar v2, subtitle cadence, tile peers and upright photos.

## Techniques chosen (and why)
- Cards x-2112030785037594624 'Subtitle play 1' + x-2110086295242625024 'Motion fluidity' (from index.json, no sheets opened).
- Signature RollerKiln: a drawn roller kiln in cross-section. Cold state at 7.5 s (burners gutter out on "shut"). Relit state at 29.1 s as the IPO-price payoff (laser level at ₹148, close ₹135.12 under it). 5.6 s in all, three shot types between (T9).
- Signature subtitle `kiln` (T10): words roll in on a conveyor of roller dots, hot burnt-orange cooling to ink, in sense groups (T12). 85% of cues, no chips. The serif payoff cue was deleted after critic 1.
- Camera v2 (T11): punch on "too", pull-reveal on the kiln return, whip Headline to Board. 3 accents, then 2 after critic 2 asked to drop the SampleBoard pre-zoom.
- Mix (T9b): TileHook, B-roll pair, RollerKiln, B-roll pair, PalletStack, HeadlineProof, SampleBoard, RollerKiln, EndBrand. B-roll 20%, 4 photos.
- T13: "tile makers" is followed by Kajaria and Somany with their since-listing moves (two-source closes in prices.json).
- T14: the 4 photos are upright on contact.jpg; EXIF orientation none.
- T8: the kiln is literal Morbi plant hardware, and the labels state plain facts.
- Own shots written for the reel: TileHook, RollerKiln, PalletStack, SampleBoard, look.js (87% of runtime). Novelty: roller-kiln, caption-kiln, glaze-floor, tile-hook, sample-board, pallet-stack.

## Audit
Pan 2.0% · reversals 0.33/s · motion 2.18 · longest gap 1.35 s (from 6.17 s) · hard cuts 0 · figures ✓ (0 figures, spoken = screen) · B-roll 20% · photos 4 upright · camera v2 3 accents · cadence 0.87/s · signature ×2 5.6 s · signature subtitle 85% · freshness 0.31 · length 32.87 s. **FAIL** (2 checks):
- Safe zone (camera scale), new check added today by Claude Code: 7 hits, first at 15.0 s "₹14.4 Cr a year ago" ghost label off the left edge. The Mint tag is also 25 px past the left margin. Recorded, not re-rendered.
- Hook (T16, added today after this reel was scripted): static open · re-hook at 3.49 s, needs frame 0 in motion and a pattern interrupt at 2.5–5 s.

## Critic loops
n = 2.
- Loop 1 (FIX, 6 blockers): SampleBoard Kajaria count idle 1.60 s; Kajaria card −2.6% vs voice "3%" (script changed to 2.6%); kiln gas dial outside the right safe margin; cold kiln gutter-out only 0.57 s before the gas photo (B-roll 1 moved to start at "tile"); relit kiln showed "₹0" and "₹123" counting up to ₹148 (now enters whole, static); PalletStack label at x≈3 px. Minor: serif "clear:" cue deleted.
- Loop 2 (ESCALATE, 2 blockers): all loop-1 fixes verified on frames. SampleBoard over-scaled by the pull pre-zoom plus phrase steps (board x 0–985, bottom into the caption band). Relit-kiln level group in the left and right margins (right edges ≈903, laser body left ≈54). Fixes proposed: remove moves[2] pull; SampleBoard SZ 360 / XS [100, 500]; shift the level group inside x 70–870; EndBrand anchor to "end:rupees+0.45" so ₹148 gets about 0.75 s of read.
- After loop 2, Claude Code fixed an engine bug (a v2 pull before a cut was held across the previous shot) and added the audit check "Safe zone (camera scale)". That check still flags the two small issues above in this render.
- Minor notes carried forward: the Mint subhead in the HeadlineProof screenshot says 1.60%, the card and voice say 1.7% (closes vs intraday). Glaze-floor reads close to a plain cream grid. The hook twist plays over product photos and the ₹148-vs-₹135 tension first shows at 30 s (an earlier glimpse of the level would set up the payoff).

## Editor's notes
"Visuals are Ok. Incorporate the learning newly introduced."

## Evidence
- T5 +1: reel-own shots carry 87% of runtime, freshness 0.31 against the closest reel, editor signed off the visuals.
- T8 +1: kiln labels state plain facts ("IPO price", "Morbi · roller kiln"); the critic found no line or label decoding a metaphor.
- T9 +1: RollerKiln returns as the IPO payoff, 2 appearances, 5.6 s, three shot types between; audit "Signature returns" passes; visuals signed off.
- T9b +1: the shot mix (hook, B-roll, signature, news proof, peers, price) read as a mix in both critic loops; B-roll 20%, 4 photos.
- T10 +1: `kiln` subtitle on 85% of cues, calm, no chips; audit passes; visuals signed off.
- T11 +1: camera v2 audit passes (3 accents). Caveat: the pull pre-zoom plus phrase steps over-scaled SampleBoard (critic 2 blocker) until the pull was removed. The grammar held; its effect on layout needs a safe-zone margin.
- T12 +1: cadence 0.87 reveals/s, sense groups, no word-by-word pops.
- T13 +1: tile makers followed by Kajaria and Somany with computed since-listing moves; critic passes.
- T14 +1: 4 photos upright, audit "Photo orientation" passes.
- T15 / T16 — untested: the reel was scripted before they existed, and the Hook check fails here (static open, re-hook at 3.49 s). Not counted either way.
- new (not a rule): content scaled by camera moves left the safe zone at camera scale in three shots. Now an audit check, "Safe zone (camera scale)"; no PLAYBOOK line added.
