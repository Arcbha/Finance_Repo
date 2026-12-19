"""Clean the editor's statue bookmark on its ×4 upscale: remove the old site copy ("…you appear.", sub, button, body
paragraph), the rainbow glitch streak and the thin UI rules (rows 47–48 and 438–439, columns 5–7 and 810–811 in the
837×536 original) + crosshairs, keeping the statue, crowd and the dotted rings.
in  assets/statue-x4.png (3348×2144) → out assets/statue-clean-x4.png. Deterministic.
Method: a clean sky plate (per-row median of sky-hued pixels, smoothed) → masks by colour (Lab) against that plate:
  copy over sky   = anything off the plate (rings there are sacrificed, the old headline sat on them)
  rainbow streak  = chroma off the plate but not a ring dot (ring dots: lighter, same a*)
  body paragraph  = near-white, neutral strokes (skin and coloured robes kept)
  UI rules        = sky-hued pixels a few levels above the plate on the known rows/columns
then cv2 Telea inpaint; the big copy areas are finally re-set to the plate (no ghost letters)."""
import sys
import numpy as np
import cv2

d = sys.argv[1] if len(sys.argv) > 1 else "studio/posters/evening-2026-12-04-cover/assets"
img = cv2.imread(f"{d}/statue-x4.png")
H, W = img.shape[:2]
k = W / 837.0
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
hue, sat, val = (hsv[..., i].astype(np.int16) for i in range(3))
skyhue = (np.abs(hue - 102) < 9) & (sat > 150)

# clean sky plate: per-row median of saturated sky pixels in the left 2/3 (no statue), smoothed
plate_row = np.zeros((H, 3), np.float32)
for y in range(H):
    row = img[y, : int(600 * k)]
    m = skyhue[y, : int(600 * k)]
    plate_row[y] = np.median(row[m], 0) if m.sum() > 50 else (plate_row[y - 1] if y else 0)
plate_row = cv2.GaussianBlur(plate_row[:, None, :], (1, 0), sigmaX=1, sigmaY=25)[:, 0, :]
plate = np.repeat(plate_row[:, None, :], W, 1).astype(np.uint8)

lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.int16)
labp = cv2.cvtColor(plate, cv2.COLOR_BGR2LAB).astype(np.int16)
dL, da, db = (lab[..., i] - labp[..., i] for i in range(3))
diff = np.abs(img.astype(np.int16) - plate.astype(np.int16)).max(2)

def box(x0, y0, x1, y1):
    return (slice(max(0, int(y0 * k)), min(H, int(y1 * k))), slice(max(0, int(x0 * k)), min(W, int(x1 * k))))

copy = np.zeros((H, W), np.uint8); fine = np.zeros((H, W), np.uint8)
for b in [box(18, 222, 535, 296), box(18, 292, 218, 338), box(22, 372, 172, 405), box(28, 458, 118, 482)]:
    copy[b] = np.where(diff[b] > 16, 255, copy[b])
# rainbow streak: colour off the plate and not a ring dot (ring dots are lighter with a* close to the sky's)
b = box(240, 190, 425, 380)
ring = (dL[b] > 14) & (np.abs(da[b]) < 7)
fine[b] = np.where(((np.abs(da[b]) > 5) | (db[b] > 14)) & ~ring, 255, fine[b])
b = box(236, 188, 266, 226)                      # the streak's white head (it looked like a smudge at the crop edge)
fine[b] = np.where(diff[b] > 12, 255, fine[b])
b = box(310, 286, 348, 312)                      # the streak's pale tail
fine[b] = np.where(diff[b] > 12, 255, fine[b])
b = box(236, 186, 545, 385)                      # dark specks left where ring dots met the old copy
fine[b] = np.where(dL[b] < -7, 255, fine[b])
# body paragraph: near-white neutral strokes only
# measured on the crisp 837 px original (strokes are clean there), then scaled ×4; skips the scarf (x<215, y>478) and
# the white robe (x>418, y>494)
o = cv2.imread(f"{d}/statue-original.jpg").astype(np.int16)
mn, mx = o.min(2), o.max(2)
t1 = ((mn > 150) & (mx - mn < 60)).astype(np.uint8)
keep = np.zeros_like(t1); keep[458:508, 165:455] = 1
keep[478:, :215] = 0; keep[494:, 418:] = 0
t1 = cv2.dilate(t1 * keep, np.ones((2, 2), np.uint8))
t4 = cv2.resize(t1 * 255, (W, H), interpolation=cv2.INTER_NEAREST)
fine = cv2.bitwise_or(fine, t4)
b = box(165, 458, 455, 508)
neutral = (np.abs(lab[..., 1][b] - 128) < 9) & (np.abs(lab[..., 2][b] - 128) < 16) & (lab[..., 0][b] > 160)
over_sky = (o[..., 2] < 120)  # original pixel neighbourhood is sky-blue (R low) → strokes there are text
fine[b] = np.where(neutral, 255, fine[b])
# UI rules + crosshairs
for bb in [box(0, 46, 837, 50), box(0, 437, 837, 441), box(4, 0, 9, 536), box(809, 0, 813, 436),
           box(0, 428, 16, 450), box(800, 428, 820, 450)]:
    fine[bb] = np.where((diff[bb] > 5) & (skyhue[bb] | (sat[bb] < 140)), 255, fine[bb])
st = box(640, 0, 800, 536)
fine[st] = np.where(skyhue[st] | (fine[st] == 0), fine[st], 0)

copy = cv2.dilate(copy, np.ones((9, 9), np.uint8), iterations=2)
fine = cv2.dilate(fine, np.ones((5, 5), np.uint8), iterations=2)
mask = cv2.bitwise_or(copy, fine)
out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
w = cv2.GaussianBlur(copy.astype(np.float32) / 255, (0, 0), 5)[..., None] * 0.9
out = (out * (1 - w) + plate * w).astype(np.uint8)
# body band: where the original's neighbourhood is mostly sky, set to the sky plate (text halos gone, heads untouched)
oh = cv2.cvtColor(o.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.int16)
osky = ((np.abs(oh[..., 0] - 102) < 10) & (oh[..., 1] > 110)).astype(np.float32)
osky = cv2.blur(osky, (7, 7))
bandm = np.zeros_like(osky); bandm[455:512, 160:460] = 1
sk = ((osky > 0.45) * bandm).astype(np.float32)
sk4 = cv2.GaussianBlur(cv2.resize(sk, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 3)[..., None]
out = (out * (1 - sk4) + plate * sk4).astype(np.uint8)
cv2.imwrite(f"{d}/statue-clean-x4.png", out)
cv2.imwrite(f"{d}/../work/statue-mask.png", mask)
print("cleaned", out.shape, "masked px", int((mask > 0).sum()))
