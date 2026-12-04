"""a · map the keycap photo's black void into the spruce ground (shadow-only lift); the key's sheen is untouched.
usage: key_spruce.py <key-clean.png> <out.png>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32) / 255
lum = im @ np.array([0.299, 0.587, 0.114], np.float32)
H, W = lum.shape
g0 = np.array([0x07, 0x2E, 0x2A], np.float32) / 255
g1 = np.array([0x0A, 0x35, 0x30], np.float32) / 255
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
ground = g1 * (1 - yy) + g0 * yy
# void weight: 1 on pure black, 0 once the plastic shows (smooth, slightly blurred so edges stay soft)
w = 1 - np.clip((nd.gaussian_filter(lum, 2) - 0.015) / 0.16, 0, 1)
w = w[..., None] ** 1.4
out = im * (1 - w) + np.maximum(im, ground) * w
out = np.clip(out, 0, 1)
Image.fromarray((out * 255).astype(np.uint8)).save(sys.argv[2])
print("ok", sys.argv[2], W, H)
