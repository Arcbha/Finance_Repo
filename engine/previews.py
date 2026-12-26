#!/usr/bin/env python3
"""engine/previews.py — keeps RM Inbox → Studio clean (editor, 2026-11-26: "older versions of the same post should
automatically be removed", plus a Delete button in the app).

    python3 engine/previews.py prune [--dry]     keep only the newest version of each post in studio/previews/index.json
                                                 and delete the preview files of the older ones
    python3 engine/previews.py delete <slug>…    drop these posts from Studio (index entry + preview files)

A "version" is the same post under a variant suffix: <slug>-a … -h, -v2, -alt, -open, -open-hook, -hook3, -mix, -subtitle,
-camera, -broll. A carousel's cover and slide posters (<slug>-cover, <slug>-s3 …) go as soon as their carousel <slug> is in the index. Only the
small preview copies under studio/previews/ are removed; the reel / carousel / poster folders and their renders stay, so
re-running the preview step brings a post back. engine/preview.py, carousel.py and poster.py call prune() after every
write; RM Inbox's Delete button edits index.json and removes the same files directly.
"""
import json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "studio/previews"
IDX = OUT / "index.json"
VARIANT = re.compile(r"-(?:[a-h]|v\d+|alt\d*|open|hook\d*|mix|subtitle|camera|broll|cover)$")


def family(slug):
    s = slug
    while True:
        t = VARIANT.sub("", s)
        if t == s or not t:
            return s
        s = t


def files_of(e):
    slug = e["slug"]
    if "slides" not in e:                                   # a reel
        return [OUT / f"{slug}.mp4", OUT / f"{slug}.jpg"]
    if e.get("kind") == "poster":
        return [OUT / "posters" / f"{slug}.jpg"]
    return [OUT / "carousels" / slug]


def remove_files(e):
    for f in files_of(e):
        if f.is_dir():
            shutil.rmtree(f)
        else:
            f.unlink(missing_ok=True)


def replaced(slug):
    """→ slugs this carousel says it replaces (carousel.json "replaces")"""
    try:
        old = json.loads((ROOT / "studio/carousels" / slug / "carousel.json").read_text()).get("replaces") or []
    except Exception:
        return []
    return [old] if isinstance(old, str) else list(old)


def prune_index(idx):
    """→ (idx, dropped entries): newest per family per list; a carousel's -cover poster goes when its carousel exists"""
    dropped = []
    for key in ("reels", "carousels"):
        lst = sorted(idx.get(key, []), key=lambda e: e.get("rendered", ""), reverse=True)
        import re as _re
        part = lambda s: _re.match(r"(.+?)(?:-v\d+)?-(?:cover|s\d+)$", s)   # a carousel's cover / slide poster (<slug>[-v2]-cover, <slug>[-v2]-s3)
        slugs = {e["slug"] for e in lst}
        fams = {family(e["slug"]) for e in lst if not part(e["slug"])}
        keep, seen = [], set()
        gone = {r for e in lst for r in replaced(e["slug"])} if key == "carousels" else set()
        for e in lst:
            fam = family(e["slug"]) if key == "reels" else e["slug"]      # E-422: -v2, -v3 of one day are different stories; each keeps its card
            if fam in gone:
                dropped.append(e)                         # a redo that names it under "replaces" shows instead
                continue
            m = part(e["slug"])
            if key == "carousels" and m and (m.group(1) in slugs or family(m.group(1)) in fams):
                dropped.append(e)                         # its carousel shows it; a re-rendered cover never pushes the carousel out (2026-11-29)
                continue
            if fam in seen:
                dropped.append(e)
                continue
            seen.add(fam)
            keep.append(e)
        idx[key] = keep
    return idx, dropped


def write(idx):
    IDX.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")


def prune(dry=False, quiet=False):
    if not IDX.exists():
        return []
    idx, dropped = prune_index(json.loads(IDX.read_text()))
    if not dry:
        for e in dropped:
            remove_files(e)
        if dropped:
            write(idx)
    if not quiet or dropped:
        for e in dropped:
            print(f"{'would drop' if dry else '· dropped older version'} {e['slug']} (→ {family(e['slug'])})")
    return dropped


def delete(slugs):
    idx = json.loads(IDX.read_text())
    gone = []
    for key in ("reels", "carousels"):
        for e in [e for e in idx.get(key, []) if e["slug"] in slugs]:
            remove_files(e); gone.append(e["slug"])
        idx[key] = [e for e in idx.get(key, []) if e["slug"] not in slugs]
    write(idx)
    print(f"✓ removed from Studio: {', '.join(gone) or 'nothing'}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["prune"]:
        prune(dry="--dry" in a)
    elif a[:1] == ["delete"] and len(a) > 1:
        delete(set(a[1:]))
    else:
        print(__doc__)
        sys.exit(2)
