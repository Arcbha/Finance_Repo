#!/usr/bin/env python3
"""Render the bespoke slides of the market-top5-nov26 carousel (build/slides.html) to MP4s.

  python3 studio/carousels/market-top5-nov26/tools/render_slides.py [2,3,4,6] --still 99   → build/slide-N.png (the finished frame, 2×: the post is stills, editor 2026-11-25)
  python3 studio/carousels/market-top5-nov26/tools/render_slides.py [2,3,4,6] [--still 6.0] [--fps 25]   (video, unused)

Colour and data are injected from color.json / prices.json (iron gate: the page never types a colour).
Frames are drawn at 2× (2160×2700) and scaled down with Lanczos to 1080×1350 (carousel supersampling).
Outputs: build/slide-N.mp4 (used by carousel.json clip slides) and build/stills/slide-N_t.png for checks.
"""
import asyncio, glob, json, shutil, subprocess, sys
from pathlib import Path

D = Path(__file__).resolve().parents[1]
DUR = {2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 8: 1, 9: 1}   # stills only


async def browser(p):
    try:
        return await p.chromium.launch()
    except Exception:  # noqa: BLE001 — cloud machine with a different browser revision
        exe = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0]
        return await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])


async def page_for(b, n):
    pg = await b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    data = {"C": json.loads((D / "color.json").read_text()), "P": json.loads((D / "prices.json").read_text()) if (D / "prices.json").exists() else {}}
    await pg.add_init_script(f"window.C={json.dumps(data['C'])};window.P={json.dumps(data['P'])};")
    await pg.goto((D / "build/slides.html").as_uri())
    await pg.evaluate("document.fonts.ready")
    await pg.evaluate(f"show({n})")
    return pg


async def render(n, fps, still):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await browser(p)
        pg = await page_for(b, n)
        sec = pg.locator(f"#s{n}")
        if still is not None:
            out = D / "build" / f"slide-{n}.png" if still >= 99 else D / "build/stills" / f"slide-{n}_{still:.1f}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            await pg.evaluate(f"seek({min(still, 20)})")
            await sec.screenshot(path=str(out))
            await b.close()
            print(out)
            return
        fr = D / "build/frames" / f"s{n}"
        shutil.rmtree(fr, ignore_errors=True); fr.mkdir(parents=True)
        frames = round(DUR[n] * fps)
        for i in range(frames + 1):
            await pg.evaluate(f"seek({i / fps})")
            await sec.screenshot(path=str(fr / f"{i:04d}.png"))
        await b.close()
    out = D / "build" / f"slide-{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(fr / "%04d.png"),
                    "-vf", "scale=1080:1350:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "16",
                    "-preset", "slow", "-tune", "film", "-movflags", "+faststart", str(out)], check=True)
    print(out, f"{frames + 1} frames")


async def main():
    args = sys.argv[1:]
    slides = [int(x) for x in (args[0].split(",") if args and not args[0].startswith("--") else DUR)]
    still = float(args[args.index("--still") + 1]) if "--still" in args else None
    fps = int(args[args.index("--fps") + 1]) if "--fps" in args else 25
    await asyncio.gather(*(render(n, fps, still) for n in slides))


if __name__ == "__main__":
    asyncio.run(main())
