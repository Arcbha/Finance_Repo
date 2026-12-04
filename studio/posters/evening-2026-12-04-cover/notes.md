# evening-2026-12-04-cover · Mahavitaran’s IPO Takes Aim at Debt

## Brief
Evening deep dive, slide 1 only (COVER-PLAYBOOK §11): two cover options (a · same art, c · wild), one shared palette chosen as
colorist, cover strategy for Sol. Proposed, unlisted offer: no ticker, no price, no dates. No editor pick, no pop cue.

## Facts on the cover
| Figure | Source 1 | Source 2 |
|---|---|---|
| Up to ₹9,500 crore of net proceeds to repay or prepay borrowings | Mahavitaran draft abridged prospectus (SEBI), Objects of the Issue, https://www.sebi.gov.in/sebi_data/commondocs/dec-2026/MSEDCL%20DAP_p.pdf#page=4 | ETEnergyworld / PTI, https://energy.economictimes.indiatimes.com/news/power/maharashtra-state-electricity-distribution-company-files-draft-papers-for-10000-cr-ipo/136399615 |
| IPO of up to ₹10,000 crore, all fresh equity (claim context only, not on the cover) | same prospectus, Details of the Issue | same ET report |

## Pictures
- a: editor bookmark 20261130-173110-shots-41 (837×536) → `assets/statue-x4.png` (Real-ESRGAN ×4) → `assets/statue-clean-x4.png`
  (`tools/clean_statue.py`: removed the old site copy, sub, button and body paragraph, the rainbow glitch streak, the UI rules and
  crosshairs). No signature, watermark or logo in the picture. Reserved: `art use bm-20261130-173110-shots-41-evening-2026-12-04`.
- c: "India - Hyderabad - 149 - electricity grid", https://www.flickr.com/photos/56796376@N00/3921003774 (Openverse
  17f0832b…, CC BY 2.0) → ×4 → `tools/wires_ink.py` → `assets/wires-ink.png` + `wires-ink-rust.png`. A small street sign on the
  pole is unreadable after the riso. Also downloaded and not used: wires-delhi, wires-tangled, wires-jama (logged in assets/library.json).

## References and taste
- The bookmark itself (keep mode): statue, rings, crowd, sky and its light serif headline block.
- 20261130-173110-shots-14 (taste): a hard-cut two-ink print → c's riso drums.
- 20261130-173110-shots-33 (taste): a tactile, extreme crop of one material → c's crop of the wire knot.
- Freshness brief: c follows idea 2 (street distribution lines), seen from below. Kept away from glossy 3D, transformer
  machinery, faces as the subject and stacked cards.

## Concepts
- a · same-art · keep: the statue raises a lit lamp over a crowd looking up. A power utility asks the public for money; the claim
  says where it goes. Studio's pick (editor art; the last 5 logged picks went to a).
- c · wild · from the story: a real wire tangle printed in cobalt over a rust ₹9,500 crore. The grid and its loans are one knot.

## Loops (render passes, ≤ 2)
1. a: stray smudge at the left edge, faint ghost letters → cleaned the rainbow's head and tail and the dark ring specks. c: the
   small lines were lost in the wires → "For lenders, up to" moved onto clean paper above the figure, cobalt drum lightened to 86 %.
2. c: the figure moved down so the wires overprint its lower half (that is the idea); line collision fixed.

## New move
`lit-lamp-in-a-kept-archive-print` (a): the kept picture gets one light, nothing redrawn. `figure-overprinted-by-photo-ink` (c).

## Open doubts
- a: the bottom faces (y ≥ 1270) are soft where the old paragraph crossed them. They sit in the Swipe band; at 2× check them, and if
  they read soft, crop the picture 10–20 px lower.
- a: the ring segment under the old headline is gone (the old copy sat on it). The rings now fade out there, behind our figure line.
- The cover never says "proposed". The claim names an IPO, and slide 2 must say draft / proposed / unlisted.

## Lessons (proposed for POSTERS.md, the learner decides)
- A keep-mode picture with a site layout baked in (copy over faces): measure the text mask on the crisp original, scale it ×4, then
  inpaint. Masks measured on the ×4 miss the anti-aliased strokes.
- A sky plate (per-row median of sky pixels) cleans flat grounds better than a median blur, which keeps broad glitches.
