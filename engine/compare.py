#!/usr/bin/env python3
"""engine/compare.py — frame-by-frame SSIM of a render against a reference video, plus a side-by-side sheet.

    python engine/compare.py <render.mp4> <reference.mp4> [--out dir] [--min-mean 0.95] [--min-frame 0.85]

SSIM is computed on luma at 540×960 (Gaussian window σ=1.5, the standard Wang et al. constants).
Writes <out>/ssim.json (per frame), <out>/compare.jpg (1 row per second: reference | render | difference) and
<out>/worst.jpg (the 6 lowest frames). Exit code 1 when the thresholds are not met.
"""
import argparse, json, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 540, 960
FONT = Path(__file__).resolve().parent / "runtime/fonts/Inter-Variable.woff2"


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def ssim(a, b):
    a = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float64); b = cv2.cvtColor(b, cv2.COLOR_RGB2GRAY).astype(np.float64)
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5)
    ma, mb = g(a), g(b)
    va, vb, cov = g(a * a) - ma ** 2, g(b * b) - mb ** 2, g(a * b) - ma * mb
    return float((((2 * ma * mb + C1) * (2 * cov + C2)) / ((ma ** 2 + mb ** 2 + C1) * (va + vb + C2))).mean())


def font(px):
    try:
        return ImageFont.truetype(str(FONT), px)
    except OSError:
        return ImageFont.load_default(px)


def tile_row(ref, ren, label):
    tw, th = 216, 384
    d = np.abs(ref.astype(np.int16) - ren.astype(np.int16)).max(axis=2).astype(np.uint8)
    heat = cv2.applyColorMap(np.clip(d * 4, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)[:, :, ::-1]
    row = Image.new("RGB", (tw * 3, th), "black")
    for i, im in enumerate((ref, ren, heat)):
        row.paste(Image.fromarray(im).resize((tw, th)), (i * tw, 0))
    dr = ImageDraw.Draw(row)
    dr.rounded_rectangle((4, 4, 12 + dr.textlength(label, font=font(14)), 24), 5, fill=(13, 18, 34))
    dr.text((8, 6), label, font=font(14), fill="white")
    return row


def grid(rows, cols, out):
    if not rows:
        return
    w, h = rows[0].size
    sheet = Image.new("RGB", (w * cols, h * ((len(rows) + cols - 1) // cols)), (13, 18, 34))
    for i, r in enumerate(rows):
        sheet.paste(r, ((i % cols) * w, (i // cols) * h))
    sheet.save(out, quality=85)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("render"); ap.add_argument("reference")
    ap.add_argument("--out"); ap.add_argument("--min-mean", type=float, default=0.95); ap.add_argument("--min-frame", type=float, default=0.85)
    a = ap.parse_args()
    out = Path(a.out or Path(a.render).parent.parent / "audit")
    out.mkdir(parents=True, exist_ok=True)
    scores, keep, fps = [], {}, 30
    for i, (r, g) in enumerate(zip(frames(a.render), frames(a.reference))):
        s = ssim(g, r)
        scores.append(s)
        if i % fps == 0:
            keep[i] = (g, r)
        keep.setdefault("worst", [])
        keep["worst"].append((s, i, g, r))
        keep["worst"] = sorted(keep["worst"], key=lambda x: x[0])[:6]
    sc = np.array(scores)
    res = {"frames": len(sc), "mean": round(float(sc.mean()), 4), "min": round(float(sc.min()), 4), "min_frame": int(sc.argmin()),
           "below_min_frame": int((sc < a.min_frame).sum()), "p5": round(float(np.percentile(sc, 5)), 4),
           "pass": bool(sc.mean() >= a.min_mean and sc.min() >= a.min_frame), "thresholds": {"mean": a.min_mean, "frame": a.min_frame},
           "worst": [{"frame": i, "t": round(i / fps, 2), "ssim": round(s, 4)} for s, i, _, _ in keep["worst"]], "per_frame": [round(x, 4) for x in sc]}
    (out / "ssim.json").write_text(json.dumps(res) + "\n")
    grid([tile_row(g, r, f"{i / fps:04.1f}s  ssim {scores[i]:.3f}") for i, (g, r) in sorted((k, v) for k, v in keep.items() if k != "worst")], 3, out / "compare.jpg")
    grid([tile_row(g, r, f"{i / fps:05.2f}s  ssim {s:.3f}") for s, i, g, r in keep["worst"]], 3, out / "worst.jpg")
    print(f"{'✓' if res['pass'] else '✗'} SSIM mean {res['mean']} · min {res['min']} (frame {res['min_frame']}, {res['min_frame'] / fps:.2f}s) · "
          f"{res['below_min_frame']} frames < {a.min_frame} · {res['frames']} frames → {out}/compare.jpg, worst.jpg")
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
