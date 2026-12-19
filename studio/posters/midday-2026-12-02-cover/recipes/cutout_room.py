"""Cut the editor's isometric room (upscaled x8) off its orange studio ground -> room-cut.png (RGBA, the picture's own pixels),
plus the option-b recolour room-cut-b.png (gradient map of the same pixels onto the colorist's option-b tokens) and
crops for slides 2/3. Deterministic. Run: python3 studio/posters/midday-2026-12-02-cover/recipes/cutout_room.py"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

D = Path(__file__).resolve().parent.parent
A = D / "assets"
im = Image.open(A / "room-x8.png").convert("RGB")
f = np.asarray(im, float)
H, W, _ = f.shape

# ground model: the orange backdrop is a smooth gradient; estimate it per row/col from the border, fit a bilinear plane
yy, xx = np.mgrid[0:H, 0:W]
border = np.zeros((H, W), bool)
b = 40
border[:b, :] = border[-b:, :] = border[:, :b] = border[:, -b:] = True
X = np.stack([np.ones(border.sum()), xx[border] / W, yy[border] / H, (xx[border] / W) * (yy[border] / H)], 1)
ground = np.zeros_like(f)
Xa = np.stack([np.ones(H * W), xx.ravel() / W, yy.ravel() / H, (xx.ravel() / W) * (yy.ravel() / H)], 1)
for c in range(3):
    coef, *_ = np.linalg.lstsq(X, f[..., c][border], rcond=None)
    ground[..., c] = (Xa @ coef).reshape(H, W)
dist = np.sqrt(((f - ground) ** 2).sum(2))
# saturation helps: the room's whites/greys are far from orange; orange parts inside are enclosed and filled below
fg = ((f[..., 0] - f[..., 2]) < 112) & (dist > 20)
fg = ndimage.binary_opening(fg, iterations=3)
lab, n = ndimage.label(fg)
sizes = ndimage.sum(fg, lab, range(1, n + 1))
fg = lab == (int(np.argmax(sizes)) + 1)
# the room is a convex hexagon: take the convex hull of the main blob so orange pipes at the rim stay in
from scipy.spatial import ConvexHull
pts = np.argwhere(fg)[:, ::-1]
hull = ConvexHull(pts)
from PIL import ImageDraw
m = Image.new("L", (W, H), 0)
ImageDraw.Draw(m).polygon([tuple(pts[i]) for i in hull.vertices], fill=255)
m = m.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2.2))
rgba = im.copy()
rgba.putalpha(m)
bb = m.getbbox()
cut = rgba.crop(bb)
cut.save(A / "room-cut.png")

# option b: the same pixels gradient-mapped onto the colorist's option-b tokens (ink -> blue -> ice; the orange plastic -> burnt accent)
col = json.loads((D / "color.json").read_text())
ob = col["options"]["b"]
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
c = np.asarray(cut, float)
rgb, al = c[..., :3], c[..., 3:]
L = (rgb @ [0.299, 0.587, 0.114]) / 255.0
stops = [(0.0, hexrgb(ob["type"])), (0.35, hexrgb(ob["counter"])), (0.7, hexrgb(ob["tint"])), (1.0, hexrgb(ob["plate"]))]
def gmap(L):
    out = np.zeros(L.shape + (3,))
    for (a, ca), (bq, cb) in zip(stops, stops[1:]):
        k = np.clip((L - a) / (bq - a), 0, 1)[..., None]
        sel = ((L >= a) & (L <= bq))[..., None]
        out = np.where(sel, ca * (1 - k) + cb * k, out)
    return out
mapped = gmap(L)
# warm (orange) plastic keeps its role: pixels whose hue is orange go to the option-b accent, shaded by their own luminance
r, g, bl = rgb[..., 0], rgb[..., 1], rgb[..., 2]
warm = np.clip(((r - bl) - 60) / 60, 0, 1)[..., None]
acc = hexrgb(ob["accent"])
accent_shade = acc * (0.55 + 0.75 * L[..., None])
mapped = mapped * (1 - warm) + np.clip(accent_shade, 0, 255) * warm
Image.fromarray(np.concatenate([np.clip(mapped, 0, 255), al], 2).astype(np.uint8), "RGBA").save(A / "room-cut-b.png")
print("cut", cut.size, "bbox", bb)
