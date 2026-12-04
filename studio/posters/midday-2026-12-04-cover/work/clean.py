"""E-056 clean of the editor's art (bookmark 20261126-205945-shots): crop the picture out of the screenshot,
remove the source post's asterisks and the scribbled marks on the label tapes (TELEA inpaint, deterministic)."""
import cv2, numpy as np
im = cv2.imread('../../../artwork/bm-20261126-205945-shots-any-2026-12-04/art.jpg')
c = im[712:1537, :].copy(); cv2.imwrite('crop.png', c)
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); v, s = hsv[..., 2].astype(int), hsv[..., 1].astype(int)
tape = cv2.morphologyEx(((v > 195) & (s < 45)).astype(np.uint8) * 255, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
ink = cv2.bitwise_and((((v < 185) & (s < 70)) * 255).astype(np.uint8), tape)
for (x0, x1) in [(30, 135), (790, 895)]:                       # the source post's asterisks
    g = cv2.cvtColor(c[30:140, x0:x1], cv2.COLOR_BGR2GRAY); ink[30:140, x0:x1] |= ((g < 225) * 255).astype(np.uint8)
y0, y1, x0, x1 = 300, 352, 310, 378                              # brow tape scribble
ink[y0:y1, x0:x1] |= ((((v < 150) & (s < 70))[y0:y1, x0:x1]) * 255).astype(np.uint8)
m = cv2.dilate(ink, np.ones((3, 3), np.uint8), 2)
out = cv2.inpaint(c, m, 4, cv2.INPAINT_TELEA); cv2.imwrite('clean.png', out)
cv2.imwrite('zc.png', np.vstack([cv2.resize(out[230:390, 250:600], (700, 320)), cv2.resize(out[680:825, 100:420], (700, 317))]))
