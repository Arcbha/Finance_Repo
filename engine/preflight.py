#!/usr/bin/env python3
"""engine/preflight.py <slug> — the checks that need only carousel.json and notes.md, run BEFORE any picture is bought or any
slide rendered (Phase 7E, 2026-12-19: midday-2026-12-19 rendered, failed 7 gates, then spent repair rounds on mistakes a
spec read would have caught).

Checks (the same functions the final audit uses, so preflight PASS never contradicts the audit):
  · Edition copy        every figure on a slide comes from its cited fact; the affected group is named; terms explained (engine/edition.py)
  · Follow on slide 3   slot, carrier, the post's own follow line (carousel.follow3_problems)
  · Script rulebook     the notes' ## Structure sentences really are on the slides (script_check.rulebook)
  · Type case           no ALL-CAPS words beyond real acronyms, no letterSpacing / textTransform in the spec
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


def financial(problems):
    return [p for v in problems.values() for p in v if re.search(r"numbers? outside fact|missing approved fact|cite must match", p)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    got = check(slug)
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
