"""Tiny deterministic paint kit for drawn likenesses (COVER-PLAYBOOK §7c): every mark is a new shape — filled
polygons, tapered strokes along Catmull-Rom curves, soft gradient blobs — laid in paint colours sampled from the
editor's painting. No photo pixels are read here.
"""
import numpy as np
import cv2

SS = 2  # supersampling for crisp, anti-aliased edges


def spline(pts, n=24):
    """Catmull-Rom through pts → dense polyline."""
    p = np.asarray(pts, np.float32)
    if len(p) < 3:
        return p
    p = np.vstack([p[0], p, p[-1]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-2])
    return np.asarray(out, np.float32)


class Canvas:
    def __init__(self, rgb, origin=(0, 0)):
        self.img = rgb.astype(np.float32).copy()
        self.h, self.w = self.img.shape[:2]
        self.ox, self.oy = origin
        self.cover = np.zeros((self.h, self.w), np.float32)  # where paint was laid (for compositing)

    def _xy(self, pts):
        return [(x - self.ox, y - self.oy) for x, y in pts]

    def _blur(self, m, blur):
        if blur > 0:
            k = int(blur * 3) * 2 + 1
            m = cv2.GaussianBlur(m, (k, k), blur)
        return m

    def poly(self, pts, blur=1.0, smooth=True):
        p = spline(self._xy(pts) + [self._xy(pts)[0]]) if smooth else np.asarray(self._xy(pts), np.float32)
        big = np.zeros((self.h * SS, self.w * SS), np.uint8)
        cv2.fillPoly(big, [np.round(p * SS).astype(np.int32)], 255, cv2.LINE_AA)
        m = cv2.resize(big, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return self._blur(m, blur)

    def ellipse(self, cx, cy, rx, ry, ang=0, blur=1.0):
        big = np.zeros((self.h * SS, self.w * SS), np.uint8)
        cv2.ellipse(big, (int((cx - self.ox) * SS), int((cy - self.oy) * SS)), (max(1, int(rx * SS)), max(1, int(ry * SS))),
                    ang, 0, 360, 255, -1, cv2.LINE_AA)
        m = cv2.resize(big, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return self._blur(m, blur)

    def stroke(self, pts, w0, w1=None, blur=0.6, taper=0.35, n=24):
        """Tapered stroke: width w0→w1 along the curve, thinned at both ends over `taper` of its length."""
        w1 = w0 if w1 is None else w1
        p = spline(self._xy(pts), n)
        big = np.zeros((self.h * SS, self.w * SS), np.uint8)
        L = len(p)
        for i, (x, y) in enumerate(p):
            t = i / max(1, L - 1)
            w = w0 + (w1 - w0) * t
            if taper > 0:
                e = min(t, 1 - t) / taper
                w *= np.clip(np.sin(min(1.0, e) * np.pi / 2), 0.15, 1)
            cv2.circle(big, (int(x * SS), int(y * SS)), max(1, int(w * SS / 2)), 255, -1, cv2.LINE_AA)
        m = cv2.resize(big, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return self._blur(m, blur)

    def lay(self, m, color, a=1.0, clip=None):
        if clip is not None:
            m = m * clip
        m = np.clip(m * a, 0, 1)[..., None]
        c = np.asarray(color, np.float32)
        self.img = self.img * (1 - m) + c * m
        self.cover = np.maximum(self.cover, m[..., 0])
        return m[..., 0]

    def grad(self, m, c0, c1, p0, p1, a=1.0, clip=None):
        """Lay a linear gradient c0 at p0 → c1 at p1 through mask m."""
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        x0, y0 = p0[0] - self.ox, p0[1] - self.oy
        x1, y1 = p1[0] - self.ox, p1[1] - self.oy
        d = np.array([x1 - x0, y1 - y0], np.float32)
        t = np.clip(((xx - x0) * d[0] + (yy - y0) * d[1]) / max(1e-6, d @ d), 0, 1)[..., None]
        col = np.asarray(c0, np.float32) * (1 - t) + np.asarray(c1, np.float32) * t
        if clip is not None:
            m = m * clip
        mm = np.clip(m * a, 0, 1)[..., None]
        self.img = self.img * (1 - mm) + col * mm
        self.cover = np.maximum(self.cover, mm[..., 0])

    def texture(self, region, seed=7, amp=0.035, streak=0.025, angle=-20):
        """Painterly surface on our own paint: low-frequency mottling + directional brush streaks."""
        rng = np.random.default_rng(seed)
        n = rng.standard_normal((self.h, self.w)).astype(np.float32)
        low = cv2.GaussianBlur(n, (0, 0), 6)
        low /= (low.std() + 1e-6)
        k = np.zeros((15, 15), np.float32)
        k[7, :] = 1
        M = cv2.getRotationMatrix2D((7, 7), angle, 1)
        k = cv2.warpAffine(k, M, (15, 15))
        k /= k.sum()
        st = cv2.filter2D(n, -1, k)
        st /= (st.std() + 1e-6)
        f = 1 + (amp * low + streak * st) * region
        self.img = self.img * f[..., None]

    def out(self):
        return np.clip(self.img, 0, 255)
