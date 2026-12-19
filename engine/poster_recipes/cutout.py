"""cutout — the subject cut out in natural colour (optional grade), placed like silhouette-spotlight. For collage, sticker,
paper-cut and type-weave posters.

params  photo · anchor_src · anchor_css · zoom · mask_blur 4 · grade {gain:1.0, sat:1.0, warm:[1,1,1]} · shadow {blur:18, alpha:0.35, dx:0, dy:12}"""
import numpy as np
from PIL import Image, ImageFilter
from ._common import photo, mask, clean_alpha, place


def build(p, ctx):
    src = photo(ctx, p["photo"])
    a = clean_alpha(mask(ctx, p["photo"]), p.get("mask_blur", 4), 0.35, 0.65)
    g = p.get("grade", {})
    rgb = np.asarray(src).astype(np.float32) / 255
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = g.get("sat", 1.0)
    rgb = np.clip((rgb * sat + lum[..., None] * (1 - sat)) * np.array(g.get("warm", [1, 1, 1]), np.float32) * g.get("gain", 1.0), 0, 1)
    fig = Image.fromarray((np.dstack([rgb, a]) * 255 + 0.5).astype(np.uint8), "RGBA")
    out = place(ctx, fig, p["anchor_src"], p["anchor_css"], p["zoom"])
    if p.get("shadow"):
        sd = p["shadow"]
        al = out.split()[-1].filter(ImageFilter.GaussianBlur(sd.get("blur", 18) * ctx.scale))
        sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
        sh.putalpha(al.point(lambda v: int(v * sd.get("alpha", 0.35))))
        base = Image.new("RGBA", out.size, (0, 0, 0, 0))
        base.paste(sh, (round(sd.get("dx", 0) * ctx.scale), round(sd.get("dy", 12) * ctx.scale)), sh)
        base.alpha_composite(out)
        out = base
    out.save(ctx.out(p["out"]))
