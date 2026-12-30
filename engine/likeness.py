#!/usr/bin/env python3
"""Are two slides (or two covers) the same design? Read-only, free, no gate: the trial comparison and Studio read it.

sameness.py measures where edges run. That finds a copied page, and it reads past two things a reader does not (E-639):
  recolour       the same picture in other colours: no difference. Everything here is measured without colour first, and colour is said beside it, never set against it.
  another prop   the same staged scene, crop and page with a new object in the middle. Edges change, so 0.86 is not reached, and the reader still sees the same post.
So five things are read apart and none is added to a score:
  shape   edges and light, brand furniture painted out          place  which parts of the page are busy and which are calm
  form    how the page is built (rail, between, document, …)     medium and view, from the picture's own order, where one was kept
A pair is "same page" by shape alone, "same recipe" when place, medium and view (or form, on a page without a picture) agree, whatever object or colour is new.
Beside the verdict, `recurs` names what returns whatever the medium, view and picture are called: the words standing in the same part of two covers, one page form twice,
busy and calm parts in the same places (E-647). Two covers with a photographed dial and a photographed ring box above words at the foot left are no "same recipe", and still one habit.
What can't be read is None and said: a post that has only its pixels is never called different for it.

  python3 engine/likeness.py pair A.png B.png
"""
import re
import sys
from pathlib import Path

BRAND = 124 / 1350                 # the wordmark's own band (SLIDE-GRAMMAR): the same on every post by rule, so it says nothing
SAME_PAGE, SAME_PLACE, HABIT = 0.86, 0.90, 0.80   # shape: sameness.ECHO_PAIR. place: see calibrate() in test_likeness.py
FAR = 12                           # ΔE from which a reader calls two grounds two colours
KINDS = {"photo": r"photo|documentary|shot on film|still life", "model": r"papercraft|paper (?:model|sculpt)|cut[- ]paper|miniature|diorama|scale model|clay|plasticine|3d|render|cgi",
         "print": r"engrav|etching|lithograph|woodcut|linocut|screen[- ]?print|risograph|riso|halftone|archive print", "paint": r"paint|gouache|watercolou?r|oil on|fresco|pastel|chalk|ink|pencil|illustrat|drawing|hatch",
         "collage": r"collage|montage", "textile": r"embroider|felt|woven|knit|textile|quilt", "glass": r"stained glass|mosaic|enamel|neon"}
VIEWS = {"above": r"above|overhead|top[- ]down|bird|aerial|satellite|orbit", "below": r"below|low angle|ground level|worm|looking up", "side": r"side[- ]on|profile|cutaway|section|flat on|straight on|front(?:al|[- ]on)?",
         "close": r"close|macro|detail|inches", "far": r"far|distan|wide|horizon|panoram", "eye": r"eye[- ]level"}


def kinds(words, table=None):
    """the kinds a phrase names, for COMPARING two orders only. It is never shown to a model, so it is no list of styles to choose from"""
    return {k for k, rx in (table or KINDS).items() if re.search(rx, str(words or "").lower())}


def _open(path):
    from PIL import Image
    im = Image.open(path).convert("RGB").resize((432, 540))
    im.paste(im.getpixel((8, round(540 * BRAND) + 6)), (0, 0, 432, round(540 * BRAND)))
    return im


def shape(path):
    """sameness' own descriptor, with the wordmark's band painted out"""
    import tempfile

    import sameness
    with tempfile.NamedTemporaryFile(suffix=".png") as t:
        _open(path).save(t.name)
        return sameness._desc(t.name)


def place(path):
    """a 9 × 6 map of how busy each part is: log of the spread of lightness, so a strong and a soft picture in one place read alike"""
    import numpy as np
    a = np.asarray(_open(path).convert("L"), dtype=np.float32)
    m = np.log1p(a.reshape(9, 60, 6, 72).transpose(0, 2, 1, 3).reshape(54, -1).std(axis=1))
    m = m - m.mean()
    return m / (np.linalg.norm(m) + 1e-6)


def ground(path):
    """the colour that covers most of the page's rim: what the reader calls the post's colour"""
    im = _open(path).resize((54, 68))
    rim = [im.getpixel((x, y)) for x in range(54) for y in range(6, 68) if x < 3 or x > 50 or y > 64]
    q = {}
    for p in rim:
        q.setdefault(tuple(v // 24 for v in p), []).append(p)
    best = max(q.values(), key=len)
    return "#%02X%02X%02X" % tuple(round(sum(v) / len(best)) for v in zip(*best))


def seen(path, way=None):
    """way: {"medium", "view", "form"} as far as known"""
    return {"shape": shape(path), "place": place(path), "ground": ground(path), "way": way or {}}


def pair(a, b):
    import carousel
    out = {"shape": round(float(a["shape"] @ b["shape"]), 3), "place": round(float(a["place"] @ b["place"]), 3), "ground": round(carousel.delta_e(a["ground"], b["ground"]))}
    for k, table in (("medium", KINDS), ("view", VIEWS)):
        x, y = kinds(a["way"].get(k), table), kinds(b["way"].get(k), table)
        out[k] = bool(x & y) if x and y else None
    x, y = a["way"].get("form"), b["way"].get("form")
    out["form"] = x == y if x and y else None
    out["same"] = verdict(out)
    out["recurs"] = recurs(a, b, out["place"])
    return out


def recurs(a, b, near):
    """→ [what stands again], read from the pages alone and never from what their pictures are called"""
    x, y, out = a["way"], b["way"], []
    if x.get("words") and x.get("words") == y.get("words"):
        out.append(f"words at the {x['words']}")
    form = str(x.get("form") or "")
    if form and form == y.get("form") and form != "cover":
        out.append(f"page form {form}")
    if near >= HABIT:
        out.append(f"busy and calm parts alike ({near:.2f})")
    return out


def stand(o):
    """where a cover's headline stands: head, middle or foot, and left or right (every cover is set from its left edge)"""
    c = (o or {}).get("claim") or {}
    if not all(isinstance(c.get(k), (int, float)) for k in ("y", "size")) or not c.get("lines"):
        return ""
    tall = len(c["lines"]) * c["size"] * 1.02
    at = (c["y"] + tall / 2) / 1350
    x = c.get("x") or 0
    side = "right" if x >= 480 else "left"
    return f"{'head' if at < .4 else 'foot' if at > .6 else 'middle'} {side}"


def verdict(p):
    """→ "same page", "same recipe", "" (different), or None: the pixels differ and the rest is not known"""
    if p["shape"] >= SAME_PAGE:
        return "same page"
    if p["place"] < SAME_PLACE:
        return ""
    if p["medium"] is None and p["view"] is None:
        return "same recipe" if p["form"] else "" if p["form"] is False else None
    return "same recipe" if p["medium"] is not False and p["view"] is not False and p["form"] is not False else ""


def way(slide, cover=None):
    """how a slide was made, from its own record. cover: the winning option of cover-spec.json"""
    o = ((cover or {}).get("art") or {}).get("order") if cover else slide.get("pictureOrder")
    o = o or {}
    words = stand(cover) if cover else ""
    form = "cover" if cover else o.get("page") or slide.get("drawn") or ("full page" if o.get("at") == "full page" else "band " + slide["composition"] if slide.get("composition") else None)
    return {k: v for k, v in (("medium", o.get("medium")), ("view", o.get("view")), ("form", form), ("words", words)) if v}


def ways(root, slug):
    """{slide: way} of a post under root (a repository or a build's record)"""
    import json
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    root = Path(root)
    slides = rj(root / f"studio/carousels/{slug}/carousel.json").get("slides") or []
    spec, poster = rj(root / f"studio/posters/{slug}-cover/cover-spec.json"), rj(root / f"studio/posters/{slug}-cover/poster.json")
    if not slides:                                            # an earlier trial laid out by creative-trial/memory.py keeps only what this reads
        return {int(n): w for n, w in rj(root / f"studio/carousels/{slug}/ways.json").items()}
    won = next((o for o in spec.get("options") or [] if o.get("id") == (poster.get("chosenOption") or spec.get("chosen"))), None)
    return {n: way(s, won if n == 1 and won else None) for n, s in enumerate(slides, 1)}


def film(mp4, box, at=(0.05, 0.5, 0.95)):
    """three stills of a moving cover: it is compared at its start, middle and end, not by its poster alone"""
    import json
    import subprocess
    box = Path(box)
    box.mkdir(parents=True, exist_ok=True)
    long = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(mp4)], capture_output=True, text=True, check=True).stdout)["format"]["duration"])
    out = []
    for k, t in enumerate(at):
        f = box / f"{Path(mp4).stem}-{k}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{long * t:.2f}", "-i", str(mp4), "-frames:v", "1", str(f)], check=True)
        out.append(f)
    return out


def posts(mine, theirs):
    """mine, theirs: {slide number: [seen, …]} (a moving cover has several) → {"cover": pair, "inner": [the likest five], "same": [...], "unknown": n}. Covers are held against
    covers and inner slides against every inner slide; the closing card is the house's own and left out by the caller"""
    best = lambda xs, ys: max((pair(x, y) for x in xs for y in ys), key=lambda p: (p["same"] == "same page", p["same"] == "same recipe", p["shape"]))  # noqa: E731
    inner = [{"mine": n, "theirs": m, **best(a, b)} for n, a in mine.items() if n > 1 for m, b in theirs.items() if m > 1]
    out = {"cover": best(mine[1], theirs[1]) if mine.get(1) and theirs.get(1) else None, "inner": sorted(inner, key=lambda p: -p["shape"])[:5],
           "same": [p for p in inner if p["same"]], "recurring": sorted(({k: p[k] for k in ("mine", "theirs", "shape", "place", "recurs")} for p in inner if p["recurs"]), key=lambda p: -p["place"]), "unknown": sum(p["same"] is None for p in inner), "compared": len(inner)}
    return out


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    a, b = map(seen, sys.argv[2:4])
    print(pair(a, b))
