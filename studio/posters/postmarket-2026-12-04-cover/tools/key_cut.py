"""slides 2–3 · cut the editor's keycap out of its black void with a real alpha (its own pixels, nothing drawn).
Silhouette = convex hull of everything lit (the face, the right sidewall, the faint left edge highlight), so the shaded
left sidewall stays as dark plastic; edge feathered 2 px. usage: key_cut.py <key-clean.png> <out-rgba.png> [<out-small.png>]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import convex_hull_image

im = Image.open(sys.argv[1]).convert("RGB")
a = np.asarray(im).astype(np.float32) / 255
lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
lit = nd.gaussian_filter(lum, 3) > 0.035
lab, n = nd.label(lit)
sizes = nd.sum(lit, lab, range(1, n + 1))
keep = np.isin(lab, 1 + np.where(sizes > sizes.max() * 0.002)[0])
hull = convex_hull_image(keep)
hull = nd.binary_erosion(hull, iterations=3)
alpha = nd.gaussian_filter(hull.astype(np.float32), 2.0)
rgba = np.dstack([a, alpha]) * 255
out = Image.fromarray(rgba.astype(np.uint8), "RGBA")
out.save(sys.argv[2])
if len(sys.argv) > 3:
    out.resize((out.width // 2, out.height // 2), Image.LANCZOS).save(sys.argv[3])
print("ok", out.size, "hull px", int(hull.sum()))
