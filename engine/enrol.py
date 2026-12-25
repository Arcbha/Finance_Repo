#!/usr/bin/env python3
"""engine/enrol.py <slug> — a new day's post gets the settings of the last one that is on the code path. No model calls.

    python3 engine/enrol.py premarket-2026-12-28            called when its build or its readiness report starts
    python3 engine/enrol.py premarket-2026-12-28 --check    says what it would do, writes nothing

Why (E-171): the switches name posts one by one, in ten lists of studio/model-routing.json. A date nobody added ran the old planner
path from start to finish (22 and 23 December: about 2.4 million Sol tokens of supervision a day), and one list forgotten ran half of it.
`controller.carry_on` names, per edition, the post whose settings later dates take: {"premarket": "premarket-2026-12-24"}. Its slug's
place in every list is copied, so there is one line to change and no list to forget. An edition not named there is left alone, and so
is a post already in the controller's list, an earlier date, or a test copy (-v2).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DAY = re.compile(r"([a-z]+)-(\d{4}-\d{2}-\d{2})")


def enrolled(text, slug):
    """→ (the routing file's text with `slug` in every list its model post is in, the model post) or (text, "")"""
    controller = json.loads(text).get("controller") or {}
    m = DAY.fullmatch(slug)
    model = str((controller.get("carry_on") or {}).get(m[1]) or "") if m else ""
    like = DAY.fullmatch(model)
    if not like or like[1] != m[1] or m[2] <= like[2] or slug in (controller.get("trial_slugs") or []):
        return text, ""
    # a list entry is followed by "," or "]"; the carry_on value and the notes are not touched
    new = re.sub(rf'"{re.escape(model)}"(?=\s*[,\]])', f'"{slug}", "{model}"', text)
    return (new, model) if slug in json.loads(new)["controller"]["trial_slugs"] else (text, "")


MUST = ("premarket", "midday", "postmarket", "evening")      # carousel editions: their fallback is the old planner path (S2)


def main(argv):
    """exit 2 when a carousel edition's post could not be enrolled: studio_run.sh retries once and then stops the build, because the
    fallback is the old planner path, over 100M tokens a finished post (Account 2's simplification audit, S2, 25 Dec)"""
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    f = ROOT / "studio/model-routing.json"
    try:
        new, model = enrolled(f.read_text(), argv[0])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        m = DAY.fullmatch(argv[0])
        print(f"{argv[0]}: not enrolled ({type(exc).__name__}: {exc})", file=sys.stderr)
        sys.exit(2 if m and m[1] in MUST else 1)
    if not model:
        print(f"{argv[0]}: its settings stay as they are")
        return
    if "--check" not in argv:
        f.write_text(new)
    print(f"{argv[0]}: on the code path with the settings of {model}")


if __name__ == "__main__":
    main(sys.argv[1:])
