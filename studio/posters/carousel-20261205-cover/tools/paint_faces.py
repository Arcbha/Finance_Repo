"""Drawn likenesses for carousel-20261205-cover (editor fix 2026-12-05, COVER-PLAYBOOK §7c).

Mukesh Ambani (the magician), Akash Ambani (tightrope walker, left) and Isha Ambani (swing, right) are painted from
scratch with tools/brush.py: new shapes, strokes and gradients in the skin, hair and shadow colours of the editor's own
painting. The reference photos in assets/ref/ were studied by eye for each person's features (face shape, brows, eyes,
nose, smile, hair, beard); no photo pixel is read, warped, traced or composited by this script.

usage: paint_faces.py <base.png 2628x2004> <out.png> [--debug <dir>]
"""
import sys
import numpy as np
import cv2
from PIL import Image
from brush import Canvas

# paint colours sampled from the editor's painting (skin, hair, lips) — picture colours, not design tokens
SKIN_HI = (246, 160, 102)
SKIN = (222, 128, 76)
SKIN_MID = (200, 108, 62)
SKIN_SH = (166, 80, 46)
SKIN_DEEP = (112, 48, 26)
BLUSH = (214, 104, 70)
HAIR = (34, 24, 22)
HAIR_HI = (84, 74, 72)
GREY = (150, 146, 142)
LINE = (58, 24, 14)
LIP = (150, 58, 42)
LIP_DARK = (82, 22, 12)
TEETH = (246, 232, 206)
EYE_W = (236, 214, 188)
SHADE_DEBUG = []
IRIS = (44, 24, 16)


def sky_fill(c, region, cols):
    """Replace a region with the painting's own sky: per row, interpolate the sky sampled at two clear columns."""
    a = c.img
    xl, xr = cols
    for y in range(c.h):
        if not region[y].any():
            continue
        L = np.median(a[y, xl - 6:xl + 6], axis=0)
        R = np.median(a[y, xr - 6:xr + 6], axis=0)
        t = (np.arange(c.w, dtype=np.float32) - xl) / (xr - xl)
        row = L[None] * (1 - t[:, None]) + R[None] * t[:, None]
        m = region[y][:, None]
        a[y] = a[y] * (1 - m) + row * m
    rng = np.random.default_rng(3)
    n = cv2.GaussianBlur(rng.standard_normal(a.shape[:2]).astype(np.float32), (0, 0), 1.2) * 2.2
    a += (n * region)[..., None]


def mukesh(base):
    """The magician. Crop 900..1750 × 400..1200 of the 2628×2004 art; coordinates below are crop-local."""
    X0, Y0, X1, Y1 = 900, 400, 1750, 1200
    crop = base[Y0:Y1, X0:X1].astype(np.float32)
    orig = crop.copy()
    c = Canvas(crop)

    # 1 · trim the bushy wig back to the painting's sky (Mukesh wears his hair short)
    r, g, b = crop[..., 0], crop[..., 1], crop[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    yy, xx = np.mgrid[0:c.h, 0:c.w]
    # sky model: a smooth quadratic fitted to the painting's clear sky in this crop, plus the art's fine grain
    sky = (g > r + 12) & (b > r + 12) & (lum > 95) & (b < r + 90)
    ys, xs = np.nonzero(sky)
    sel = np.random.default_rng(5).choice(len(ys), min(20000, len(ys)), replace=False)
    ys, xs = ys[sel].astype(np.float32) / c.h, xs[sel].astype(np.float32) / c.w
    A = np.stack([np.ones_like(xs), xs, ys, xs * xs, ys * ys, xs * ys], 1)
    Y_, X_ = yy.astype(np.float32) / c.h, xx.astype(np.float32) / c.w
    AA = np.stack([np.ones_like(X_), X_, Y_, X_ * X_, Y_ * Y_, X_ * Y_], -1)
    model = np.zeros_like(crop)
    for ch in range(3):
        coef, *_ = np.linalg.lstsq(A, crop[..., ch][sky][sel], rcond=None)
        model[..., ch] = AA @ coef
    rng = np.random.default_rng(3)
    model += cv2.GaussianBlur(rng.standard_normal(model.shape[:2]).astype(np.float32), (0, 0), 1.0)[..., None] * 1.6
    navy0 = (b > g + 18) & (b > r + 25)
    band = (yy > 120) & (yy < 500) & ((xx < 300) | (xx > 545))
    rim = (np.abs(crop - model).sum(2) > 36) & (xx < 140) | (np.abs(crop - model).sum(2) > 36) & (xx > 690)
    wig = (band & (~sky | rim) & ~navy0).astype(np.uint8)
    wig = cv2.morphologyEx(wig, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    wig = cv2.dilate(wig, np.ones((13, 13), np.uint8)).astype(np.float32) * band
    okm = (sky & (wig == 0)).astype(np.float32)
    res = (crop - model) * okm[..., None]
    num = cv2.GaussianBlur(res, (0, 0), 28)
    den = cv2.GaussianBlur(okm, (0, 0), 28)[..., None] + 1e-3
    model = model + num / den
    soft = cv2.GaussianBlur(wig, (0, 0), 1.5)[..., None]
    c.img = c.img * (1 - soft) + model * soft

    # 2 · brim line (kept from the painting, laid back on top at the end)
    brim_pts = [(60, 205), (160, 168), (250, 151), (340, 119), (430, 110), (520, 128), (610, 162), (690, 180), (790, 225)]
    bx = np.array([p[0] for p in brim_pts], np.float32)
    by = np.array([p[1] for p in brim_pts], np.float32)
    brim_y = np.interp(np.arange(c.w), bx, by)
    navy = ((b > g + 18) & (b > r + 25)).astype(np.float32)
    keep_brim = ((yy <= brim_y[None, :] + 3) & (navy > 0)).astype(np.float32)
    keep_brim = np.maximum(keep_brim, (yy <= brim_y[None, :] - 2).astype(np.float32) * (navy > 0))
    keep_brim = cv2.GaussianBlur(keep_brim, (0, 0), 1.0)

    # 3 · short hair under the brim: back-and-sides, black with grey at the temples, combed back
    for s in (-1, 1):
        cx = 420
        def P(x, y):
            return (cx + s * (x - cx), y)
        hair = c.poly([P(222, 170), P(266, 146), P(292, 150), P(282, 210), P(268, 262), P(254, 296), P(236, 330),
                       P(220, 336), P(212, 290), P(212, 220)], blur=1.4)
        c.lay(hair, HAIR)
        c.lay(c.poly([P(232, 220), P(256, 200), P(266, 226), P(254, 272), P(238, 292), P(226, 260)], blur=7), GREY, 0.35, clip=hair)
        for k in range(8):
            x0 = 222 + k * 8
            c.lay(c.stroke([P(x0 + 8, 164 + k * 2), P(x0, 230), P(x0 - 8, 300 - k * 4)], 2.2, 1.0, blur=0.7), HAIR_HI, 0.5, clip=hair)

    # 4 · ears (drawn before the face so the cheek overlaps their front edge)
    for s in (-1, 1):
        cx = 420
        def P(x, y):
            return (cx + s * (x - cx), y)
        ear = c.poly([P(256, 272), P(236, 262), P(222, 288), P(222, 336), P(232, 380), P(250, 398), P(264, 384)], blur=1.2)
        c.grad(ear, SKIN_MID, SKIN_SH, P(222, 300), P(262, 330))
        c.lay(c.stroke([P(240, 284), P(230, 316), P(236, 352), P(248, 376)], 6, 3, blur=1.5), SKIN_DEEP, 0.6)
        c.lay(c.stroke([P(234, 278), P(226, 304)], 3, blur=1.5), SKIN_HI, 0.5)
        c.lay(c.stroke([P(226, 290), P(222, 340), P(234, 384)], 2.2, blur=0.8), LINE, 0.5)

    # 5 · the face: broad, round, widest at the jowls, chin resting on the collar
    face_pts = [(280, 108), (266, 180), (254, 250), (246, 330), (242, 410), (252, 470), (284, 520), (346, 556), (420, 568),
                (494, 556), (556, 520), (588, 470), (598, 410), (594, 330), (586, 250), (574, 180), (562, 108)]
    face = c.poly(face_pts, blur=1.2)
    # volume: a height field (round head + cheek apples, jowls, nose, chin, brow ridge; dips for sockets and folds)
    # lit from the painting's upper-left key, mapped onto the painting's own skin ramp
    Yg, Xg = np.mgrid[0:c.h, 0:c.w].astype(np.float32)
    def G(x, y, rx, ry, k):
        return k * np.exp(-(((Xg - x) / rx) ** 2 + ((Yg - y) / ry) ** 2))
    H = cv2.GaussianBlur(face, (0, 0), 38) * 90
    H += G(330, 384, 52, 44, 26) + G(510, 384, 52, 44, 26)          # cheek apples
    H += G(300, 466, 46, 54, 18) + G(540, 466, 46, 54, 18)          # jowls
    H += G(418, 330, 18, 60, 22) + G(420, 378, 34, 24, 26)          # nose ridge + bulb
    H += G(418, 526, 52, 28, 16) + G(420, 552, 80, 14, 8)           # chin + soft second chin
    H += G(348, 252, 56, 14, 10) + G(492, 252, 56, 14, 10)          # brow ridge
    H -= G(348, 290, 40, 18, 14) + G(492, 290, 40, 18, 14)          # eye sockets
    H -= G(420, 506, 46, 10, 8)                                     # under the lower lip
    gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=5) / 32
    gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=5) / 32
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1)
    nx, ny = -gx * nz, -gy * nz
    L = np.array([-0.42, -0.5, 0.76], np.float32); L /= np.linalg.norm(L)
    sh = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    SHADE_DEBUG.append(sh)
    sh = (sh - 0.55) / 0.45
    ramp_t = np.array([-1.5, -0.6, -0.1, 0.25, 0.55, 0.9], np.float32)
    ramp_c = np.array([SKIN_DEEP, SKIN_SH, SKIN_MID, SKIN, SKIN_HI, (252, 190, 134)], np.float32)
    shade = np.stack([np.interp(sh, ramp_t, ramp_c[:, k]) for k in range(3)], -1)
    fm = face[..., None]
    c.img = c.img * (1 - fm) + shade * fm
    c.cover = np.maximum(c.cover, face)
    # brim shadow on the forehead and the crease of the second chin
    c.lay(c.poly([(250, 96), (590, 96), (590, 150), (420, 140), (250, 166)], blur=10), SKIN_SH, 0.85, clip=face)
    c.lay(c.stroke([(362, 546), (420, 557), (478, 546)], 3, blur=1.2), SKIN_DEEP, 0.6, clip=face)
    # face contour (the painting's inked edge)
    c.lay(c.stroke(face_pts[1:-1], 3.4, 3.4, blur=1.0, taper=0.06), LINE, 0.6)

    # 6 · arched heavy brows, deep-set eyes under a lid fold, smiling eyes narrowed by full cheeks
    for s, cx in ((-1, 350), (1, 490)):
        def E(x, y):
            return (cx + s * x, y)
        # lid-crease shadow under the brow (deep-set eyes)
        c.lay(c.stroke([E(-34, 272), E(-6, 264), E(24, 266), E(44, 278)], 12, blur=5), SKIN_SH, 0.75, clip=face)
        c.lay(c.stroke([E(-26, 270), E(0, 264), E(26, 268)], 2.6, blur=1.2), SKIN_DEEP, 0.7, clip=face)
        # eye opening: a smiling almond, lower lid lifted
        eye = c.poly([E(-30, 293), E(-16, 284), E(4, 281), E(24, 284), E(36, 292), E(22, 291), E(2, 291), E(-16, 293)], blur=0.7)
        c.lay(eye, (206, 176, 146), 0.9)
        c.lay(c.ellipse(cx + s * 3, 290, 10.5, 9, blur=0.7), IRIS, 1.0, clip=eye)
        c.lay(c.stroke([E(-28, 290), E(4, 284), E(34, 290)], 4, blur=1.5), (90, 50, 34), 0.6, clip=eye)  # lid shadow on the eyeball
        c.lay(c.ellipse(cx + s * 3 - 4, 287, 2.4, 2.0, blur=0.5), (250, 240, 228), 0.95, clip=eye)
        # lash line: strong, dropping at the outer corner
        c.lay(c.stroke([E(-36, 296), E(-18, 284), E(4, 279), E(26, 283), E(42, 296)], 5, 3.4, blur=0.7, taper=0.18), LINE, 0.95)
        # crow's feet (laughter)
        c.lay(c.stroke([E(40, 298), E(54, 300)], 2.0, blur=0.9), SKIN_DEEP, 0.6)
        c.lay(c.stroke([E(38, 306), E(52, 314)], 2.0, blur=0.9), SKIN_DEEP, 0.5)
        # lower lid, puffy bag and dark circle
        c.lay(c.stroke([E(-26, 295), E(0, 293), E(32, 292)], 2.4, blur=0.9), SKIN_DEEP, 0.7)
        c.lay(c.stroke([E(-22, 300), E(2, 299), E(30, 297)], 6, blur=2.5), SKIN_HI, 0.55, clip=face)
        c.lay(c.stroke([E(-22, 316), E(2, 324), E(32, 312)], 8, blur=5), SKIN_SH, 0.75, clip=face)
        c.lay(c.stroke([E(-18, 306), E(4, 311), E(28, 304)], 5, blur=2.5), SKIN_HI, 0.4, clip=face)
        # brows: thick, dark, arched, peaking two-thirds out and dropping to the temple
        c.lay(c.stroke([E(-40, 248), E(-16, 241), E(14, 237), E(40, 242), E(60, 256)], 16, 7, blur=1.0, taper=0.16), HAIR)
        for k in range(8):
            c.lay(c.stroke([E(-36 + k * 12, 258 - k * 2), E(-26 + k * 12, 246 - k * 1.5)], 1.8, blur=0.6, taper=0.4), HAIR_HI, 0.35)

    # 7 · long broad nose: lit bridge, rounded fleshy tip, wide nostril wings
    c.lay(c.stroke([(410, 270), (414, 330), (420, 380)], 18, 30, blur=7, taper=0.1), SKIN_HI, 0.6, clip=face)
    c.lay(c.stroke([(440, 276), (448, 340), (464, 384)], 10, 18, blur=6), SKIN_SH, 0.85, clip=face)
    c.lay(c.stroke([(396, 280), (392, 336), (382, 378)], 6, 10, blur=6), SKIN_SH, 0.4, clip=face)
    c.lay(c.ellipse(420, 390, 34, 26, blur=5), SKIN_HI, 0.7, clip=face)
    c.lay(c.ellipse(412, 382, 14, 9, blur=4), (254, 196, 144), 0.75, clip=face)
    for s in (-1, 1):
        c.lay(c.ellipse(420 + s * 44, 398, 17, 14, blur=4), SKIN, 0.75, clip=face)
        c.lay(c.stroke([(420 + s * 30, 376), (420 + s * 56, 392), (420 + s * 50, 412), (420 + s * 22, 414)], 5, 3, blur=1.2), SKIN_DEEP, 0.85)
        c.lay(c.ellipse(420 + s * 21, 409, 11, 5.5, ang=s * 18, blur=1.0), LINE, 0.9)
    c.lay(c.ellipse(420, 426, 38, 8, blur=5), SKIN_SH, 0.55, clip=face)

    # 8 · the broad warm smile: a full row of upper teeth, corners pulled up into round cheeks
    for s in (-1, 1):
        cx = 420
        def P(x, y):
            return (cx + s * (x - cx), y)
        # deep nasolabial folds from the nose wings round the mouth
        c.lay(c.stroke([P(370, 404), P(342, 436), P(326, 472), P(336, 500)], 13, 5, blur=5), SKIN_SH, 0.9, clip=face)
        c.lay(c.stroke([P(368, 406), P(343, 438), P(329, 472)], 3.6, 1.6, blur=1.0), SKIN_DEEP, 0.85)
        c.lay(c.stroke([P(360, 408), P(336, 440)], 7, blur=4), SKIN_HI, 0.4, clip=face)
        c.lay(c.ellipse(*P(304, 418), 38, 30, blur=14), BLUSH, 0.3, clip=face)
    mouth = c.poly([(336, 440), (380, 447), (420, 449), (460, 447), (504, 440), (488, 468), (456, 490), (420, 498), (384, 490), (352, 468)], blur=0.8)
    c.lay(mouth, LIP_DARK)
    teeth = c.poly([(350, 448), (386, 451), (420, 452), (454, 451), (490, 448), (474, 466), (420, 476), (366, 466)], blur=0.7)
    c.grad(teeth, (238, 222, 194), (200, 178, 150), (420, 452), (420, 474))
    for x in (384, 402, 420, 438, 456):
        c.lay(c.stroke([(x, 454), (x + (x - 420) * 0.05, 469)], 1.2, blur=0.6, taper=0.3), (176, 146, 116), 0.55)
    c.lay(c.stroke([(334, 440), (380, 444), (420, 447), (460, 444), (506, 440)], 6, blur=1.0, taper=0.22), LIP, 0.95)
    c.lay(c.stroke([(364, 484), (420, 503), (476, 484)], 10, blur=1.8, taper=0.35), LIP, 0.9)
    c.lay(c.stroke([(396, 498), (420, 502), (444, 498)], 3, blur=1.5, taper=0.4), (214, 128, 100), 0.75)
    c.lay(c.stroke([(374, 512), (420, 522), (466, 512)], 9, blur=5), SKIN_SH, 0.55, clip=face)
    for s in (-1, 1):
        c.lay(c.ellipse(420 + s * 86, 440, 5, 5, blur=1.5), LINE, 0.7)
        # cheeks bunching beside the smile
        c.lay(c.ellipse(420 + s * 112, 458, 30, 40, blur=12), SKIN_HI, 0.35 if s < 0 else 0.15, clip=face)
    # 9 · surface: a light painterly grain on our own paint only
    region = np.clip(c.cover, 0, 1)
    c.texture(region, seed=11, amp=0.012, streak=0.012, angle=-25)

    # 10 · brim back on top
    out = c.out()
    kb = keep_brim[..., None]
    out = out * (1 - kb) + orig * kb
    base[Y0:Y1, X0:X1] = out
    return base


def fit_sky(crop, valid):
    """Smooth quadratic sky fitted to the painting's own clear sky pixels in a crop, plus fine grain."""
    h, w = crop.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ys, xs = np.nonzero(valid)
    sel = np.random.default_rng(5).choice(len(ys), min(12000, len(ys)), replace=False)
    yv, xv = ys[sel].astype(np.float32) / h, xs[sel].astype(np.float32) / w
    A = np.stack([np.ones_like(xv), xv, yv, xv * xv, yv * yv, xv * yv], 1)
    Y_, X_ = yy / h, xx / w
    AA = np.stack([np.ones_like(X_), X_, Y_, X_ * X_, Y_ * Y_, X_ * Y_], -1)
    model = np.zeros_like(crop)
    for ch in range(3):
        coef, *_ = np.linalg.lstsq(A, crop[..., ch][ys[sel], xs[sel]], rcond=None)
        model[..., ch] = AA @ coef
    model += cv2.GaussianBlur(np.random.default_rng(9).standard_normal((h, w)).astype(np.float32), (0, 0), 1.0)[..., None] * 1.5
    return model


def is_sky(crop):
    r, g, b = crop[..., 0], crop[..., 1], crop[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    return (g > r + 12) & (b > r + 12) & (lum > 95) & (b < r + 90)


def shade_ramp(mask, H, L, ramp_t, ramp_c):
    gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3) / 8
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1)
    L = np.asarray(L, np.float32); L /= np.linalg.norm(L)
    sh = np.clip(-gx * nz * L[0] - gy * nz * L[1] + nz * L[2], 0, 1)
    sh = (sh - 0.55) / 0.45
    rc = np.asarray(ramp_c, np.float32)
    return np.stack([np.interp(sh, ramp_t, rc[:, k]) for k in range(3)], -1)


def akash(base):
    """Tightrope walker, left: head tipped back in three-quarter view, looking up-right at the falling confetti.
    Akash's marks: full short black beard joined to the moustache, round face, thick brows, dark hair swept up,
    a pleased half-smile. The painting's brown top hat stays. Crop 480..680 × 380..580 (coordinates crop-local)."""
    X0, Y0, X1, Y1 = 480, 380, 680, 580
    crop = base[Y0:Y1, X0:X1].astype(np.float32)
    c = Canvas(crop)
    yy, xx = np.mgrid[0:c.h, 0:c.w]
    sky = is_sky(crop)
    model = fit_sky(crop, sky & ((xx > 120) | (yy < 20)))
    # clear the old head back to sky (the hat crown and its brim curl at the top-left stay)
    clear = c.poly([(72, 50), (106, 46), (134, 52), (140, 96), (136, 128), (100, 134), (70, 132), (64, 96)], blur=1.0, smooth=False)
    clear = np.maximum(clear, c.poly([(44, 92), (72, 86), (78, 132), (40, 132)], blur=1.0, smooth=False))
    c.img = c.img * (1 - clear[..., None]) + model * clear[..., None]
    SK_HI, SK, SK_MID, SK_SH, SK_DEEP = (240, 180, 130), (220, 152, 104), (198, 128, 84), (158, 90, 56), (100, 50, 30)
    # neck behind the beard, down into the white collar
    c.lay(c.poly([(84, 116), (112, 118), (110, 136), (86, 136)], blur=1.0), SK_SH)
    # hair: dark, swept up under the hat, and the back of the head
    c.lay(c.poly([(66, 52), (100, 42), (126, 48), (130, 60), (116, 58), (96, 60), (80, 66), (76, 88), (72, 100), (64, 102), (58, 90), (60, 70)], blur=0.8), HAIR)
    head = [(74, 60), (70, 82), (72, 104), (82, 122), (98, 131), (114, 128), (125, 116), (130, 98), (129, 76), (122, 60), (100, 54)]
    face = c.poly(head, blur=0.8)
    Yg, Xg = np.mgrid[0:c.h, 0:c.w].astype(np.float32)
    H = cv2.GaussianBlur(face, (0, 0), 9) * 30
    H += 7 * np.exp(-(((Xg - 122) / 6) ** 2 + ((Yg - 88) / 9) ** 2))   # nose
    H += 5 * np.exp(-(((Xg - 110) / 9) ** 2 + ((Yg - 92) / 7) ** 2))   # cheek
    shade = shade_ramp(face, H, (-0.3, -0.55, 0.78), np.array([-1.4, -0.5, 0.0, 0.3, 0.6, 0.95], np.float32),
                       [SK_DEEP, SK_SH, SK_MID, SK, SK_HI, (252, 214, 172)])
    c.img = c.img * (1 - face[..., None]) + shade * face[..., None]
    c.cover = np.maximum(c.cover, face)
    # ear
    c.lay(c.ellipse(78, 88, 6.5, 10, ang=-10, blur=0.7), SK_MID)
    c.lay(c.stroke([(78, 81), (75, 90), (78, 96)], 2, blur=0.6), SK_DEEP, 0.7)
    # beard: full, short and dense along the jaw and chin, joined to the moustache
    beard = c.poly([(80, 86), (84, 104), (96, 114), (110, 116), (122, 110), (129, 100), (130, 110), (124, 124), (110, 132),
                    (94, 132), (82, 124), (74, 108), (74, 92)], blur=0.8)
    c.lay(beard, HAIR)
    c.lay(c.poly([(92, 118), (116, 118), (112, 128), (96, 128)], blur=2.5), HAIR_HI, 0.4)
    for k in range(6):
        c.lay(c.stroke([(82 + k * 7, 106 + k), (84 + k * 7, 124)], 1.2, blur=0.5, taper=0.4), HAIR_HI, 0.35)
    c.lay(c.stroke([(108, 101), (118, 99), (128, 101)], 4.4, blur=0.6, taper=0.3), HAIR)
    # half-smile showing through the beard
    c.lay(c.stroke([(110, 107), (119, 108), (127, 105)], 2.4, blur=0.5, taper=0.3), LIP, 0.95)
    c.lay(c.stroke([(112, 108.5), (119, 109.2), (125, 107)], 1.0, blur=0.4, taper=0.3), TEETH, 0.8)
    # nose (three-quarter, pointing right and up)
    c.lay(c.stroke([(118, 76), (124, 88), (127, 94)], 2.6, blur=0.7), SK_SH, 0.7)
    c.lay(c.ellipse(125, 94, 4.4, 3.4, blur=0.7), SK_HI, 0.8)
    c.lay(c.ellipse(121, 96, 2.0, 1.4, blur=0.5), LINE, 0.85)
    # eyes looking up-right; near eye bigger, far eye foreshortened; thick dark brows
    for (ex, ey, w) in ((104, 78, 6.5), (123, 76, 4.2)):
        c.lay(c.ellipse(ex, ey, w, 2.8, blur=0.5), EYE_W, 0.9)
        c.lay(c.ellipse(ex + w * 0.35, ey - 0.6, 2.4, 2.4, blur=0.4), IRIS)
        c.lay(c.stroke([(ex - w - 1, ey + 1), (ex, ey - 3.6), (ex + w + 1, ey - 0.6)], 2.2, blur=0.5, taper=0.2), LINE)
    c.lay(c.stroke([(95, 72), (104, 68), (112, 69)], 4.2, 3, blur=0.5, taper=0.2), HAIR)
    c.lay(c.stroke([(119, 69), (125, 67), (131, 70)], 3.6, 2.4, blur=0.5, taper=0.2), HAIR)
    c.lay(c.stroke(head[1:8], 1.6, blur=0.6, taper=0.1), LINE, 0.5)
    c.texture(np.clip(c.cover, 0, 1), seed=21, amp=0.015, streak=0.0)
    base[Y0:Y1, X0:X1] = c.out()
    return base


def isha(base):
    """Swing artist, right: an oval face with a warm closed-lip smile, defined arched brows, dark almond eyes and
    long dark-brown waves from a side part falling over both shoulders. Crop 1840..2040 × 300..520."""
    X0, Y0, X1, Y1 = 1840, 300, 2040, 520
    crop = base[Y0:Y1, X0:X1].astype(np.float32)
    c = Canvas(crop)
    yy, xx = np.mgrid[0:c.h, 0:c.w]
    sky = is_sky(crop)
    model = fit_sky(crop, sky & (yy < 140))
    # clear the old bob back to sky above the shoulders
    clear = c.poly([(40, 48), (100, 30), (156, 46), (162, 150), (40, 150)], blur=1.0, smooth=False) * (yy < 152)
    c.img = c.img * (1 - clear[..., None]) + model * clear[..., None]
    SK_HI, SK, SK_MID, SK_SH, SK_DEEP = (248, 204, 164), (236, 180, 134), (220, 156, 112), (180, 112, 78), (120, 66, 44)
    HAIR_B, HAIR_BH, HAIR_BD = (58, 34, 24), (126, 78, 48), (30, 18, 14)
    # long hair behind: from the crown down past the shoulders, onto the top
    back = c.poly([(64, 70), (78, 48), (102, 40), (128, 46), (144, 66), (148, 100), (154, 140), (160, 178), (150, 206),
                   (136, 204), (130, 160), (76, 160), (70, 204), (56, 206), (48, 176), (54, 136), (58, 100)], blur=1.0)
    c.lay(back, HAIR_BD)
    # neck
    c.lay(c.poly([(90, 128), (114, 128), (118, 162), (88, 162)], blur=1.0), SK_SH)
    c.lay(c.poly([(92, 150), (116, 150), (118, 162), (90, 162)], blur=3), SK_MID, 0.6)
    head = [(76, 82), (76, 104), (82, 124), (94, 138), (104, 142), (116, 137), (126, 122), (130, 102), (128, 80), (116, 64), (90, 64)]
    face = c.poly(head, blur=0.8)
    Yg, Xg = np.mgrid[0:c.h, 0:c.w].astype(np.float32)
    H = cv2.GaussianBlur(face, (0, 0), 9) * 30
    H += 5 * np.exp(-(((Xg - 104) / 5) ** 2 + ((Yg - 106) / 12) ** 2))
    shade = shade_ramp(face, H, (-0.35, -0.5, 0.79), np.array([-1.4, -0.5, 0.0, 0.3, 0.6, 0.95], np.float32),
                       [SK_DEEP, SK_SH, SK_MID, SK, SK_HI, (254, 222, 186)])
    c.img = c.img * (1 - face[..., None]) + shade * face[..., None]
    c.cover = np.maximum(c.cover, face)
    # brows: defined, gently arched
    for s in (-1, 1):
        c.lay(c.stroke([(103 + s * 6, 90), (103 + s * 13, 86), (103 + s * 21, 88)], 3, 1.8, blur=0.5, taper=0.25), HAIR_BD)
    # eyes: dark almonds, lined, smiling
    for s in (-1, 1):
        ex = 103 + s * 13
        c.lay(c.poly([(ex - 7, 97), (ex, 93.4), (ex + 7, 96.6), (ex, 98.6)], blur=0.4), EYE_W, 0.9)
        c.lay(c.ellipse(ex, 96, 2.8, 2.8, blur=0.4), IRIS)
        c.lay(c.stroke([(ex - 8, 97.5), (ex, 92.6), (ex + 8, 96.5)], 2.2, blur=0.5, taper=0.2), LINE)
        c.lay(c.stroke([(ex - 5, 100), (ex + 5, 99.6)], 1.2, blur=0.6), SK_SH, 0.6)
    # nose: slim
    c.lay(c.stroke([(106, 100), (107, 110), (105, 115)], 2.0, blur=0.7), SK_SH, 0.5)
    c.lay(c.ellipse(103, 116, 4, 2.2, blur=0.6), SK_SH, 0.55)
    c.lay(c.ellipse(105, 113, 2.4, 1.8, blur=0.6), SK_HI, 0.6)
    # warm closed-lip smile
    c.lay(c.poly([(93, 123), (103, 121.5), (113, 123), (110, 128), (96, 128)], blur=0.6), (178, 76, 64))
    c.lay(c.stroke([(92, 122.6), (98, 124.4), (103, 124.8), (108, 124.4), (114, 122.6)], 1.4, blur=0.4, taper=0.2), LIP_DARK, 0.9)
    c.lay(c.stroke([(98, 126), (108, 126)], 1.2, blur=0.6), (226, 140, 120), 0.6)
    c.lay(c.ellipse(89, 113, 6, 4, blur=3), BLUSH, 0.3, clip=face)
    c.lay(c.ellipse(118, 113, 6, 4, blur=3), BLUSH, 0.25, clip=face)
    # front hair: side part on her right, a sweep across the forehead, waves framing the face and over the shoulders
    c.lay(c.poly([(74, 96), (70, 70), (84, 50), (110, 42), (136, 52), (146, 76), (142, 110), (134, 84), (122, 66), (96, 70),
                  (84, 84), (80, 100)], blur=0.8), HAIR_B)
    for s, x0 in ((-1, 72), (1, 134)):
        c.lay(c.stroke([(x0, 84), (x0 + s * 6, 112), (x0 - s * 2, 136), (x0 + s * 6, 160), (x0 + s * 2, 190)], 13, 8, blur=0.9, taper=0.12), HAIR_B)
        c.lay(c.stroke([(x0 - s * 2, 88), (x0 + s * 4, 114), (x0 - s * 4, 138), (x0 + s * 4, 162), (x0, 186)], 2.6, 1.4, blur=0.8), HAIR_BH, 0.75)
    c.lay(c.stroke([(88, 56), (112, 48), (134, 58)], 3, blur=1.2), HAIR_BH, 0.7)
    c.lay(c.stroke([(96, 70), (118, 64), (132, 76)], 2, blur=1.0), HAIR_BH, 0.5)
    c.lay(c.stroke(head[0:9], 1.3, blur=0.6, taper=0.1), LINE, 0.4)
    c.texture(np.clip(c.cover, 0, 1), seed=31, amp=0.015, streak=0.0)
    base[Y0:Y1, X0:X1] = c.out()
    return base


def main():
    src, dst = sys.argv[1], sys.argv[2]
    base = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    base = mukesh(base)
    base = akash(base)
    base = isha(base)
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(dst)
    if "--debug" in sys.argv:
        d = sys.argv[sys.argv.index("--debug") + 1]
        im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
        im.crop((900, 400, 1750, 1200)).save(f"{d}/d-muk.jpg", quality=92)
        im.crop((480, 380, 680, 580)).resize((600, 600), Image.LANCZOS).save(f"{d}/d-ak.jpg", quality=92)
        im.crop((1840, 300, 2040, 520)).resize((600, 660), Image.LANCZOS).save(f"{d}/d-is.jpg", quality=92)
    print("ok", dst)


if __name__ == "__main__":
    main()
