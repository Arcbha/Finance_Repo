from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parents[1]
ims = [Image.open(D / f"build/slide-{n}.png").resize((540, 675)) for n in range(2, 9)]
c = Image.new("RGB", (540 * 4, 675 * 2), "white")
for i, im in enumerate(ims):
    c.paste(im, ((i % 4) * 540, (i // 4) * 675))
c.save("/tmp/sheet.jpg", quality=85)
