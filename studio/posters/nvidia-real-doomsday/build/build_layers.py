"""Builds the two raster layers for the Huang poster at device resolution (2160x2700):
figure.png  black silhouette, only the face lit (spotlight), smoothed cutout edge
bg.png      orange halftone field with a red-orange glow behind the head, bottom darkening, grain
"""
import json, sys
import numpy as np
from PIL import Image, ImageFilter

D = sys.argv[1] if len(sys.argv) > 1 else "."
W, H = 2160, 2700
cfg = json.load(open(f"{D}/layout.json"))
k, T = cfg["k"], cfg["T"]              # device px per source px · device y of the hair top

src = Image.open(f"{D}/huang-011.jpg").convert("RGB")
SW, SH = src.size
HAIR_TOP, FACE_X = 690, 1605           # source landmarks (pinned on the grid crop)
X0 = W / 2 - FACE_X * k                # device x of source x=0
Y0 = T - HAIR_TOP * k

# ---------------------------------------------------------------- mask: isnet, smoothed to a clean silhouette
m = Image.open(f"{D}/mask-isnet-general-use.png").convert("L")
m = m.filter(ImageFilter.GaussianBlur(cfg.get("mask_blur", 7)))
ma = np.asarray(m).astype(np.float32) / 255
ma = np.clip((ma - 0.42) / 0.16, 0, 1); ma = ma * ma * (3 - 2 * ma)

# ---------------------------------------------------------------- spotlight on the face (source coords)
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
cx, cy, rx, ry = cfg["light"]
d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
L = np.exp(-d2 * cfg["light_k"])
d = np.sqrt(d2)
cut = np.clip((cfg.get('cut', 1.12) - d) / cfg.get('feather', 0.45), 0, 1); L *= cut * cut * (3 - 2 * cut)
ey, es, ed = cfg.get('eye_band', [1520, 95, 0.0])
L *= 1 - ed * np.exp(-((yy - ey) / es) ** 2)
c0, c1 = cfg.get('chin_fade', [99999, 100000])
cf = np.clip((c1 - yy) / (c1 - c0), 0, 1); L *= cf * cf * (3 - 2 * cf)
L = np.clip(L * cfg.get('L_gain', 1.0), 0, 1)

a = np.asarray(src).astype(np.float32) / 255
lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
# warm, soft, slightly lifted skin like the reference (peach highlights, rosy lips)
g = np.power(np.clip(a, 0, 1), 0.92) * np.array(cfg["warm"], np.float32)
sat = cfg.get('sat', 0.88)
g = g * sat + lum[..., None] * (1 - sat) * np.array(cfg["warm"], np.float32)
g = np.clip(g * cfg["gain"], 0, 1)
black = np.array(cfg["black"], np.float32) / 255
rgb = black + (g - black) * L[..., None]
rgba = np.dstack([np.clip(rgb, 0, 1), ma])
fig = Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA")

# place on the device canvas
nw, nh = round(SW * k), round(SH * k)
fig = fig.resize((nw, nh), Image.LANCZOS)
canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
canvas.alpha_composite(fig, (round(X0), round(Y0))) if X0 >= 0 else None
if X0 < 0:
    canvas.paste(fig, (round(X0), round(Y0)), fig)
canvas.save(f"{D}/figure.png")

# ---------------------------------------------------------------- background: halftone field
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

def fbm(scale, octaves=4):
    out = np.zeros((H, W), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        s = max(2, int(W / scale * 2 ** o))
        n = rng.random((int(H / W * s) + 2, s + 2)).astype(np.float32)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
        out += n * amp; tot += amp; amp *= 0.5
    return out / tot

hx, hy = W / 2, cfg["glow_y"]
gr = np.sqrt(((X - hx) / cfg["glow_rx"]) ** 2 + ((Y - hy) / cfg["glow_ry"]) ** 2)
glow = np.exp(-gr ** 2 * 1.6)
noise = fbm(260) - 0.5
spray = fbm(40, 2) - 0.5

tone = cfg.get('tone0', 0.30) + 0.05 * (Y / H) + glow * cfg.get('glow_amt', 0.55) + noise * 0.18 + spray * glow * cfg.get('spray', 0.35)
tone = np.clip(tone, 0.08, 0.95)

# staggered dot lattice, pitch p (device px)
p = cfg["pitch"]
row = np.floor(Y / p)
xo = X + (row % 2) * p / 2
fx = (xo % p) - p / 2
fy = (Y % p) - p / 2
dist = np.sqrt(fx ** 2 + fy ** 2)
r = (p / 2) * np.sqrt(tone) * 1.05
ink = np.clip(r - dist + 0.5, 0, 1)            # anti-aliased dot

paper_out = np.array([249, 179, 16], np.float32)
paper_in = np.array([247, 150, 22], np.float32)
ink_out = np.array([229, 146, 0], np.float32)
ink_in = np.array(cfg.get('ink_in', [221, 86, 14]), np.float32)
gw = np.clip(glow * 1.25, 0, 1)[..., None]
paper = paper_out * (1 - gw) + paper_in * gw
inkc = ink_out * (1 - gw) + ink_in * gw
bg = paper * (1 - ink[..., None]) + inkc * ink[..., None]

# soft shadow of the figure on the field (the reference's darker halo hugging the head)
sh = Image.fromarray((np.asarray(canvas)[..., 3]).astype(np.uint8)).filter(ImageFilter.GaussianBlur(cfg["halo_blur"]))
sh = np.asarray(sh).astype(np.float32) / 255
bg *= (1 - sh[..., None] * cfg["halo"] * np.array([0.10, 0.28, 0.55], np.float32))

# bottom darkening (reference: ~0.74 at the very bottom)
bd = np.clip((Y - H * 0.72) / (H * 0.28), 0, 1) ** 1.6
bg *= (1 - bd[..., None] * 0.30)
# grain
bg += (rng.standard_normal((H, W, 1)).astype(np.float32) * 4.0)
Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").save(f"{D}/bg.png")

# dots texture for inside the headline letters (transparent, dark-orange dots)
tile = np.zeros((int(p * 2) * 8, int(p) * 8, 4), np.uint8)
ty, tx = np.mgrid[0:tile.shape[0], 0:tile.shape[1]].astype(np.float32)
trow = np.floor(ty / p); txo = tx + (trow % 2) * p / 2
td = np.sqrt(((txo % p) - p / 2) ** 2 + ((ty % p) - p / 2) ** 2)
ta = np.clip(p * 0.26 - td + 0.5, 0, 1)
tile[..., 0], tile[..., 1], tile[..., 2] = 236, 170, 70
tile[..., 3] = (ta * 255 * cfg["text_dots"]).astype(np.uint8)
Image.fromarray(tile, "RGBA").save(f"{D}/dots.png")
print("layers ok", nw, nh, round(X0), round(Y0))
