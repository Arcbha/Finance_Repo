#!/usr/bin/env python3
"""engine/produce_end.py — the controller's own end of a carousel, in code (2026-12-22 night, tests 9-10 of premarket-2026-12-22).

After the render, the only gates left were the end stage's: the cover loop (Seedance, `poster.py loop`), its motion review and
the blind freshness review. The controller could not do them, so the planner's Flash workers took them, and Flash cannot see
pictures: ~80 calls, still FAIL. Here they are stages of their own, with one Sonnet call for every look at a picture.

  python3 engine/produce_end.py draft <slug>     carousel.py render + audit; passes when the only open gates are end-stage ones (◌)
  python3 engine/produce_end.py pick <slug>      the cover pick: the editor's (RM_COVER_PICK), the studio's on a test build or
                                                 after the wait (build-now's auto-pick), else options to RM Inbox + park (exit 75)
  python3 engine/produce_end.py apply <slug> <request>   the pick applied by code for a post on the planner path
  python3 engine/produce_end.py wanted <request>  the option this build request should build: the latest tap for its post
  python3 engine/produce_end.py loop <slug>      the cover loop (poster.py loop), slide 1 plays it, re-render; ✗ rows fail it
  python3 engine/produce_end.py certify <slug>   the audit once more after the review: PASS or the failing rows (exit 1)
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import jobs

ROOT = Path(__file__).resolve().parents[1]
PARKED = 75
CRASH = 70                       # the renderer raised (its own exit 1 also means "the audit says FAIL")


def folder(slug):
    return ROOT / "studio/carousels" / slug


def failing(slug, pending_ok=True, since=None):
    """the audit's open rows: ✗ always; ◌ (end stage pending) only when pending_ok is False. since: the render's start time —
    an audit.txt older than that is the last run's, never this one's verdict (2026-12-22 audit of PR 433: a render that
    crashed before writing its audit could pass on the old file)"""
    a = folder(slug) / "audit.txt"
    if not a.is_file():
        return ["no audit.txt"]
    if since is not None and a.stat().st_mtime < since:
        return ["audit.txt was not written by this render (the render stopped before its audit)"]
    if not a.read_text(errors="ignore").strip():
        return ["audit.txt is empty"]
    text = a.read_text(errors="ignore")
    if not re.match(r"(PASS|FAIL)\b", text) or not re.search(r"^[✓✗◌] ", text, re.M):
        return ["audit.txt holds no finished audit"]      # empty or cut short: a crash mid-write is never a pass
    if text.startswith("PASS"):
        return []
    rows = [ln.split(" · ")[0] for ln in text.splitlines() if ln.startswith("✗ ") or (not pending_ok and ln.startswith("◌ "))]
    return rows or ([] if pending_ok else ["audit is not PASS"])


def render(slug, *extra):
    """→ (exit code, last lines). The old audit goes first, so whatever audit.txt says afterwards was written by THIS render
    (2026-12-23: a crashed render left the last PASS in place and the draft, loop and certify stages all accepted it)."""
    (folder(slug) / "audit.txt").unlink(missing_ok=True)
    import time
    render.started = time.time() - 1
    r = subprocess.run([sys.executable, str(ROOT / "engine/carousel.py"), slug, *extra], cwd=ROOT, capture_output=True, text=True)
    tail = [ln for ln in (r.stdout + r.stderr).splitlines() if ln.strip() and "Deprecation" not in ln and "getdata" not in ln]
    return CRASH if r.returncode and "Traceback (most recent call last)" in r.stdout + r.stderr else r.returncode, tail[-6:]


def crashed(slug, rc):
    """carousel.py exits 1 on a FAIL audit and on a crash after it (the preview): the audit's own verdict tells them apart"""
    a = folder(slug) / "audit.txt"
    verdict = a.read_text(errors="ignore")[:4] if a.is_file() else ""
    return [f"carousel.py stopped with exit {rc} although its audit says PASS"] if rc and verdict == "PASS" else \
        [f"carousel.py stopped with exit {rc}"] if rc not in (0, 1) else []


def words_on_slides(slug):
    """preflight's repairs go into carousel.json, and the slide pictures already hold the old words: a redo of the render alone
    would check the new GIFT Nifty reading and publish the old one. Repaired words are set again (free, no picture is bought)."""
    import compose
    import preflight
    fixed = preflight.fix(slug)
    # pages an older page builder set are set again too: a resume from render kept them, and a fix in compose.py never reached
    # them (test 20, 2026-12-23: "None" in empty row cells still printed after E-154) (E-160)
    every = any(not x.startswith("notes.md") for x in fixed) or compose.stale(folder(slug))
    some = [] if every else compose.reworded(folder(slug))                  # only these: a slide nobody touched keeps the picture its review passed
    if (every or some) and (folder(slug) / "build/slides.html").is_file():
        part = ["--slides", ",".join(map(str, some))] if some else []
        import art_direction
        art_direction.pages_now(slug, set(some))
        r = subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), slug, *part], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            return [f"compose: {ln}" for ln in (r.stdout + r.stderr).strip().splitlines()[-3:]]
    print("\n".join(f"· preflight fixed {x}" for x in fixed))
    return []


def still_for_spent_clips(slug):
    """two clips of this cover were bought and refused: its still takes their place, never a third (engine/still_cover.py, E-202)"""
    import still_cover
    pdir = ROOT / "studio/posters" / cover_slug(slug)
    if not still_cover.spent(pdir):
        return False
    cj = folder(slug) / "carousel.json"
    spec = json.loads(cj.read_text())
    still_cover.settle(spec, pdir)
    cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    return True


def moved_apart(slug):
    """slides that would look like a recent post's get their picture moved (engine/vary.py) → True when some were, and are set again"""
    try:
        import vary
        bars = vary.turned(slug)
        said = " · ".join(x for x in (f"picture moved: {bars}" if bars else "", vary.run(slug)) if x)      # "picture moved": the slides are set again
    except (Exception, SystemExit) as exc:  # noqa: BLE001 — a help, never a stop: the audit measures the same thing afterwards
        said = f"likeness not measured before the render: {type(exc).__name__}: {str(exc)[:160]}"
    if said:
        print(said)
    if "picture moved" not in said:
        return False
    r = subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), slug], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print("compose: " + (r.stdout + r.stderr).strip()[-200:])
    return True


def draft(slug):
    still_for_spent_clips(slug)          # else the refused clip fails the render before the loop stage is reached
    if bad := words_on_slides(slug):
        print("\n".join(bad))
        return 1
    # a freshness verdict from an earlier render (or a worker that could not see the pictures) is not this render's: it would
    # print ✗ Sameness review, and the review that replaces it never runs while a ✗ stands (repair thread, 2026-12-22 night)
    old = folder(slug) / "sameness.md"
    if old.is_file():
        old.replace(folder(slug) / "sameness.prev.md")
    import gift_nifty
    if gift_nifty.keep(slug):
        print(f"GIFT Nifty: the saved reading's `{gift_nifty.KEY}` row written back into notes.md")
    cj = folder(slug) / "carousel.json"
    before = cj.read_text()
    moved = moved_apart(slug)
    rc, tail = render(slug)
    bad = failing(slug, since=render.started) + crashed(slug, rc)
    if bad and moved:                        # a moved picture is never the reason a post stops
        cj.write_text(before)
        subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), slug], cwd=ROOT, capture_output=True, text=True)
        print("the pictures were put back where they stood: " + "; ".join(bad)[:200])
        rc, tail = render(slug)
        bad = failing(slug, since=render.started) + crashed(slug, rc)
    if bad:
        print("\n".join(tail + bad))
        return 1
    print("render: every gate passes but the end stage's (cover loop, its review, the freshness review)")
    return 0


def cover_slug(slug):
    spec = json.loads((folder(slug) / "carousel.json").read_text())
    s1 = (spec.get("slides") or [{}])[0]
    return s1.get("poster") or f"{slug}-cover"


def wanted_pick(req):
    """the option this build request should build ("" = none asked). A later tap for the same post wins, whichever request runs first:
    two taps, or a tap after the 60-minute studio pick was queued, used to build (and animate and review) the losing cover too, and a
    retry of the older request put the old cover back."""
    folder_ = ROOT / "studio/schedule/build"

    def option(r):
        m = re.match(r"Cover option (\w)\b", str(r.get("note") or ""))
        return m[1].lower() if m and r.get("kind") == "revise" else ""
    try:
        mine = json.loads((folder_ / f"{req}.json").read_text())
    except (OSError, ValueError):
        return ""
    if not option(mine):
        return ""
    when = lambda r: jobs.ts(r.get("added") or "")
    best = mine
    for p in folder_.glob("*.json"):
        try:
            r = json.loads(p.read_text())
            if r.get("slug") == mine.get("slug") and option(r) and r.get("status") not in ("cancelled", "superseded") and when(r) > when(best):
                best = r
        except (OSError, ValueError, AttributeError, TypeError):
            continue
    return option(best)


def takes(slug, req):
    """does the code controller run this request? Every one for a post it is on, but not the editor's own change ("Fix slide 3 …"):
    its stages are all done by then, so it would answer "done" and change nothing."""
    import produce
    if not slug or not produce.controller_on(slug):
        return False
    try:
        r = json.loads((ROOT / "studio/schedule/build" / f"{req}.json").read_text())
    except (OSError, ValueError):
        return True
    return r.get("kind") != "revise" or bool(wanted_pick(req)) or any(str(k).startswith("controller_") for k in r)


def clear_choice(cover, first, series=False):
    """the studio's own pick, once both covers are painted: the painter sets a subject higher than asked, its words then need a box laid over
    it, and the clip moves under that box. Of 18 saved posts, 3 of 4 whose chosen cover needed a box had their clips refused, 1 of 14
    without (midday-2026-12-19-v3, E-439). A cover whose words stand clear comes first; the editor's tap is never changed. series: the insides
    are ordered in the world of the cover the director chose, so another cover would open a post about something else: suitcases followed a
    shelf of files (evening-2026-12-29-v4, E-627)"""
    if series:
        return first
    try:
        options = json.loads((cover / "cover-settled.json").read_text()).get("options") or []
    except (OSError, ValueError):
        return first
    boxed = {o.get("id"): any((o.get(k) or {}).get("plate") for k in ("claim", "dek")) for o in options}
    return next((i for i, b in boxed.items() if not b), first) if boxed.get(first) else first


def pick(slug):
    """the cover pick before any art is finished. A live post waits for the editor (COVER-PLAYBOOK §11); a test build takes the
    studio's pick (Archit 2026-12-22: tests never wait)."""
    spec_p = ROOT / "studio/posters" / cover_slug(slug) / "cover-spec.json"
    spec = json.loads(spec_p.read_text())
    ids = [o.get("id") for o in spec.get("options") or []]
    want = (os.environ.get("RM_COVER_PICK") or "").strip().lower()
    out = folder(slug) / ".cover-pick"
    if want in ids:
        out.write_text(want + "\n")
        print(f"cover: option {want} (the editor's pick)")
        return 0
    if os.environ.get("RM_CONTROLLER_TEST") == "1" or os.environ.get("RM_COVER_AUTO") == "1":
        import art_direction
        mine = clear_choice(spec_p.parent, spec.get("chosen"), art_direction.on(art_direction.APPROACHES, slug))
        if mine != spec.get("chosen"):
            print(f"cover: the words of option {spec.get('chosen')} need a box over its picture, option {mine}'s stand clear")
        out.write_text(str(mine) + "\n")
        print(f"cover: option {mine} (the studio's pick — {'test build' if os.environ.get('RM_CONTROLLER_TEST') == '1' else 'no editor pick in time'})")
        return 0
    import cover_build
    cover_build.link_cover(slug)
    for what, cmd in (("show the options in RM Inbox", ["engine/carousel.py", slug, "--options"]),
                      ("wait for the editor", ["engine/jobs.py", "block", slug,
                       f"COVER OPTIONS {slug}: choose {' or '.join(ids)} in RM Inbox → Studio (the studio's pick "
                       f"{spec.get('chosen')} is used if none comes in time)"])):
        r = subprocess.run([sys.executable, str(ROOT / cmd[0]), *cmd[1:]], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:                    # parked without the job's block nobody waits: no 60-min fallback, the post just ends
            print(f"cover: could not {what}: {(r.stderr or r.stdout).strip()[-200:]}")
            return 1
    print(f"cover: options in RM Inbox, waiting for the editor's pick (parked, exit {PARKED})")
    return PARKED


def apply_pick(slug, req):
    """the cover pick on the planner path, in code: `cover_build.py finish` with the option this request asks for. A DeepSeek worker
    spent 40 calls on "Cover option a" and never found that command (premarket-2026-12-23, 09:09, E-141)
    --force: the spec exists, so the engine built these covers, whatever the switch says for other posts (creative_director.HANDOFF)
    → 0 applied · 2 nothing to apply (no pick, or a cover the engine did not build) · 1 it could not"""
    want = wanted_pick(req)
    if not want:
        return 2
    spec_p = ROOT / "studio/posters" / cover_slug(slug) / "cover-spec.json"
    if not spec_p.is_file() or want not in [o.get("id") for o in json.loads(spec_p.read_text()).get("options") or []]:
        return 2
    r = subprocess.run([sys.executable, str(ROOT / "engine/cover_build.py"), "finish", slug, want, "--force"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print(f"cover option {want} not applied: {(r.stderr or r.stdout).strip()[-300:]}")
        return 1
    (folder(slug) / ".cover-pick").write_text(want + "\n")
    print(f"cover option {want} applied")
    return 0


def chosen(slug):
    p = folder(slug) / ".cover-pick"
    return p.read_text().strip() if p.is_file() else ""


def loop(slug):
    import still_cover
    cs = cover_slug(slug)
    cj = folder(slug) / "carousel.json"
    if still_for_spent_clips(slug):
        rc, tail = render(slug)
        bad = failing(slug, since=render.started) + crashed(slug, rc)
        print("\n".join(tail + bad) if bad else "still cover on slide 1: both clips were refused; open: the review's gates only")
        return 1 if bad else 0
    import cover_build

    def unmoved(rule, told):
        spec = still_cover.clear(json.loads(cj.read_text()))
        spec["slides"][0].pop("clip", None)
        spec["editorOverrides"] = {**(spec.get("editorOverrides") or {}), "stillCover": rule}
        cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
        rc, tail = render(slug)
        bad = failing(slug, since=render.started) + crashed(slug, rc)
        print("\n".join(tail + bad) if bad else told)
        return 1 if bad else 0

    if cover_build.calm_places(slug) and (words := still_cover.boxed(ROOT / "studio/posters" / cs)):       # nothing while switch 32 is off
        return unmoved(f"{still_cover.UNFILMED} · {words}", f"no clip bought: the cover's {words} needs a box over the picture, and the subject would move under it")
    import cover_assess
    still_cover.free_first(ROOT / "studio/posters" / cs)
    (ROOT / "studio/posters" / cs / "loop.json").unlink(missing_ok=True)      # a refused take of an earlier run says nothing about this one
    r = subprocess.run([sys.executable, str(ROOT / "engine/poster.py"), "loop", cs], cwd=ROOT, capture_output=True, text=True)
    if r.returncode and cover_assess.KEPT in r.stdout + r.stderr:      # nothing was asked of the clip's maker (switch 39, E-670)
        return unmoved(still_cover.UNAPPROVED, "no clip bought: the finished still was not approved for motion")
    if r.returncode:
        said = (r.stdout + r.stderr).strip().splitlines()      # every failed check, not the last five lines (which were all ✓)
        print("\n".join([ln for ln in said if ln.lstrip().startswith("✗")] or said[-5:]) or f"poster.py loop exit {r.returncode}")
        return 1
    spec = json.loads(cj.read_text())
    still_cover.clear(spec)                                                   # an earlier run finished with the still
    spec["slides"][0]["clip"] = {"src": f"studio/posters/{cs}/loop.mp4"}
    cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    rc, tail = render(slug)
    bad = failing(slug, since=render.started) + crashed(slug, rc)
    if bad:
        print("\n".join(tail + bad))
        return 1
    print("cover loop on slide 1; open: the review's gates only")
    return 0


def certify(slug):
    rc, tail = render(slug, "--audit")
    bad = failing(slug, pending_ok=False, since=render.started) + crashed(slug, rc)
    if bad:
        print("\n".join(bad))
        return 1
    import cold_read
    import slide_review
    d = folder(slug)
    left = cold_read.problems(d) or slide_review.from_review(d)      # jobs.py done asks for both on these exports
    import reader_accept
    taken = reader_accept.accepted(slug, d) if left else None      # Archit 2026-12-23: only the reader's findings → needs-repair
    if left and taken is not None and all(x.startswith("fresh reader: ") for x in left):
        print("audit: PASS · needs-repair, fresh reader only:\n" + "\n".join("  " + x for x in taken))
        return 0
    if left:
        print("\n".join(left))
        return 1
    print("audit: PASS")
    return 0


def main(argv):
    if len(argv) == 4 and argv[1] == "takes":
        return 0 if takes(argv[2], argv[3]) else 1
    if len(argv) == 3 and argv[1] == "wanted":
        print(wanted_pick(argv[2]))
        return 0
    if len(argv) == 4 and argv[1] == "apply":
        return apply_pick(argv[2], argv[3])
    if len(argv) < 3 or argv[1] not in ("draft", "pick", "loop", "certify"):
        print(__doc__)
        return 2
    return {"draft": draft, "pick": pick, "loop": loop, "certify": certify}[argv[1]](argv[2])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
