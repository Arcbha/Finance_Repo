"""collage — cut-paper collage: photos and archive prints (engine/library.py: Library of Congress, Art Institute of Chicago,
Commons, NASA…) cut out (rembg) or torn into scraps, laid on a paper ground with soft shadows. A world built from real pictures
instead of drawn primitives (editor 2026-11-30, E-077).

params  ground (a color.json token) · items [{photo, cut: "subject"|"torn"|"rect", box [x, y, w, h] (CSS px, where it lands),
        rot 0 (degrees), focus [x, y], tone: "duotone"|"mono"|"none", colors [shadow, highlight] (for duotone)}] · seed · out"""
import numpy as np
from PIL import Image, ImageOps, ImageFilter
from ._common import photo, hex_rgb, mask, clean_alpha, fbm


def build(p, ctx):
    s = ctx.scale
    canvas = Image.new("RGBA", (ctx.W, ctx.H), tuple(int(v) for v in hex_rgb(p["ground"])) + (255,))
    rng = np.random.default_rng(p.get("seed", 5))
    for it in p["items"]:
        x, y, w, h = (int(v * s) for v in it["box"])
        im = photo(ctx, it["photo"])
        if it.get("cut") == "subject":
            a = Image.fromarray((clean_alpha(mask(ctx, it["photo"])) * 255).astype(np.uint8))
            bb = a.getbbox() or (0, 0, im.width, im.height)
            im, a = im.crop(bb), a.crop(bb)
            k = min(w / im.width, h / im.height)
            im, a = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS), a.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        else:
            im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=tuple(it.get("focus", [0.5, 0.5])))
            a = Image.new("L", (w, h), 255)
            if it.get("cut", "torn") == "torn":           # a torn edge: the alpha bites in by a noisy few px all round
                n = fbm(rng, w, h, 60 * s)
                yy, xx = np.mgrid[0:h, 0:w]
                dist = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
                a = Image.fromarray(((dist > (4 + n * 14) * s) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6 * s))
        tone = it.get("tone", "duotone")
        if tone != "none":
            g = np.asarray(ImageOps.grayscale(im)).astype(np.float32)[..., None] / 255
            if tone == "duotone" and it.get("colors"):
                c0, c1 = (hex_rgb(c) for c in it["colors"])
                im = Image.fromarray(np.clip(c0 * (1 - g) + c1 * g, 0, 255).astype(np.uint8), "RGB")
            else:
                im = ImageOps.grayscale(im).convert("RGB")
        piece = im.convert("RGBA"); piece.putalpha(a)
        rot = it.get("rot", 0)
        if rot:
            piece = piece.rotate(rot, Image.BICUBIC, expand=True)
        sh = Image.new("RGBA", piece.size, (0, 0, 0, 0)); sh.putalpha(piece.getchannel("A").point(lambda v: int(v * 0.35)))
        sh = sh.filter(ImageFilter.GaussianBlur(10 * s))
        canvas.alpha_composite(sh, (x + int(6 * s), y + int(10 * s)))
        canvas.alpha_composite(piece, (x, y))
    canvas.convert("RGB").save(ctx.out(p["out"]))
