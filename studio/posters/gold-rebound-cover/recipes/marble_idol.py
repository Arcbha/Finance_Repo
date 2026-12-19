"""marble-idol — a classical marble bust drawn entirely in code: a signed-distance sculpture (ellipsoids, capsules, smooth
unions; curls as a sphere cluster) ray-marched orthographically in numpy, lit by one warm key (soft shadows + occlusion),
a cool rim from the right, and toned through the colorist's marble ramp. No photo, no likeness: a generic classical figure.

Writes `out` (RGBA statue, alpha = the stone) and `geo` (npz: depth, normals, light, mask at render res) for the chains.
params: out, geo, res (render px per CSS px), head {c, yaw, pitch, roll, s}, yaw (torso, deg), key [x,y,z], rim [x,y,z],
        spot {c, r}, ramp [5 hex dark→light], warm, cool, seed
"""
import numpy as np
from PIL import Image
from poster_recipes._common import hex_rgb, smooth, fbm

# ---------------------------------------------------------------- sdf primitives (p: (N,3) float32, CSS px, y down)
def ell(p, c, r):
    q = (p - np.asarray(c, np.float32)) / np.asarray(r, np.float32)
    k0 = np.linalg.norm(q, axis=1)
    k1 = np.linalg.norm(q / np.asarray(r, np.float32), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)

def sph(p, c, r):
    return np.linalg.norm(p - np.asarray(c, np.float32), axis=1) - r

def cap(p, a, b, r, rb=None):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32)
    pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    rr = r if rb is None else r + (rb - r) * h
    return np.linalg.norm(pa - h[:, None] * ba, axis=1) - rr

def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)

def smax(a, b, k):
    return -smin(-a, -b, k)

def rot(yaw, pitch, roll):
    y, x, z = np.radians([yaw, pitch, roll])
    Ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    Rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return (Ry @ Rx @ Rz).astype(np.float32)


class Idol:
    def __init__(self, p):
        h = p["head"]
        self.hc = np.asarray(h["c"], np.float32); self.hs = float(h.get("s", 1.0))
        self.HR = rot(h["yaw"], h["pitch"], h.get("roll", 0))          # head local → world
        self.TR = rot(p.get("yaw", 0), 0, 0)
        self.tc = np.asarray([555, 900, 0], np.float32)
        self.shift = np.asarray(list(p.get("shift", [0, 0])) + [0], np.float32)
        rng = np.random.default_rng(p.get("seed", 3))
        # curls: points on the upper/back cranium (local frame), jittered sizes
        pts = []
        n = 560; g = np.pi * (3 - np.sqrt(5))
        for i in range(n):
            yv = 1 - 2 * (i + 0.5) / n; r = np.sqrt(1 - yv * yv); th = g * i
            v = np.array([np.cos(th) * r, yv, np.sin(th) * r])
            P = np.array([0, -38, -18]) + v * np.array([124, 140, 144])
            front = v[2] > 0.35 and P[1] > -95          # keep the face and brow clear
            if P[1] < 30 and not front and not (abs(v[0]) > 0.8 and P[1] > -20):
                pts.append((P * 1.02, 15 + 7 * rng.random()))
        self.curls = pts

    def head(self, q):                       # q in head-local px (unscaled), face toward +z, y down
        d = ell(q, (0, -38, -18), (118, 134, 140))
        d = smin(d, ell(q, (0, 8, 40), (90, 118, 86)), 30)                 # face mass
        d = smin(d, ell(q, (0, 92, 34), (84, 64, 84)), 34)                  # jaw
        d = smin(d, ell(q, (0, 146, 76), (44, 32, 34)), 24)                 # chin
        for s in (-1, 1):
            d = smin(d, ell(q, (s * 56, 36, 70), (34, 26, 28)), 18)         # cheekbones
            d = smin(d, ell(q, (s * 114, 24, -22), (11, 30, 20)), 10)       # ears
        d = smin(d, cap(q, (-58, -6, 102), (58, -6, 102), 16), 20)          # brow ridge
        for s in (-1, 1):
            d = smax(d, -ell(q, (s * 38, 12, 112), (26, 13, 10)), 8)        # sockets
            d = smin(d, sph(q, (s * 38, 14, 98), 20), 5)                    # blank eyes
        d = smin(d, cap(q, (0, -6, 112), (0, 66, 162), 11, 16), 16)         # nose bridge → tip
        d = smin(d, ell(q, (0, 74, 148), (24, 14, 16)), 8)                  # nostrils
        d = smin(d, ell(q, (0, 88, 104), (40, 38, 30)), 22)                 # muzzle
        d = smin(d, ell(q, (0, 103, 112), (30, 8, 10)), 8)                  # upper lip
        d = smin(d, ell(q, (0, 118, 108), (26, 9, 10)), 8)                 # lower lip
        d = smax(d, -ell(q, (0, 110, 120), (28, 1.6, 8)), 3)                # mouth line
        for P, r in self.curls:
            d = smin(d, sph(q, P, r), 6)
        return d

    def sdf(self, p):
        p = p - self.shift
        # torso (yawed about a vertical axis through the sternum)
        t = (p - self.tc) @ self.TR + self.tc
        d = ell(t, (552, 905, -70), (330, 300, 185))                        # ribcage
        for s, x in ((-1, 418), (1, 690)):
            d = smin(d, ell(t, (x, 858, 50), (176, 116, 98)), 30)           # pectorals
            d = smin(d, ell(t, (555 + s * 300, 920, -70), (118, 220, 140)), 50)   # lats
            d = smin(d, ell(t, (555 + s * 225, 1200, -40), (110, 200, 130)), 50)  # obliques
        d = smin(d, ell(t, (555, 1170, -30), (240, 280, 150)), 60)           # abdomen
        for y in (1035, 1135, 1235):
            for x in (488, 622):
                d = smin(d, ell(t, (x, y, 70), (60, 44, 34)), 30)            # abs
        d = smin(d, sph(t, (160, 820, -20), 122), 50)                        # deltoid L
        d = smin(d, sph(t, (955, 812, -20), 116), 50)                        # deltoid R
        d = smin(d, cap(t, (560, 650, -50), (270, 770, -40), 68), 40)        # trapezius
        d = smin(d, cap(t, (560, 650, -50), (850, 762, -40), 68), 40)
        d = smin(d, cap(t, (522, 724, 52), (300, 700, 14), 17), 22)          # clavicles
        d = smin(d, cap(t, (600, 724, 52), (830, 697, 14), 17), 22)
        d = smin(d, cap(t, (150, 850, -20), (120, 1380, -10), 100, 90), 40)   # arm L (down, out of frame)
        stump = cap(t, (955, 830, -26), (1090, 990, -14), 96)               # arm R, broken
        stump = smax(stump, (t @ np.asarray([0.74, 0.62, 0.26], np.float32)) - (0.74 * 1010 + 0.62 * 900 + 0.26 * -20), 6)
        d = smin(d, stump, 40)
        # neck
        d = smin(d, cap(p, (560, 712, -36), (606, 520, -10), 86), 50)
        d = smin(d, cap(p, (652, 520, 4), (574, 724, 46), 26), 20)           # sternocleidomastoid
        d = smin(d, cap(p, (548, 600, -6), (540, 724, 40), 22), 20)
        # head: only evaluated near it
        q = ((p - self.hc) @ self.HR) / self.hs
        near = np.linalg.norm(q, axis=1) < 260
        hd = np.linalg.norm(q, axis=1) - 230
        if near.any():
            hd = hd.copy(); hd[near] = self.head(q[near])
        d = smin(d, hd * self.hs, 30)
        return d


def build(p, ctx):
    res = float(p.get("res", 1.0))
    W, H = int(1080 * res), int(1350 * res)
    xs = (np.arange(W, dtype=np.float32) + 0.5) / res
    ys = (np.arange(H, dtype=np.float32) + 0.5) / res
    X, Y = np.meshgrid(xs, ys)
    idol = Idol(p)
    N = W * H
    ox = np.stack([X.ravel(), Y.ravel(), np.full(N, 520, np.float32)], 1)
    z = np.full(N, 520, np.float32); hit = np.zeros(N, bool); alive = np.ones(N, bool)
    eps = 0.6
    for it in range(140):
        idx = np.nonzero(alive)[0]
        if not len(idx):
            break
        pts = ox[idx].copy(); pts[:, 2] = z[idx]
        d = idol.sdf(pts)
        z[idx] -= d * 0.9
        h = d < eps
        hit[idx[h]] = True
        dead = h | (z[idx] < -420)
        alive[idx[dead]] = False
    print(f"  marched: {hit.sum()} hits")
    hi = np.nonzero(hit)[0]
    P = ox[hi].copy(); P[:, 2] = z[hi]
    e = 0.8
    nrm = np.zeros_like(P)
    for a in range(3):
        dv = np.zeros(3, np.float32); dv[a] = e
        nrm[:, a] = idol.sdf(P + dv) - idol.sdf(P - dv)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-6)
    L = np.asarray(p.get("key", [-0.55, -0.75, 0.45]), np.float32); L /= np.linalg.norm(L)
    Lr = np.asarray(p.get("rim", [0.85, -0.2, -0.5]), np.float32); Lr /= np.linalg.norm(Lr)
    # soft shadow toward the key
    sh = np.ones(len(P), np.float32); tt = np.full(len(P), 3.0, np.float32)
    base = P + nrm * 1.5
    for it in range(48):
        act = (tt < 700) & (sh > 0.02)
        if not act.any():
            break
        ia = np.nonzero(act)[0]
        d = idol.sdf(base[ia] + L * tt[ia, None])
        sh[ia] = np.minimum(sh[ia], np.clip(6 * d / tt[ia], 0, 1))
        tt[ia] += np.clip(d, 2, 40)
    sh = smooth(sh)
    # occlusion
    ao = np.zeros(len(P), np.float32)
    for k, s in enumerate((8, 18, 34, 60, 95)):
        ao += (s - idol.sdf(P + nrm * s)) / s * (0.5 ** k)
    ao = np.clip(1 - 0.9 * ao, 0, 1)
    diff = np.clip(nrm @ L, 0, 1)
    wrap = np.clip((nrm @ L + 0.35) / 1.35, 0, 1)
    sc = np.asarray(p["spot"]["c"], np.float32); sr = float(p["spot"]["r"])
    spot = np.exp(-(((P[:, 0] - sc[0]) ** 2 + (1.25 * (P[:, 1] - sc[1])) ** 2) / (2 * sr * sr)))
    rim = np.clip(nrm @ Lr, 0, 1) * (1 - np.clip(nrm[:, 2], 0, 1)) ** 1.2 * ao ** 2
    Hh = (nrm + np.asarray([0, 0, 1], np.float32) + L); Hh /= np.linalg.norm(Hh, axis=1, keepdims=True)
    spec = np.clip(nrm @ (L + np.asarray([0, 0, 1], np.float32)) / np.linalg.norm(L + np.asarray([0, 0, 1], np.float32)), 0, 1) ** 24
    light = (0.86 * diff * sh + 0.10 * wrap) * spot * (0.35 + 0.65 * ao) + 0.025 * ao
    def grid(v, fill=0.0):
        g = np.full(N, fill, np.float32); g[hi] = v; return g.reshape(H, W)
    Lg, Rg, Sg = grid(light), grid(rim * (0.5 + 0.5 * ao)), grid(spec * sh * spot)
    # march/shadow-ray misses leave isolated dark pits: a median pass over the light field removes them
    from PIL import ImageFilter
    Lg = np.asarray(Image.fromarray(Lg.astype(np.float32)).filter(ImageFilter.MedianFilter(7))) * (hit.reshape(H, W))
    Ag, Dg = grid(ao, 1.0), grid(P[:, 2], -420)
    Ng = np.zeros((N, 3), np.float32); Ng[hi] = nrm; Ng = Ng.reshape(H, W, 3)
    M = hit.reshape(H, W).astype(np.float32)
    np.savez_compressed(ctx.out(p["geo"]), light=Lg, rim=Rg, ao=Ag, depth=Dg, n=Ng, mask=M, shadow=grid(sh * spot), res=res)
    # tone: marble ramp + texture
    rng = np.random.default_rng(p.get("seed", 3))
    veins = fbm(rng, W, H, 260 * res, 5)
    vein = np.abs(np.sin((X * 0.9 + Y * 0.45) / 38 + veins * 9.0))
    vein = 1 - 0.0 * (1 - smooth(vein / 0.12))
    mott = 0.9 + 0.2 * fbm(rng, W, H, 90 * res, 4)
    t = np.clip(Lg * 1.22 * mott * vein, 0, 1.15)
    ramp = [hex_rgb(h) for h in p["ramp"]]
    stops = np.asarray([0.0, 0.10, 0.30, 0.62, 0.95])
    col = np.zeros((H, W, 3), np.float32)
    for i in range(4):
        a = np.clip((t - stops[i]) / (stops[i + 1] - stops[i]), 0, 1)[..., None]
        m = ((t >= stops[i]) & ((t < stops[i + 1]) | (i == 3)))[..., None]
        col = np.where(m, ramp[i] * (1 - a) + ramp[i + 1] * a, col)
    warm, cool = hex_rgb(p["warm"]), hex_rgb(p["cool"])
    wk = (smooth((t - 0.4) / 0.5) * 0.4)[..., None]
    col = col * (1 - wk) + warm * wk
    col += (Sg * 0.18)[..., None] * warm
    rk = np.clip(Rg * 2.2, 0, 0.85)[..., None]
    col = col * (1 - rk) + cool * rk
    rgba = np.dstack([np.clip(col, 0, 255), M * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, "RGBA").resize((ctx.W, ctx.H), Image.LANCZOS)
    from PIL import ImageFilter as _F
    r, g_, b, al = im.split(); im = Image.merge("RGBA", (r, g_, b, al.filter(_F.GaussianBlur(1.7))))
    im.save(ctx.out(p["out"]))
