"""Mukesh Ambani likeness, v3 (editor fix 2026-12-05, second pass, COVER-PLAYBOOK §7c).

Why v3: v2 hid his strongest mark — the thick, side-parted, swept-back black hair — under the top hat and drew a generic
balloon face. v3 tips the painting's own hat back (the same hat pixels, moved up) so the hair shows under the brim, and
redraws the head in new marks to the proportions measured by eye from a frontal reference photo (off canvas):
face as wide as it is long (hairline→chin ≈ cheek width), eyes on 0.36 of that length and 0.44 of the width apart,
low thick near-straight brows, small smiling eyes with puffy lower lids, a long broad nose with a round tip, a wide
smile with the upper row of teeth, deep nasolabial folds, full jowls and a soft double chin on the collar,
greying at the temples. No photo pixel is read, traced, warped or composited: every mark is a new shape or stroke
(tools/brush.py) in skin, hair and lip colours sampled from the editor's painting, lit from its upper-left key.

usage: paint_mukesh_v3.py <base.png 2628x2004, labelled jars, no faces painted> <out.png> [--debug <dir>]
Akash and Isha come from paint_faces.akash / paint_faces.isha (v2), applied after.
"""
import sys
import numpy as np
import cv2
from PIL import Image
from brush import Canvas
import paint_faces as pf

# skin ramp sampled from the editor's original magician face (percentiles 3…98 of its skin) — picture colours
SK_DEEP = (104, 48, 28)
SK_SH = (154, 78, 46)
SK_MID = (190, 104, 64)
SK = (212, 124, 82)
SK_HI = (234, 152, 104)
SK_TOP = (248, 184, 136)
HAIR = (26, 20, 20)
HAIR_MID = (52, 40, 38)
HAIR_HI = (104, 92, 92)
GREY = (160, 154, 150)
LINE = (62, 24, 12)
LIP = (150, 62, 44)
LIP_HI = (200, 112, 86)
MOUTH = (70, 18, 10)
TEETH = (246, 232, 204)
TEETH_SH = (196, 168, 140)
EYE_W = (226, 200, 172)
IRIS = (40, 22, 16)

CX = 425  # face centre, crop-local


def M(p):
    """mirror a left-half point to the right half"""
    return (2 * CX - p[0], p[1])


def sym(left):
    """closed outline from a left half (top→bottom), mirrored back up the right side"""
    return list(left) + [M(p) for p in reversed(left)]


def mukesh(base):
    X0, Y0, X1, Y1 = 900, 0, 1750, 1200
    crop = base[Y0:Y1, X0:X1].astype(np.float32)
    orig = crop.copy()
    c = Canvas(crop)
    h, w = c.h, c.w
    yy, xx = np.mgrid[0:h, 0:w]
    r, g, b = crop[..., 0], crop[..., 1], crop[..., 2]

    # 1 · the painting's hat, lifted: mask by its navy (b well above g and r), filled, then moved up 76 px
    sky0 = (g - r > 35) & (np.abs(b - g) < 16)
    hat = ((b > r + 10) & ~sky0 & (yy > 180) & (yy < 640) & (xx > 80) & (xx < 800)).astype(np.uint8)
    hat[(xx > 700) & (yy > 556)] = 0   # the brim's tip was tangled with the wig's curls: cut at the brim line
    hat = cv2.morphologyEx(hat, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cnts, _ = cv2.findContours(hat, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    big = max(cnts, key=cv2.contourArea)
    hat = np.zeros_like(hat)
    cv2.drawContours(hat, [big], -1, 1, -1)
    hatf = cv2.GaussianBlur(hat.astype(np.float32), (0, 0), 0.8)
    LIFT = 76
    Mt = np.float32([[1, 0, 0], [0, 1, -LIFT]])
    hat_px = cv2.warpAffine(orig, Mt, (w, h), borderMode=cv2.BORDER_REPLICATE)
    hat_m = cv2.warpAffine(hatf, Mt, (w, h))

    # 2 · clear the old head (hat, wig, face, goatee, neck) back to the painting's sky
    sky = pf.is_sky(crop)
    model = pf.fit_sky(crop, sky & (yy > 170) & (yy < 980))
    head_zone = (yy > 175) & (yy < 952) & (xx > 50) & (xx < 800)
    coat = (yy > 930) & ~sky
    clear = (head_zone & ~sky & ~coat).astype(np.uint8)
    # keep the rope and the performers' props at the frame's sides
    clear[:, :70] = 0
    clear[:, 790:] = 0
    clear = cv2.dilate(clear, np.ones((17, 17), np.uint8)).astype(np.float32) * head_zone
    okm = (sky & (clear == 0)).astype(np.float32)
    res = (crop - model) * okm[..., None]
    model = model + cv2.GaussianBlur(res, (0, 0), 24) / (cv2.GaussianBlur(okm, (0, 0), 24)[..., None] + 1e-3)
    soft = cv2.GaussianBlur(clear, (0, 0), 1.2)[..., None]
    c.img = c.img * (1 - soft) + model * soft
    # the bow tie and collar stay exactly as painted
    collar = ((yy > 936) & ~sky & ~(r > g + 30)).astype(np.uint8)
    collar = cv2.GaussianBlur(cv2.erode(collar, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)

    Yg, Xg = yy.astype(np.float32), xx.astype(np.float32)

    def G(x, y, rx, ry, k):
        return k * np.exp(-(((Xg - x) / rx) ** 2 + ((Yg - y) / ry) ** 2))

    def G2(x, y, rx, ry, k):  # symmetric pair
        return G(x, y, rx, ry, k) + G(2 * CX - x, y, rx, ry, k)

    def mir(pts):
        return [M(p) for p in pts]

    # 3 · neck under the jaw, down into the collar (in the face's shadow)
    neck = c.poly([(318, 850), (532, 850), (540, 956), (CX, 984), (310, 956)], blur=1.2)
    c.grad(neck, SK_SH, SK_DEEP, (330, 880), (520, 960))

    # 4 · hair, back mass: close at the sides over the ears, the volume on top
    hair_back = c.poly([(CX, 436), (340, 446), (300, 480), (276, 536), (266, 610), (264, 676), (270, 716), (284, 712),
                        (288, 660), (562, 660), (566, 712), (590, 722), (604, 680), (616, 610), (614, 540), (584, 480),
                        (510, 442)], blur=1.2)
    c.lay(hair_back, HAIR)

    # 5 · ears
    for s in (-1, 1):
        def P(x, y):
            return M((x, y)) if s > 0 else (x, y)
        ear = c.poly([P(272, 708), P(248, 702), P(236, 728), P(238, 774), P(248, 810), P(264, 824), P(278, 810)], blur=1.0)
        c.grad(ear, SK_MID if s < 0 else SK_SH, SK_SH if s < 0 else SK_DEEP, P(238, 740), P(274, 780))
        c.lay(c.stroke([P(256, 718), P(246, 750), P(250, 786), P(260, 806)], 6, 3, blur=1.4), SK_DEEP, 0.6)
        c.lay(c.stroke([P(244, 714), P(238, 742)], 3, blur=1.3), SK_HI, 0.45 if s < 0 else 0.2)

    # 6 · the face, caricatured: narrower temples, widest at the full jowls, a broad round chin over the collar
    face_left = [(CX, 556), (326, 562), (290, 586), (276, 640), (272, 700), (268, 762), (264, 822), (270, 874), (292, 916),
                 (334, 946), (384, 962)]
    face_pts = face_left + [(CX, 966)] + mir(reversed(face_left))[:-1]
    face = c.poly(face_pts, blur=1.0)
    H = cv2.GaussianBlur(face, (0, 0), 34) * 84
    H += G(CX, 610, 120, 40, 12)                                    # forehead dome
    H += G2(322, 688, 34, 12, 11)                                   # brow ridge
    H -= G2(352, 724, 40, 18, 16)                                   # eye sockets
    H += G2(334, 796, 54, 40, 30)                                   # cheek apples pushed up by the smile
    H += G2(296, 884, 46, 58, 22)                                   # full jowls
    H += G(CX, 744, 15, 52, 18) + G(CX, 804, 32, 24, 30)            # long nose ridge + round tip
    H += G2(375, 816, 20, 15, 14)                                   # nostril wings
    H -= G2(358, 858, 12, 44, 15)                                   # nasolabial grooves
    H += G(CX, 922, 48, 22, 14) + G(CX, 956, 100, 12, 8)            # chin + soft second chin
    H -= G(CX, 904, 40, 8, 7)                                       # under the lower lip
    gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=5) / 32
    gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=5) / 32
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1)
    L = np.array([-0.5, -0.5, 0.71], np.float32); L /= np.linalg.norm(L)
    sh = np.clip(-gx * nz * L[0] - gy * nz * L[1] + nz * L[2], 0, 1)
    sh = (sh - 0.55) / 0.40
    sh = sh + (CX - Xg) / 700.0                                     # the warm key falls off left → right
    ramp_t = np.array([-1.3, -0.5, -0.1, 0.22, 0.52, 0.9], np.float32)
    ramp_c = np.array([SK_DEEP, SK_SH, SK_MID, SK, SK_HI, SK_TOP], np.float32)
    shade = np.stack([np.interp(sh, ramp_t, ramp_c[:, k]) for k in range(3)], -1)
    c.img = c.img * (1 - face[..., None]) + shade * face[..., None]
    c.cover = np.maximum(c.cover, face)
    # form shadow down the far side, under the cheekbone and round the jaw
    c.lay(c.poly(mir([(272, 640), (268, 720), (266, 800), (272, 866), (296, 912), (340, 944), (392, 960), (380, 930), (332, 896),
                      (306, 820), (300, 720), (296, 650)]), blur=16), SK_SH, 0.7, clip=face)
    c.lay(c.poly([(276, 680), (272, 760), (284, 850), (300, 846), (292, 760), (292, 690)], blur=12), SK_SH, 0.35, clip=face)
    # the clean-shaven beard shadow on the jaw, chin and upper lip (a cool, darker skin)
    jaw = c.poly([(270, 840), (300, 900), (350, 940), (CX, 958), (500, 940), (550, 900), (580, 840), (548, 880), (500, 918),
                  (CX, 930), (350, 918), (302, 880)], blur=14)
    c.lay(jaw, (120, 74, 60), 0.28, clip=face)
    c.lay(c.stroke([(326, 950), (CX, 966), (524, 950)], 9, blur=6), SK_DEEP, 0.55, clip=face)

    # 7 · brows: thick, low, near-straight and long, outer ends turning down
    for s in (-1, 1):
        def E(x, y):
            return (CX + s * x, y)
        c.lay(c.stroke([E(14, 696), E(40, 686), E(76, 682), E(108, 685), E(134, 696), E(146, 708)], 19, 7, blur=1.6, taper=0.1),
              HAIR, 0.95)
        for k in range(18):
            x0 = 18 + k * 7
            c.lay(c.stroke([E(x0, 698 - k * 0.2), E(x0 + 11, 684 + k * 0.5)], 1.5, blur=0.5, taper=0.4), HAIR_HI, 0.3)
        # the heavy upper lid fold close under the brow
        c.lay(c.stroke([E(46, 708), E(74, 703), E(102, 705), E(124, 714)], 10, blur=4), SK_SH, 0.75, clip=face)
        c.lay(c.stroke([E(50, 710), E(76, 705), E(104, 708)], 2.4, blur=1.0), SK_DEEP, 0.7, clip=face)

    # 8 · eyes: smiling crescents under heavy lids, dark bags beneath
    for s in (-1, 1):
        ex = CX + s * 76
        def E(x, y):
            return (ex + s * x, y)
        eye = c.poly([E(-24, 729), E(-10, 718), E(6, 715), E(20, 718), E(28, 727), E(14, 729), E(-2, 731), E(-14, 731)],
                     blur=0.6)
        c.lay(eye, EYE_W, 0.8)
        c.lay(c.ellipse(ex - s * 2, 724, 10, 10, blur=0.6), IRIS, 1.0, clip=eye)
        c.lay(c.stroke([E(-24, 723), E(2, 719), E(28, 723)], 5, blur=1.3), (70, 36, 24), 0.7, clip=eye)
        c.lay(c.ellipse(ex - s * 2 - 3, 723, 2.0, 1.6, blur=0.4), (250, 242, 230), 0.9)
        c.lay(c.stroke([E(-30, 731), E(-14, 718), E(4, 713), E(22, 716), E(34, 729)], 6.5, 3.6, blur=0.6, taper=0.16), LINE, 0.95)
        c.lay(c.stroke([E(-20, 717), E(4, 712), E(26, 715)], 7, blur=2.5), SK_MID, 0.6, clip=face)
        # the lifted lower lid, the puffy bag, its dark crescent
        c.lay(c.stroke([E(-22, 732), E(4, 733), E(28, 728)], 2.4, blur=0.8), SK_DEEP, 0.75)
        c.lay(c.stroke([E(-18, 737), E(4, 740), E(28, 735)], 7, blur=2.6), SK_HI, 0.45, clip=face)
        c.lay(c.stroke([E(-22, 752), E(4, 760), E(34, 750)], 10, blur=4.5), SK_DEEP, 0.55, clip=face)
        c.lay(c.stroke([E(30, 734), E(44, 738)], 1.8, blur=0.8), SK_DEEP, 0.55)
        c.lay(c.stroke([E(28, 744), E(42, 752)], 1.8, blur=0.8), SK_DEEP, 0.45)

    # 9 · long broad nose: lit bridge, round fleshy tip, wide wings, shadow on the right
    c.lay(c.stroke([(CX - 6, 712), (CX - 6, 760), (CX - 4, 796)], 12, 22, blur=6, taper=0.1), SK_HI, 0.5, clip=face)
    c.lay(c.stroke([(CX + 18, 716), (CX + 24, 768), (CX + 36, 804)], 9, 16, blur=6), SK_SH, 0.85, clip=face)
    c.lay(c.ellipse(CX, 806, 31, 25, blur=5), SK_HI, 0.55, clip=face)
    c.lay(c.ellipse(CX - 9, 798, 12, 9, blur=3.5), SK_TOP, 0.7, clip=face)
    c.lay(c.stroke([(CX + 26, 792), (CX + 28, 814), (CX + 16, 828)], 6, blur=3), SK_SH, 0.6, clip=face)
    for s in (-1, 1):
        c.lay(c.ellipse(CX + s * 44, 816, 18, 15, blur=4), SK if s < 0 else SK_MID, 0.8, clip=face)
        c.lay(c.stroke([(CX + s * 28, 796), (CX + s * 56, 808), (CX + s * 56, 826), (CX + s * 26, 832)], 5, 3.4, blur=1.1),
              SK_DEEP, 0.85)
        c.lay(c.ellipse(CX + s * 18, 825, 11, 5.6, ang=s * 16, blur=0.9), LINE, 0.92)
    c.lay(c.ellipse(CX + 6, 838, 32, 7, blur=4), SK_SH, 0.6, clip=face)
    c.lay(c.poly([(CX - 56, 846), (CX, 838), (CX + 56, 846), (CX + 44, 860), (CX - 44, 860)], blur=7), (120, 74, 60), 0.35,
          clip=face)
    c.lay(c.stroke([(CX - 6, 836), (CX - 7, 856)], 3, blur=2), SK_HI, 0.3, clip=face)

    # 10 · the wide grin: thin upper lip, a full row of upper teeth, fuller lower lip, corners deep in the cheeks
    for s in (-1, 1):
        def P(x, y):
            return M((x, y)) if s > 0 else (x, y)
        c.lay(c.stroke([P(372, 822), P(346, 850), P(332, 884), P(340, 920)], 15, 6, blur=5), SK_SH, 0.9, clip=face)
        c.lay(c.stroke([P(370, 824), P(346, 850), P(334, 882)], 3.6, 1.6, blur=1.0), SK_DEEP, 0.9)
        c.lay(c.stroke([P(362, 826), P(340, 852)], 7, blur=4), SK_HI, 0.35 if s < 0 else 0.12, clip=face)
        c.lay(c.ellipse(*P(310, 834), 38, 28, blur=14), (204, 98, 66), 0.22, clip=face)
    mouth = c.poly([(346, 862), (388, 866), (CX, 867), (462, 866), (504, 862), (488, 886), (458, 902), (CX, 908), (392, 902),
                    (362, 886)], blur=0.7)
    c.lay(mouth, MOUTH)
    teeth = c.poly([(358, 866), (392, 869), (CX, 870), (458, 869), (492, 866), (476, 883), (CX, 892), (374, 883)], blur=0.6)
    c.grad(teeth, TEETH, TEETH_SH, (CX - 20, 869), (CX + 40, 890))
    for x in (388, 406, CX, 444, 462):
        c.lay(c.stroke([(x, 871), (x + (x - CX) * 0.06, 885)], 1.1, blur=0.6, taper=0.3), (170, 140, 112), 0.5)
    c.lay(c.stroke([(344, 861), (388, 863), (CX, 864), (462, 863), (506, 861)], 5, blur=0.9, taper=0.2), LIP, 0.95)
    c.lay(c.stroke([(370, 894), (CX, 911), (480, 894)], 11, blur=1.6, taper=0.35), LIP, 0.92)
    c.lay(c.stroke([(400, 907), (CX - 4, 911), (446, 907)], 3.2, blur=1.6, taper=0.4), LIP_HI, 0.7)
    for s in (-1, 1):
        c.lay(c.ellipse(CX + s * 80, 861, 4.5, 4.5, blur=1.4), LINE, 0.7)
    c.lay(c.stroke([(386, 926), (CX, 934), (464, 926)], 8, blur=5), SK_SH, 0.5, clip=face)

    # 11 · face contour: the painting's soft inked edge
    c.lay(c.stroke(face_pts[2:-2], 2.6, 2.6, blur=1.2, taper=0.05), LINE, 0.32)

    # 12 · front hair: side part on his right (viewer's left), the forelock swept across and lifted,
    #      sides close over the ears, greying at the temples; it rises into the lifted hat
    front = c.poly([(268, 708), (266, 660), (270, 610), (282, 556), (300, 506), (340, 470), (400, 448), (470, 444), (540, 458),
                    (592, 494), (620, 548), (622, 610), (606, 664), (598, 708), (588, 668), (582, 636), (568, 612), (548, 606),
                    (516, 616), (484, 604), (446, 594), (396, 588), (350, 588), (318, 582), (300, 590), (288, 616), (280, 668)],
                   blur=1.0)
    c.lay(front, HAIR)
    # the forelock: one big wave from the part, crest lit from the upper left, rolling over to his left
    c.lay(c.poly([(330, 570), (344, 520), (400, 486), (480, 480), (560, 506), (604, 556), (606, 600), (570, 574), (500, 548),
                  (420, 546), (360, 572)], blur=10), HAIR_MID, 1.0, clip=front)
    c.lay(c.poly([(350, 548), (390, 512), (460, 498), (536, 512), (580, 544), (520, 532), (450, 528), (394, 540)], blur=6),
          HAIR_HI, 0.62, clip=front)
    for k in range(7):
        t = k / 6
        y0 = 500 + k * 14
        c.lay(c.stroke([(334 + 6 * t, y0 + 74 - 40 * t), (360, y0 + 4), (440, y0 - 12), (530, y0 + 2), (600, y0 + 58)],
                       3.4, 1.4, blur=1.0, taper=0.3), HAIR_HI, 0.34, clip=front)
    c.lay(c.stroke([(326, 590), (334, 536), (354, 482)], 3.4, 1.4, blur=0.9, taper=0.3), (10, 8, 8), 0.9, clip=front)
    # the forelock rolling over the hairline, lower on his left (viewer's right)
    c.lay(c.stroke([(344, 592), (400, 592), (452, 598), (500, 612), (548, 628), (582, 650)], 6, 2.6, blur=1.6, taper=0.2),
          HAIR_MID, 0.85, clip=front)
    for s in (-1, 1):
        def P(x, y):
            return M((x, y)) if s > 0 else (x, y)
        c.lay(c.poly([P(268, 700), P(268, 650), P(276, 616), P(284, 630), P(282, 670), P(276, 704)], blur=5), GREY, 0.3,
              clip=front)
        for k in range(5):
            c.lay(c.stroke([P(270 + k * 2.5, 702), P(272 + k * 2.5, 660), P(280 + k * 2.5, 622)], 1.3, blur=0.6, taper=0.4), GREY, 0.45,
                  clip=front)
    c.lay(c.stroke([(292, 622), (344, 606), (CX, 602), (500, 616), (570, 640)], 18, blur=8), SK_SH, 0.6, clip=face)

    # 12 · painterly grain on our paint only
    c.texture(np.clip(c.cover, 0, 1), seed=13, amp=0.012, streak=0.014, angle=-25)
    out = c.out()

    # 13 · the lifted hat back on top, with its shadow on the hair; bow tie and collar exactly as painted
    shadow = cv2.GaussianBlur(cv2.warpAffine(hatf, np.float32([[1, 0, 4], [0, 1, -LIFT + 16]]), (w, h)), (0, 0), 9)
    on_head = cv2.GaussianBlur(np.maximum(front, hair_back), (0, 0), 2)
    out = out * (1 - 0.45 * (shadow * (1 - hat_m) * on_head)[..., None])
    out = out * (1 - hat_m[..., None]) + hat_px * hat_m[..., None]
    collar = collar * (1 - face)
    out = out * (1 - collar[..., None]) + orig * collar[..., None]
    base[Y0:Y1, X0:X1] = out
    return base


def main():
    src, dst = sys.argv[1], sys.argv[2]
    base = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    base = mukesh(base)
    base = pf.akash(base)
    base = pf.isha(base)
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    im.save(dst)
    if "--debug" in sys.argv:
        d = sys.argv[sys.argv.index("--debug") + 1]
        im.crop((1050, 300, 1650, 1050)).save(f"{d}/v3-muk.jpg", quality=92)
        im.crop((900, 0, 1750, 1200)).resize((425, 600), Image.LANCZOS).save(f"{d}/v3-head-small.jpg", quality=92)
        im.resize((876, 668), Image.LANCZOS).save(f"{d}/v3-full.jpg", quality=90)
    print("ok", dst)


if __name__ == "__main__":
    main()
