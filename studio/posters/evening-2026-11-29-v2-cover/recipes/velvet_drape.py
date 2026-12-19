"""velvet-drape: a jeweller's back wall hung with bottle-green velvet. Vertical drape folds (sum of seeded sines whose phase
bends with height, so the cloth gathers toward a rail at the top), a lit pool behind the figure (`spot`), a darker band where
the claim sits (`dark_top`), velvet pile (fine anisotropic noise) and a separate RGBA grain layer for the top of the stack,
plus an RGBA sheen layer (light along the fold crests only, `pad` px wider each side) that the cover loop can drift.
Deterministic (seeded), numpy + PIL; every colour from p["pal"] (color.json tokens).
params: out, grain_out, sheen_out, seed, spot[x,y,r], dark_top, pad, grain_alpha, sheen_alpha, fold_gain, diag, vignette,
        pal{deep, mid, lift, black, sheen, [shade]}"""
import numpy as np
from PIL import Image
from poster_recipes._common import hex_rgb, smooth


def _noise(rng, H, W, cy, cx):
    gh, gw = H // cy + 3, W // cx + 3
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    im = Image.fromarray(g, "F").resize((gw * cx, gh * cy), Image.BICUBIC)
    return np.asarray(im)[:H, :W]


def _folds(rng, xs, ys, Wc, Hc):
    f = np.zeros_like(xs)
    for k in range(6):
        per = rng.uniform(130, 320)
        ph = rng.uniform(0, 6.283)
        bend = rng.uniform(-0.25, 0.25)
        amp = rng.uniform(0.5, 1.0) / (1 + 0.35 * k)
        # the fold period tightens toward the top (gathered at the rail)
        gather = 0.72 + 0.28 * np.clip(ys / Hc, 0, 1)
        f += amp * np.sin((xs / gather) / per * 6.283 + ph + bend * ys / 300.0)
    f = (f - f.min()) / (f.max() - f.min() + 1e-6)
    return f


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: hex_rgb(v) for k, v in p["pal"].items()}
    Wc, Hc = W / S, H / S
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32) / S

    fold = _folds(rng, xs, ys, Wc, Hc)
    crest = smooth((fold - 0.5) / 0.45)          # lit crests
    trough = smooth((0.45 - fold) / 0.4)         # shaded valleys

    sx, sy, sr = p["spot"]
    d = np.sqrt(((xs - sx) / 1.0) ** 2 + ((ys - sy) / 1.15) ** 2) / sr
    spot = np.clip(1 - d, 0, 1) ** 1.6

    # tone: 0 = deep, 1 = lift. The folds keep modelling the cloth everywhere (also in the darker claim band), so the
    # ground is a lit drape, not a flat field (carousel gate "Depth": ≤ 55 % one flat colour)
    fg = float(p.get("fold_gain", 0.13))
    top = smooth((p["dark_top"] - ys) / p["dark_top"])           # the claim band falls toward deep
    base = (0.2 + 0.55 * spot) * (1 - 0.65 * top)
    folds = fg * (crest * (0.45 + 0.55 * spot) - 0.9 * trough) * (1 - 0.35 * top)
    diag = float(p.get("diag", 0.0)) * (xs / Wc - ys / Hc)        # a slow tonal slope across the drape
    tone = base + folds + diag
    pile = _noise(rng, H, W, 6 * S, 1 * S) * 0.035 + _noise(rng, H, W, 1 * S, 1 * S) * 0.02
    tone = np.clip(tone + pile, 0, 1)[:, :, None]
    if "shade" in pal:            # four stops: the fold valleys fall to the black point, the crests catch the lift
        stops = [pal["shade"], pal["deep"], pal["mid"], pal["lift"]]
        kk = np.clip(tone * 3, 0, 2.999)
        i0 = np.floor(kk).astype(int)
        fr = kk - i0
        S0 = np.stack(stops)
        img = S0[i0[..., 0]] + (S0[np.minimum(i0[..., 0] + 1, 3)] - S0[i0[..., 0]]) * fr
    else:
        lo = np.clip(tone / 0.5, 0, 1)
        hi = np.clip((tone - 0.5) / 0.5, 0, 1)
        img = pal["deep"] + (pal["mid"] - pal["deep"]) * lo
        img = img + (pal["lift"] - img) * hi
    # corners to the true black point
    vx = (xs / Wc - 0.5) * 2; vy = (ys / Hc - 0.48) * 2
    vig = smooth((np.sqrt(vx ** 2 * 0.8 + vy ** 2 * 0.7) - 0.75) / 0.6)[:, :, None]
    img = img + (pal["black"] - img) * (vig * float(p.get("vignette", 0.7)))
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(ctx.out(p["out"]))

    # grain: print speckle, neutral light/dark
    g = rng.standard_normal((H, W)).astype(np.float32)
    a = np.clip(np.abs(g) - 1.4, 0, 2) / 2 * p.get("grain_alpha", 40)
    rgb = np.where(g[:, :, None] > 0, 236, 6).astype(np.uint8) * np.ones((1, 1, 3), np.uint8)
    Image.fromarray(np.dstack([rgb, a.astype(np.uint8)]), "RGBA").save(ctx.out(p["grain_out"]))

    # sheen: light only along crests, wider than the frame so it can drift
    if p.get("sheen_out"):
        pad = int(p.get("pad", 60))
        Wp = W + 2 * pad * S
        ys2, xs2 = np.mgrid[0:H, 0:Wp].astype(np.float32) / S
        xs2 = xs2 - pad
        rng2 = np.random.default_rng(int(p.get("seed", 1)))
        f2 = _folds(rng2, xs2, ys2, Wc, Hc)
        c2 = smooth((f2 - 0.7) / 0.25)
        d2 = np.sqrt((xs2 - sx) ** 2 + ((ys2 - sy) / 1.15) ** 2) / (sr * 1.2)
        s2 = np.clip(1 - d2, 0, 1) ** 1.2
        alpha = np.clip(c2 * s2 * p.get("sheen_alpha", 60), 0, 255).astype(np.uint8)
        col = (np.ones((H, Wp, 3), np.float32) * pal["sheen"]).astype(np.uint8)
        Image.fromarray(np.dstack([col, alpha]), "RGBA").save(ctx.out(p["sheen_out"]))
