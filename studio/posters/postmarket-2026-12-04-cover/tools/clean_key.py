import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert("RGB")).astype(float)
H, W, _ = im.shape
# share-icon UI mark (top right) -> the picture's own black ground
im[0:110, 1340:] = np.median(im[120:200, 1300:1480].reshape(-1, 3), 0)
# old "Esc" legend: whitish, low-saturation pixels in the legend box
x0, y0, x1, y1 = 520, 530, 820, 740
box = im[y0:y1, x0:x1]
lum = box.mean(2)
base = nd.median_filter(lum, size=41)
m = (lum - base) > 7
m = nd.binary_opening(m, iterations=1)
m = nd.binary_dilation(m, iterations=13)
full = np.zeros((H, W), bool)
full[y0:y1, x0:x1] = m
w = (~full).astype(float)
s = 18
num = np.stack([nd.gaussian_filter(im[..., c] * w, s) for c in range(3)], -1)
den = nd.gaussian_filter(w, s)[..., None] + 1e-6
fill = num / den + np.random.default_rng(6).normal(0, 1.6, im.shape)
soft = nd.gaussian_filter(full.astype(float), 3)[..., None]
out = np.clip(im * (1 - soft) + fill * soft, 0, 255).astype(np.uint8)
print("masked px", int(full.sum()))
Image.fromarray(out).save(dst)
Image.fromarray(out).crop((450, 400, 900, 850)).save("/tmp/rmwork/esc2.png")
Image.fromarray(out).crop((1250, 0, 1480, 180)).save("/tmp/rmwork/share2.png")
