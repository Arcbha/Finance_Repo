#!/usr/bin/env python3
"""What earlier trials looked like, for the next trial's machine (E-638).

A trial starts from main, where no earlier trial is recorded, so three posts of one night were each compared with older posts and never with
each other: two of their pages stood at 0.977 and all four covers had a pink to lilac ground, and every check passed. Here a finished trial is
kept small (history/<post>/), and `restore` lays it out on the next trial's machine where the usual checks look. Nothing of that is committed,
so the posts for the feed never see a trial.

    memory.py add <record>       a finished build's record → history/<post>/ (slides as JPEG, its colours, elements, cover order, shortlist ids)
    memory.py restore [<post>]   on the build machine (or in a test copy): history → the places the checks read. The post itself is left out
    memory.py compare <post>     what the post was compared with, and what was not assessed and why → JSON on stdout
"""
import contextlib
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HISTORY = HERE / "history"
sys.path.insert(0, str(ROOT / "engine"))


def rj(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


def wj(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, indent=1, ensure_ascii=False) + "\n")


def add(record):
    """from a build's record: only what the checks read. Bookmarks by id, never their pictures or notes"""
    from PIL import Image
    import likeness
    record = Path(record) / "studio" if (Path(record) / "studio").is_dir() else Path(record) / "repo/studio"
    for d in sorted((record / "carousels").glob("*")):
        pages = sorted((d / "out").glob("*.png"))
        if len(pages) < 3:
            continue
        box = HISTORY / d.name
        box.mkdir(parents=True, exist_ok=True)
        for f in pages:
            Image.open(f).convert("RGB").save(box / f"{f.stem}.jpg", quality=88)
        cover = record / "posters" / f"{d.name}-cover"
        spec, poster, short = rj(cover / "cover-spec.json"), rj(cover / "poster.json"), rj(d / "artwork-shortlist.json")
        if not (d / "out/01.png").is_file() and (cover / "poster.jpg").is_file():           # a moving cover: its still
            Image.open(cover / "poster.jpg").convert("RGB").resize((1080, 1350)).save(box / "01.jpg", quality=88)
        pick = poster.get("chosenOption") or spec.get("chosen")
        o = next((x for x in spec.get("options") or [] if x.get("id") == pick), {})
        order = (o.get("art") or {}).get("order") or {}
        slides = rj(d / "carousel.json").get("slides") or []
        wj(box / "keep.json", {
            "at": short.get("at") or poster.get("created", ""), "urls": (rj(d / "subject.json").get("urls") or [])[:1],
            "palette": [{"slide": n, "look": None, **{k: s["palette"][k] for k in ("ground", "accent") if k in s["palette"]}} for n, s in enumerate(slides, 1) if s.get("palette")],
            "elements": rj(record / "carousels/sameness.json").get("posts", {}).get(d.name, {}).get("phrases", []),
            "cover": {"id": pick, "approach": o.get("approach", ""), "order": {k: order[k] for k in ("medium", "view", "shows") if k in order}},
            "shortlist": [x["id"] for x in short.get("pictures", [])], "cover_composition": short.get("cover_composition"),
            "ways": likeness.ways(record.parent, d.name)})
        print("kept:", d.name, len(pages), "slides")


def restore(slug="", history=None, root=None):
    """→ the posts laid out, oldest first. root: another copy of the repository, for tests"""
    from PIL import Image
    import sameness
    root = Path(root or ROOT)
    done, reg_at = [], root / "studio/carousels/palettes.json"
    reg = rj(reg_at)
    rows = sorted(((rj(b / "keep.json"), b) for b in Path(history or HISTORY).glob("*/")), key=lambda x: (x[0].get("at", ""), x[1].name))
    for keep, box in rows:
        name, pages = box.name, sorted(box.glob("[0-9]*.jpg"))
        if name == slug or not keep or len(pages) < 3:
            continue
        d = root / "studio/carousels" / name
        (d / "out").mkdir(parents=True, exist_ok=True)
        ims = []
        for f in pages:
            im = Image.open(f).convert("RGB")
            im.save(d / "out" / f"{f.stem}.png", compress_level=1)
            ims.append(im.resize((432, 540)))
        sheet = Image.new("RGB", (4 * 440, -(-len(ims) // 4) * 548), "white")
        for k, im in enumerate(ims):
            sheet.paste(im, (k % 4 * 440, k // 4 * 548))
        sheet.save(d / "contact.jpg", quality=85)
        wj(d / "subject.json", {"slug": name, "urls": keep["urls"]})                      # two stories of one day stay two stories (engine/story.py)
        if keep.get("ways"):
            wj(d / "ways.json", keep["ways"])                                              # how each slide was built (engine/likeness.py)
        if keep["shortlist"]:
            wj(d / "artwork-shortlist.json", {"at": keep["at"], "pictures": [{"id": i} for i in keep["shortlist"]], "cover_composition": keep.get("cover_composition")})
        if keep["cover"].get("order"):
            c = keep["cover"]
            wj(root / "studio/posters" / f"{name}-cover/cover-spec.json", {"chosen": c["id"], "options": [{"id": c["id"], "approach": c["approach"], "art": {"order": c["order"]}}]})
        # marked for what it is, as its own request once was: counted as posts of the feed, four trials took the share of the editor's artwork from 80 % to 40 %
        # and a finished carousel was refused for it (evening-2026-12-30-v2, E-650)
        wj(root / "studio/schedule/build" / f"build-trial-{name}.json", {"slug": name, "kind": name.split("-")[0], "by": "chat", "controller_test": True, "status": "done",
                                                                          "why": "TEST BUILD: an earlier unpublished trial, laid out for comparison only."})
        reg.pop(name, None)
        reg[name] = keep["palette"]
        wj(reg_at, reg)
        if keep["elements"] and root == ROOT:                                              # matched again: each machine had numbered its own shapes alike
            with contextlib.redirect_stdout(io.StringIO()):
                sameness.record(name, "\n".join(keep["elements"]))
        done.append(name)
    return done


def restored(path):
    """a file `restore` made on this machine, which is not part of the build's own record"""
    if re.match(r"studio/schedule/build/build-trial-", str(path)):
        return True
    m = re.match(r"studio/(?:carousels|posters)/([^/]+?)(?:-cover)?/", str(path))
    return bool(m and (HISTORY / m[1]).is_dir())


def compare(slug):
    """the comparison as it stands on this machine, in words a report can carry. What could not be compared is said, never left out"""
    import art_direction
    import carousel
    import sameness
    car = sameness.CAR
    posts = sameness.recent(slug, sameness.WINDOW)
    pages = lambda p: sorted((car / p / "out").glob("*.png"))                              # noqa: E731
    still = lambda p: next((f for f in (car / p / "out/01.png", ROOT / f"studio/posters/{p}-cover/poster.jpg") if f.is_file()), None)      # noqa: E731
    missing = {p: "no rendered slides" for p in posts if len(pages(p)) < 3}
    if len(pages(slug)) < 3:
        missing[slug] = "this post has no rendered slides"
    covers, unread = art_direction.recent_covers(slug)
    out = {"post": slug, "compared_with": [p for p in posts if p not in missing], "trials_among_them": [p for p in posts if (HISTORY / p).is_dir()], "not_assessed": missing,
           "slides": [{"post": o, "mean_of_three": m, "nearest": [int(b[1]), int(b[2]), round(b[0], 3)], "alike": m >= sameness.ECHO_POST or b[0] >= sameness.ECHO_PAIR}
                      for o, m, b in sameness.echo(slug)],
           "cover": [], "covers_in_words": [c["post"] for c in covers], "covers_without_an_order": unread}
    if still(slug):
        mine = sameness._desc(still(slug))
        out["cover"] = [{"post": p, "likeness": round(float(mine @ sameness._desc(still(p))), 3) if still(p) else "no still of its cover"} for p in posts]
        spec = rj(car / slug / "carousel.json").get("slides") or rj(HISTORY / slug / "keep.json").get("palette") or []
        ground = lambda rows: next((r["ground"] for r in rows if r.get("slide") == 1), "")   # noqa: E731
        g = ((spec[0].get("palette") or spec[0]).get("ground") if spec else "") or ""
        reg = rj(sameness.PALETTE_REG)
        for c in out["cover"]:
            if g and (h := ground(reg.get(c["post"], []))):
                c.update(grounds=[g, h], colour_distance=round(carousel.delta_e(g, h)))
    # the same reading a person makes: a recolour or a new prop is no difference, every inner slide against every inner slide, a moving cover at three moments (E-639)
    import tempfile
    import likeness
    with tempfile.TemporaryDirectory() as tmp:
        def seen(p):
            way, film = likeness.ways(ROOT, p), ROOT / f"studio/posters/{p}-cover/loop.mp4"
            stills = ([still(p)] if still(p) else []) + (likeness.film(film, Path(tmp) / p) if film.is_file() else [])
            inner = [f for f in pages(p) if f.stem != "01"][:-1]
            return {1: [likeness.seen(f, way.get(1)) for f in stills], **{int(f.stem): [likeness.seen(f, way.get(int(f.stem)))] for f in inner}}
        mine = seen(slug) if len(pages(slug)) >= 3 else {}
        out["design"] = [{"post": p, "cover_moments": len(theirs[1]), **{k: v for k, v in likeness.posts(mine, theirs).items() if k != "inner"}}
                         for p in out["compared_with"] if mine for theirs in [seen(p)]]
    ours = [x["id"] for x in rj(car / slug / "artwork-shortlist.json").get("pictures", [])]
    out["offered_again"] = {p: sorted(set(ours) & {x["id"] for x in rj(car / p / "artwork-shortlist.json").get("pictures", [])}) for p in posts
                            if (car / p / "artwork-shortlist.json").is_file()}
    return out


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        print(json.dumps(compare(sys.argv[2]), indent=1, ensure_ascii=False))
    elif sys.argv[1] == "restore":
        print("earlier trials laid out:", restore(*sys.argv[2:3]))
    else:
        add(sys.argv[2])
