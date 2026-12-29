#!/usr/bin/env python3
"""engine/picture_limits.py — how many pictures one post may buy, counted on its receipts, so a new build request does not start from nought.

Behind switch 30_creative_approaches (off). Today a refused slide picture is bought again at most once in a build request
(repair_round.pictures_again); a second request starts a new count. engine/seedream.py, where every picture is bought, asks refuse() before
a request leaves. A picture found on disk is never a purchase and never reaches this.

    python3 engine/picture_limits.py <slug>        what the post has bought and what is left"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

COVER, AGAIN_SLIDE, AGAIN_POST, USD = 3, 1, 2, 0.20       # two cover options and one more; one correction a slide, two a post; estimated dollars


def bought(root, slug):
    """the post's own receipts, and the requests whose answer never came (they may have been billed) → [{"slide", "model"}]"""
    out = []
    for target, at in (("cover", root / "studio/posters" / f"{slug}-cover/assets/seedream"), ("slide", root / "studio/carousels" / slug / "assets/seedream")):
        for f in sorted(at.glob("*.seedream.json")) + sorted(x for x in at.glob("*.seedream-sent.json") if not x.with_name(x.name.replace("-sent", "")).exists()):
            try:
                r = json.loads(f.read_text())
            except (OSError, ValueError):
                r = {}
            out.append({"slide": 1 if target == "cover" else r.get("slide_number") or 0, "model": r.get("model"), "name": f.name.split(".seedream")[0]})
    return out


def spent(rows):
    import seedream
    return round(sum(seedream.estimate(2048 * 1152, 0 if r["model"] == seedream.FLASH else 1, r["model"] or seedream.MODEL) for r in rows), 4)


def refuse(root, slug, target, slide=None, cost=0.0):
    """→ "" or why this picture is not bought"""
    rows = bought(Path(root), slug)
    if target == "cover":
        have = sum(r["slide"] == 1 for r in rows)
        if have >= COVER:
            return f"{have} cover pictures were bought for this post: at most {COVER}"
    elif target == "slide":
        inner = [r["slide"] for r in rows if r["slide"] != 1]
        have, again = inner.count(slide), len(inner) - len(set(inner))
        if have > AGAIN_SLIDE:
            return f"slide {slide} already had its {AGAIN_SLIDE} corrected picture"
        if have and again >= AGAIN_POST:
            return f"this post already had {again} corrected pictures: at most {AGAIN_POST}"
    if (total := spent(rows) + cost) > USD:
        return f"pictures for this post would come to an estimated ${total:.3f}: at most ${USD:.2f}"
    return ""


def main(argv):
    if len(argv) != 1:
        print(__doc__); return 2
    rows = bought(ROOT, argv[0])
    print("\n".join(f"slide {r['slide']}: {r['name']} · {r['model']}" for r in rows) or "no picture bought")
    print(f"estimated ${spent(rows):.3f} of ${USD:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
