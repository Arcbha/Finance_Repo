"""red_ground — a saturated tone-on-tone ground lit from one point (replicate of the editor's red-gold reference, 2026-11-25).

params  colors {base, deep, mid, hot, glow} (color.json tokens) · hot_at [x, y] CSS (corner glow centre) · hot_r CSS radius ·
        peak [x, y] CSS (local glow around the light) · peak_r · deep_at [x, y] (vignette centre, darkest) · deep_r ·
        keep {poly: [[x, y] …], max: "#hex", feather} (the zone under the headline never brighter than max, per channel) ·
        bars [{x, w, top, bottom}] CSS (faint soft-edged bars) · bars_alpha 0.10 · glows [{at, r, color, alpha}] · grain 0.012 · seed 7"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb as hx, smooth as sm


def keep_mask(kb, W, H, s):
    """the headline zone as a soft mask (device px): a polygon (CSS) blurred by `feather` CSS px"""
    from PIL import ImageDraw
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(x * s, y * s) for x, y in kb["poly"]], fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(kb.get("feather", 80) * s / 2))).astype(np.float32) / 255


def build(p, ctx):
    W, H, s = ctx.W, ctx.H, ctx.scale
    c = {k: hx(v) / 255.0 for k, v in p["colors"].items()}
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / s           # CSS px
    # base: crimson at the left/top-left, mid crimson toward the right and bottom-right
    t = sm(np.clip((xx / 1080) * 0.75 + (yy / 1350) * 0.25, 0, 1))
    img = c["base"] * (1 - t[..., None]) + c["mid"] * t[..., None]
    # deep vignette (lower left)
    dx, dy = p["deep_at"]
    d = np.sqrt((xx - dx) ** 2 + (yy - dy) ** 2) / p["deep_r"]
    k = (1 - sm(d))[..., None] * 0.85
    img = img * (1 - k) + c["deep"] * k
    # hot corner glow (upper right) — screened in, so it brightens toward the light
    hx_, hy_ = p["hot_at"]
    g = np.exp(-(((xx - hx_) ** 2 + (yy - hy_) ** 2) / (2 * (p["hot_r"] / 2.2) ** 2)))[..., None]
    img = img * (1 - g) + (c["hot"] * 0.7 + c["glow"] * 0.3) * g
    # extra soft glows [{at, r, color, alpha}] (colours are color.json tokens)
    for gl in p.get("glows", []):
        gx, gy = gl["at"]
        k = np.exp(-(((xx - gx) ** 2 + (yy - gy) ** 2) / (2 * (gl["r"] / 2.2) ** 2)))[..., None] * gl.get("alpha", 0.5)
        img = img * (1 - k) + (hx(gl["color"]) / 255.0) * k
    # bars: faint, soft-edged, lighter than the ground (lit by the glow)
    bar = np.zeros((H, W), np.float32)
    for b in p.get("bars", []):
        x0, x1 = b["x"], b["x"] + b["w"]
        m = sm((xx - x0) / 6) * sm((x1 - xx) / 6) * sm((yy - b["top"]) / 40) * (1 - sm((yy - b["bottom"] + 260) / 260))
        bar = np.maximum(bar, m)
    bar = np.asarray(Image.fromarray((bar * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 * s))).astype(np.float32) / 255
    img = img + (c["hot"] - img) * (bar * p.get("bars_alpha", 0.10))[..., None]
    # local light around the peak (warm, soft) — additive-ish
    px, py = p["peak"]
    pk = np.exp(-(((xx - px) ** 2 + (yy - py) ** 2) / (2 * (p["peak_r"] / 2.2) ** 2)))[..., None]
    img = img + (c["glow"] - img) * pk * p.get("peak_alpha", 0.55)
    # keep the headline zone dark (contrast >= 7 for white type): feathered boxes, one per line, applied after every glow
    kb = p.get("keep")
    if kb:
        inside = keep_mask(kb, W, H, s)
        cap = hx(kb["max"]) / 255.0
        img = img * (1 - inside[..., None]) + np.minimum(img, cap) * inside[..., None]
    rng = np.random.default_rng(p.get("seed", 7))
    img = img + (rng.standard_normal((H, W, 1)).astype(np.float32) * p.get("grain", 0.012))
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(ctx.out(p["out"]))
