#!/usr/bin/env python3
"""engine/still_cover.py — a post whose two cover clips were both refused finishes with its still cover, as needs-repair.

Decision card of 2026-12-23, "Finish a post with a still cover when both animation clips are refused?" → "Yes, finish as needs-repair"
(taken on Archit's standing "take the recommended option", 23 Dec): "The post is built and reviewed with a still cover, marked
needs-repair with the missing animation named. You decide whether to post it or ask for a new clip." Test 20 the same evening bought two
clips of a small kite, both were refused, and a post with nothing else wrong ended with no post (E-165).

Two ways there. finish(): poster.py refused the first take and the repair round's new one (clips_refused in the round's record).
settle(): the *review* refused two, in one run or over several: `motion.refusals` in the cover's poster.json keeps each reason, so no run
buys a third clip (premarket-2026-12-24, E-202). A provider that never delivered, a crash and any other open finding still stop the post.
From E-223 a bought clip is never filmed again: a refusal gets another cut of it (engine/loop_cut.py), and the still comes when no cut is
left or two loops were refused.
No check of the clip is loosened: a refused clip is never shown, and the post is never "ready". Another cover pick, or a build request
that names the loop stage (`controller_redo`), forgets the refusals and tries a clip again.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

RULE = "both cover clips were refused: still cover, needs-repair (decision card 2026-12-23)"
UNFILMED = "the cover's words stand in a box over its picture, so no clip was bought: still cover, needs-repair"

UNAPPROVED = "the finished still was not approved for motion, so no clip was bought: still cover, needs-repair"


def save(d, spec):
    import paid_calls
    paid_calls.write_json(Path(d) / "carousel.json", spec)


def clear(spec):
    """this rule's own waiver off the post; one the editor gave stays"""
    over = spec.get("editorOverrides")
    if isinstance(over, dict) and str(over.get("stillCover") or "").startswith((RULE, UNFILMED, UNAPPROVED)):
        over.pop("stillCover")
        if not over:
            spec.pop("editorOverrides")
    return spec


def refusals(pdir, now=""):
    """why earlier clips of this cover were refused; `now`: the refusal being handled, which a run that died may have noted already"""
    try:
        got = (json.loads((Path(pdir) / "poster.json").read_text()).get("motion") or {}).get("refusals") or []
    except (OSError, ValueError, AttributeError):
        return []
    return [x for x in got if x != " ".join(now.split())[:300]]


def standing(pdir):
    """the review's refusal of the clip that is there now, or "" """
    try:
        said = str((json.loads((Path(pdir) / "poster.json").read_text()).get("motion") or {}).get("review") or "")
    except (OSError, ValueError, AttributeError):
        return ""
    return said[4:].lstrip(": ") if said.lower().startswith("fail") else ""


def filmed(pdir):
    """loop.json when slide 1's loop is a bought clip, else {}: its refusal gets another cut of it, never another clip (E-223)"""
    try:
        made = json.loads((Path(pdir) / "loop.json").read_text())
    except (OSError, ValueError):
        return {}
    return made if made.get("engine") == "seedance" and made.get("model") not in (None, "soft-motion") else {}


def next_cut(pdir):
    """the number of the next cut of the bought clip (engine/loop_cut.py), or None. A loop made before E-223 starts at the first"""
    made = filmed(pdir)
    later = made.get("cuts_left", [0]) if made else []
    return later[0] if later else None


def motion(pdir):
    """the cover's motion as its poster.json has it; {} when there is none"""
    try:
        return json.loads((Path(pdir) / "poster.json").read_text()).get("motion") or {}
    except (OSError, ValueError, AttributeError):
        return {}


def free_left(pdir):
    """the bought take was refused, and code can still move this subject from the cover's own pixels, which costs nothing and stays where
    the picture stands (engine/soft_motion.py): once, before the still (test 37's wing swung over the words, E-233)"""
    import soft_motion
    m = motion(pdir)
    return bool(filmed(pdir) and not m.get("free") and soft_motion.on(Path(pdir).name) and soft_motion.possible(pdir, m.get("action")))


def free_first(pdir):
    """the loop stage starts on a take poster.py's checks refused in every cut → code moves the subject at once where it can. Judged
    again first, the same clip failed the same check and used up the stage's repair round (midday-2026-12-20-v2, E-319)"""
    import paid_calls
    if filmed(pdir).get("ok") is not False or next_cut(pdir) is not None or not free_left(pdir):
        return False
    f = Path(pdir) / "poster.json"
    p = json.loads(f.read_text())
    p["motion"]["free"] = True
    paid_calls.write_json(f, p)
    return True


def spent(pdir):
    """two loops of this cover were refused, or the one clip bought for it has no other cut left: no more"""
    now = standing(pdir)
    if free_left(pdir) or not now and motion(pdir).get("free"):
        return False                                # the free loop is still to come, or still to be judged
    return len(refusals(pdir, now)) + bool(now) >= 2 or bool(now) and filmed(pdir) and next_cut(pdir) is None


def note(motion, why):
    """the motion block with one more refusal on it"""
    why = " ".join(why.split())[:300]
    return {**motion, "refusals": [x for x in motion.get("refusals") or [] if x != why] + [why]}


def forget(pdir):
    """a new clip was asked for by name. The bought one that was refused is still the one its plate and action would give, so it came back
    unchanged; where code can move the subject, its free loop takes that turn (E-580). A free loop that had passed was forgotten the same way and the
    refused bought clip came back in its place (evening-2026-12-26-v2, E-585)"""
    import paid_calls
    import soft_motion
    f = Path(pdir) / "poster.json"
    try:
        p = json.loads(f.read_text())
    except (OSError, ValueError):
        return
    m = p.get("motion") or {}
    ours = bool(filmed(pdir) if m.get("refusals") else m.get("free")) and soft_motion.on(Path(pdir).name) and soft_motion.possible(pdir, m.get("action"))
    if any([m.pop("refusals", None), m.pop("cut", None), m.pop("free", None)]):
        if ours:
            m["free"] = True
        paid_calls.write_json(f, p)


def waive(spec, why):
    """the still in place of the clip, under this rule → False when the editor's own waiver stands"""
    clear(spec)
    if (spec.get("editorOverrides") or {}).get("stillCover"):
        return False
    spec["slides"][0].pop("clip", None)
    spec["editorOverrides"] = {**(spec.get("editorOverrides") or {}), "stillCover": f"{RULE} · the second clip: {' '.join(why.split())[:200]}"}
    return True


def boxed(pdir):
    """the finished cover needs a box behind its headline or its line, and no clip of it was ever bought. The subject then stands under the words and
    moves there: of 5 saved posts whose cover needed a box, 4 had the clip refused (E-439, E-618).
    → which words, or an empty string"""
    pdir = Path(pdir)
    if (pdir / "assets/seedance/loop.mp4").is_file():
        return ""
    try:
        page = (pdir / "poster.html").read_text()
    except OSError:
        return ""
    import re
    return " and ".join(name for cls, name in (("hl", "headline"), ("dk", "line under it"))
                        if re.search(rf'<div class="{cls}"[^>]*style="[^"]*background:(?!none)', page))


def settle(spec, pdir, why=""):
    """the second refusal: noted on the cover, and the still takes the clip's place (the caller saves the spec and renders)"""
    import paid_calls
    f = Path(pdir) / "poster.json"
    p = json.loads(f.read_text())
    why = why or standing(pdir) or (refusals(pdir) or [""])[-1]
    p["motion"] = {k: v for k, v in note(p.get("motion") or {}, why).items() if k != "review"}
    paid_calls.write_json(f, p)
    return waive(spec, why)


def issue(d):
    """the needs-repair line while the post shows its still cover under this rule, else "" """
    try:
        spec = json.loads((Path(d) / "carousel.json").read_text())
        said = str((spec.get("editorOverrides") or {}).get("stillCover") or "")
        still = not spec["slides"][0].get("clip")
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError):
        return ""
    return "the cover does not move: " + said if still and said.startswith((RULE, UNFILMED, UNAPPROVED)) else ""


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
    spec = json.loads(before)
    if not waive(spec, row["clips_refused"]):
        return ""                                  # the editor's own waiver: not this rule's to word
    save(d, spec)
    if rr.render(slug):                            # any other gate open: the post stops, as it would have
        (d / "carousel.json").write_text(before)
        rr.render(slug)
        return ""
    return issue(d)
