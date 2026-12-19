"""Repaint the Mukesh Ambani caricature into the showman's face of magician-ambani.png (2628×2004), in the painting's own
vocabulary: eye-aligned photo reference, smooth caricature displacement (wider jowls, rounder cheeks, bigger grin), skin
colour transferred from the editor's original magician face, painted planes (stylization + edge-preserving), inked contour
from the photo's own edges; composited under the hat brim and between the hair puffs. Deterministic.
usage: repaint_mukesh.py <eye distance px> <out.png>
"""
import sys
import numpy as np
import cv2
from skimage.transform import SimilarityTransform

d = 'studio/posters/carousel-20261205-cover/'
base = cv2.cvtColor(cv2.imread(d + 'assets/magician-ambani.png'), cv2.COLOR_BGR2RGB)
orig = cv2.cvtColor(cv2.imread(d + 'assets/magician-x8.png'), cv2.COLOR_BGR2RGB)
orig = cv2.resize(orig, (base.shape[1], base.shape[0]), interpolation=cv2.INTER_CUBIC)
photo = cv2.cvtColor(cv2.imread(d + 'assets/ref/mukesh-a-x4.png'), cv2.COLOR_BGR2RGB)
H, W = base.shape[:2]
src = np.array([[770, 490], [1030, 536]], float)
eyes = float(sys.argv[1])
out_path = sys.argv[2]
cx, cy, ey = 1314, 740, 700
dst = np.array([[cx - eyes / 2, ey], [cx + eyes / 2, ey]], float)
tf = SimilarityTransform.from_estimate(dst, src)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
t = np.clip((yy - (cy - 60)) / 260, 0, 1)
t = t * t * (3 - 2 * t)
xs = cx + (xx - cx) / (1 + 0.16 * t)
ys = yy.copy()
for bx, by, r, k in [(cx, cy + 70, 130, 0.18), (cx - 110, cy + 40, 90, 0.10), (cx + 110, cy + 40, 90, 0.10)]:
    dx, dy = xs - bx, ys - by
    dd = np.sqrt(dx * dx + dy * dy) / r
    g = np.where(dd < 1, (1 - dd * dd) ** 2, 0)
    s = 1 - k * g
    xs, ys = bx + dx * s, by + dy * s
c = tf(np.stack([xs.ravel(), ys.ravel()], 1))
face = cv2.remap(photo, c[:, 0].reshape(H, W).astype(np.float32), c[:, 1].reshape(H, W).astype(np.float32),
                 cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
rx, ry = 200, 232
oval = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) <= 1
fl = cv2.cvtColor(face, cv2.COLOR_RGB2LAB).astype(np.float32)
ol = cv2.cvtColor(orig, cv2.COLOR_RGB2LAB).astype(np.float32)
fh = cv2.cvtColor(face, cv2.COLOR_RGB2HSV)
oh = cv2.cvtColor(orig, cv2.COLOR_RGB2HSV)
skin_f = oval & (fh[..., 1] > 60) & (fh[..., 2] > 70)
skin_o = oval & (oh[..., 0] < 25) & (oh[..., 1] > 70) & (oh[..., 2] > 110)
ms, ss = fl[skin_f].mean(0), fl[skin_f].std(0) + 1e-3
mr, sr = ol[skin_o].mean(0), ol[skin_o].std(0) + 1e-3
sr = sr * np.array([1.15, 1, 1])
tl = (fl - ms) / ss * sr + mr
tl = 0.2 * fl + 0.8 * tl
face = cv2.cvtColor(np.clip(tl, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
p = cv2.stylization(face, sigma_s=30, sigma_r=0.28)
p = cv2.edgePreservingFilter(p, flags=1, sigma_s=20, sigma_r=0.25)
g = cv2.cvtColor(face, cv2.COLOR_RGB2GRAY)
e = cv2.Canny(cv2.GaussianBlur(g, (5, 5), 0), 30, 80)
e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)).astype(np.float32) / 255, (3, 3), 0)
ink = np.array([70, 30, 20], np.float32)
p = p.astype(np.float32) * (1 - 0.45 * e[..., None]) + ink * 0.45 * e[..., None]
m = oval.astype(np.float32)
bb = base.astype(int)
m[(bb[..., 2] > bb[..., 0] + 10) & (yy < 700)] = 0          # the hat brim stays the painting's
m[(bb.sum(2) < 200) & (np.abs(xx - cx) > 150)] = 0          # the hair puffs stay the painting's
m[(bb[..., 1] > bb[..., 0] + 5)] = 0                       # never over the sky
m = cv2.GaussianBlur(m, (0, 0), 4)
out = np.clip(base.astype(np.float32) * (1 - m[..., None]) + p * m[..., None], 0, 255).astype(np.uint8)
cv2.imwrite(out_path, cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
cv2.imwrite(out_path.replace('.png', '-crop.png'), cv2.cvtColor(out[450:1050, 900:1750], cv2.COLOR_RGB2BGR))
