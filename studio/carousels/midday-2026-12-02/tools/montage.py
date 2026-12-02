import sys
from PIL import Image
ns = [int(a) for a in sys.argv[2:]]
w = Image.new("RGB", (540 * len(ns), 675))
for i, n in enumerate(ns):
    w.paste(Image.open(f"/tmp/s{n}.jpg"), (i * 540, 0))
w.save(sys.argv[1])
