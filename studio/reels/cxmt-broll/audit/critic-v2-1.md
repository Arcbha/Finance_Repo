# critic v2 · loop 1/2 · cxmt-broll

**Verdict: FIX** · 5 blockers (3 machine, 2 visual) · 5 fixes

Judged: renders/cxmt-broll.mp4 (867 frames, 04:21), timeline.json (04:21), style.txt (04:22). The engine fixes to role tags and lean were made after this render. Timeline steps still show x 418/538 (±60), so min-text and reversals have to be re-measured on the next render.

## Viewer pass ("Netflix, not Discovery")
- **3 s: stays.** The lime field with −3.9% lands at 0.76 s. The Micron fab cut at 2.6 s is a good first pattern break.
- **10 s: stays.** Fab → booth → racks → chip on noir → G5 lime field with the inset at 11 s. A new image arrives every 1–3 s. One weak link: the booth (CXMT) cuts in on "The same week," while the voice is still on Micron, then sits idle for 2.4 s.
- **20 s: mostly stays.** The CXMT chip cutaway (12.3 s), the Mint headline with faces (14–15.8 s), the whip to the chart with the Mehrotra cameo (16.3 s) all land on their words. **Swipe risk: 18.2–24.2 s**, six seconds on one chart card. The breaks inside it are a pull at 19.9 s and the "stock" ghost at 22.3 s, and 20.5→22.3 s has no event (1.73 s in the measured event list).
- **Pattern breaks** come every 2–4 s up to 18 s, then thin out (fixes 2–3).
- **Freshness:** 0.53 vs jio-ipo-mix. Three B-roll cutaways and a new caption system. This is a fresh idea, not a re-skin.
- **Cutaways:** fab on "session" ✓ · booth on "The same week" ✗ (move it to "CXMT") · racks on "server" ✓ · CXMT chip on "smaller memory cell" ✓ (it hides InsideObject's density labels; accepted) · Mehrotra on "12 Oct, Micron closed" ✓ (the search bar behind him is blurred, so focus reads as deliberate). Huang/Kwak: the Mint headline names Nvidia and SK Hynix, not the people. Their faces are a stretch, and they currently cover the proof (see blockers).
- **Subtitles/camera vs the reference:** the run, karaoke, serif and chips styles read as designed. **Wipe does not.** It is a full-width off-white bar that fills left to right, so for most of the cue it shows an empty slab with 1–3 words. On the lime opening (0.35–3.6 s) and on noir (16.3–19.7 s) it is the brightest object in frame. That is the v1 "caption plate". Over the photo cutaways (cues 2 and 6) it earns its place as a legibility plate.

## Machine checks → shot-list causes
| ✗ check | cause | fix |
|---|---|---|
| Gap 1.69 s from 4.31 s | broll[0] booth enters at "The" (3.61) and racks at "server" (6.00). Nothing new happens on "China's CXMT said its". | Booth anchor → `word:CXMT` (5.03). Fab holds 2.6–5.0 under captions at 3.61 and 4.31. Gaps ≤ 1.42 s. |
| (latent) gap 20.57→22.30 s, 1.73 s in event list | After bar2 at "0.4", nothing new until "A stock". | Move the pull from "Nasdaq" to "off" (21.26). |
| Reversals 1.18/s | Phrase lean ±60 (fixed in engine to ±24, not yet rendered), plus 11 camera moves. The punch at "stock" is an in-out on a word that already has a ghost, a serif cue and a verdict chip. | Remove the punch at "stock". Re-measure with the ±24 lean. |
| Min text 15.6 px 'SK hynix' | Face role tag during scale-in | Engine fix already made (tags only at full size, 28 px). Verify on re-render; no shot-list change. |

## Per shot
| # | shot | same material? | same calm? | one subject? |
|---|---|---|---|---|
| 0 | OpeningFigure + fab/booth/racks B-roll | ✗ wipe plate under the hero on the lime field (v1 plate); figure/type ✓ | ✓ one punch | ✗ figure vs bright caption slab |
| 1 | HeroObject (chip, 2026) | ✓ matches golden | ✓ | ✓ |
| 2 | InsideObject (G5) + inset + chips | ✓ field/grid ✓ | ~ inset + chips together is busy | ~ chips "production" and "September." collide ("September. ction"); engine layout |
| — | B-roll CXMT chip (12.3–14.0) | ✓ photo, colour | ✓ | ✓ (wipe plate acceptable over a photo) |
| 3 | HeadlineProof + faces | ✓ card/tags | ✓ | ✗ Huang covers the body copy and Kwak sits on "steps up" in the highlight rect. The proof is hidden 0.17 s after it lights. |
| 4 | SearchToChart + Mehrotra cameo | ✓ matches golden | ~ pull + punch + ghost + verdict in 4 s | ✗ 16.3–19.7 s the white wipe slab competes with the cameo and the bar; ✓ otherwise |
| 5 | Dock | ✓ | ✓ push | ✓ |
| 6 | EndBrand | ✓ | ✓ | ✓ |

v1 failures: caption plates **present** (wipe cues 0 and 8) · stacked clutter: faces over the headline · template labels: none · hero figure in the first second ✓.

## Fixes (most important first)
- shot 0 (OpeningFigure) · `broll[0].at` → `["word:session-0.1","word:CXMT","word:server"]` · because the longest gap is 1.69 s from 4.31 s (≤ 1.5 s), and the booth should land on the word CXMT
- reel · `captions.cues` → set `"0": "run"`, `"7": "run"`, `"8": "karaoke"` (all other cues unchanged) · because golden captions have no plate and contrast-v1 lists caption plates. Wipe stays only over photos (cues 2, 6).
- reel · `moves` → remove `{"kind":"punch","at":"word:stock","amt":0.1}` · because reversals are 1.18/s (≤ 1.0), and "stock" already carries the ghost, the serif cue and the verdict chip (same calm)
- shot 4 (SearchToChart) · `moves[pull].at` `"word:Nasdaq"` → `"word:off"` · because 20.57→22.30 s has no event (1.73 s), and it gives a pattern break mid-way through the 6 s chart hold
- ENGINE: HeadlineProof `faces` sit below the card (under the source line, inside x 70–887), never overlapping the headline image or the highlight rect · because one subject: the faces hide the proof at 15.0–15.8 s

Notes for the editor (not blocking): the chips caption style collides ("production" over "September.") at 11.5–12.0 s and needs an engine layout pass. The Huang and Kwak faces are not named in the Mint headline, so confirm the article body names them (notes.md) or drop them.
