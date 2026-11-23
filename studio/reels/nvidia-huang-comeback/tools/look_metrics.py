#!/usr/bin/env python3
"""Look metrics for the audit: footage sharpness (variance of the Laplacian on footage shots) and grade consistency
   (spread of per-shot mean chroma in Lab — lower = the shots share one look).  python3 tools/look_metrics.py <mp4> [...]"""
import sys, subprocess, numpy as np, cv2
SHOTS = [0.8, 2.2, 3.9, 5.2, 6.1, 8.8, 9.8, 11.3, 12.8, 14.5]          # one sample per shot (mid-shot)
FOOT = [2.2, 9.8, 11.3]                                                # the three footage shots
def frame(v, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', v, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
for v in sys.argv[1:]:
    F = {t: frame(v, t) for t in sorted(set(SHOTS + FOOT))}
    sharp = np.mean([cv2.Laplacian(cv2.cvtColor(cv2.resize(F[t], (1080, 1920)), cv2.COLOR_BGR2GRAY), cv2.CV_64F).var() for t in FOOT])
    labs = [cv2.cvtColor(F[t], cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(float) for t in SHOTS]
    ab = np.array([[l[:, 1].mean() - 128, l[:, 2].mean() - 128] for l in labs])          # per-shot mean colour cast
    shadows = np.array([l[l[:, 0] < 60][:, 1:].mean(0) - 128 if (l[:, 0] < 60).any() else [0, 0] for l in labs])
    print(f"{v.split('/')[-1]:40s} footage sharpness {sharp:7.1f} · shot-cast spread {np.linalg.norm(ab.std(0)):.2f} · shadow-cast spread {np.linalg.norm(shadows.std(0)):.2f} · mean shadow cast a*{shadows[:,0].mean():+.2f} b*{shadows[:,1].mean():+.2f}")
