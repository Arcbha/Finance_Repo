#!/usr/bin/env python3
"""Real-ESRGAN General x4v3 (ONNX, 128-px tiles) super-resolution for the B-roll crops.
   python3 tools/sr.py <model.onnx> <in_dir> <out_dir>   — each 608×1080 crop → ×4 → Lanczos down to 1080×1920."""
import sys, os, glob, numpy as np, onnxruntime as ort
from PIL import Image
model, src, dst = sys.argv[1:4]; os.makedirs(dst, exist_ok=True)
so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count()
sess = ort.InferenceSession(model, so, providers=['CPUExecutionProvider'])
T, O = 128, 12                                   # tile, overlap (input px)
def up(img):
    a = np.asarray(img.convert('RGB')).astype(np.float32) / 255.
    H, W, _ = a.shape; pad = np.pad(a, ((O, O + T), (O, O + T), (0, 0)), mode='reflect')
    out = np.zeros((H * 4, W * 4, 3), np.float32); step = T - 2 * O
    for y in range(0, H, step):
        for x in range(0, W, step):
            tile = pad[y:y + T, x:x + T].transpose(2, 0, 1)[None]
            r = sess.run(None, {'image': tile})[0][0].transpose(1, 2, 0)
            core = r[O * 4:(T - O) * 4, O * 4:(T - O) * 4]
            h, w = min(step, H - y) * 4, min(step, W - x) * 4
            out[y * 4:y * 4 + h, x * 4:x * 4 + w] = core[:h, :w]
    return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8))
for f in sorted(glob.glob(os.path.join(src, '*.png'))):
    o = os.path.join(dst, os.path.basename(f)[:-4] + '.jpg')
    if os.path.exists(o): continue
    up(Image.open(f)).resize((1080, 1920), Image.LANCZOS).save(o, quality=93)
    print(o, flush=True)
