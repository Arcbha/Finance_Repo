#!/usr/bin/env python3
"""engine/preflight.py <slug> — the checks that need only carousel.json and notes.md, run BEFORE any picture is bought or any
slide rendered (Phase 7E, 2026-12-19: midday-2026-12-19 rendered, failed 7 gates, then spent repair rounds on mistakes a
spec read would have caught).

Checks (the same functions the final audit uses, so preflight PASS never contradicts the audit):
  · Edition copy        every figure on a slide comes from its cited fact; the affected group is named; terms explained (engine/edition.py)
  · Follow on slide 3   slot, carrier, the post's own follow line (carousel.follow3_problems)
  · Script rulebook     the notes' ## Structure sentences really are on the slides (script_check.rulebook)
  · Type case           no ALL-CAPS words beyond real acronyms, no letterSpacing / textTransform in the spec
  · Headline + dek      every dek there, ≤ its sentence and word limits (grammar.dek_problems, the audit's own check)
--visual adds the free draft render: the cover and slide pages measured with placeholder art (spacing, safe area, type
ladder) — run it once the pages are written and before any Seedream image is bought.
--fix corrects the mechanical ones in place first (type case: capitals that are not acronyms, letter-spacing / uppercase in the
spec; script rulebook: a HOOK / REHOOK line in notes.md that a slide says in other words is re-pointed to the slide's own
sentence). carousel.py runs `--fix` before every full render and refuses to render past a FINANCIAL line.
Exit 0 PASS · 1 problems (printed one per line, each with its gate) · 2 no carousel.json.
A figure problem ("numbers outside fact") is FINANCIAL: never render or publish past it (editor + GPT review 2026-12-19).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))


def public_text(slide):
    import grammar
    return " ".join(grammar.words_of(slide))


def check(slug):
    d = ROOT / "studio/carousels" / slug
    cj = d / "carousel.json"
    if not cj.exists():
        return None
    spec = json.loads(cj.read_text())
    slides = spec.get("slides") or []
    notes = (d / "notes.md").read_text() if (d / "notes.md").exists() else ""
    out = {}
    daily_news = any(s.get("type") == "news" for s in slides)
    import edition
    import grammar
    if not daily_news and grammar.applies(slug, spec) and edition.applies(slug, spec):
        try:
            out["Edition copy"] = edition.problems(slug, spec, notes)
        except Exception as e:  # noqa: BLE001
            out["Edition copy"] = [f"couldn't be checked: {type(e).__name__} {str(e)[:100]}"]
    if not daily_news and grammar.applies(slug, spec):
        # token plan S5e (2026-12-22): the dek's length is in the spec, not the render. "Headline + dek" failed in 48 audit
        # runs from 19 Dec, 66 of its lines a dek sentence over the child-length limit, each found only after a full render.
        # The same grammar.dek_problems on the same slides the audit checks, without the rendered words (that part stays
        # in the audit).
        N = len(slides)
        dk = []
        for n, s in enumerate(slides, 1):
            if n < N - 1 and s.get("type") != "end":
                dk += grammar.dek_problems(n, s, None)
        out["Headline + dek"] = dk
    import carousel
    if not daily_news and slug not in carousel.FOLLOW3_GRANDFATHERED and len(slides) > 2:
        try:
            out["Follow on slide 3"] = carousel.follow3_problems(slug, slides)
        except Exception as e:  # noqa: BLE001
            out["Follow on slide 3"] = [f"couldn't be checked: {type(e).__name__} {str(e)[:100]}"]
    try:
        import script_check
        said = " ".join(public_text(s) for s in slides).replace("*", "")
        rb = script_check.rulebook(notes, said)
        if not spec.get("structure"):
            rb.append("carousel.json has no `structure` map {component: slide}")
        out["Script rulebook"] = rb
    except Exception as e:  # noqa: BLE001
        out["Script rulebook"] = [f"couldn't be checked: {type(e).__name__} {str(e)[:100]}"]
    caps = []
    for n, s in enumerate(slides, 1):
        if s.get("type") == "meme":
            continue
        for part in re.split(r"(?<=[.!?])\s+", public_text(s)):
            if carousel.allcaps(part.replace("*", ""), spec.get("acronyms", ())):
                caps.append(f"slide {n}: '{part[:40]}' (a real acronym? add it to carousel.json `acronyms`)")
        style = json.dumps(s)
        if re.search(r'"(letterSpacing|letter-spacing)"\s*:\s*"?(?!0(px|em)?")', style) or re.search(r'(?i)uppercase', style):
            caps.append(f"slide {n}: letter-spacing or uppercase in the spec")
    out["Type case"] = caps
    return {k: v for k, v in out.items() if v}


def _decap(text, extra):
    import carousel
    ok = carousel.ACRONYMS | set(extra)

    def one(m):
        w = m.group(0)
        if not w.isupper() or carousel.CAPS_OK.match(w) or w in ok or len(w) < 2:
            return w
        return w.capitalize() if m.start() == 0 or text[:m.start()].rstrip()[-1:] in ".!?:" else w.lower()
    return re.sub(r"(?<![A-Za-z])[A-Za-z]+\d*", one, re.sub(r"\b(?:NSE|BSE):\s*[A-Z0-9&-]+", lambda m: m.group(0).replace(" ", "\0"), text)).replace("\0", " ")


def fix(slug):
    """the mechanical fixes, in place; returns what changed (one line each)"""
    import difflib
    import grammar
    import script_check
    d = ROOT / "studio/carousels" / slug
    cj = d / "carousel.json"
    if not cj.exists():
        return []
    spec = json.loads(cj.read_text())
    extra = spec.get("acronyms", ())
    done = []

    def walk(x, n, public=False):
        if isinstance(x, dict):
            for k in list(x):
                v = x[k]
                if k in ("letterSpacing", "letter-spacing") and str(v).strip() not in ("0", "0px", "0em", "normal"):
                    x.pop(k); done.append(f"slide {n}: letter-spacing {v} removed")
                elif k in ("textTransform", "text-transform") and "upper" in str(v).lower():
                    x.pop(k); done.append(f"slide {n}: uppercase removed")
                elif isinstance(v, str) and (k in grammar.PUBLIC or public and k == "text"):
                    new = _decap(v, extra)
                    if new != v:
                        x[k] = new; done.append(f"slide {n}: '{v[:30]}' → '{new[:30]}'")
                else:
                    walk(v, n, public or k in grammar.PUBLIC)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                if isinstance(v, str) and public:
                    new = _decap(v, extra)
                    if new != v:
                        x[i] = new; done.append(f"slide {n}: '{v[:30]}' → '{new[:30]}'")
                else:
                    walk(v, n, public)
    for n, sl in enumerate(spec.get("slides") or [], 1):
        if sl.get("type") != "meme":
            walk(sl, n)
    if done:
        cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    np_ = d / "notes.md"
    if np_.exists():
        notes = np_.read_text()
        said = " ".join(public_text(sl) for sl in spec.get("slides") or []).replace("*", "")
        sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n", said) if len(x.strip()) > 12]
        sn = script_check._norm(said)
        for k in ("HOOK", "REHOOK 1", "REHOOK 2"):
            m = re.search(rf"^({k}\b[^:\n]*:\s*)(.+)$", notes, re.M)
            if not m or script_check._norm(m.group(2).strip('"“”')) in sn:
                continue
            best = max(sentences, key=lambda x: difflib.SequenceMatcher(None, x.lower(), m.group(2).lower()).ratio(), default="")
            if best and difflib.SequenceMatcher(None, best.lower(), m.group(2).lower()).ratio() >= 0.55:
                notes = notes[:m.start(2)] + best + notes[m.end(2):]
                done.append(f"notes.md {k}: now the slide's own sentence “{best[:50]}”")
        if notes != np_.read_text():
            np_.write_text(notes)
    return done


def visual(slug):
    """the free visual preflight (Phase 7 P1): measure the slide and cover pages already written — with or without their art
    (a missing picture renders as an empty box, i.e. a placeholder) — for text outside the safe area, overlaps, gaps and the
    type ladder, before any Seedream image is bought. Slides the engine lays out itself are measured at the render."""
    import carousel
    import spacing
    res = spacing.measure(slug)
    sp = [p for p in spacing.problems(res) if not re.search(r"(?i)broken|image|picture", p)]
    ladder = []
    for r in res:
        if "/posters/" not in str(r.get("source", "")):      # grammar slides have their own ladder (engine/grammar.py) at render
            continue
        items = [{"text": b["text"], "px": b["fs"]} for b in r["blocks"] if not b.get("svg") and not b.get("bleed")]
        bad = carousel.ladder_problems(items) if items else []
        if bad:
            ladder.append(f"slide {r['slide']}: " + ", ".join(bad[:4]))
    return {k: v for k, v in {"Spacing": sp, "Type ladder": ladder}.items() if v}


COPY_GATES = ("Edition copy", "Follow on slide 3", "Script rulebook", "Type case", "Headline + dek")


def copy_blockers(problems):
    """the copy problems that stop a full render (token plan S5b): every line of the copy gates, except a check that could
    not run ("couldn't be checked" never blocks — a broken checker must not stop a post)"""
    out = []
    for gate in COPY_GATES:
        for line in (problems or {}).get(gate) or []:
            if not str(line).startswith("couldn't be checked"):
                out.append(f"{gate}: {line}")
    return out


def financial(problems):
    return [p for v in problems.values() for p in v if re.search(r"numbers? outside fact|missing approved fact|cite must match", p)]


def main():
    args = [x for x in sys.argv[1:] if x not in ("--fix", "--visual")]
    if len(args) != 1:
        sys.exit(__doc__)
    slug = args[0]
    if "--fix" in sys.argv:
        for line in fix(slug):
            print(f"fixed · {line}")
    got = check(slug)
    if got is not None and "--visual" in sys.argv:
        got.update(visual(slug))
    if got is None:
        print(f"preflight {slug}: no carousel.json yet")
        sys.exit(2)
    if not got:
        print(f"preflight {slug}: PASS (edition copy, follow slide 3, script rulebook, type case)")
        return
    for gate, items in got.items():
        for item in items:
            print(f"✗ {gate}: {item}")
    money = financial(got)
    print(f"preflight {slug}: {sum(map(len, got.values()))} problem(s)" +
          (f" — {len(money)} FINANCIAL: fix the copy or the facts before any render" if money else "") +
          " · fix in carousel.json / notes.md, then run preflight again (no render needed)")
    sys.exit(1)


if __name__ == "__main__":
    main()
