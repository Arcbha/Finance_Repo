"""backroom-smoke: the kerb dealer's back room. A graphite plaster wall (top → bottom gradient, a soft mottled wash and a
faint trowel streak texture), a floor plane from `floor_y` down with perspective boards that converge on `vp` and fade,
an oversized RGBA smoke layer (soft fbm wisps, `pad` CSS px larger on every side so the cover loop can drift it without an
edge showing) and an RGBA grain layer (print speckle) for the top of the stack.
Deterministic (seeded), numpy + PIL; every colour from p["pal"] (color.json tokens).
params: out, smoke_out, grain_out, seed, floor_y, vp[x,y], pad, smoke_alpha, grain_alpha,
        pal{wall_top, wall_bot, wash, floor_near, floor_far, seam, smoke}"""
import numpy as np
from PIL import Image
from poster_recipes._common import hex_rgb, smooth


def _noise(rng, H, W, cell):
    gh, gw = H // cell + 3, W // cell + 3
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    im = Image.fromarray(g, "F").resize((gw * cell, gh * cell), Image.BICUBIC)
    return np.asarray(im)[:H, :W]


def _fbm(rng, H, W, cell, octaves=4):
    out = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += _noise(rng, H, W, max(2, int(cell / (2 ** o)))) * amp
        tot += amp
        amp *= 0.5
    return out / tot


def build(p, ctx):
    S = int(ctx.scale)
    W, H = ctx.W, ctx.H
    rng = np.random.default_rng(int(p.get("seed", 1)))
    pal = {k: hex_rgb(v) for k, v in p["pal"].items()}
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32) / S
    fy = float(p["floor_y"])

    # wall: gradient + mottled wash + faint vertical trowel streaks
    f = np.clip(ys / fy, 0, 1)[:, :, None]
    wall = pal["wall_top"] + (pal["wall_bot"] - pal["wall_top"]) * f
    wash = _fbm(rng, H, W, 180 * S)[:, :, None]
    wall = wall + (pal["wash"] - wall) * np.clip(wash * 0.9 + 0.15, 0, 0.55)
    streak = _noise(rng, H, W, 3 * S)
    streak = np.asarray(Image.fromarray(streak, "F").resize((W, H // 40 + 1), Image.BILINEAR).resize((W, H), Image.BICUBIC))
    wall = wall + (pal["wash"] - wall) * np.clip(streak * 0.12, 0, 0.2)[:, :, None]

    # floor: perspective boards converging on vp, near edge lighter, far edge darker, fading into the wall line
    vx, vy = p["vp"]
    infl = smooth((ys - fy) / 2.0)[:, :, None]
    d = np.clip((ys - fy) / (1350 - fy), 0, 1)[:, :, None]
    floor = pal["floor_far"] + (pal["floor_near"] - pal["floor_far"]) * d
    ang = np.arctan2(xs - vx, np.maximum(ys - vy, 1.0))
    boards = np.abs(((ang * 18.0) % 1.0) - 0.5)
    seam = (1 - smooth(boards / 0.05)) * np.clip((ys - fy) / 40.0, 0, 1)
    floor = floor + (pal["seam"] - floor) * (seam * 0.55)[:, :, None]
    grainf = _noise(rng, H, W, 2 * S)[:, :, None] * 0.035
    floor = floor * (1 + grainf)
    img = wall * (1 - infl) + floor * infl
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(ctx.out(p["out"]))

    # smoke: oversized RGBA wisps (drifted by the cover loop)
    pad = int(p.get("pad", 60))
    SH, SW = H + 2 * pad * S, W + 2 * pad * S
    sy, sx = np.mgrid[0:SH, 0:SW].astype(np.float32) / S
    n1 = _fbm(rng, SH, SW, 260 * S, 5)
    n2 = _fbm(rng, SH, SW, 90 * S, 4)
    wisps = smooth((n1 * 1.6 + n2 * 0.7 + 0.05) * 1.4)
    band = smooth(1 - np.abs((sy - pad) - 760) / 620)          # thickest across the room's middle
    a = np.clip(wisps * band * float(p.get("smoke_alpha", 0.3)), 0, 1)
    rgba = np.zeros((SH, SW, 4), np.uint8)
    rgba[..., :3] = pal["smoke"].astype(np.uint8)
    rgba[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(ctx.out(p["smoke_out"]))

    # grain: print speckle, light and dark specks
    g = rng.standard_normal((H, W)).astype(np.float32)
    ga = np.clip(np.abs(g) - 1.4, 0, 2) / 2 * float(p.get("grain_alpha", 40))
    rgba = np.zeros((H, W, 4), np.uint8)
    light = g > 0
    rgba[..., 0] = np.where(light, 238, 5); rgba[..., 1] = np.where(light, 240, 7); rgba[..., 2] = np.where(light, 236, 10)
    rgba[..., 3] = np.clip(ga, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(ctx.out(p["grain_out"]))
