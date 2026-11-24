#!/usr/bin/env python3
"""engine/render.py — render a studio reel with headless Chromium (the golden HTML + Playwright engine).

    python engine/render.py <slug> stills 3,7.5,16     → build/stills/s_03.00.png …   (fast, no motion blur)
    python engine/render.py <slug> final [--workers N] [--fresh] [--allow-estimate] [--until SEC]
                                                        → build/frames/f_00000.jpg … → renders/<slug>.mp4
                                                          --until 10 → only 0–10 s → renders/<slug>-0-10s.mp4 (section review;
                                                          the frames stay on disk, so the full render later resumes from them)

Final renders are resumable: frames already on disk are kept, unless the timeline, engine or assets changed
(build/frames/.key), in which case the frames are cleared. Work is split across N browser workers (default: CPU count).
Motion blur (6 sub-frames, 0.55 shutter) only inside transition windows the shots declare.
Visuals only — no audio is muxed.
"""
import argparse, asyncio, functools, hashlib, http.server, io, json, multiprocessing as mp, os, shutil, subprocess, sys, threading, time
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import compile as compiler  # noqa: E402

FPS = 30
SHUTTER = 0.55 / FPS  # ~200° shutter


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def page_url(port, reel):
    return f"http://127.0.0.1:{port}/engine/runtime/index.html?reel=/{reel.relative_to(ROOT).as_posix()}"


async def launch(p):
    try:
        return await p.chromium.launch()
    except Exception:  # noqa: BLE001 — Playwright's browser revision differs on this machine (cloud sessions ship /opt/pw-browsers)
        import glob, os
        for exe in sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")) + [os.environ.get("STUDIO_CHROME", "")]:
            if exe and Path(exe).exists():
                return await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        raise


def reel_scale(reel):
    """shotlist.json "scale": 2 → every frame is captured at 2160×3840 (device pixel ratio 2; E.gl and the shots' canvases
    follow window.devicePixelRatio). The supersampled source for posts that must look ultra-detailed: carousel.py scales it down to 1080×1350 (editor 2026-11-18: same resolution, more detail). Default 1."""
    try:
        return max(1, min(3, int(json.loads((reel / "shotlist.json").read_text()).get("scale", 1))))
    except Exception:  # noqa: BLE001
        return 1


async def open_page(p, url, scale=1):
    b = await launch(p)
    pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=scale)
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    await pg.goto(url)
    try:
        await pg.evaluate("window.ready")
    except Exception as e:
        raise RuntimeError(f"engine failed to start: {e} {errors}") from None
    if errors:
        raise RuntimeError(f"engine error: {errors}")
    return b, pg


async def grab(pg, t, blur=True):
    n = int(await pg.evaluate(f"window.mb({t})")) if blur else 1
    if n <= 1:
        await pg.evaluate(f"window.render({t})")
        return Image.open(io.BytesIO(await pg.screenshot(type="png"))).convert("RGB")
    acc = None
    for i in range(n):
        await pg.evaluate(f"window.render({t + (i / (n - 1) - 0.5) * SHUTTER})")
        a = np.asarray(Image.open(io.BytesIO(await pg.screenshot(type="png"))).convert("RGB"), dtype=np.float32)
        acc = a if acc is None else acc + a
    return Image.fromarray((acc / n).clip(0, 255).astype(np.uint8))


def worker(args):
    url, frames_dir, todo, scale = args
    from playwright.async_api import async_playwright

    async def run():
        async with async_playwright() as p:
            b, pg = await open_page(p, url, scale)
            for f in todo:
                out = frames_dir / f"f_{f:05d}.jpg"
                if out.exists():
                    continue
                im = await grab(pg, f / FPS)
                tmp = out.with_suffix(".tmp")
                im.save(tmp, "JPEG", quality=96 if scale > 1 else 93, subsampling=0 if scale > 1 else 2)
                os.replace(tmp, out)  # atomic: a killed render never leaves a half frame
            await b.close()
    asyncio.run(run())
    return len(todo)


def content_key(reel):
    h = hashlib.sha1()
    h.update(f"scale={reel_scale(reel)}".encode())
    for p in sorted([reel / "build/timeline.json", *(ROOT / "engine/runtime").rglob("*.js"), ROOT / "engine/runtime/index.html",
                     *(reel / "assets").rglob("*"), *(reel / "shots").glob("*.js")]):
        if p.is_file():
            h.update(p.name.encode()); h.update(p.read_bytes())
    return h.hexdigest()


def stills(reel, times, blur):
    port = serve()
    out = reel / "build/stills"
    out.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright

    async def run():
        async with async_playwright() as p:
            b, pg = await open_page(p, page_url(port, reel), reel_scale(reel))
            paths = []
            for t in times:
                path = out / f"s_{t:05.2f}.png"
                (await grab(pg, t, blur)).save(path)
                paths.append(path)
            await b.close()
            return paths
    for p in asyncio.run(run()):
        print(p.relative_to(ROOT))


GRADE_OK = ("eq", "colorbalance", "colortemperature", "curves", "vignette", "noise", "unsharp", "hue", "selectivecolor", "lutrgb", "format")


def grade_vf(reel):
    """the colorist's grade (studio/reels/<slug>/color.json "grade_vf": an ffmpeg filter chain), applied at encode.
    Only colour filters are allowed — a grade never moves, crops or retimes a frame."""
    p = reel / "color.json"
    if not p.exists():
        return None
    vf = (json.loads(p.read_text()).get("grade_vf") or "").strip()
    if not vf:
        return None
    for part in vf.split(","):
        name = part.split("=", 1)[0].strip()
        if name not in GRADE_OK:
            sys.exit(f"✗ color.json grade_vf: filter '{name}' is not a colour filter (allowed: {', '.join(GRADE_OK)})")
    print(f"grade: {vf}")
    return vf


def final(reel, tl, workers, fresh, until=None):
    import color_gate; color_gate.require(reel)          # IRON GATE: colour is the colorist's (E-043)
    t0 = time.time()
    frames = reel / "build/frames"
    key = content_key(reel)
    if fresh or not (frames / ".key").exists() or (frames / ".key").read_text() != key:
        shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir(parents=True, exist_ok=True)
    (frames / ".key").write_text(key)
    for tmp in frames.glob("*.tmp"):
        tmp.unlink()
    total = int(round(tl["duration"] * FPS))
    if until:
        total = min(total, int(round(until * FPS)))
    have = {int(p.stem[2:]) for p in frames.glob("f_*.jpg")}
    todo = [f for f in range(total) if f not in have]
    print(f"{tl['slug']}: {total} frames · {len(have)} on disk · {len(todo)} to render · {workers} workers")
    if todo:
        port = serve()
        url = page_url(port, reel)
        chunks = [todo[k::workers] for k in range(workers)]  # interleaved, so blur-heavy windows spread evenly
        ctx = mp.get_context("spawn")
        with ctx.Pool(workers) as pool:
            pool.map(worker, [(url, frames, c, reel_scale(reel)) for c in chunks if c])
    t1 = time.time()
    out = reel / "renders" / (f"{tl['slug']}-0-{until:g}s.mp4" if until else f"{tl['slug']}.mp4")
    out.parent.mkdir(exist_ok=True)
    grade = grade_vf(reel)
    sc = reel_scale(reel)
    rate = ["-crf", "18", "-maxrate", "14M", "-bufsize", "28M"] if sc == 1 else ["-crf", "14", "-maxrate", f"{14 * sc * sc}M", "-bufsize", f"{28 * sc * sc}M"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "f_%05d.jpg"), "-frames:v", str(total), *(["-vf", grade] if grade else []),
                    "-c:v", "libx264", *rate,   # temporal grain made CRF-only encodes ~96 Mbps (E-029)
                    "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], check=True)
    t2 = time.time()
    rep = {"frames": total, "rendered": len(todo), "workers": workers, "render_s": round(t1 - t0, 1), "encode_s": round(t2 - t1, 1), "total_s": round(t2 - t0, 1)}
    (reel / "build/render.json").write_text(json.dumps(rep) + "\n")
    print(f"✓ {out.relative_to(ROOT)} · render {rep['render_s']}s + encode {rep['encode_s']}s = {rep['total_s']}s")
    subprocess.run([sys.executable, str(ROOT / "engine/preview.py"), tl["slug"]] + (["--src", str(out)] if until else []))   # phone copy for RM Inbox → Studio


def section(reel, tl, workers, a, b):
    """render frames [a, b) only, into their own folder, and encode renders/<slug>-<a>-<b>s.mp4 (for splicing one slide)"""
    frames = reel / "build/frames-section"
    shutil.rmtree(frames, ignore_errors=True); frames.mkdir(parents=True)
    f0, f1 = int(round(a * FPS)), int(round(b * FPS))
    todo = list(range(f0, f1))
    port = serve(); url = page_url(port, reel)
    chunks = [todo[k::workers] for k in range(workers)]
    with mp.get_context("spawn").Pool(workers) as pool:
        pool.map(worker, [(url, frames, c, reel_scale(reel)) for c in chunks if c])
    for i, f in enumerate(todo):                                   # renumber from 0 for ffmpeg
        os.replace(frames / f"f_{f:05d}.jpg", frames / f"s_{i:05d}.jpg")
    out = reel / "renders" / f"{tl['slug']}-{a:g}-{b:g}s.mp4"
    grade = grade_vf(reel); sc = reel_scale(reel)
    rate = ["-crf", "18"] if sc == 1 else ["-crf", "14", "-maxrate", f"{14 * sc * sc}M", "-bufsize", f"{28 * sc * sc}M"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "s_%05d.jpg"), *(["-vf", grade] if grade else []),
                    "-c:v", "libx264", *rate, "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], check=True)
    print(f"✓ {out.relative_to(ROOT)} · {len(todo)} frames")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("mode", choices=["stills", "final"])
    ap.add_argument("times", nargs="?", default="")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--fresh", action="store_true", help="discard frames on disk")
    ap.add_argument("--blur", action="store_true", help="stills with motion blur")
    ap.add_argument("--allow-estimate", action="store_true", help="final render on estimated timings (never for publishing)")
    ap.add_argument("--until", type=float, help="final: render only 0–SEC (a section for review) → renders/<slug>-0-<SEC>s.mp4")
    ap.add_argument("--section", help="final: render only A,B seconds into build/frames-section → renders/<slug>-A-Bs.mp4 (splice one changed slide without discarding the rest)")
    a = ap.parse_args()
    try:
        reel, tl = compiler.compile_reel(a.slug, final=a.mode == "final" and not a.allow_estimate)
    except compiler.CompileError as e:
        sys.exit(f"✗ {e}")
    if a.mode == "stills":
        stills(reel, [float(x) for x in a.times.split(",") if x], a.blur)
    else:
        if a.section:
            section(reel, tl, max(1, a.workers), *[float(x) for x in a.section.split(",")])
        else:
            final(reel, tl, max(1, a.workers), a.fresh, a.until)


if __name__ == "__main__":
    main()
