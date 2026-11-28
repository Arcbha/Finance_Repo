#!/usr/bin/env python3
"""AI upscaler for small pictures (editor 2026-11-28: bookmarks arrive small; COVER-PLAYBOOK §7f).

Real-ESRGAN x4plus (Qualcomm AI Hub ONNX export, BSD-3) on onnxruntime, CPU, tiled 128 → 512 px. Runs on this machine:
no Claude tokens, no paid API. The model (~62 MB) downloads once on first use to ~/.cache/rm-studio/ and is checked
against a pinned SHA-256. If it can't be had, falls back to Lanczos + unsharp and says so.

    python3 engine/upscale.py setup                          # fetch + verify the model (studio:setup does this)
    python3 engine/upscale.py <in> [-o out.png] [--min-short 1350 | --scale 2|4] [--lanczos]
                                                             # default out: <in stem>-x4.png beside the input
Output is never larger than needed: --min-short N scales just enough for the short side to reach N (max ×4).
"""
import argparse, hashlib, io, os, sys, urllib.request, zipfile
from pathlib import Path

URL = ("https://qaihub-public-assets.s3.us-west-2.amazonaws.com/qai-hub-models/models/real_esrgan_x4plus/"
       "releases/v0.67.0/real_esrgan_x4plus-onnx-float.zip")
SHA = "2ac78e1073a67a7577116ac5c44af78f6cce9642efca3c8e62675d68255fa91c"
CACHE = Path(os.environ.get("RM_MODEL_CACHE", Path.home() / ".cache" / "rm-studio")) / "real_esrgan_x4plus"
ONNX = CACHE / "real_esrgan_x4plus.onnx"
TILE, PAD, S = 128, 12, 4                 # model input 128 → 512; tiles overlap by PAD on each side to hide seams


def setup(quiet=False):
    if ONNX.exists() and (CACHE / "real_esrgan_x4plus.data").exists():
        return True
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        quiet or print("· downloading Real-ESRGAN x4plus (~62 MB, once)…", file=sys.stderr)
        raw = urllib.request.urlopen(URL, timeout=300).read()
        if hashlib.sha256(raw).hexdigest() != SHA:
            print("✗ model checksum mismatch — not used", file=sys.stderr)
            return False
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for n in z.namelist():
                if n.endswith((".onnx", ".data")):
                    (CACHE / Path(n).name).write_bytes(z.read(n))
        return True
    except Exception as e:  # noqa: BLE001
        print(f"✗ model download failed: {e}", file=sys.stderr)
        return False


def esrgan_x4(rgb):
    """rgb: HxWx3 uint8 → (4H)x(4W)x3 uint8, tiled with overlap."""
    import numpy as np, onnxruntime as ort
    so = ort.SessionOptions(); so.log_severity_level = 3
    sess = ort.InferenceSession(str(ONNX), so, providers=["CPUExecutionProvider"])
    h, w = rgb.shape[:2]
    src = np.pad(rgb.astype(np.float32) / 255.0, ((PAD, PAD + TILE), (PAD, PAD + TILE), (0, 0)), mode="reflect")
    out = np.zeros((h * S, w * S, 3), np.float32)
    step = TILE - 2 * PAD
    for y in range(0, h, step):
        for x in range(0, w, step):
            t = src[y:y + TILE, x:x + TILE].transpose(2, 0, 1)[None]
            r = sess.run(None, {"image": np.ascontiguousarray(t)})[0][0].transpose(1, 2, 0)
            core = r[PAD * S:(PAD + step) * S, PAD * S:(PAD + step) * S]
            hh, ww = min(step, h - y) * S, min(step, w - x) * S
            out[y * S:y * S + hh, x * S:x * S + ww] = core[:hh, :ww]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def upscale(src, dst=None, scale=None, min_short=None, lanczos=False):
    from PIL import Image, ImageFilter
    import numpy as np
    im = Image.open(src); im.load()
    w, h = im.size
    f = scale or (max(1.0, min(4.0, min_short / min(w, h))) if min_short else 4.0)
    tw, th = round(w * f), round(h * f)
    dst = Path(dst) if dst else Path(src).with_name(f"{Path(src).stem}-x{f:g}.png")
    alpha = im.getchannel("A") if im.mode in ("RGBA", "LA") else None
    rgb = im.convert("RGB")
    how = "lanczos+unsharp"
    if f <= 1.0:
        big, how = rgb, "unchanged (already big enough)"
    elif not lanczos and setup(quiet=True):
        big = Image.fromarray(esrgan_x4(np.asarray(rgb))).resize((tw, th), Image.LANCZOS)
        how = "Real-ESRGAN x4plus" + ("" if f == 4 else f" → Lanczos to ×{f:.2f}")
    else:
        big = rgb.resize((tw, th), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    if alpha is not None:
        big = big.convert("RGBA"); big.putalpha(alpha.resize(big.size, Image.LANCZOS))
    big.save(dst)
    print(f"✓ {src} {w}×{h} → {dst} {big.size[0]}×{big.size[1]} · {how}")
    return dst


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        ok = setup(); print("✓ Real-ESRGAN x4plus ready" if ok else "✗ not available — upscale falls back to Lanczos"); sys.exit(0 if ok else 1)
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("src"); a.add_argument("-o", "--out")
    g = a.add_mutually_exclusive_group(); g.add_argument("--scale", type=float); g.add_argument("--min-short", type=int)
    a.add_argument("--lanczos", action="store_true", help="skip the AI model")
    o = a.parse_args()
    upscale(o.src, o.out, o.scale, o.min_short, o.lanczos)


if __name__ == "__main__":
    main()
