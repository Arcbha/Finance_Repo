#!/usr/bin/env python3
"""Creative trials in Studio (Archit, 30 December 2026): finished experiments shown on their own page of RM Inbox, apart from the feed.

A trial is data in one folder, studio/creative-trials/, and nothing else in the studio reads it: no preview index, schedule, job, build queue, palette or
sameness register, usage ledger or Analytics. Nothing is rendered or bought here: `add` copies pictures that a finished run left behind.

  creative_trials.py add entry.json <folder>    entry: the trial in the form below; every "from" names a file in <folder>. Pictures become JPEG
  creative_trials.py score scores.json          {slug: {copy, visual, reader}}: the two scorecards of a trial, never added up into one
  creative_trials.py check                      the promises: every file is there, nothing is oversized, no trial stands in the feed's own registers

Contract (RM Inbox reads it): studio/schedule/README.md § Creative trials."""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOX = "studio/creative-trials"
MUST = ("slug", "title", "subject", "when", "certified", "certification", "editorial", "slides", "grid", "covers", "corrections", "influence", "references", "cost")
FEED = ("studio/previews/index.json", "studio/carousels/palettes.json", "studio/carousels/sameness.json", "studio/carousel-usage.json", "studio/post-tokens.json",
        "studio/schedule/recurring.json", "studio/artwork/status.json")
VERDICTS = {"loved", "fine", "wrong"}
MAX = 5_000_000
MARKS = {"good", "partial", "weak", "hold", "unknown"}
COPY = ("Headline is clear", "Headline makes you swipe", "Why it matters to the reader", "Facts and figures", "How it works", "The other side", "Each slide adds something", "Ending")
VISUAL = ("Cover idea fits this story", "Reads at grid size", "Could not be another story's cover", "Slide 2", "Inner pictures vary and teach", "Words and picture say one thing", "Saved artwork used")


def rj(p, other=None):
    return json.loads(p.read_text()) if p.is_file() else other


def files(t):
    """every file a trial's entry shows"""
    out = [t["grid"]] + [s[k] for s in t["slides"] for k in ("src", "poster") if s.get(k)] + [c["src"] for c in t["covers"] + t["corrections"]]
    return out + ([t["film"]["src"]] if t.get("film") else []) + [r["src"] for r in t["references"] if r.get("src")]


def add(entry, folder, root=ROOT):
    from PIL import Image
    t, box = json.loads(Path(entry).read_text()), root / BOX
    if not re.fullmatch(r"[a-z]+-\d{4}-\d\d-\d\d(?:-v\d+)?", t["slug"]):
        raise SystemExit(f"not a trial's name: {t['slug']}")
    home = box / t["slug"]
    shutil.rmtree(home, ignore_errors=True)
    home.mkdir(parents=True)

    def put(x, key="src"):
        src, name = Path(folder) / x.pop("from" if key == "src" else f"{key}_from"), x.pop("as" if key == "src" else f"{key}_as")
        if src.suffix == ".mp4":
            shutil.copyfile(src, home / name)
        else:
            im = Image.open(src).convert("RGB")
            if im.width > 1600:
                im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
            im.save(home / name, quality=86, optimize=True)
        x[key] = f"{t['slug']}/{name}"
    for x in [*t["slides"], *t["covers"], *t["corrections"], *([t["film"]] if t.get("film") else [])]:
        put(x)
        if "poster_from" in x:
            put(x, "poster")
    grid = {"from": t.pop("grid"), "as": "grid.jpg"}
    put(grid)
    t["grid"] = grid["src"]
    index = rj(box / "index.json", {"version": 1, "trials": []})
    index["trials"] = sorted([x for x in index["trials"] if x["slug"] != t["slug"]] + [t], key=lambda x: x["finished"], reverse=True)
    (box / "index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n")
    print(f"{t['slug']}: {len(files(t))} files shown")


def card_problems(t):
    """words and pictures are judged apart: a good picture never lifts a weak line. Every mark names the slides it was read from; what nobody has looked at is "unknown"."""
    s, out = t.get("scores"), []
    if not s:
        return ["no scorecards"]
    for k, names in (("copy", COPY), ("visual", VISUAL)):
        card = s.get(k) or {}
        rows = card.get("rows") or []
        if tuple(r.get("what") for r in rows) != names or not card.get("by") or not card.get("about"):
            out.append(f"its {k} scorecard is not whole")
            continue
        for r in rows:
            n = r.get("slides") or []
            if r.get("mark") not in MARKS or not str(r.get("why") or "").strip():
                out.append(f"{k}, {r['what']}: no mark with its reason")
            elif (r["mark"] == "unknown") == bool(n) or not all(isinstance(x, int) and 1 <= x <= len(t["slides"]) for x in n):
                out.append(f"{k}, {r['what']}: a mark names the slides it was read from, and unknown names none")
    r = s.get("reader") or {}
    if "current" not in r or not r.get("note") or r.get("score") is None and r["current"]:
        out.append("its reader score does not say which version was read")
    return out


def score(path, root=ROOT):
    box, got = root / BOX, json.loads(Path(path).read_text())
    index = rj(box / "index.json")
    if gone := set(got) - {t["slug"] for t in index["trials"]}:
        raise SystemExit(f"not a trial: {', '.join(sorted(gone))}")
    for t in index["trials"]:
        if t["slug"] in got:
            t["scores"] = got[t["slug"]]
            if bad := card_problems(t):
                raise SystemExit(f"{t['slug']}: {'; '.join(bad)}")
    (box / "index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(got)} trials scored")


def problems(root=ROOT):
    box, out = root / BOX, []
    index = rj(box / "index.json", {"version": 1, "trials": []})
    for t in index["trials"]:
        if gone := [k for k in MUST if k not in t]:
            out.append(f"{t.get('slug')}: no {', '.join(gone)}")
            continue
        out += [f"{t['slug']}: {x}" for x in card_problems(t)]
        for f in files(t):
            at = root / f if f.startswith("bookmarks/") else box / f
            if not at.is_file() or not at.resolve().is_relative_to((root / ("bookmarks" if f.startswith("bookmarks/") else BOX)).resolve()):
                out.append(f"{t['slug']}: {f} is not there")
            elif at.stat().st_size > MAX:
                out.append(f"{t['slug']}: {f} is over {MAX // 1_000_000} MB")
        for reg in FEED:
            if (root / reg).is_file() and re.search(rf'"{re.escape(t["slug"])}"', (root / reg).read_text()):
                out.append(f"{t['slug']} stands in {reg}: a trial never enters the feed's registers")
        for kind in ("carousels", "posters", "previews/carousels"):
            if (root / "studio" / kind / t["slug"]).exists():
                out.append(f"{t['slug']} has a folder in studio/{kind}: a trial lives in {BOX} only")
    known = {t["slug"] for t in index["trials"]}
    for f in sorted((box / "ratings").glob("*.json")):
        r = rj(f, {})
        if f.stem not in known or r.get("slug") != f.stem or r.get("verdict") not in VERDICTS:
            out.append(f"ratings/{f.name}: not a rating of a trial")
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["add"] and len(sys.argv) == 4:
        add(*sys.argv[2:4])
    elif sys.argv[1:2] == ["score"] and len(sys.argv) == 3:
        score(sys.argv[2])
    elif sys.argv[1:] == ["check"]:
        bad = problems()
        print("\n".join(f"✗ {x}" for x in bad) or "✓ creative trials: complete, and apart from the feed")
        sys.exit(bool(bad))
    else:
        sys.exit(__doc__)
