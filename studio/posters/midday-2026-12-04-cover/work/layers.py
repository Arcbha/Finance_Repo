"""All pixel layers for the three cover options (deterministic). Run from work/: python3 layers.py
a/b: the editor's art (clean ×4) split into base (blades inpainted) · blades · head, ground baked in (no blend modes);
b = the same pixels gradient-mapped to color.json options.b metal_map. c: KSH's own photos through a two-ink riso pass."""
import cv2, numpy as np
A = '../assets/'
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
GA, GB = hexc('#E8EFF9'), hexc('#F8EAE4')                      # cover grounds a / b
MAP = [hexc('#0E3D3A'), hexc('#3C8F80'), hexc('#D5F0E6')]      # options.b metal_map
PAPER, INK_CU, INK_BL, KRAFT = hexc('#E8EFF9'), hexc('#C8461F'), hexc('#005FC0'), hexc('#D7B48A')

c1 = cv2.cvtColor(cv2.imread('clean.png'), cv2.COLOR_BGR2RGB).astype(np.float32)
x4 = cv2.cvtColor(cv2.imread('clean-x4.png'), cv2.COLOR_BGR2RGB)
W = 2480; H = round(x4.shape[0] * W / x4.shape[1])
big = cv2.resize(x4, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
up = lambda m: cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), (3, 3), 0)
fg, st = cv2.imread('m_fg.png', 0) > 0, cv2.imread('m_strips.png', 0) > 0
inp1 = cv2.inpaint(c1.astype(np.uint8), cv2.dilate(st.astype(np.uint8) * 255, np.ones((5, 5), np.uint8), iterations=2), 9, cv2.INPAINT_TELEA)
mst = cv2.dilate(st.astype(np.uint8), np.ones((5, 5), np.uint8), iterations=2)
base = big.copy(); mb = up(mst)[..., None]
base = base * (1 - mb) + cv2.resize(inp1, (W, H)).astype(np.float32) * mb
a_st, a_hd = up(st), up(fg & ~st)


def gmap(img):
    L = (img @ np.array([0.299, 0.587, 0.114], np.float32)) / 255.0
    lo = np.clip(L / 0.5, 0, 1)[..., None]; hi = np.clip((L - 0.5) / 0.5, 0, 1)[..., None]
    m = np.where((L < 0.5)[..., None], MAP[0] * (1 - lo) + MAP[1] * lo, MAP[1] * (1 - hi) + MAP[2] * hi)
    hsv = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    w = np.clip((hsv[..., 1].astype(np.float32) - 25) / 60, 0, 1)[..., None]
    return img * (1 - w) + m * w


def bake(img, g):          # multiply the white studio ground onto the page ground
    return np.clip(img * g / 255.0, 0, 255)


def save(name, img, alpha=None):
    img = np.clip(img, 0, 255).astype(np.uint8)
    if alpha is None:
        cv2.imwrite(A + name, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        rgba = np.dstack([img, np.clip(alpha * 255, 0, 255).astype(np.uint8)])
        cv2.imwrite(A + name, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))


fade = np.clip(np.linspace(0, 1, H) / 0.12, 0, 1)[:, None] * np.ones((1, W))          # top edge of the crop melts away
for k, g, f in (('a', GA, lambda x: x), ('b', GB, gmap)):
    save(f'{k}-base.png', bake(f(base), g), fade)
    save(f'{k}-blades.png', bake(f(big), g), a_st)
    save(f'{k}-head.png', bake(f(big), g), a_hd)
    # slide 3 echo: the head alone, turned (mirrored) — blades stay behind on the cover
    save(f'{k}-head-turned.png', bake(f(big), g)[:, ::-1], a_hd[:, ::-1])
    # slide 2 band: the wrap's own ribbon (neck wraps), laid flat edge to edge
    rib = cv2.resize(f(big)[int(H * 0.60):int(H * 0.86), int(W * 0.22):int(W * 0.70)], (2160, 900), interpolation=cv2.INTER_CUBIC)
    save(f'{k}-ribbon.jpg', rib)


def cutout(path, rot):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, s = hsv[..., 0], hsv[..., 1]
    m = ((s > 70) & (hue > 5) & (hue < 30)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    a = cv2.GaussianBlur(m.astype(np.float32), (5, 5), 0)
    h, w = im.shape[:2]; R = cv2.getRotationMatrix2D((w / 2, h / 2), rot, 1.0)
    cos, sin = abs(R[0, 0]), abs(R[0, 1]); nw, nh = int(h * sin + w * cos), int(h * cos + w * sin)
    R[0, 2] += nw / 2 - w / 2; R[1, 2] += nh / 2 - h / 2
    im = cv2.warpAffine(im, R, (nw, nh), borderValue=(255, 255, 255)); a = cv2.warpAffine(a, R, (nw, nh))
    ys, xs = np.where(a > 0.5); return im[ys.min():ys.max(), xs.min():xs.max()].astype(np.float32), a[ys.min():ys.max(), xs.min():xs.max()]


cu, cua = cutout('copper-x4.png', -36)          # KSH rectangular conductors, bars turned horizontal (cut ends at left)
ins, insa = cutout('insulated-x4.png', -36)     # KSH paper-insulated strands
bar, bara = cutout('copper-x4.png', 31)        # bars level for slide 3 (a/b)
save('conductor.png', bar, bara)
save('conductor-b.png', gmap(bar), bara)


def riso(img, alpha, seed, shift=(6, 4)):
    """two-ink riso pass: copper ink = body density, blue ink = shadows, misregistered, grain; on paper"""
    rng = np.random.default_rng(seed)
    L = (img @ np.array([0.299, 0.587, 0.114], np.float32)) / 255.0
    dA = np.clip((1.02 - L) * 1.25, 0, 1) * alpha
    dB = np.clip((0.62 - L) * 2.2, 0, 1) * alpha
    dB = np.roll(dB, shift, axis=(0, 1))
    gr = rng.normal(0, 1, L.shape).astype(np.float32); gr = cv2.GaussianBlur(gr, (0, 0), 1.1)
    dA = np.clip(dA + gr * 0.06 * (dA > 0.02), 0, 1); dB = np.clip(dB + gr * 0.08 * (dB > 0.02), 0, 1)
    out = PAPER * (1 - dA[..., None] * (1 - INK_CU / 255)) * (1 - dB[..., None] * (1 - INK_BL / 255))
    return out, np.clip(np.maximum(dA, dB) * 1.4, 0, 1)


ri, ra = riso(ins, insa, 7); save('c-insulated-riso.png', ri, ra)
rc, rca = riso(cu, cua, 11); save('c-conductor-riso.png', rc, rca)
# kraft insulation tape: the photo's own kraft tone with paper fibre (seeded), riso grain
rng = np.random.default_rng(3)
n = rng.normal(0, 1, (700, 2600)).astype(np.float32)
fib = cv2.GaussianBlur(n, (0, 0), sigmaX=22, sigmaY=1.2) * 3.2 + cv2.GaussianBlur(n, (0, 0), 0.8) * 0.5
kr = KRAFT[None, None, :] * (1 + fib[..., None] * 0.07)
kr = kr * (1 - 0.10 * np.clip(np.abs(np.linspace(-1, 1, 700))[:, None, None] ** 6, 0, 1))      # tape edges a touch darker
save('c-kraft.jpg', kr)
print('ok', W, H)
