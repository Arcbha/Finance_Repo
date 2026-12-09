"""Contrast table for the evening-2026-12-09 palette (colorist working file)."""
import json, sys

def lum(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def cr(a, b):
    a, b = lum(a), lum(b)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)

spec = json.load(open(sys.argv[1]))
roles = {k: v["hex"] for k, v in spec["roles"].items()}
for g in ("salt", "seaglass", "stone"):
    print(g, " ".join(f"{k} {cr(roles[k], roles[g]):.1f}" for k in ("ink", "soft", "coral", "coral_text", "kelp", "kelp_text")))
print("harbour_night", " ".join(f"{k} {cr(roles[k], roles['harbour_night']):.1f}" for k in ("salt", "soft_dark", "coral_hi", "kelp_hi", "coral")))
