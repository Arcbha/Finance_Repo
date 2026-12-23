#!/usr/bin/env python3
"""Famous business → its leader's real face (editor 2026-12-11, COVER-PLAYBOOK §7h, E-097; early check E-098).

One matcher for every place that asks "does this story need a leader's face?":
  python3 engine/leaders.py need <slug>       which groups the story names, with example faces (exit 0 either way)
  python3 engine/leaders.py strategy <slug>   BEFORE cover options: cover-strategy.md (or carousel.json/poster.json leaderFace)
                                              must name the face or a reasoned `leaderFace none` — exit 1 otherwise
  python3 engine/leaders.py record <slug>     the controller's art stage: the strategy's face → carousel.json leaderFace + photo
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


def story_text(d):
    """what the post tells: carousel.json alone once its slides cite facts (the cited facts ride on each slide's `fact`), so a
    business named only in an unused fact (test 14: Mahindra in F10, on no slide) asks for no face; notes.md + carousel.json
    otherwise"""
    spec = read(d / "carousel.json")
    try:
        cited = any(isinstance(s, dict) and s.get("cite") for s in json.loads(spec or "{}").get("slides") or [])
    except ValueError:
        cited = False
    return spec if cited else read(d / "notes.md") + spec


def story_hits(d, with_strategy=False):
    text = story_text(d)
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


def strategy(d, plan_text=None):
    """before the cover options: the face is named in the strategy (or recorded), not discovered at the final audit.
    plan_text: a strategy not yet on disk (creative_director checks Opus's answer before anything is written or bought)"""
    hit = hits(story_text(d) + (plan_text or "")) if plan_text is not None \
        else story_hits(d, with_strategy=True)
    if not hit:
        return True, "no listed business in the story"
    lf = leader_face(d)
    if isinstance(lf, dict) and lf.get("none") and len(str(lf["none"]).split()) >= NONE_WORDS:
        return True, "leaderFace.none with a reason"
    people = [e.get("person") for e in entries(lf) if isinstance(e, dict) and e.get("person")]
    if people:
        return True, f"leaderFace {' + '.join(people)}"
    plan = (plan_text if plan_text is not None else read(d / "cover-strategy.md")).lower()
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
    text = story_text(d)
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


UA = {"User-Agent": "rm-studio/1.0 (carousel engine)"}


def wiki_photo(person, business=""):
    """(image URL, page URL) of the person's lead picture on Wikipedia, or (None, None) — no model call, no key. The page of
    the name first; a disambiguation page or no picture → a search for "<person> <business>" (test 17, 2026-12-22: "Anil
    Agarwal" alone is a disambiguation page, so no photo was found and the Business face gate failed)."""
    import urllib.parse
    import urllib.request

    def get(url):
        return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20).read())
    try:
        j = get("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(bare(person).replace(" ", "_")))
        img = (j.get("originalimage") or j.get("thumbnail") or {}).get("source")
        if img and j.get("type") != "disambiguation":
            return img, (j.get("content_urls") or {}).get("desktop", {}).get("page")
    except Exception:                                    # noqa: BLE001 — fall through to the search
        pass
    try:
        q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrlimit": 5,
                                    "gsrsearch": f"{bare(person)} {business}".strip(), "prop": "pageimages|info",
                                    "piprop": "original", "inprop": "url"})
        pages = sorted((get("https://en.wikipedia.org/w/api.php?" + q).get("query") or {}).get("pages", {}).values(),
                       key=lambda p: p.get("index", 99))
        surname = bare(person).split()[-1].lower()
        for p in pages:
            if (p.get("original") or {}).get("source") and surname in p.get("title", "").lower():
                return p["original"]["source"], p.get("fullurl")
    except Exception:                                    # noqa: BLE001 — the caller says no photo was found
        pass
    return None, None


def shelved(person, here):
    """a photo of this person that an earlier post already fetched, checked and used: (file, source) or (None, None). Test 20
    (premarket-2026-12-23-v9, 2026-12-23): Wikipedia gave no photo of Anil Agarwal on that run, two earlier posts held his."""
    for cj in sorted((ROOT / "studio/carousels").glob("*/carousel.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        if cj.parent == here:
            continue
        try:
            lf = json.loads(cj.read_text()).get("leaderFace")
        except (OSError, ValueError):
            continue
        for e in lf if isinstance(lf, list) else [lf] if isinstance(lf, dict) else []:
            f = cj.parent / str(e.get("photo") or "")
            if bare(str(e.get("person") or "")).lower() == bare(person).lower() and e.get("photo") and f.is_file():
                return f, e.get("source") or ""
    return None, None


def record(slug, fetch=wiki_photo):
    """the controller's face step (art stage, before Seedream): what the strategy decided becomes carousel.json leaderFace.
    A named leader → their real photo (Wikipedia's lead picture, upscaled when small) on the story slide that names the
    business, which then needs no Seedream picture; `No leader face: <reason>` → leaderFace.none. Test 15 (2026-12-22): the
    options stopped on the leader check after Opus had answered, and nothing in the controller fetched the face."""
    d = post_dir(slug)
    if not d or not applies(slug) or leader_face(d):
        return "nothing to do"
    hit = story_hits(d)
    if not hit:
        return "no listed business in the story"
    spec = json.loads(read(d / "carousel.json"))
    slides = spec.get("slides") or []
    plan = read(d / "cover-strategy.md")
    m = re.search(r"(?i)no leader face:\s*(.+)", plan)
    if m and len(m.group(1).split()) >= NONE_WORDS:
        spec["leaderFace"] = {"none": m.group(1).strip()}
        (d / "carousel.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
        return "leaderFace none: " + m.group(1).strip()[:80]
    out, why = [], []
    for g in hit:
        words = [k.strip().lower() for k in g["match"]]
        n = next((i for i, s in enumerate(slides[1:-1], 2) if any(re.search(r"\b" + re.escape(w) + r"\b", json.dumps(
            {k: s.get(k) for k in ("heading", "title", "dek", "sub", "fact", "copy", "who")}, ensure_ascii=False).lower())
            for w in words)), None)
        if not n:
            why.append(f"{g['name']} is named on no story slide")
            continue                                     # named only in the notes (a fact no slide uses)
        named = [face_name(f) for f in g["faces"] if bare(face_name(f)).lower() in plan.lower()]
        person = (named or suggest(read(d / "notes.md") + json.dumps(slides[n - 1]), g)[0])[0]
        import shutil
        import subprocess
        import urllib.request
        import urllib.parse                          # the suffix of the URL's path, never its query (test 18: ".org&utm_…")
        stem = f"assets/leader-{re.sub(r'[^a-z0-9]+', '-', bare(person).lower()).strip('-')}"
        (d / "assets").mkdir(exist_ok=True)
        kept, page = shelved(person, d)
        if kept:                                     # the same person's photo from an earlier post: no fetch, no network
            rel = stem + kept.suffix.lower()
            shutil.copyfile(kept, d / rel)
            img = None
        else:
            img = None
            for _ in range(2):                       # one more try: a refused or empty answer is often momentary
                try:
                    img, page = fetch(person, g["name"])
                except TypeError:                        # a one-argument fetch (tests)
                    img, page = fetch(person)
                if img:
                    break
            if not img:
                why.append(f"no photo found for {person} ({g['name']}) on Wikipedia, and no earlier post holds one")
                continue
            ext = Path(urllib.parse.urlparse(img).path).suffix.lower()
            rel = stem + (ext if ext in (".jpg", ".jpeg", ".png", ".webp") else ".jpg")
            try:
                (d / rel).write_bytes(urllib.request.urlopen(urllib.request.Request(img, headers=UA), timeout=30).read())
            except Exception as exc:                     # noqa: BLE001
                why.append(f"the photo of {person} did not download: {type(exc).__name__} {str(exc)[:80]}")
                continue
        try:
            from PIL import Image
            if min(Image.open(d / rel).size) < 1080:
                subprocess.run([sys.executable, str(ROOT / "engine/upscale.py"), str(d / rel), "-o", str(d / rel),
                                "--min-short", "1350"], cwd=ROOT, capture_output=True, timeout=900)
        except Exception:                                # noqa: BLE001 — a small picture is caught by "Photo resolution"
            pass
        s = slides[n - 1]
        s["seedreamAssets"] = [str((d / rel).relative_to(ROOT))]
        s["medium"] = "photo"
        out.append({"person": bare(person), "slide": n, "photo": rel, "source": page or img})
    if not out:
        return "; ".join(why or ["no story slide names the business, or no photo found"]) + " — the Business face gate decides"
    spec["leaderFace"] = out[0] if len(out) == 1 else out
    (d / "carousel.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    return " + ".join(f"{e['person']} · slide {e['slide']}" for e in out)


def main(argv):
    if len(argv) == 3 and argv[1] == "record":
        print(record(argv[2]))
        d = post_dir(argv[2])
        if d and applies(argv[2]):
            _, ok, seen = check(d)
            if not ok:                                   # the art stage buys the slide pictures next; the render would refuse the post
                print(f"✗ Business face: {seen}")
                return 1
        return 0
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
