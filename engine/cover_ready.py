#!/usr/bin/env python3
"""engine/cover_ready.py — which of the editor's saved pictures can carry a cover, and how, measured by code before the cover call.

The controller's cover call was offered the 40 OLDEST unused pictures by path alone, beside a sheet that shows each about 76 px wide.
Of 29 covers two took one, the same picture both times; the rest said the picture fills the frame (no calm ground for the words) or is
a page full of someone else's lettering. Both can be measured for nothing:
  lettering   words of 3+ letters tesseract reads in the picture; more than LETTERED = a page or a poster: taste only
              (`seen: lettering` in the kept file = lettering or a signature tesseract missed, marked by eye on 26 December 2026)
  calm        where a cover's words stand without a plate, by cover_build's own test (ground_under: BUSY and EDGES)
  on ground   no calm part, but its top edge is one colour: at the foot of the cover, and the ground goes on in that colour
              (cover_build.grounded)
  as a strip  busy to its top edge: the same place, but the edge shows under the words. The editor allowed both on 26 December 2026
              ("Ok with A and B"), so it is offered after the ones that blend in

  python3 engine/cover_ready.py            measure what is new (kept in studio/artwork/cover-ready.json by the picture's hash), print it
"""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
KEPT = ROOT / "studio/artwork/cover-ready.json"
VERSION = 3
MOST, COLS = 16, 4   # pictures offered to one cover, and columns on their sheet
LETTERED = 1        # words read in the picture: above this it is a page or a poster, not a picture for our words
ZONES = {"top": (60, 140, 960, 420), "bottom": (60, 810, 960, 420), "top left": (60, 140, 560, 560), "top right": (460, 140, 560, 560),
         "bottom left": (60, 690, 560, 560), "bottom right": (460, 690, 560, 560)}
SMALL = 150         # px on the short side: less than this is a crumb of a page, not a picture
FLAT = 0.02         # a frame quieter than this from edge to edge is a plain colour: no picture at all


def lettering(path):
    """→ the number of words of 3+ letters in the picture, or None when tesseract cannot say. A small picture is read at 2,000 px: a
    menu line or a maker's name in a screenshot is 8 px tall as saved"""
    from PIL import Image
    try:
        with Image.open(path) as im, tempfile.TemporaryDirectory() as t:
            im = im.convert("RGB")
            if (k := 2000 / max(im.size)) > 1:
                im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            im.save(Path(t) / "read.png")
            r = subprocess.run(["tesseract", str(Path(t) / "read.png"), "-", "--psm", "11", "tsv"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode:
        return None
    rows = [x.split("\t") for x in r.stdout.splitlines()[1:]]
    return sum(1 for x in rows if len(x) == 12 and float(x[10]) >= 80 and sum(c.isalpha() for c in x[11]) >= 3)


def calm(path):
    """→ [zone at position]: where 420-560 px of cover words stand on calm ground, one position a zone;
    None for a plain colour from edge to edge, which is no picture"""
    import cover_build as cb
    from PIL import Image
    with Image.open(path) as im:
        w, h = im.size
    spots = ("50% 0%", "50% 100%", "50% 50%") if w * cb.H < h * cb.W else ("0% 50%", "100% 50%", "50% 50%")
    out = {}
    for at in spots:
        page = cb.placed(path, at)
        if cb.ground_under(page, {"x": 0, "y": 0, "w": cb.W, "lines": ["x"], "size": cb.H}, "claim")[2] < FLAT:
            return None
        for zone, (x, y, zw, zh) in ZONES.items():
            if zone in out:
                continue
            spread, edges = cb.ground_under(page, {"x": x, "y": y, "w": zw, "lines": ["x"], "size": zh}, "claim")[2:]
            if spread <= cb.BUSY and edges <= cb.EDGES:
                out[zone] = at
    return [f"{z} at {at}" for z, at in out.items()]


def plain_top(path):
    """the top edge is one colour, by cover_build.grounded's own test: the ground can go on in it"""
    import cover_build as cb
    from PIL import Image, ImageStat
    with Image.open(path) as im:
        im = im.convert("RGB")
    e = max(2, min(im.size) // 60)
    return max(ImageStat.Stat(im.crop((0, e, im.width, 2 * e))).stddev) < cb.PLAIN


def measure(path):
    from PIL import Image
    with Image.open(path) as im:
        if min(im.size) < SMALL:
            return {"words": 0, "use": None, "calm": []}
    words = lettering(path)
    if words is None or words > LETTERED:
        return {"words": words, "use": None, "calm": []}
    spots = calm(path)
    use = None if spots is None else "calm" if spots else "ground" if plain_top(path) else "strip"
    return {"words": words, "use": use, "calm": spots or []}


def shelf(pictures, keep=True):
    """[{id, src, note, file}] → the ones a cover can use, each with `use` (calm | ground | strip) and `calm` (where the words go)"""
    try:
        kept = json.loads(KEPT.read_text())
        kept = kept["pictures"] if kept.get("version") == VERSION else {}
    except (OSError, ValueError, KeyError):
        kept = {}
    out, new = [], False
    for p in pictures:
        try:
            key = hashlib.sha256(Path(p["file"]).read_bytes()).hexdigest()[:16]
            if key not in kept:
                row = {"id": p["id"], **measure(p["file"])}
                if row["words"] is None:                 # no tesseract here: not measured, so not kept and not offered
                    continue
                kept[key], new = row, True
        except Exception:                                # noqa: BLE001 — a picture that cannot be read is only not offered
            continue
        if kept[key]["use"]:
            out.append({**p, "use": kept[key]["use"], "calm": kept[key]["calm"]})
    if new and keep:
        KEPT.parent.mkdir(parents=True, exist_ok=True)
        KEPT.write_text(json.dumps({"version": VERSION, "pictures": kept}, indent=1, sort_keys=True) + "\n")
    return out


def offer(slug, story="", most=MOST):
    """the pictures this cover is offered: those that blend in before the strips, a note that shares a word with the story first, then in
    an order that differs from post to post, so the whole shelf comes round"""
    said = {w for w in re.findall(r"[a-z]{5,}", story.lower())}
    def rank(p):
        near = len(said & set(re.findall(r"[a-z]{5,}", (p["note"] or "").lower())))
        return (p["use"] == "strip", -near, hashlib.sha256(f"{slug}{p['id']}".encode()).hexdigest())
    return sorted(shelf(unused()), key=rank)[:most]


def line(p):
    where = {"ground": "on a ground", "strip": "as a strip"}.get(p["use"]) or "words " + ", ".join(p["calm"][:2])
    return f"- {p['src']} · {where}" + (f" · note: {p['note'][:160]}" if p["note"] else "")


def sheet(rows, to):
    """the offered pictures, whole and large enough to judge (about 1,000 tokens), each under its id"""
    from PIL import Image, ImageDraw
    if not rows:
        return None
    tw, th, g = 232, 200, 6
    out = Image.new("RGB", (COLS * (tw + g) + g, -(-len(rows) // COLS) * (th + 20 + g) + g), (246, 246, 246))
    dr = ImageDraw.Draw(out)
    for k, p in enumerate(rows):
        x, y = g + (k % COLS) * (tw + g), g + (k // COLS) * (th + 20 + g)
        with Image.open(p["file"]) as im:
            im = im.convert("RGB")
            im.thumbnail((tw, th))
            out.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        dr.text((x + 2, y + th + 3), p["id"], fill=(30, 30, 30), font_size=13)
    out.save(to, quality=85)
    return to


def unused():
    import schedule
    taken = schedule._taken()
    return [{"id": b["id"], "note": b.get("note") or "", "src": f"studio/artwork/bm-{b['id']}/{b['_imgs'][0]}", "file": b["_dir"] / b["_imgs"][0]}
            for b in schedule._bookmarks() if b["id"] not in taken and b["_imgs"]]


if __name__ == "__main__":
    have = unused()
    rows = shelf(have)
    for r in rows:
        print(f"{r['id']}: {r['use']} {', '.join(r['calm'])}".rstrip())
    print(f"{len(have)} unused pictures · {sum(r['use'] == 'calm' for r in rows)} carry a cover's words as they are · "
          f"{sum(r['use'] == 'ground' for r in rows)} on a ground · "
          f"{sum(r['use'] == 'strip' for r in rows)} as a strip · {len(have) - len(rows)} taste only (lettering or no picture)")
