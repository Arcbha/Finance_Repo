"""Masks for the editor's art at 1x: fg (head + strips), strips (flat matte copper blades), head (fg minus strips).
Strips are flat (low local texture), saturated, and mostly outside the head's silhouette."""
import cv2, numpy as np
c = cv2.imread('clean.png'); h, w = c.shape[:2]
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV).astype(np.float32)
s, v = hsv[..., 1], hsv[..., 2]
g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32)
fg = ((s > 38) | (v < 200)).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
# fill holes (tapes inside the head)
ff = fg.copy() * 255; m = np.zeros((h + 2, w + 2), np.uint8)
cv2.floodFill(ff, m, (5, 5), 128)
fg = ((ff == 255) | (ff == 0)).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
# local texture
mu = cv2.blur(g, (9, 9)); sd = np.sqrt(np.maximum(cv2.blur(g * g, (9, 9)) - mu * mu, 0))
flat = (sd < 6.5) & (s > 110) & (v > 170) & (v < 235)
flat = cv2.morphologyEx(flat.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
# keep flat components that are large
n, lab, st, _ = cv2.connectedComponentsWithStats(flat)
strips = np.zeros_like(flat)
for i in range(1, n):
    x0, x1 = st[i, cv2.CC_STAT_LEFT], st[i, cv2.CC_STAT_LEFT] + st[i, cv2.CC_STAT_WIDTH]
    inner = x0 >= 280 and x1 <= 640                     # flat patches on the head itself (chin, neck), not blades
    if st[i, cv2.CC_STAT_AREA] > 1500 and not inner:
        strips[lab == i] = 1
strips = cv2.morphologyEx(strips, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
strips = cv2.dilate(strips, np.ones((3, 3), np.uint8), iterations=4)       # take the blade rims too
strips = (strips & fg)
head = (fg & (1 - strips))
cv2.imwrite('m_fg.png', fg * 255); cv2.imwrite('m_strips.png', strips * 255); cv2.imwrite('m_head.png', head * 255)
vis = c.copy(); vis[strips > 0] = (vis[strips > 0] * 0.4 + np.array([255, 120, 0]) * 0.6).astype(np.uint8)
vis[fg == 0] = (vis[fg == 0] * 0.5).astype(np.uint8)
cv2.imwrite('seg_vis.jpg', cv2.resize(vis, None, fx=0.7, fy=0.7))
print('strips', strips.mean(), 'fg', fg.mean())
