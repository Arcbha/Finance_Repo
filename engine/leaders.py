#!/usr/bin/env python3
"""Famous business → its leader's real face (editor 2026-12-11, COVER-PLAYBOOK §7h, E-097; early check E-098).

One matcher for every place that asks "does this story need a leader's face?":
  python3 engine/leaders.py need <slug>       which groups the story names, with example faces (exit 0 either way)
  python3 engine/leaders.py strategy <slug>   BEFORE cover options: cover-strategy.md (or carousel.json/poster.json leaderFace)
                                              must name the face or a reasoned `leaderFace none` — exit 1 otherwise
  python3 engine/leaders.py check <slug>      the publish gate "Business face" (also called by carousel.py)
The story text is the post's notes.md + carousel.json (+ cover-strategy.md for `need`/`strategy`); studio/leaders.json is the list.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SINCE = "2026-12-11"
NONE_WORDS = 8


def groups():
    p = ROOT / "studio/leaders.json"
    return json.loads(p.read_text())["groups"] if p.exists() else []


def post_dir(slug):
    slug = slug.removesuffix("-cover")
    for k in ("studio/carousels", "studio/posters"):
        if (ROOT / k / slug).is_dir():
            return ROOT / k / slug
    return None


def read(p):
    return p.read_text(errors="ignore") if p and p.is_file() else ""


def hits(text):
    t = text.lower()
    return [g for g in groups() if any(re.search(r"\b" + re.escape(k.strip().lower()) + r"\b", t) for k in g["match"])]


def applies(slug):
    m = re.search(r"\d{4}-\d{2}-\d{2}", slug)
    return not m or m.group(0) >= SINCE


def leader_face(d):
    for name in ("carousel.json", "poster.json"):
        try:
            lf = json.loads(read(d / name) or "{}").get("leaderFace")
        except ValueError:
            lf = None
        if lf:
            return lf
    return {}


def story_hits(d, with_strategy=False):
    text = read(d / "notes.md") + read(d / "carousel.json")
    if with_strategy:
        text += read(d / "cover-strategy.md")
    return hits(text)


def check(d):
    """the publish gate: (applies, ok, seen)"""
    hit = story_hits(d)
    if not hit:
        return False, True, "no listed business in the story"
    lf = leader_face(d)
    names = ", ".join(g["name"] for g in hit)
    if lf.get("none"):
        ok = len(str(lf["none"]).split()) >= NONE_WORDS
        return True, ok, f"{names}: " + ("no leader face, reason given" if ok else f"leaderFace.none needs a reason of ≥ {NONE_WORDS} words")
    ph = lf.get("photo") or ""
    ok = bool(lf.get("person")) and bool(lf.get("source")) and bool(ph) and (d / ph).exists()
    return True, ok, f"{names}: " + (f"{lf.get('person')} · slide {lf.get('slide', 1)}" if ok else
                                     "leaderFace {person, slide, photo (file in the post's assets/), source URL} missing or the file is absent")


def strategy(d):
    """before the cover options: the face is named in the strategy (or recorded), not discovered at the final audit"""
    hit = story_hits(d, with_strategy=True)
    if not hit:
        return True, "no listed business in the story"
    lf = leader_face(d)
    if lf.get("none") and len(str(lf["none"]).split()) >= NONE_WORDS:
        return True, "leaderFace.none with a reason"
    if lf.get("person"):
        return True, f"leaderFace {lf['person']}"
    plan = read(d / "cover-strategy.md").lower()
    faces = [f for g in hit for f in g["faces"]]
    named = [f for f in faces if re.sub(r"\s*\(.*\)", "", f).lower() in plan]
    if named:
        return True, f"cover-strategy names {', '.join(named)}"
    m = re.search(r"no leader face:\s*(.+)", plan)
    if m and len(m.group(1).split()) >= NONE_WORDS:
        return True, "cover-strategy gives a no-leader-face reason"
    return False, (f"the story names {', '.join(g['name'] for g in hit)} — cover-strategy.md must name the leader whose real photo "
                   f"carries the cover or a slide (e.g. {', '.join(faces[:4])}), or a line `No leader face: <≥ {NONE_WORDS}-word reason>` "
                   f"(COVER-PLAYBOOK §7h)")


def need_line(slug):
    """one line for the context pack / briefs; '' when nothing applies"""
    d = post_dir(slug)
    if not d or not applies(slug):
        return ""
    hit = story_hits(d, with_strategy=True)
    if not hit:
        return ""
    lf = leader_face(d)
    got = f" · recorded: {lf.get('person') or 'none — ' + str(lf.get('none'))[:60]}" if lf else " · not recorded yet"
    return ("Leader face REQUIRED (COVER-PLAYBOOK §7h): " + "; ".join(f"{g['name']} → {', '.join(g['faces'][:3])}" for g in hit)
            + " — a real photo of the leader that fits this story on the cover or a slide, carousel.json leaderFace" + got)


def main(argv):
    if len(argv) != 3 or argv[1] not in ("need", "strategy", "check"):
        sys.exit(__doc__)
    cmd, slug = argv[1], argv[2]
    d = post_dir(slug)
    if not d:
        sys.exit(f"no post folder for {slug}")
    if not applies(slug):
        print(f"✓ {slug}: before {SINCE}, rule not applied"); return 0
    if cmd == "need":
        print(need_line(slug) or "no listed business in the story"); return 0
    if cmd == "strategy":
        ok, seen = strategy(d)
    else:
        _, ok, seen = check(d)
    print(("✓ " if ok else "✗ ") + seen)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
