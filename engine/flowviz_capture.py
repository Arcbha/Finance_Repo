#!/usr/bin/env python3
"""engine/flowviz_capture.py — capture a flowviz page (Python Playwright, the one the GitHub runner installs).

    python3 engine/flowviz_capture.py <spec.json> <outdir> stills <f1,f2,...>
    python3 engine/flowviz_capture.py <spec.json> <outdir> video <out.mp4>

Opens engine/runtime/flowviz/index.html at 720x1280 × 1.5 (= 1080x1920), writes <outdir>/layout.json and the frames;
prints the page's info JSON on its last line. Called by engine/flowviz.py.
"""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "engine/runtime/flowviz/index.html"


def fix_paths(o, base):
    """asset paths in the spec are relative to the spec's folder; flags/ is the runtime's own folder"""
    if isinstance(o, list):
        for v in o: fix_paths(v, base)
    elif isinstance(o, dict):
        for k, v in list(o.items()):
            if k == "img" and isinstance(v, str) and not v.startswith(("file:", "http", "data:", "flags/")):
                o[k] = (base / v).resolve().as_uri()
            else:
                fix_paths(v, base)


def launch(p):
    args = ["--allow-file-access-from-files", "--font-render-hinting=none"]
    if os.getenv("STUDIO_CHROME"):
        return p.chromium.launch(args=args, executable_path=os.environ["STUDIO_CHROME"])
    try:
        return p.chromium.launch(args=args)
    except Exception:
        exe = "/opt/pw-browsers/chromium"            # this cloud box ships one Chromium for its own Playwright
        for c in Path("/opt/pw-browsers").glob("chromium-*/chrome-linux*/chrome"):
            exe = str(c)
        return p.chromium.launch(args=args + ["--headless=new", "--no-sandbox"], executable_path=exe)


def main():
    spec_path, outdir, mode = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    arg = sys.argv[4] if len(sys.argv) > 4 else "0"
    spec = json.loads(Path(spec_path).read_text())
    fix_paths(spec, Path(spec_path).resolve().parent)
    # the footer mark is the editor's logo (editor 2026-12-13: "It should mimic the logo at the footer"), colours from engine/brand.json
    try:
        spec["brandLogo"] = json.loads((Path(__file__).resolve().parent / "brand.json").read_text()).get("logo")
    except (OSError, ValueError):
        pass
    outdir.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = launch(p)
        page = b.new_page(viewport={"width": 720, "height": 1280}, device_scale_factor=spec.get("scaleFactor", 1.5))
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        if os.getenv("STUDIO_CHROME"):
            # Managed Chromium can disable file: navigation. Serve local runtime assets only.
            from urllib.parse import urlsplit, unquote
            def local(route):
                url = urlsplit(route.request.url)
                path = (ROOT / unquote(url.path.lstrip("/"))).resolve()
                if url.hostname == "studio.test" and path.is_relative_to(ROOT) and path.is_file():
                    return route.fulfill(path=path)
                return route.abort()
            page.route("**/*", local)
            page.goto("https://studio.test/" + PAGE.relative_to(ROOT).as_posix())
        else:
            page.goto(PAGE.as_uri())
        info = page.evaluate("""async (s) => {
            await document.fonts.ready;
            for (const f of ['700 20px "FV Times"', 'italic 400 20px "FV Times"', '400 20px "FV Times"', '700 20px "FV Lora"',
                             '400 20px "FV Lora"', 'italic 400 20px "FV Lora"', '700 20px "FV Inter"', '400 20px "FV Inter"', '400 20px "FV Logo"']) await document.fonts.load(f);
            return window.flowviz.init(s); }""", spec)
        page.wait_for_timeout(150)
        if errors:
            sys.exit("page errors:\n" + "\n".join(errors))
        boxes = page.evaluate("() => window.flowviz.boxes()")
        (outdir / "layout.json").write_text(json.dumps({"info": info, "boxes": boxes}, indent=1))
        if mode == "stills":
            for f in [int(x) for x in arg.split(",")]:
                page.evaluate("(f) => window.flowviz.frame(f)", f)
                page.screenshot(path=str(outdir / f"frame-{f:04d}.png"))
        elif mode == "video":
            fps, n = spec.get("fps", 30), info["frames"]
            ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
                                   "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-shortest",
                                   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium", "-tune", "grain", "-profile:v", "high",
                                   "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", arg], stdin=subprocess.PIPE)
            for f in range(n):
                page.evaluate("(f) => window.flowviz.frame(f)", f)
                ff.stdin.write(page.screenshot(type="png"))
            ff.stdin.close()
            if ff.wait() != 0:
                sys.exit("ffmpeg failed")
        b.close()
    print(json.dumps(info))


if __name__ == "__main__":
    main()
