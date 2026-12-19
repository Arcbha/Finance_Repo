"""window-daylight: a jeweller's morning window on a pale ground. A vertical two-token gradient (pal.top → pal.bot), a soft
pool of white light at `spot` [x, y, r] (CSS px), two broad diagonal window-light bands (white, low alpha, soft edges, angle
`ray_angle` degrees), a whisper of vignette toward pal.edge, and a separate RGBA neutral grain layer for the top of the stack.
Deterministic (seeded), numpy + PIL; every colour from p["pal"] (color.json tokens) or neutral white/grey.
params: out, grain_out, seed, spot[x,y,r], spot_gain, rays[[x_center, width, alpha]...], ray_angle, vignette, grain_alpha,
        pal{top, bot, edge}"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: np.array(hex_rgb(v), np.float32) for k, v in p["pal"].items()}
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32) / S
    Hc, Wc = H / S, W / S
    t = np.clip(ys / Hc, 0, 1)[..., None]
    img = pal["top"] * (1 - t) + pal["bot"] * t
    sx, sy, sr = p.get("spot", [Wc * 0.7, Hc * 0.3, 600])
    d = np.sqrt((xs - sx) ** 2 + (ys - sy) ** 2) / sr
    light = np.exp(-d * d * 1.6) * float(p.get("spot_gain", 0.6))
    a = np.deg2rad(float(p.get("ray_angle", 24)))
    u = xs * np.cos(a) + ys * np.sin(a) * -1.0      # coordinate across the bands
    for cx, w, al in p.get("rays", []):
        band = np.exp(-((u - cx) / w) ** 2)
        light = light + band * float(al) * (1 - 0.6 * t[..., 0])
    light = np.clip(light, 0, 1)[..., None]
    img = img * (1 - light) + 255.0 * light
    # vignette toward the edge token
    vx, vy = (xs / Wc - 0.5) * 2, (ys / Hc - 0.5) * 2
    v = np.clip((vx * vx * 0.6 + vy * vy * 0.8) - 0.35, 0, 1)[..., None] * float(p.get("vignette", 0.25))
    img = img * (1 - v) + pal["edge"] * v
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(ctx.out(p["out"]))
    # neutral grain, RGBA
    g = rng.standard_normal((H, W)).astype(np.float32)
    gi = Image.fromarray(np.clip(128 + g * 60, 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.6 * S / 2))
    ga = np.asarray(gi).astype(np.float32)
    lum = np.clip(ga, 0, 255).astype(np.uint8)
    alpha = (np.abs(ga - 128) / 128 * float(p.get("grain_alpha", 20))).astype(np.uint8)
    rgba = np.dstack([lum, lum, lum, alpha])
    Image.fromarray(rgba, "RGBA").save(ctx.out(p["grain_out"]))
