"""Replace the two jar labels in the editor's magician painting with the story's own labels (the old brand label is covered
completely — no brand carried over). The label keeps the art's own label grammar (a deep band over a golden band, cream
lettering), set in Fraunces, wrapped round the jar (cylinder compression + arc), shaded by the jar's own light and kept
behind the gloved fingers. Deterministic.

usage: jar_labels.py <in.png> <out.png>
"""
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

FONT = "engine/runtime/fonts/Fraunces.ttf"
BAND = (31, 45, 104)      # sampled from the art's own label band (deep blue) — picture colour
GOLD = (236, 184, 50)     # sampled from the art's own golden band — picture colour
CREAM = (250, 240, 214)
INK = (24, 32, 74)

JARS = [  # x0, y0, x1, y1 (x8 px), tilt deg, band split y (fraction), small line, big line
    {"box": (58, 616, 248, 792), "tilt": 1.7, "split": 0.40, "small": "tested in", "big": "RELIANCE"},
    {"box": (1496, 620, 1690, 796), "tilt": 3.4, "split": 0.40, "small": "bound for", "big": "US · EUROPE"},
]


def font(size, wght, opsz=None):
    f = ImageFont.truetype(FONT, size)
    try:
        axes = f.get_variation_axes()
        vals = []
        for a in axes:
            n = a.get("name", b"").decode() if isinstance(a.get("name"), bytes) else str(a.get("name"))
            if "eight" in n or n.lower().startswith("wght"):
                vals.append(wght)
            elif "ptical" in n or n.lower().startswith("opsz"):
                vals.append(opsz or a["maximum"])
            elif "oft" in n.lower():
                vals.append(50)
            else:
                vals.append(a.get("default", a["minimum"]))
        f.set_variation_by_axes(vals)
    except Exception:
        pass
    return f


def fit(draw, text, wmax, size, wght, track=0.0):
    while size > 8:
        f = font(size, wght)
        w = sum(draw.textlength(ch, font=f) for ch in text) + track * size * (len(text) - 1)
        if w <= wmax:
            return f, w
        size -= 1
    return font(8, wght), wmax


def draw_tracked(draw, xy, text, f, fill, track, size):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + track * size


def label(W, H, j, S=4):
    """flat label at S× for clean type, returned at W×H"""
    w, h = W * S, H * S
    im = Image.new("RGB", (w, h), GOLD)
    d = ImageDraw.Draw(im)
    sy = int(h * j["split"])
    d.rectangle([0, 0, w, sy], fill=BAND)
    d.rectangle([0, sy, w, sy + 3 * S], fill=CREAM)
    pad = int(w * 0.13)
    f, tw = fit(d, "SOFTWARE", w - 2 * pad, int(sy * 0.62), 800, 0.06)
    size = f.size
    asc = f.getbbox("SOFTWARE")
    draw_tracked(d, ((w - tw) / 2, (sy - (asc[3] - asc[1])) / 2 - asc[1]), "SOFTWARE", f, CREAM, 0.06, size)
    # golden band: small italic-ish line + big line
    fs, tws = fit(d, j["small"], w - 2 * pad, int((h - sy) * 0.20), 500)
    fb, twb = fit(d, j["big"], w - 2 * pad, int((h - sy) * 0.36), 900, 0.02)
    gb = h - sy
    bs = fs.getbbox(j["small"]); bb = fb.getbbox(j["big"])
    total = (bs[3] - bs[1]) + gb * 0.06 + (bb[3] - bb[1])
    y = sy + (gb * 0.80 - total) / 2
    d.text(((w - tws) / 2, y - bs[1]), j["small"], font=fs, fill=INK)
    y += (bs[3] - bs[1]) + gb * 0.06
    draw_tracked(d, ((w - twb) / 2, y - bb[1]), j["big"], fb, INK, 0.02, fb.size)
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32)


def main(src, dst):
    art = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB).astype(np.float32)
    H, Wd = art.shape[:2]
    hsv = cv2.cvtColor(art.astype(np.uint8), cv2.COLOR_RGB2HSV)
    out = art.copy()
    for j in JARS:
        x0, y0, x1, y1 = j["box"]
        W, Hh = x1 - x0, y1 - y0
        flat = label(W, Hh, j)
        # cylinder wrap: output u in [-1,1] samples label s = asin(u*k)/asin(k); arc pulls the centre down
        k = 0.92
        yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32)
        u = (xx / (W - 1)) * 2 - 1
        s = np.arcsin(np.clip(u * k, -1, 1)) / np.arcsin(k)
        sx = ((s + 1) / 2 * (W - 1)).astype(np.float32)
        arc = 7 * (1 - u * u)
        sy = (yy - arc).astype(np.float32)
        wrapped = cv2.remap(flat, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        alpha = cv2.remap(np.ones((Hh, W), np.float32), sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        # rotate to the jar's tilt
        M = cv2.getRotationMatrix2D((W / 2, Hh / 2), -j["tilt"], 1.0)
        wrapped = cv2.warpAffine(wrapped, M, (W, Hh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
        alpha = cv2.warpAffine(alpha, M, (W, Hh), flags=cv2.INTER_LINEAR, borderValue=0)
        # the jar's own light: horizontal luminance profile of the jar body just above the label
        body = art[max(0, y0 - 40):y0 - 8, x0:x1].mean(0).mean(1)
        prof = cv2.GaussianBlur(body.reshape(1, -1), (0, 0), 6).ravel()
        prof = np.clip(prof / np.percentile(prof, 92), 0.55, 1.06)
        shade = np.tile(prof, (Hh, 1))[..., None]
        cyl = 0.80 + 0.26 * np.exp(-((u + 0.38) / 0.45) ** 2) - 0.22 * u ** 4      # the jar's round light (key from the left)
        vert = 1.02 - 0.10 * (yy / Hh)
        wrapped = wrapped * (0.35 + 0.65 * shade) * cyl[..., None] * vert[..., None]
        grain = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (Hh, W)).astype(np.float32), (0, 0), 0.8) * 4
        wrapped = wrapped + grain[..., None]
        # soft edges like a paper label, and the gloved fingers stay in front
        alpha = cv2.GaussianBlur(alpha, (0, 0), 1.4) * 0.97
        reg = hsv[y0:y1, x0:x1]
        fingers = (reg[..., 1] < 90) & (reg[..., 2] > 125) & (np.arange(y0, y1)[:, None] > y0 + Hh * 0.80)
        fingers = cv2.GaussianBlur(cv2.dilate(fingers.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.2)
        alpha = alpha * (1 - fingers)
        # a touch of the art's softness and paper grain
        wrapped = cv2.GaussianBlur(wrapped, (0, 0), 0.7)
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - alpha[..., None]) + wrapped * alpha[..., None]
    cv2.imwrite(dst, cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    print("ok", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
