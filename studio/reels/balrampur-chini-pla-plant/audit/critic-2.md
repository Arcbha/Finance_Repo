# critic 2/2 · Section 1 (0-11.05 s) · ESCALATE · 1 blocker · 1 fix

Judged from MP4 frames (0, 2, 7, 8.2, 10 s + 2 fps sheet). Rows after 11.05 s not judged.

## Loop-1 blockers
1. Frame 0 empty / company not whole: FIXED. BALRAMPUR CHINI whole at t=0, grains mid-air; heap from ~1 s.
2. Top-heavy 0-2.5 s: FIXED. SUGAR + heap at ~1 s, molasses pool along the foot; frame balanced.
3. Plant shot: FIXED. Lit slate outline, ember at chimney, cream mark (no colour plate), NOT RUNNING YET large cream. Minor: the mark is still a small white disc plus tiny text; fine. At 10 s "YET" is still mid-reveal (clipped), settles by 10.5 s.
4. Micro-labels: PARTLY. Chapter chip 02/03 is readable now. The NIFTY / -1.8% label at the slate tube top is NOT on screen (checked 6.5, 7, 8.2 s). The slate tube is an unlabelled bar, so the benchmark compare reads as nothing and the -1.8% figure is lost. Blocker.

## Minor
- "CRORE" under 3,080 and "NSE: BALRAMCHIN" are ~14-24 px, hard to read on a phone; the voice carries it, acceptable.
- Vessel frames leave the lower ~35% empty (subtitle only); acceptable as the caption band.

## Fix left for the editor
- SHOT: vessel/Nifty tube · render the stacked "NIFTY" / "-1.8%" label (40 px, cream, above the slate tube top, visible 6.5-9.5 s). It is in the spec but missing in the render (check z-index/opacity/clip). Without it the tube is unlabelled and T25/V10 context fails. If the label is dropped on purpose, the voice must say "Nifty is down 1.8%" at that moment.
