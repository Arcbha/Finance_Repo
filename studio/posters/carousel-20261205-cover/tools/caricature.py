"""Paint a caricature face from a reference photo into the editor's painted magician (bm-20261130-173110-shots-15), in the
art's own vocabulary: aligned on the eyes, exaggerated with a smooth displacement field (no drawing), colour-transferred onto the
art's skin, smoothed into flat painted planes (edge-preserving + Kuwahara), highlights lifted to the art's cream, outlines inked
from the photo's own edges, then composited under the hat and between the hair puffs.

usage: caricature.py <spec.json>   (deterministic; no randomness)
spec: {"base": png, "out": png, "photo": png, "src_eyes": [[x,y],[x,y]], "dst_eyes": [[x,y],[x,y]],
       "face": {"cx", "cy", "rx", "ry", "top", "bottom"}, "widen": 0.12, "bulge": {"x","y","r","k"}, "skin_box": [x0,y0,x1,y1],
       "keep_hat": {"y_max": n}, "debug": png}
"""
import json, sys
import numpy as np
import cv2
from skimage.transform import SimilarityTransform, warp


def kuwahara(img, r):
    img = img.astype(np.float32)
    k = r + 1 if (r + 1) % 2 else r + 2
    h = k // 2
    m = cv2.blur(img, (k, k), borderType=cv2.BORDER_REFLECT)
    m2 = cv2.blur(img * img, (k, k), borderType=cv2.BORDER_REFLECT)
    means, vars_ = [], []
    for dy in (-1, 1):
        for dx in (-1, 1):
            M = np.roll(m, (-dy * h, -dx * h), axis=(0, 1))
            M2 = np.roll(m2, (-dy * h, -dx * h), axis=(0, 1))
            v = (M2 - M * M).sum(axis=2)
            means.append(M); vars_.append(v)
    vars_ = np.stack(vars_); idx = vars_.argmin(0)
    out = np.zeros_like(img)
    for i, m in enumerate(means):
        out[idx == i] = m[idx == i]
    return out


def lab_transfer(src, ref, mask_src, mask_ref, amt=1.0):
    s = cv2.cvtColor(src, cv2.COLOR_RGB2LAB).astype(np.float32)
    r = cv2.cvtColor(ref, cv2.COLOR_RGB2LAB).astype(np.float32)
    ms, ss = s[mask_src].mean(0), s[mask_src].std(0) + 1e-3
    mr, sr = r[mask_ref].mean(0), r[mask_ref].std(0) + 1e-3
    t = (s - ms) / ss * sr + mr
    t = s * (1 - amt) + t * amt
    return cv2.cvtColor(np.clip(t, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)


def main(spec):
    S = json.load(open(spec))
    base = cv2.cvtColor(cv2.imread(S["base"]), cv2.COLOR_BGR2RGB)
    H, W = base.shape[:2]
    photo = cv2.cvtColor(cv2.imread(S["photo"]), cv2.COLOR_BGR2RGB)
    tf = SimilarityTransform()
    tf.estimate(np.array(S["dst_eyes"], float), np.array(S["src_eyes"], float))   # dst → src (inverse map)
    f = S["face"]
    cx, cy = f["cx"], f["cy"]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    # caricature displacement (inverse): widen the lower face (cheeks, jowls), swell the smile
    t = np.clip((yy - (cy - 0.2 * f["ry"])) / (1.2 * f["ry"]), 0, 1)
    t = t * t * (3 - 2 * t)
    sx = 1 + S.get("widen", 0.1) * t
    xs = cx + (xx - cx) / sx
    ys = yy.copy()
    for b in S.get("bulges", []):
        dx, dy = xs - b["x"], ys - b["y"]
        d = np.sqrt(dx * dx + dy * dy) / b["r"]
        g = np.where(d < 1, (1 - d * d) ** 2, 0)
        sc = 1 - b["k"] * g
        xs, ys = b["x"] + dx * sc, b["y"] + dy * sc
    # shrink factor on the head height (shorter forehead → rounder face)
    ys = cy + (ys - cy) * S.get("vscale", 1.0)
    coords = tf(np.stack([xs.ravel(), ys.ravel()], 1))
    mx = coords[:, 0].reshape(H, W).astype(np.float32)
    my = coords[:, 1].reshape(H, W).astype(np.float32)
    face = cv2.remap(photo, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

    # face mask (ellipse) — limited by the hat above and the collar below
    m = (((xx - cx) / f["rx"]) ** 2 + ((yy - cy) / f["ry"]) ** 2) <= 1
    m &= (yy >= f["top"]) & (yy <= f["bottom"])
    fh = cv2.cvtColor(face, cv2.COLOR_RGB2HSV)
    bg = (fh[..., 1] < S.get("bg_sat", 45)) & (fh[..., 2] > S.get("bg_val", 140))     # the photo's pale backdrop never enters
    bg = cv2.morphologyEx(bg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)
    m &= ~bg
    from scipy.ndimage import binary_fill_holes
    m = binary_fill_holes(m)                                                 # teeth and highlights are not backdrop
    mask = m.astype(np.float32)
    # keep the hat: bluish dark pixels of the base above y_max stay
    hb = base.astype(np.int32)
    hat = (hb[..., 2] > hb[..., 0] + 25) & (yy < S["keep_hat"]["y_max"])
    hat = cv2.dilate(hat.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    mask[hat] = 0
    for poly in S.get("exclude_poly", []):                                   # parts of the art that stay (a hat that isn't blue)
        ex = np.zeros((H, W), np.uint8); cv2.fillPoly(ex, [np.array(poly, np.int32)], 1)
        mask[ex.astype(bool)] = 0
    mask = cv2.GaussianBlur(mask, (0, 0), S.get("feather", 6))

    # paint: colour onto the art's skin, flat planes, cream highlights, inked edges
    x0, y0, x1, y1 = S["skin_box"]
    ref_mask = np.zeros((H, W), bool); ref_mask[y0:y1, x0:x1] = True
    hsv = cv2.cvtColor(base, cv2.COLOR_RGB2HSV)
    ref_mask &= (hsv[..., 0] < 25) & (hsv[..., 1] > 70) & (hsv[..., 2] > 90)   # orange skin only (no moustache)
    fsk = cv2.cvtColor(face, cv2.COLOR_RGB2HSV)
    src_mask = m & (fsk[..., 2] > 50) & (fsk[..., 2] < 245)
    painted = lab_transfer(face, base, src_mask, ref_mask, S.get("transfer", 0.9))
    for _ in range(S.get("ep_passes", 2)):
        painted = cv2.edgePreservingFilter(painted, flags=1, sigma_s=S.get("sigma_s", 25), sigma_r=S.get("sigma_r", 0.25))
    painted = np.clip(kuwahara(painted, S.get("kuwahara", 4)), 0, 255).astype(np.uint8)
    # tonal sculpt: lift highlights toward the art's cream, deepen the shadows toward its umber line
    pf = painted.astype(np.float32) / 255
    L = pf.mean(2, keepdims=True)
    cream = np.array(S.get("cream", [245, 222, 190]), np.float32) / 255
    ink = np.array(S.get("ink", [70, 30, 18]), np.float32) / 255
    hi = np.clip((L - S.get("hi_from", 0.62)) / 0.25, 0, 1) ** 1.5 * S.get("hi_amt", 0.65)
    lo = np.clip((S.get("lo_from", 0.30) - L) / 0.25, 0, 1) * S.get("lo_amt", 0.5)
    pf = pf * (1 - hi) + cream * hi
    pf = pf * (1 - lo) + ink * lo
    # contrast punch, like the art's dramatic modelling
    pf = np.clip((pf - 0.5) * S.get("contrast", 1.12) + 0.5 + S.get("lift", 0.0), 0, 1)
    gray = cv2.cvtColor((pf * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    e = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 2.0), S.get("canny_lo", 30), S.get("canny_hi", 80)).astype(np.float32) / 255
    e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)), (0, 0), 1.2) * S.get("line_amt", 0.55)
    pf = pf * (1 - e[..., None]) + ink * e[..., None]
    # the art's ESRGAN softness and a faint paper tooth so the new face matches the old pixels
    pf = cv2.GaussianBlur(pf, (0, 0), S.get("soften", 0.8))
    painted = (np.clip(pf, 0, 1) * 255).astype(np.uint8)

    # posterise the planes a little (painted value steps), then ink the silhouette like the art's own contour
    if S.get("poster_levels"):
        q = np.round(painted.astype(np.float32) / 255 * S["poster_levels"]) / S["poster_levels"] * 255
        painted = np.clip(painted * (1 - S.get("poster_amt", 0.35)) + q * S.get("poster_amt", 0.35), 0, 255).astype(np.uint8)
    out = base.astype(np.float32) * (1 - mask[..., None]) + painted.astype(np.float32) * mask[..., None]
    if S.get("contour", 0):
        hard = (mask > 0.5).astype(np.uint8)
        ring = cv2.morphologyEx(hard, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
        ring[(yy < S["keep_hat"]["y_max"] + 10)] = 0                       # no line against the hat brim
        ring = cv2.GaussianBlur(ring, (0, 0), 1.3) * S["contour"]
        inkc = np.array(S.get("ink", [70, 30, 18]), np.float32)
        out = out * (1 - ring[..., None]) + inkc * ring[..., None]
    out = np.clip(out, 0, 255).astype(np.uint8)
    cv2.imwrite(S["out"], cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
    if S.get("debug"):
        bx = S.get("debug_box", [0, 0, W, H])
        crop = out[bx[1]:bx[3], bx[0]:bx[2]]
        cv2.imwrite(S["debug"], cv2.cvtColor(crop, cv2.COLOR_RGB2BGR))
    print("ok", S["out"])


if __name__ == "__main__":
    main(sys.argv[1])
