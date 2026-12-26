#!/usr/bin/env python3
"""engine/small_review.py — the Sonnet review with its pictures at reading size and the second half on its own (2026-12-24, plan step 3).

Measured on 21 inline reviews of 23-24 December: 47,000 to 51,000 tokens each. A 1080 × 1350 slide is about 1,870 tokens, eight of them
15,000, and the second question (freshness, facts, cover loop) went to the same conversation, so all eight were read again. Now
  · the blind reading sees every slide at 768 × 960: about 980 tokens each, the 28 px type still 20 px high;
  · the second question goes to a new conversation (claude_stream's "fresh"): it gets one sheet of the slides, slide 3 at reading size (its
    picture is described for the record), the recent posts, the loop strip and the desk pack, which holds every printed word. The blind
    reading's own answer is put at its end ("reading"), so the desk can finish the lines the reader stumbled on.
The order stays: the facts leave only after the blind reading has come back, and the reading never sees them. The same questions, the
same keys, the same code reads the answer. engine/recheck.py's second look is made small the same way.

On for posts named in studio/model-routing.json economics.budget.phase_slugs "21_small_review"; works on top of "11_inline_review" only.
RM_SMALL_REVIEW=0|1 overrides the switch.   python3 engine/small_review.py <slug>  → what the review would send, about how many tokens
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

PHASE = "21_small_review"
SLIDE_W, RECENT_W, TILE_W, ACROSS = 768, 1120, 380, 4
PAIRS_W = 660                                          # two slides a row: 330 px each, still larger than on the sheet of recent posts
AGAIN = "Your blind reading is saved and stays as it is. Now judge the same slides against what you could not see before."
SHORT = "\nBe brief: every sentence you write has at most 20 words, and nothing comes before or after the JSON object."


def on(slug):
    if os.environ.get("RM_SMALL_REVIEW") in ("0", "1"):
        return os.environ["RM_SMALL_REVIEW"] == "1"
    import post_budget
    return post_budget.phase_on(PHASE, slug)


def small(path, folder, width, name=None):
    """the picture at this width, never enlarged"""
    from PIL import Image
    with Image.open(path) as im:
        im = im.convert("RGB")
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        out = folder / (name or f"{Path(path).stem}-small.png")
        im.save(out, **({"quality": 88} if out.suffix == ".jpg" else {}))
    return out


def sheet(slides, folder):
    """[(number, picture)] → one sheet, four across, each tile numbered above its slide"""
    from PIL import Image, ImageDraw, ImageFont
    tiles = []
    for n, p in slides:
        with Image.open(p) as im:
            tiles.append((n, im.convert("RGB").resize((TILE_W, round(im.height * TILE_W / im.width)), Image.LANCZOS)))
    gap, head = 12, 30
    high, cols = max(t.height for _, t in tiles), min(ACROSS, len(tiles))
    rows = -(-len(tiles) // cols)
    out = Image.new("RGB", (cols * TILE_W + (cols - 1) * gap, rows * (high + head)), "white")
    pen = ImageDraw.Draw(out)
    for i, (n, t) in enumerate(tiles):
        x, y = (i % cols) * (TILE_W + gap), (i // cols) * (high + head)
        pen.text((x + 4, y + 3), f"Slide {n}", fill="black", font=ImageFont.load_default(20))
        out.paste(t, (x, y + head))
    f = folder / "slides-sheet.jpg"
    out.save(f, quality=88)
    return f


def shrink(messages, folder):
    """the review's two messages ([{text, images: [{label, path}]}], paths repo-relative or absolute) → the small ones. One message (a
    review that is not combined) only gets the smaller slides"""
    root = folder.parents[3]                               # …/studio/carousels/<slug>/cold-read
    full = lambda p: Path(p) if Path(p).is_absolute() else root / p  # noqa: E731
    rel = lambda p: str(p.relative_to(root))  # noqa: E731
    first, rest = messages[0], messages[1:]
    slides = [(int(im["label"].split()[-1]), full(im["path"])) for im in first["images"]]
    reading = {n: small(p, folder, SLIDE_W) for n, p in slides}
    out = [{**first, "images": [{"label": f"Slide {n}", "path": rel(reading[n])} for n, _ in slides]}]
    if not rest:
        return out
    second = rest[0]
    third = [{"label": "Slide 3", "path": rel(reading[3])}] if 3 in reading else []
    size = {"Recent posts": (RECENT_W, "recent-small.jpg"), "Measured pairs": (PAIRS_W, "pairs-small.jpg")}
    others = [{**im, "path": rel(small(full(im["path"]), folder, *size[im["label"]]))} if im["label"] in size else im for im in second["images"]]
    nums = ", ".join(str(n) for n, _ in slides)
    intro = (f"You read slide(s) {nums} of this carousel blind; that reading is saved, stays as it is, and stands at the end of this message. "
             f"The sheet \"Slides\" above shows slide(s) {nums} again, small: judge the pictures on it{', and slide 3 on its larger copy' if third else ''}, "
             "and take a word that is too small to read from the desk pack. The slides are printed large: never report small type.")
    text = second["text"]
    text = text.replace(AGAIN, intro) if AGAIN in text else f"{intro}\n{text}"
    head, mark, pack = text.partition("\n\n=== DESK PACK ===\n")
    out.append({**second, "text": head + SHORT + mark + pack, "fresh": True, "reading": True,
                "images": [{"label": "Slides", "path": rel(sheet(slides, folder))}, *third, *others]})
    return out


def picture_tokens(path):
    """off the receipts: rechecks of 1, 2, 3 and 4 slides differ by about 1,870 tokens a 1080 × 1350 slide, so width × height / 780"""
    from PIL import Image
    with Image.open(path) as im:
        return round(im.width * im.height / 780)


def estimate(messages, root=ROOT, answers=(1_800, 3_200)):
    """→ tokens of the whole review, an estimate to compare shapes with: pictures as above, text at 4 characters a token, 700 for the
    command line's own words, and the usual length of the two answers. The receipt of a real review is the measurement."""
    total, seen = 0, 0
    for m, answer in zip(messages, answers):
        size = 700 + len(m["text"]) // 4 + sum(picture_tokens(root / im["path"]) for im in m["images"])
        total += size + answer + (0 if m.get("fresh") or not seen else seen - 700)
        seen = size + answer
    return total


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    import cold_read
    for flag, name in (("0", "as it was"), ("1", "small")):
        os.environ["RM_SMALL_REVIEW"] = flag
        got = cold_read.inline_messages(argv[1], True)
        print(f"{name}: about {estimate(got):,} tokens · " + " | ".join(
            f"{len(m['images'])} pictures {sum(picture_tokens(ROOT / im['path']) for im in m['images']):,} + {len(m['text']) // 4:,} text" for m in got))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
