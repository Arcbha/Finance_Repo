"""Option c: the real Hyderabad pole photo (Openverse/Flickr, upscaled ×4) printed as one riso ink layer.
The grey sky becomes paper (transparent), the wire tangle becomes cobalt ink with riso grain and a fine screen in the
mid-tones, so a rust figure set underneath in HTML shows through the gaps and is overprinted by the wires.
in  assets/wires-hyd-x4.png → out assets/wires-ink.png (RGBA, 2160×2700 = 1080×1350 @2×). Deterministic (seed 7)."""
import sys, math
import numpy as np
from PIL import Image, ImageOps, ImageFilter

d = sys.argv[1] if len(sys.argv) > 1 else "studio/posters/evening-2026-12-04-cover/assets"
W, H = 2160, 2700
src = Image.open(f"{d}/wires-hyd-x4.png").convert("RGB")
# 3:4 → 4:5: keep the full width, crop the bottom rooftops lightly (focus slightly high: the tangle)
src = ImageOps.fit(src, (W, H), Image.LANCZOS, centering=(0.5, 0.30))
lum = np.asarray(ImageOps.grayscale(src)).astype(np.float32) / 255
# sky ≈ 0.55–0.85 → paper; wires ≈ < 0.35 → full ink
ink = np.clip((0.66 - lum) / 0.40, 0, 1) ** 0.85
# fine riso screen in the mid-tones only (solid where dark)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
a = math.radians(22); cell = 7.0
u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
dot = np.hypot((u % cell) - cell / 2, (v % cell) - cell / 2) / (cell * 0.62)
screened = np.where(ink > 0.82, 1.0, (dot < np.sqrt(ink)).astype(np.float32) * np.clip(ink * 1.4, 0, 1))
rng = np.random.default_rng(7)
grain = rng.random((H, W)).astype(np.float32) * 0.22 + 0.78
alpha = np.clip(screened * grain * 0.86, 0, 1)
ink_rgb = np.array([0x0B, 0x3F, 0x6E], np.uint8)
out = np.zeros((H, W, 4), np.uint8)
out[..., :3] = ink_rgb
out[..., 3] = (alpha * 255).astype(np.uint8)
img = Image.fromarray(out, "RGBA").filter(ImageFilter.GaussianBlur(0.6))
img.save(f"{d}/wires-ink.png")
# second riso drum: the same tangle in rust, lighter, misregistered 7 px right / 5 px down (2× px)
r = np.zeros((H, W, 4), np.uint8)
r[..., :3] = np.array([0xE2, 0x55, 0x3A], np.uint8)
ra = np.roll(np.roll(alpha, 5, 0), 7, 1) * 0.30
r[..., 3] = (ra * 255).astype(np.uint8)
Image.fromarray(r, "RGBA").filter(ImageFilter.GaussianBlur(0.8)).save(f"{d}/wires-ink-rust.png")
print("wires-ink", img.size, "ink cover %.1f%%" % (alpha.mean() * 100))
