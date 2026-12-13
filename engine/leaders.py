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


ENSEMBLE = re.compile(r"succession|successor|heirs?\b|scions?\b|next generation|next-gen|siblings?|brothers|family (split|feud|"
                      r"settlement|pact|tree)|handover|hand over|three children|children|split the group|realign|partition", re.I)


def face_name(f):
    return f["name"] if isinstance(f, dict) else str(f)


def bare(name):
    return re.sub(r"\s*\(.*\)", "", name).strip()


def suggest(text, g):
    """(faces that fit, together?) — faces whose `for` words the story uses, in list order; every face of the group when the
    story is about them together (succession, a family split, a handover: editor 2026-12-13 — "an Ambani story with scions");
    the group's first face when nothing narrower fits"""
    t = text.lower()
    faces = g["faces"]
    if len(faces) > 1 and ENSEMBLE.search(t):
        return [face_name(f) for f in faces if "archive" not in face_name(f)], True
    named = [face_name(f) for f in faces if bare(face_name(f)).lower() in t]
    fit = [face_name(f) for f in faces if isinstance(f, dict) and any(re.search(r"\b" + re.escape(w.lower()) + r"\b", t) for w in f.get("for", []))]
    pick = list(dict.fromkeys(named + fit))
    return (pick or [face_name(faces[0])]), False


def entries(lf):
    """leaderFace as one {person, slide, photo, source}, a list of them, or {people: [...]} (several faces, 2026-12-13)"""
    if isinstance(lf, list):
        return lf
    if isinstance(lf, dict) and isinstance(lf.get("people"), list):
        return [{**{k: v for k, v in lf.items() if k != "people"}, **p} for p in lf["people"]]
    return [lf] if lf else []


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
    if isinstance(lf, dict) and lf.get("none"):
        ok = len(str(lf["none"]).split()) >= NONE_WORDS
        return True, ok, f"{names}: " + ("no leader face, reason given" if ok else f"leaderFace.none needs a reason of ≥ {NONE_WORDS} words")
    people = entries(lf)
    bad = [str(e.get("person") or "?") for e in people
           if not (e.get("person") and e.get("source") and e.get("photo") and (d / str(e["photo"])).exists())]
    ok = bool(people) and not bad
    if ok:
        return True, True, f"{names}: " + " + ".join(f"{e['person']} · slide {e.get('slide', 1)}" for e in people)
    return True, False, f"{names}: " + (f"photo file or source missing for {', '.join(bad)}" if people else
                                        "leaderFace {person, slide, photo (file in the post's assets/), source URL} — or a list / "
                                        "{people: [...]} for several faces — missing")


def strategy(d):
    """before the cover options: the face is named in the strategy (or recorded), not discovered at the final audit"""
    hit = story_hits(d, with_strategy=True)
    if not hit:
        return True, "no listed business in the story"
    lf = leader_face(d)
    if isinstance(lf, dict) and lf.get("none") and len(str(lf["none"]).split()) >= NONE_WORDS:
        return True, "leaderFace.none with a reason"
    people = [e.get("person") for e in entries(lf) if isinstance(e, dict) and e.get("person")]
    if people:
        return True, f"leaderFace {' + '.join(people)}"
    plan = read(d / "cover-strategy.md").lower()
    faces = [face_name(f) for g in hit for f in g["faces"]]
    named = [f for f in faces if bare(f).lower() in plan]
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
    text = read(d / "notes.md") + read(d / "carousel.json")
    parts = []
    for g in hit:
        pick, together = suggest(text, g)
        roles = {face_name(f): f.get("role") for f in g["faces"] if isinstance(f, dict)}
        who = ", ".join(f"{n} ({roles[n]})" if roles.get(n) else n for n in pick)
        others = [face_name(f) for f in g["faces"] if face_name(f) not in pick]
        parts.append(f"{g['name']} → {'together: ' if together else ''}{who}" + (f" [others: {', '.join(others)}]" if others else ""))
    lf = leader_face(d)
    rec = [e.get("person") for e in entries(lf) if isinstance(e, dict) and e.get("person")]
    got = (f" · recorded: {' + '.join(rec)}" if rec else f" · recorded: none — {str(lf.get('none'))[:60]}"
           if isinstance(lf, dict) and lf.get("none") else " · not recorded yet")
    return ("Leader face REQUIRED (COVER-PLAYBOOK §7h): " + "; ".join(parts)
            + " — the leader(s) THIS story is about, real photos; one face, or two–four in one frame when the story is about them "
              "together (succession, heirs, a split). carousel.json leaderFace (a list for several)" + got)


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
