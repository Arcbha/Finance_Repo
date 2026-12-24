#!/usr/bin/env python3
"""AI upscaler for small pictures (editor 2026-11-28: bookmarks arrive small; COVER-PLAYBOOK §7f).

Real-ESRGAN x4plus (Qualcomm AI Hub ONNX export, BSD-3) on onnxruntime, CPU, tiled 128 → 512 px. Runs on this machine:
no Claude tokens, no paid API. The model (~62 MB) downloads once on first use to ~/.cache/rm-studio/ and is checked
against a pinned SHA-256. If it can't be had, falls back to Lanczos + unsharp and says so.

    python3 engine/upscale.py setup                          # fetch + verify the model (studio:setup does this)
    python3 engine/upscale.py <in> [-o out.png] [--min-short 1350 | --scale 2|4] [--lanczos]
                                                             # default out: <in stem>-x4.png beside the input
Output is never larger than needed: --min-short N scales just enough for the short side to reach N (max ×16: past ×4 a
second Real-ESRGAN pass runs on the first, studio/UPSCALE.md step 2).

Video (editor 2026-12-01: "Upscale images and use" — for images, videos, carousels and reels; SOP studio/UPSCALE.md):
    python3 engine/upscale.py <clip.mp4|mov|webm> [-o out.mp4] [--min-short 1080 | --scale 2] [--model]
default: ffmpeg Lanczos + light unsharp (fast, any length); --model: Real-ESRGAN on every frame (CPU, slow — hero clips
≤ 6 s only), same fps, audio copied when present.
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


_SESS = None


def esrgan_x4(rgb):
    """rgb: HxWx3 uint8 → (4H)x(4W)x3 uint8, tiled with overlap."""
    import numpy as np, onnxruntime as ort
    global _SESS
    if _SESS is None:                  # one session per process: video frames reuse it (creating it costs seconds)
        so = ort.SessionOptions(); so.log_severity_level = 3
        _SESS = ort.InferenceSession(str(ONNX), so, providers=["CPUExecutionProvider"])
    sess = _SESS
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
    f = scale or (max(1.0, min(16.0, min_short / min(w, h))) if min_short else 4.0)
    tw, th = round(w * f), round(h * f)
    dst = Path(dst) if dst else Path(src).with_name(f"{Path(src).stem}-x{f:g}.png")
    alpha = im.getchannel("A") if im.mode in ("RGBA", "LA") else None
    rgb = im.convert("RGB")
    how = "lanczos+unsharp"
    if f <= 1.0:
        big, how = rgb, "unchanged (already big enough)"
    elif not lanczos and setup(quiet=True):
        big = Image.fromarray(esrgan_x4(np.asarray(rgb)))
        how = "Real-ESRGAN x4plus"
        if f > 4:
            # a second pass on the first (UPSCALE.md step 2). premarket-2026-12-17-v2: a 380×210 editor picture came out
            # 1520×840 for a 2160 px cover and failed "Picture resolution" (E-232). The first pass is brought down to a
            # quarter of the target first, so the second ×4 lands on it: a third of the tiles of a full second pass
            mid = big.resize((max(1, round(tw / 4)), max(1, round(th / 4))), Image.LANCZOS)
            big = Image.fromarray(esrgan_x4(np.asarray(mid)))
            how += " ×2 passes"
        big = big.resize((tw, th), Image.LANCZOS)
        how += "" if f in (4, 16) else f" → Lanczos to ×{f:.2f}"
    else:
        big = rgb.resize((tw, th), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    if alpha is not None:
        big = big.convert("RGBA"); big.putalpha(alpha.resize(big.size, Image.LANCZOS))
    big.save(dst)
    print(f"✓ {src} {w}×{h} → {dst} {big.size[0]}×{big.size[1]} · {how}")
    return dst


VIDEO = (".mp4", ".mov", ".webm", ".m4v", ".mkv", ".gif")


def upscale_video(src, dst=None, scale=None, min_short=None, model=False):
    import json as _json, subprocess, tempfile
    src = Path(src)
    pr = _json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                                     "-of", "json", str(src)], capture_output=True, text=True, check=True).stdout)
    st = pr["streams"][0]; w, h = int(st["width"]), int(st["height"]); dur = float(pr.get("format", {}).get("duration") or 0)
    f = scale or (max(1.0, min(4.0, min_short / min(w, h))) if min_short else 2.0)
    tw, th = (round(w * f) // 2) * 2, (round(h * f) // 2) * 2
    dst = Path(dst) if dst else src.with_name(f"{src.stem}-x{f:g}.mp4")
    if f <= 1.0:
        print(f"✓ {src} {w}×{h} already big enough — unchanged"); return src
    enc = ["-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    if model and dur > 4.5:
        print(f"· {src.name} is {dur:.1f} s: the frame model is for hero clips ≤ 4 s — using Lanczos", file=sys.stderr); model = False
    if not model or not setup(quiet=True):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"scale={tw}:{th}:flags=lanczos,unsharp=5:5:0.6:5:5:0.0",
                        *enc, "-c:a", "copy", str(dst)], check=True)
        how = "ffmpeg Lanczos + unsharp"
    else:
        from PIL import Image
        import numpy as np
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), str(td / "f%05d.png")], check=True)
            frames = sorted(td.glob("f*.png"))
            for k, fr in enumerate(frames):
                big = Image.fromarray(esrgan_x4(np.asarray(Image.open(fr).convert("RGB")))).resize((tw, th), Image.LANCZOS)
                big.save(td / f"u{k + 1:05d}.png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", st["r_frame_rate"], "-i", str(td / "u%05d.png"), "-i", str(src),
                            "-map", "0:v", "-map", "1:a?", *enc, "-c:a", "copy", "-shortest", str(dst)], check=True)
        how = f"Real-ESRGAN x4plus on {len(frames)} frames"
    print(f"✓ {src} {w}×{h} → {dst} {tw}×{th} · {how}")
    return dst


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        ok = setup(); print("✓ Real-ESRGAN x4plus ready" if ok else "✗ not available — upscale falls back to Lanczos"); sys.exit(0 if ok else 1)
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("src"); a.add_argument("-o", "--out")
    g = a.add_mutually_exclusive_group(); g.add_argument("--scale", type=float); g.add_argument("--min-short", type=int)
    a.add_argument("--lanczos", action="store_true", help="skip the AI model")
    a.add_argument("--model", action="store_true", help="video only: Real-ESRGAN on every frame (hero clips ≤ 4 s)")
    o = a.parse_args()
    if Path(o.src).suffix.lower() in VIDEO:
        upscale_video(o.src, o.out, o.scale, o.min_short, o.model)
    else:
        upscale(o.src, o.out, o.scale, o.min_short, o.lanczos)


if __name__ == "__main__":
    main()
