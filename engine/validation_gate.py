"""A test build of a carousel edition starts only with every validation switch on (Archit 2026-12-25, after Account 2 found
premarket-2026-12-28-v2, validation story 4, in no switch list: enrol.py copies the lists only to a live date, so the -v2 copy would
have run the old planner path). The gate reads the build request before anything is bought: a test request (controller_test, or a
reason that starts with TEST BUILD, REHEARSAL or VALIDATION) for a premarket, midday, postmarket or evening slug must be named in
studio/model-routing.json validation.slugs and be in every list validation.lists names for its kind. Exit 0 = go, 1 = refused with
the missing lists. A live (unmarked) build is never stopped here.

    python3 engine/validation_gate.py <slug> [request.json]       # request defaults to studio/schedule/build/$REQ.json
    python3 engine/validation_gate.py --add <slug> [--like <slug>] [--link <story>]  # declare a new validation story: name + every list of its kind
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDITION = re.compile(r"^(premarket|midday|postmarket|evening)-\d{4}-\d{2}-\d{2}")
MARKS = ("TEST BUILD", "REHEARSAL", "VALIDATION")


def at(tree, path):
    for key in path.split("."):
        tree = (tree or {}).get(key) if isinstance(tree, dict) else None
    return tree


def is_test(request):
    return request.get("controller_test") is True or str(request.get("why", "")).strip().upper().startswith(MARKS)


def kind_of(slug):
    return "premarket" if str(slug).startswith("premarket-") else "edition"


def missing(slug, routing):
    """the validation names and lists this test slug is not in; [] = every switch is on"""
    v = routing.get("validation") or {}
    kind = kind_of(slug)
    out = [] if slug in ((v.get("slugs") or {}).get(kind) or []) else [f"validation.slugs.{kind}"]
    for path in (v.get("lists") or {}).get(kind) or []:
        got = at(routing, path)
        if not isinstance(got, list) or slug not in got:
            out.append(path)
    return out


def check(slug, request, routing):
    """→ (ok, why)"""
    if not EDITION.match(str(slug)) or not is_test(request):
        return True, "not a test build of a carousel edition"
    if why := late(slug, request.get("note")):
        return False, f"{slug} may not use its own story: {why}. Queue it under a later edition or day. Nothing was bought."
    gone = missing(slug, routing)
    if not gone:
        return True, f"{slug}: every validation switch is on"
    return False, (f"{slug} is a test build but its switches don't match the validation set: not in {', '.join(gone)}. "
                   f"Add it to validation.slugs.{kind_of(slug)} and to every list in validation.lists.{kind_of(slug)} "
                   "(studio/model-routing.json), then press Retry. Nothing was bought.")


def late(slug, note):
    """why the story a request links came out too late for its post, or "": read from the news gathers of that day and the next. The gold loan
    story of 17:55 was queued as a midday post, whose cutoff is 15:29, and the attempt was lost at the facts (midday-2026-12-26-v8, E-557)"""
    import edition_clock
    from datetime import date, timedelta
    links, day = re.findall(r"https?://[^\s\"<>]+", str(note or "")), re.search(r"20\d\d-\d\d-\d\d", str(slug))
    if not links or not day:
        return ""
    for d in (0, 1):
        f = ROOT / "news/morning" / str(date.fromisoformat(day[0]) + timedelta(days=d)) / "candidates.json"
        try:
            rows = json.loads(f.read_text())["candidates"]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        for r in rows:
            # a story several outlets told has only its newest time here: the first of them may be early enough
            if r.get("links") == links[:1] and (why := edition_clock.too_new(slug, r.get("newest"))):
                return why
    return ""


def add(slug, text, like=None):
    """declare slug a validation story with the same switches as a declared story of its kind: wherever that story stands in a list
    (validation.slugs and every switch list), slug goes beside it. Text-wise, like engine/enrol.py, so the file keeps its layout.
    → the new text; ValueError when no declared story of its kind has every switch to copy"""
    routing = json.loads(text)
    if not missing(slug, routing):
        return text
    kind = kind_of(slug)
    for model in [like] if like else (routing.get("validation") or {}).get("slugs", {}).get(kind) or []:
        if model != slug and not missing(model, routing):
            new = re.sub(rf'"{re.escape(model)}"(?=\s*[,\]])', f'"{slug}", "{model}"', text)
            if not missing(slug, json.loads(new)):
                return new
    raise ValueError(f"no declared {kind} validation story has every switch: add {slug} by hand")


def main():
    if sys.argv[1:2] == ["--add"]:
        path = ROOT / "studio/model-routing.json"
        old = path.read_text()
        if "--link" in sys.argv and (why := late(sys.argv[2], sys.argv[sys.argv.index("--link") + 1])):
            sys.exit(f"{sys.argv[2]} may not use this story: {why}. Declare it under a later edition or day")
        new = add(sys.argv[2], old, sys.argv[sys.argv.index("--like") + 1] if "--like" in sys.argv else None)
        path.write_text(new)
        print(f"{sys.argv[2]}: " + ("declared, with every validation switch" if new != old else "already declared, every switch on"))
        return
    slug = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SLUG", "")
    req = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "studio/schedule/build" / f"{os.environ.get('REQ', '')}.json"
    try:
        request = json.loads(req.read_text())
    except (OSError, ValueError):
        request = {}
    ok, why = check(slug, request, json.loads((ROOT / "studio/model-routing.json").read_text()))
    print(why if ok else f"::error::{why}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
