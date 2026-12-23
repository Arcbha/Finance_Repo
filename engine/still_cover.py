#!/usr/bin/env python3
"""engine/still_cover.py — a post whose two cover clips were both refused finishes with its still cover, as needs-repair.

Decision card of 2026-12-23, "Finish a post with a still cover when both animation clips are refused?" → "Yes, finish as needs-repair"
(taken on Archit's standing "take the recommended option", 23 Dec): "The post is built and reviewed with a still cover, marked
needs-repair with the missing animation named. You decide whether to post it or ask for a new clip." Test 20 the same evening bought two
clips of a small kite, both were refused, and a post with nothing else wrong ended with no post (E-163).

Only the loop stage's own case: poster.py judged and refused the first take and the one new take of the repair round (clips_refused in
the round's record), and nothing else is open. A provider that never delivered, a crash, any other finding and a clip the *review*
refuses still stop the post. No check of the clip is loosened: a refused clip is never shown, and the post is never "ready".
The next build request for the loop, or another cover pick, takes the waiver off first and tries a clip again.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

RULE = "both cover clips were refused: still cover, needs-repair (decision card 2026-12-23)"


def save(d, spec):
    import paid_calls
    paid_calls.write_json(Path(d) / "carousel.json", spec)


def clear(spec):
    """this rule's own waiver off the post; one the editor gave stays"""
    over = spec.get("editorOverrides")
    if isinstance(over, dict) and str(over.get("stillCover") or "").startswith(RULE):
        over.pop("stillCover")
        if not over:
            spec.pop("editorOverrides")
    return spec


def issue(d):
    """the needs-repair line while the post shows its still cover under this rule, else "" """
    try:
        spec = json.loads((Path(d) / "carousel.json").read_text())
        said = str((spec.get("editorOverrides") or {}).get("stillCover") or "")
        still = not spec["slides"][0].get("clip")
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError):
        return ""
    return "the cover does not move: " + said if still and said.startswith(RULE) else ""


def finish(slug, d):
    """after the loop stage's repair round → the needs-repair line, or "" (nothing changed) when the rule does not apply"""
    import produce_end
    import repair_round as rr
    d = Path(d)
    row = rr.current(d).get("stages", {}).get("loop") or {}
    left = row.get("left") or []
    if row.get("status") != "done" or not row.get("clips_refused") or not left or any(f.get("owner") != "animation" for f in left):
        return ""
    before = (d / "carousel.json").read_text()
    spec = clear(json.loads(before))
    if (spec.get("editorOverrides") or {}).get("stillCover"):
        return ""                                  # the editor's own waiver: not this rule's to word
    spec["slides"][0].pop("clip", None)
    why = " ".join(row["clips_refused"].split())[:200]
    spec["editorOverrides"] = {**(spec.get("editorOverrides") or {}), "stillCover": f"{RULE} · the second clip: {why}"}
    save(d, spec)
    if rr.render(slug):                            # any other gate open: the post stops, as it would have
        (d / "carousel.json").write_text(before)
        rr.render(slug)
        return ""
    return issue(d)
