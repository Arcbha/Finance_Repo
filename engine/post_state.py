#!/usr/bin/env python3
"""engine/post_state.py — what the reviews of a post have settled, kept between build requests (Archit's plan of 2026-12-24, steps 2–3).

Every new build request used to buy a full Sonnet review of the post before it had repaired what the last one found: ten full reviews
for the 23 December pre-market post, most of them of slides nobody had touched. Now a review's record (cold-read.json) also says
which files, pictures and facts it judged, and code picks the next step from that, with its reason written down before any paid call:

  reuse    nothing the last look judged has changed: its verdict and open findings stand                    no call
  repair   some slides changed, but findings of the last look are still open: they come first               no call
  changed  the changed slides (one that prints the last look's own words is read as words), and slides whose verified fact changed, are looked at (engine/recheck.py)    one short call
           the cover's clip set again under words and a picture that passed: the clip alone is looked at, the words are not opened again
  full     no usable review yet, another story, another cover on a story not passed, other rules, or most slides changed       one full call
  hold     a slide is back to a version a review refused, or three looks of this engine left as many
           findings as before: nobody is asked until the engine or the post changes                        no call

A `controller_redo` that names "review" always buys the full review. Findings on the saved story never expire by themselves.

  studio/carousels/<slug>/.post-state.json     looks, decisions, counts; committed with the post · python3 engine/post_state.py <slug>
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import paid_calls  # noqa: E402

RULES = 1              # raise it when the review judges by other standards; new wording of the same rules keeps saved approvals
STUCK = 3              # looks of one engine that do not shrink the blocking findings
KEEP = 40
PICTURE = ("art", "seedreamAssets", "src", "layout", "medium", "type")       # what a slide shows besides its words
FREE = ("reuse", "repair", "hold")


def read(path):
    try:
        got = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}
    return got if isinstance(got, dict) else {}


def state_file(d):
    return Path(d) / ".post-state.json"


def sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()[:16]


# ---- what a look judged

def cites(slide):
    return set(re.findall(r"\bF\d+\b", " ".join(str(slide.get(k) or "") for k in ("cite", "fact"))))


def fact_texts(d):
    import slide_build
    try:
        return {k: sha([v.get("text"), v.get("status")]) for k, v in slide_build.facts(Path(d).name).items()}
    except (OSError, ValueError, KeyError, SystemExit):
        return {}


def looks_of(d, spec):
    """{slide: what it shows besides its words}; the cover's is the picked option"""
    out = {str(n): sha({k: s.get(k) for k in PICTURE}) for n, s in enumerate(spec.get("slides") or [], 1)}
    pick = Path(d) / ".cover-pick"
    out["1"] = sha(pick.read_text().strip() if pick.is_file() else "")
    return out


def cover_id(d, spec):
    """the cover's words, layout and picture as its spec has them, or "" when the engine did not build it"""
    import repair_round
    cover = repair_round.cover_of(d, spec)
    return sha(cover["option"]) if cover else ""


def clip_unseen(slug):
    """slide 1 plays a clip that has no pass of its own"""
    import cold_read
    got = cold_read.motion_part(slug)
    return bool(got) and not cold_read.motion_passed(got[0])


def clip_unjudged(slug):
    """nobody has looked at this very cut. One that was refused has been looked at: on the same slides its refusal stands, unpaid"""
    import cold_read
    got = cold_read.motion_part(slug)
    if not got:
        return False
    mo = read(got[0] / "poster.json").get("motion") or {}
    return mo["reviewed"] != cold_read.clip_seen(got[0]) if mo.get("reviewed") else not str(mo.get("review") or "").strip()


def basis(d):
    """saved with every review: the files it saw, the pictures in them, the verified facts under them, the rules it judged by"""
    import repair_round
    d = Path(d)
    spec = read(d / "carousel.json")
    known, used = fact_texts(d), set().union(*(cites(s) for s in spec.get("slides") or [] if isinstance(s, dict)), set())
    return {"files": repair_round.exported(d), "looks": looks_of(d, spec), "facts": {k: known[k] for k in sorted(used) if k in known},
            "cover": cover_id(d, spec), "rules": RULES}


def files_of(d, rec):
    """{export: hash} the review saw, or {} when an old record cannot prove it"""
    import recheck
    import repair_round
    if rec.get("files"):
        return rec["files"] if recheck.combined_hash(rec["files"]) == rec.get("export") else {}
    row = (repair_round.read(repair_round.state_file(d)).get("stages") or {}).get("review") or {}
    for files in (repair_round.exported(d), row.get("seen") or {}):
        if files and recheck.combined_hash(files) == rec.get("export"):
            return files
    return {}


def moved_facts(d, rec):
    """verified facts that say something else now, or are gone, since the review approved the slides that rest on them"""
    was = rec.get("facts") or {}
    now = fact_texts(d) if was else {}
    return sorted(k for k, v in was.items() if now.get(k) != v)


def on_facts(spec, ids):
    return {n for n, s in enumerate(spec.get("slides") or [], 1) if cites(s) & set(ids)}


def stale_facts(d, rec):
    """[] or why the approval no longer holds although every picture is the same"""
    ids = moved_facts(d, rec)
    at = sorted(on_facts(read(Path(d) / "carousel.json"), ids))
    return [f"verified facts changed under the review: {', '.join(ids)} (slides {', '.join(map(str, at)) or 'none'})"] if at else []


def since(d, rec):
    """→ (slides drawn anew or resting on another fact, slides that show another picture), or None when that cannot be told"""
    import repair_round
    was, now, spec = files_of(d, rec), repair_round.exported(d), read(Path(d) / "carousel.json")
    if not was or sorted(k[:2] for k in was) != sorted(k[:2] for k in now):
        return None
    drawn = {int(k[:2]) for k in now if now[k] != was.get(k)}        # 01.mp4 given up for 01.png is slide 1 changed, not another post
    pictures = {int(n) for n, v in looks_of(d, spec).items() if v != rec["looks"].get(n)} if rec.get("looks") else set()
    row = repair_round.current(d).get("stages", {}).get("review") or {}
    return drawn | on_facts(spec, moved_facts(d, rec)), (pictures | set(row.get("pictures") or [])) & drawn


def standing(d, rec):
    """the review without what it said about slides that changed since: all of it when nothing did, None when that cannot be told"""
    got = since(d, rec) if rec else None
    if got is None:
        return None
    if not got[0]:
        return rec
    left = left_open(d, got[0])
    changed = got[0] - set(left)

    def kept(rows):
        return [x for x in rows or [] if isinstance(x, dict) and x.get("slide") not in changed]
    desk, fresh = (rec.get(k) if isinstance(rec.get(k), dict) else {} for k in ("desk", "freshness"))
    out = {**rec, "partial": sorted(got[0]), "left": left, "confusions": kept(rec.get("confusions")),
           "repeats": [r for r in rec.get("repeats") or [] if isinstance(r, dict) and not changed & set(r.get("slides") or [])],
           "desk": {**desk, "fixes": kept(desk.get("fixes")), "figures": kept(desk.get("figures"))},
           "freshness": {**fresh, "resting_hits": kept(fresh.get("resting_hits"))}}
    return {k: v for k, v in out.items() if k != "motion"} if 1 in changed else out


def left_open(d, changed):
    """{slide: [what]} that the last round changed in part and drew, and that still looks as it left it: a refused picture beside new words"""
    import repair_round
    row = (read(state_file(d)).get("rounds") or [{}])[-1]
    now, out = repair_round.exported(d), {}
    for f in row.get("open") or []:
        name = next((k for k in now if f["slide"] in changed and int(k[:2]) == f["slide"]), None)
        if name and (row.get("files") or {}).get(name) == now[name]:
            out.setdefault(f["slide"], []).append(f["what"])
    return out


def settled(rec, f):
    """a finding of the last look that the round after it dealt with, on a slide it could not finish"""
    said = rec.get("left", {}).get(f.get("slide"))
    return said is not None and not any(re.sub(r"^\w[\w ]*: (?:fail: )?", "", f["what"])[:40] in x for x in said)


def blockers(d):
    import repair_round
    found = repair_round.review_findings(d, read(Path(d) / "carousel.json"))
    return None if found is None else repair_round.blocking(found)


def finding_id(f):
    """the same complaint about the same slide keeps its id whatever words the reviewer finds for it"""
    what = str(f.get("what", ""))
    kind = "repeat" if "is told twice" in what else what.partition(":")[0] if ":" in what[:24] else "other"
    return f"s{f.get('slide') or 0}-{f.get('owner')}-{re.sub(r'[^a-z]+', '-', kind.lower()).strip('-')[:20]}"


# ---- the next step

def engine():
    """this engine's code, as git knows it: a fix makes another try worth its price"""
    r = subprocess.run(["git", "rev-parse", "HEAD:engine"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip()[:12] if r.returncode == 0 else ""


def refused_before(d, state, changed):
    """a changed slide that is, to the pixel, a version an earlier look refused for its own fault"""
    import repair_round
    now = repair_round.exported(d)
    for look in reversed(state.get("looks") or []):
        for f in look.get("blocking") or []:
            name = next((k for k in now if f.get("slide") in changed and int(k[:2]) == f["slide"]), None)
            if name and not f["id"].endswith("-repeat") and look.get("files", {}).get(name) == now[name]:
                return f"slide {f['slide']} is back to the version refused at {look['at'][:16]}: {f['what'][:160]}"
    return ""


def stuck(state):
    last = (state.get("looks") or [])[-STUCK:]
    left = [len(x.get("blocking") or []) for x in last]
    if len(last) == STUCK and last[0].get("engine") and len({x.get("engine") for x in last} | {engine()}) == 1 and 0 < left[0] <= min(left[1:]):
        return f"the last {STUCK} looks of this engine left {', '.join(map(str, left))} blocking findings"
    return ""


def cells(value):
    """a printed field as one flat text, a table row read across: the reader quoted "Cummins Power source" off two cells"""
    import repair
    return repair.flat(" ".join(" ".join(str(x.get(k) or "") for k in ("name", "value", "change", "text")) if isinstance(x, dict) else str(x)
                                for x in (value if isinstance(value, list) else [value])))


def never_printed(d, state, changed):
    """a line two looks running could not follow, still printed though the last one wrote new words without it: the engine did not print
    them, and a third look asks the same. Jakson's table kept a cell the review had dropped, and three looks went on it (E-570). Asked once
    is not enough: other words on the slide often answer it, and such looks passed (evening-2026-12-21-v4, midday-2026-12-20-v2)"""
    import repair
    import repair_round
    last = (state.get("looks") or [])[-2:]
    if len(last) < 2 or any("asked" not in x for x in last):
        return ""
    spec = read(d / "carousel.json")
    written = repair_round.finished_words(d, spec)
    before = [(n, repair.flat(line)) for n, line in last[0]["asked"]]
    for n, line in last[1]["asked"]:
        quote = repair.flat(line)
        if n not in changed or n not in written or not quote or not any(n == m and was and (quote in was or was in quote) for m, was in before):
            continue
        for k, v in repair_round.printed(spec["slides"][n - 1]).items():
            if k in written[n] and quote in cells(v) and quote not in cells(written[n][k]):
                return f"slide {n} still prints “{line[:90]}”: two looks could not follow it, and the words the last one wrote instead are not on the slide"
    return ""


OWN = re.compile(r"slide (\d+): (?:(?:the follow line in its plain form|the follow slide prints the review's own line|"
                 r"[a-z, ]+ rewritten in the review's own words)(?:; )?)+$")


def own_words(d, changed):
    """changed slides whose every change since the last look is a line that look wrote itself, still as the round drew them. They are read
    as words, not looked at again: one wrong slide of midday-2026-12-19-v2 brought its reviewer's own clearer lines for five more, and
    all six were paid for as a second full review (27,798 tokens, E-305)"""
    rounds, now = read(state_file(d)).get("rounds") or [], {}
    import repair_round
    now = {int(k[:2]): (k, v) for k, v in repair_round.exported(d).items()}
    drawn = (rounds[-1].get("files") or {}) if rounds else {}
    said = {}
    for x in fixed_since(d):
        m = re.match(r"slide (\d+): ", x)
        if m:
            said.setdefault(int(m[1]), []).append(bool(OWN.match(x)))
    return {n for n in changed if n > 1 and n in now and all(said.get(n) or [False]) and drawn.get(now[n][0]) == now[n][1]}


def decide(slug):
    """→ {"action", "why", "changed", "own", "pictures", "old", "open", "clip"}; own: changed slides that print the last look's own words;
    clip: only the cover's clip is new, and only the clip is looked at"""
    import cold_read
    d = ROOT / "studio/carousels" / slug
    old, state = read(d / "cold-read.json"), read(state_file(d))

    def go(action, why, changed=(), pictures=(), open_=(), own=(), clip=False):
        return {"clip": clip, "action": action, "why": why, "changed": sorted(changed), "own": sorted(own), "pictures": sorted(pictures), "old": old, "open": list(open_)}
    if os.environ.get("RM_PAID_FRESH") == "1":
        return go("full", "the request asks for the review again")
    if not old.get("export"):
        return go("full", "first review of this post")
    if not cold_read.combined(slug):
        return go("full", "this post has no combined review")
    if not (old.get("desk") and old.get("freshness")):
        return go("full", "the last review is incomplete")
    if old.get("rules", RULES) != RULES:
        return go("full", "the review rules changed")
    got = since(d, old)
    if got is None:
        return go("full", "the last review cannot be matched to these slides")
    changed, pictures = got
    if not changed and clip_unjudged(slug):
        return go("changed", "the cover's clip has had no look of its own", {1}, clip=True)
    if not changed:
        return go("reuse", f"nothing changed since the review of {str(old.get('at'))[:16]}")
    desk = old.get("desk") if isinstance(old.get("desk"), dict) else {}
    settled = desk.get("verdict") == "PASS" and int(old.get("score") or 0) >= 4 and not blockers(d)
    if old.get("looks") and 1 in pictures and not settled:           # a story read and passed is not read again for its new cover (30,378 tokens, E-455)
        return go("full", "another cover was chosen", changed, pictures)
    names = ", ".join(map(str, sorted(changed)))
    open_ = blockers(d) or []
    if open_:
        return go("repair", f"slides {names} changed, but {len(open_)} finding(s) of the last look are still open", changed, pictures, open_)
    held = refused_before(d, state, changed) or stuck(state) or never_printed(d, state, changed)
    if held:
        return go("hold", held, changed, pictures)
    ids = moved_facts(d, old)
    spec = read(d / "carousel.json")
    if changed == {1} and settled and not pictures and 1 not in on_facts(spec, ids) and old.get("cover") and old["cover"] == cover_id(d, spec) \
            and clip_unseen(slug):
        return go("changed", "only the cover's clip was set again; its words and picture passed", {1}, clip=True)
    own = own_words(d, changed - pictures - on_facts(read(d / "carousel.json"), ids))
    refused = {f.get("slide") for f in ((state.get("looks") or [{}])[-1].get("blocking") or [])}
    look = changed - own or changed & refused or changed                # somebody looks at the result, at what was wrong first
    own -= look
    if len(look) > len(files_of(d, old)) // 2:
        return go("full", f"most slides changed ({names})", changed, pictures)
    if not str((old.get("desk") or {}).get("slide3") or "").strip() and {"01", "03"} <= {Path(f).stem for f in files_of(d, old)}:
        # the record at the end needs one sentence on slide 3's picture. A look that lost it (test 57) is asked for it here: without it a
        # post the desk had passed, with two reader remarks left, stopped as failed (E-309)
        slides = read(d / "carousel.json").get("slides") or []
        if len(slides) > 2 and slides[2].get("type") != "end":
            look, own = look | {3}, own - {3}
    return go("changed", f"slides {names} changed since the last look" + (f"; {', '.join(map(str, sorted(own)))} in its own words" if own else "")
              + (f"; facts {', '.join(ids)} are new" if ids else ""), look, pictures, own=own)


# ---- the record

def note(slug, decision):
    """written before anything is asked"""
    d = ROOT / "studio/carousels" / slug
    state = read(state_file(d))
    row = {**paid_calls.stamp(), "action": decision["action"], "why": decision["why"], "slides": decision["changed"],
           **({"own": decision["own"]} if decision.get("own") else {})}
    counts = {**state.get("counts", {})}
    counts[row["action"]] = counts.get(row["action"], 0) + 1
    paid_calls.write_json(state_file(d), {**state, "counts": counts, "decisions": [*state.get("decisions", []), row][-KEEP:]})


def looked(slug, decision):
    """a paid look came back: what it saw and what it left open"""
    import repair_round
    d = ROOT / "studio/carousels" / slug
    state = read(state_file(d))
    found = [{"id": finding_id(f), "slide": f.get("slide"), "what": f["what"][:200]} for f in blockers(d) or []]
    # the reader's own questions of this look: those of a slide it was not shown are the look's before it
    asked = [[c["slide"], str(c["line"])] for c in read(d / "cold-read.json").get("confusions") or []
             if isinstance(c, dict) and c.get("line") and isinstance(c.get("slide"), int) and (decision["action"] == "full" or c["slide"] in decision["changed"])]
    row = {**paid_calls.stamp(), "action": decision["action"], "slides": decision["changed"], "engine": engine(),
           "files": repair_round.exported(d), "blocking": found, "asked": asked}
    paid_calls.write_json(state_file(d), {**state, "looks": [*state.get("looks", []), row][-KEEP:]})


def repaired(d, stage, out):
    """a repair round ended: what it fixed since the last look tells the next one what to look for"""
    state = read(state_file(d))
    import repair_round
    left = [{"id": finding_id(f), "slide": f.get("slide"), "what": f["what"][:300]} for f in repair_round.blocking(out["left"]) if f.get("slide")]
    row = {**paid_calls.stamp(), "stage": stage, "fixed": out["fixed"], "open": left, "asked": out["asked"], "files": repair_round.exported(d)}
    paid_calls.write_json(state_file(d), {**state, "rounds": [*state.get("rounds", []), row][-KEEP:]})


def fixed_since(d):
    """what every round changed since the last look, of this request or an earlier one"""
    state = read(state_file(d))
    last = (state.get("looks") or [{}])[-1].get("at", "")
    return list(dict.fromkeys(str(x) for r in state.get("rounds") or [] if r["at"] >= last for x in r.get("fixed") or []))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    got = read(state_file(ROOT / "studio/carousels" / sys.argv[1]))
    print("counts: " + (", ".join(f"{k} {v}" for k, v in sorted(got.get("counts", {}).items())) or "none yet"))
    for r in got.get("decisions", []):
        print(f"{r['at'][:16]} {r['action']:<8} {r['why'][:160]}")
    for r in got.get("looks", []):
        print(f"{r['at'][:16]} look     {len(r['blocking'])} blocking: {', '.join(f['id'] for f in r['blocking']) or 'none'}")
