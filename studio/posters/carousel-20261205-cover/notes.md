# carousel-20261205-cover · notes

**Brief.** Slide 1 of carousel-20261205: Jio Platforms and Accenture commit US$480 million (US$240 million each, 50:50) to a company that builds software with Reliance Industries' businesses and sells it in the US and Europe. Editor art reserved: bm-20261130-173110-shots-15 (painted ringmaster ad). Editor asked for the magician as a cohesive Mukesh Ambani caricature in the painting's own vocabulary (no photo swap), and the rear performers as Akash and Isha Ambani if feasible.

## Facts (two sources each)
| Figure | Source 1 | Source 2 |
|---|---|---|
| US$480 million combined, US$240 million each, 50:50 | Accenture newsroom, 2 Dec 2026 | Jio Platforms NSE filing JPL, 2 Dec 2026 (+ Mint, 2 Dec) |
| First customers in the US and Europe (jar label) | Accenture newsroom, 2 Dec 2026 | Economic Times, 4 Dec 2026 |
| Built with Reliance group businesses ("tested in Reliance" label) | NSE filing JPL p.2, 2 Dec 2026 | Mint, 2 Dec 2026 |

## Pictures
- Base: `studio/editor-assets/carousel-20261205/any-bm-20261130-173110-shots-15.jpg` (219×167) → Real-ESRGAN ×4 → ×2 → faces painted in → ×1.5 = `assets/magician-ambani.png` (2628×2004). No signature or watermark found; the old jar brand labels are fully covered by the new labels.
- Likeness references (repainted, never shown as photos): Mukesh https://commons.wikimedia.org/wiki/File:Shri_Mukesh_Ambani_on_25_October_2014.jpg · Akash https://commons.wikimedia.org/wiki/File:Akash_Ambani_at_the_7th_Edition_of_the_India_Mobile_Congress_(IMC)_at_Bharat_Mandapam,_in_Pragati_Maidan,_New_Delhi.jpg · Isha https://commons.wikimedia.org/wiki/File:Isha_Ambani_at_Hamleys_1.jpg (watermark on the dress, outside the face crop).
- Option c texture: https://polyhaven.com/a/blue_painted_planks (CC0).

## Options
- **a · same-art (chosen)** "The software showman": reimagine, same medium (painting). Headline on ivory poster paper, double navy rule, the painting as the stage panel. Beyond the reference: the props now act the story (tested in Reliance / bound for US · Europe) and the cast is the family that runs telecom and retail.
- **c · wild** "Shipped from the stage": the same painted act rising out of a real photographed export crate inked navy; the headline is the crate's stencil, a light-vermilion stamp reads Export · US · Europe. From the story (export as cargo).

## Loops
1. (resumed run) Mukesh face v1 was a flat orange oval with no eyes → repainted (`tools/repaint_mukesh.py`): eye-aligned photo, wider jowls + rounder cheeks + bigger grin, skin transferred from the editor's original magician face, stylization + edge-preserving painted planes, inked contour, mask kept off the sky, hat brim and hair. Nostril highlight and chin blotch inpainted. v1 kept as `assets/magician-ambani-v1.png`.
2. Audit fixes: posterReady as a function; art panel cut to the frame (790 px) and `data-t` removed from the picture (chrome-zone + text-in-frame); `language.medium` = painting; reference path recorded; concept c recorded `from: story`. Audit PASS, 0 ✗, 0 ◦.

**New move:** caricature-painted-into-editor-art (option c: headline-as-export-crate-stencil).

## Open doubts
- The Akash and Isha faces are small (≈ 50 px tall on the cover) — they read as a man and a woman more than as likenesses; the Mukesh caricature carries the identity.
- The Mukesh face is a painted caricature from one 3/4 photo; a loop that turns the head would need a second reference.

## Lessons (proposed for POSTERS.md)
- A caricature painted into editor art needs eyes and a defined jaw: align on the eyes, transfer skin from the art's own face, and keep the mask off the sky so the jaw edge comes from the painting.
- Mark the picture with `data-asset` only, never `data-t`, or the chrome-zone gate reads the picture as text.
