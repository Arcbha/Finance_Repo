from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parents[1]
ims = [Image.open(D / f"build/slide-{n}.png").resize((540, 675)) for n in range(2, 9)]
W = Image.new("RGB", (540 * 4, 675 * 2), "white")
for i, im in enumerate(ims):
    W.paste(im, ((i % 4) * 540, (i // 4) * 675))
W.save(D / "build/sheet.jpg", quality=85)
