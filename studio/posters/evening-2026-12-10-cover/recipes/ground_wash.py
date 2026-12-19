"""ground-wash: a painted poster's flat panel becomes a painted panel.

A folk-gouache field is never one digital colour: the wash drifts from the light paper at the top, through the shell ground,
to the deeper step tone at the base, and it is mottled by the brush. This layer finds the pale, nearly neutral field of the
art with a soft colour mask (the dolls, the ornament and the mustard strip are saturated and stay untouched), then lays a
mottled wash of the colorist's own ground tones over that field only, at `alpha`.
It fixes the studio's own tell (POSTERS.md: "a flat colour plus grain reads as digital") and gives the still the depth a
painted surface has, without redrawing one pixel of the artist's figures.

params: art (the art, relative to the poster), tops[3], mid[3], bots[3] (hex, from color.json), alpha,
        seed, blotch (CSS px of the big mottle), amp (mottle strength), mid_at (y of the mid tone, 0..1)
"""
import numpy as np
from PIL import Image, ImageFilter
from poster_recipes._common import hex_rgb, fbm, smooth


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    art = Image.open(ctx.path(p.get("art") or p["photo"])).convert("RGB").resize((W, H), Image.LANCZOS)
    a = np.asarray(art).astype(np.float32)
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = a.max(2) - a.min(2)

    # the pale, near-neutral field only: bright and low saturation (soft on both sides)
    m = np.minimum((L - 150.0) / 60.0, (60.0 - sat) / 35.0)
    m = smooth(np.clip(m, 0, 1))
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(5 * S)), np.float32) / 255.0

    # the wash colour: paper at the top, shell ground through the middle, step tone at the base
    y = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    mid_at = float(p.get("mid_at", 0.55))
    t = np.clip(y / max(mid_at, 1e-3), 0, 1)
    u = np.clip((y - mid_at) / max(1e-3, 1.0 - mid_at), 0, 1)
    top = hex_rgb(p["tops"]); mid = hex_rgb(p["mid"]); bot = hex_rgb(p["bots"])
    col = (top[None] * (1 - t) + mid[None] * t) * (1 - u) + bot[None] * u   # (H,1,3)

    # brush mottle: a big soft blotch field plus a mid cell, both very light (a wash, not noise)
    blotch = int(p.get("blotch", 300))
    n1 = fbm(rng, W, H, blotch, 3) - 0.5
    n2 = fbm(rng, W, H, max(8, blotch // 7), 2) - 0.5
    n = (n1 * 1.0 + n2 * 0.45) / 1.45
    amp = float(p.get("amp", 0.055))
    mott = np.clip(1.0 + amp * 2.0 * n, 0.90, 1.10)[..., None]

    rgb = np.clip(col * mott, 0, 255)
    al = np.clip(m * float(p.get("alpha", 0.9)), 0, 1)
    out = np.concatenate([rgb, al[..., None] * 255.0], 2).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(ctx.out(p["out"]))
