# midday-2026-12-01-s3 · slide 3 signature art (signature-follow)

Brief: the cover's pig returns in a new pose acting out slide 3: nearly half of the extra GST money was handed straight back as refunds.
Medium `3d` (stage3d papercraft, the cover's paperPig construction reused for family). Art only: no text burnt in; the carousel sets kicker, heading, sub, open line and the follow footer.

## What it shows
The big pink paper pig stands emptied on the left, its whole near flank cut away (the window is ~45 % of the shell). The small green pig has stepped out and walks right, mid-stride, carrying that very flank (rendered from the same shell, same scale, only the window kept) on its back: the refund going back out.

## Open space (1080×1350)
- Text: x 0–1080, y 0–700, plain pale pink paper #FFE3EE (object tops start ≈ y 715).
- Footer: light mint mat strip, y 1160–1290, clear of objects (grid lines faint).

## coverEcho
- element: the papercraft piggy banks (big hollow pink paper pig + small solid green pig)
- cover: the green pig stands inside the big pink pig, whose flank is cut open; the flank lies on the mat
- s3: the green pig has stepped out and walks away mid-stride carrying the cut pink flank (nearly half the shell) on its back; the big pig stands emptied behind it
- context: nearly half of the extra money was handed straight back to businesses as refunds

## Fact carried (artFact)
Refunds rose ₹20,669 cr (₹18,196 → ₹38,865 cr) of the ₹46,272 cr gross rise = 44.7 % (Mint 1 Dec 2026; Forbes India; Indian Masterminds — carousel notes F1, F2, F6).

## Concepts
A (chosen) green pig carries the cut flank away · B green snout climbing out of the coin slot (reads "escape", not "handed back") · C flank posted through a slot in the mat (needs a second object).

## Loops
1. Camera too close (fov 24 at 19.5): pigs cropped, flank hid the green pig.
2. Pulled back to 30, smaller pig scale 0.8, flank tipped back: reads, but objects small and the mat ended in a pink band.
3. fov 17 + mat extended: objects sat on the bottom edge.
4. fov 19, look lowered to y 3.2: objects in y 715–1150, open top 0–700, mat to the foot.

## Audit
All gates pass except "Text roles" (no data-t elements): by design, the brief asks for art with no text; the carousel's slide carries the type.

## Lessons
- A cut-out piece reads as the same paper when it is the same geometry kept by negated clipping planes (keep = inside box, clipIntersection off), not a new shape.
- A low, nearly level camera over a long mat strip gives a calm horizon and a clean upper half for type in 3D slides.
