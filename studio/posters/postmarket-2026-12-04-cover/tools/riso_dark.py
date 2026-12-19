"""c · two-ink riso on spruce stock: jade ink (mids), lamp-yellow ink (brass highlights + the lit 6 button).
Opaque screen-print inks over a dark paper, own halftone angles, misregistered, ink grain. Deterministic.
usage: riso_dark.py <panel-x4.png> <out.png> cx cy r   (button centre/radius in x4 px)"""
import math, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

src, out = sys.argv[1], sys.argv[2]
cx, cy, r = (float(v) for v in sys.argv[3:6])
W, H = 2160, 2700
im = Image.open(src).convert("RGB")
sx, sy = W / im.width, H / im.height
im = im.resize((W, H), Image.LANCZOS)
cx, cy, r = cx * sx, cy * sy, r * sx
rgb = np.asarray(im).astype(np.float32) / 255
lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
lum = nd.gaussian_filter(lum, 1.2)
lo, hi = np.percentile(lum, 2), np.percentile(lum, 99.5)
lum = np.clip((lum - lo) / (hi - lo), 0, 1)

def hexf(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255

paper, jade, lamp, type_ = hexf("072E2A"), hexf("0E5C50"), hexf("FFD23F"), hexf("F3F7EE")

def screen(t, cell, ang, dx=0.0, dy=0.0):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = x + dx, y + dy
    a = math.radians(ang)
    u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    cu, cv = (u % cell) - cell / 2, (v % cell) - cell / 2
    d = np.hypot(cu, cv)
    rad = cell * 0.5 * np.sqrt(np.clip(t, 0, 1)) * 1.15
    return np.clip(rad - d + 0.5, 0, 1)          # anti-aliased dot

rng = np.random.default_rng(12)
grain = nd.gaussian_filter(rng.random((H, W)).astype(np.float32), 0.8)
grain = 0.78 + 0.22 * (grain - grain.min()) / (np.ptp(grain) + 1e-6)

# button mask (the lit 6) + numeral inside it
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dist = np.hypot((xx - cx) / r, (yy - cy) / (r * 0.97))
btn = np.clip((1.0 - dist) * 18, 0, 1)
num = ((lum > 0.62) & (dist < 0.62)).astype(np.float32)
num = nd.gaussian_filter(nd.binary_dilation(num > 0, iterations=2).astype(np.float32), 1.0)
glow = np.exp(-np.clip(dist - 1.0, 0, None) ** 2 / 0.35) * (dist > 0.98)

t_jade = np.clip((lum - 0.10) / 0.55, 0, 1) ** 0.9 * (1 - btn)
t_lamp = np.clip((lum - 0.62) / 0.30, 0, 1) ** 1.3 * (1 - btn) + glow * 0.55
s1 = screen(t_jade, 15, 15) * grain
s2 = screen(np.clip(t_lamp, 0, 1), 15, 75, 5, 3) * grain

o = np.ones((H, W, 1), np.float32) * paper
o = o * (1 - s1[..., None] * 0.95) + jade * s1[..., None] * 0.95
o = o * (1 - s2[..., None] * 0.92) + lamp * s2[..., None] * 0.92
# lit button: solid lamp ink, slight ink-density variation; numeral knocked out to the paper
dens = (0.9 + 0.1 * grain)[..., None]
o = o * (1 - btn[..., None]) + lamp * dens * btn[..., None]
k = (num * btn)[..., None]
o = o * (1 - k) + paper * k
img = Image.fromarray(np.clip(o * 255, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(0.6))
img.save(out)
print("ok", out, img.size, "button", round(cx), round(cy), round(r))
