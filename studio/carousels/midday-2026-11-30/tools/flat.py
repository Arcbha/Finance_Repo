"""python3 flat.py N : flat share + cinema of build/slide-N.png (same measure as engine/carousel.py depth_of)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
D = Path(__file__).resolve().parents[1]
for n in sys.argv[1:]:
    im = Image.open(D / f"build/slide-{n}.png").convert("RGB").resize((108, 135), Image.LANCZOS)
    f = np.asarray(im).astype(float)
    flat = (np.abs(f - np.median(f.reshape(-1, 3), 0)).max(2) < 14).mean()
    L = f @ [0.299, 0.587, 0.114]
    depth = np.percentile(L, 90) - np.percentile(L, 10)
    sat = ((f.max(2) - f.min(2)) / (f.max(2) + 1e-3)).mean()
    print(n, f"flat {flat:.0%}", f"cinema {depth / 90 + sat / 0.45 + (1 - float(flat > 0.55)):.2f}")
