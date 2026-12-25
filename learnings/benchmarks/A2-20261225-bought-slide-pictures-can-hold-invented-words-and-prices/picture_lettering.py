"""picture_lettering.py <picture> […] — readable words or numbers inside a bought slide picture, before it is used. Needs tesseract (the
build machine has it for the follow-line check). Prints the words it is sure of; nothing found = nothing printed for that picture."""
import re
import sys

import pytesseract
from PIL import Image, ImageOps


def words(path, sure=80):
    im = Image.open(path).convert("L")
    k = 1600 / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)))
    found = {}
    for x in (im, ImageOps.invert(im)):
        for psm in (11,):
            d = pytesseract.image_to_data(x, config=f"--psm {psm}", output_type=pytesseract.Output.DICT)
            for t, c in zip(d["text"], d["conf"]):
                t = t.strip(".,:;|'\"-_ ")
                if float(c) >= sure and (re.fullmatch(r"[A-Za-z]{4,}", t) and (t.isupper() or t.istitle() or t.islower()) or re.fullmatch(r"\d[\d,]*\.?\d{2,}", t)):
                    found[t] = max(float(c), found.get(t, 0))
    return found


if __name__ == "__main__":
    for p in sys.argv[1:]:
        if w := words(p):
            print(f"{p}: {', '.join(w)}")
