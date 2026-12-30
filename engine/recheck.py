#!/usr/bin/env python3
"""engine/recheck.py — the second review looks at what changed (2026-12-23, the audit's "changed slides plus relevant context").

After a repair round that settled every finding of the Sonnet review (engine/repair_round.py), the review used to be bought again
whole: every slide full size, for one rewritten line. Here the reviewer gets the pictures of the slides whose export changed and the
printed words of the others, and answers the same questions about them. What the first review said about the unchanged slides
stands. The merged answer is saved exactly where the full review saves it (cold-read.json, sameness.md, desk.md, motion.review), bound
to the new exports, and judged by the same code.

Which review runs, or none, is engine/post_state.py's choice; cold_read.py run asks it first. A new build request goes by the same
rule: what the last review said about slides that have not changed since stands.

Freshness is asked again only for a new picture: other words in the same layout show the same elements. Of the first review's
elements the refused ones are dropped, the rest stay recorded for the post.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import cold_read  # noqa: E402
import early_checks  # noqa: E402
import paid_calls  # noqa: E402
import post_state  # noqa: E402
import repair_round  # noqa: E402
import reviewer_words  # noqa: E402

READ = """You are a FRESH READER of an Instagram carousel by The Rupee Magazine, an Indian markets page.
You have never seen this story. It has {total} slides. You see {these}, in order{how}
The other slides are given only as the words printed on them:
{others}
Judge {these}, read in their place between the others.

{after}ONLY this JSON object:
{{"what": "what happened, in your own words, one sentence",
  "why": "why it happened, as the slides explain it, one sentence",
  "soWhat": "what it means for an Indian investor like you, one sentence",
  "confusions": [{{"slide": 3, "line": "the exact words", "why": "what you could not follow"}}],
  "repeats": [{{"slides": [2, 7], "figure": "25,900.60", "why": "told twice, nothing new the second time"}}],
  "score": 1-5}}
score: 5 = a newcomer follows it at first read; 4 = follows, one small bump; 3 or less = had to guess somewhere.
Be strict and literal: if you had to guess what a line on {these} meant, it is a confusion. A repeat counts when one of its places is
on {these}. If you understood everything, leave both lists empty. No readable text or an empty picture is a confusion."""

FRESH = """

The FRESHNESS review of the new picture(s) on slide(s) {pictures}, beside the sheet of recent posts{recent}
Name each new picture's visual elements in short plain phrases, the defining shape first. Not colours, not the wordmark or the type.
Use these names when it is the same element: {vocab}
Resting (never again, not even renamed): {rest}
Verdict FAIL when a new picture shows a resting element.
Key: "freshness": {{"elements": ["…"], "resting_hits": [{{"slide": 4, "element": "…", "instead": "one fresh angle"}}],
"verdict": "PASS or FAIL", "why": "one sentence"}}"""

CLIP = """The cover of an Instagram carousel was read and passed. Since then only its moving clip was set again: the words and the picture are the
ones that passed. {seen}Judge the clip alone, and that every printed word stays whole and clear of what moves. Never judge what the words say."""

DESK = """

The DESK FINAL{pack}. You are the desk editor who knows the story. Judge {these} against the pack:
- every figure printed there matches a CONFIRMED fact (value, unit, date, period); name its fact key, or "none";
- dates and IST times are right; companies by their full listed name; no hype, no advice; the source outlet is never named;
- what the last review asked for is settled, in its words or in others: {asked}
  Wording that broke a rule below was changed on purpose: judge what the slide says now, never ask for the same words again.
{changes}At most 3 fixes, each naming the slide and the exact change. Wording you propose is checked by code: it uses only figures of CONFIRMED
facts, keeps the slide's `who`, when the pack gives one, in its words, at most 16 words a sentence and 2 sentences in a dek, stays within the slide's word limit
given in the pack, and prints no figure another inner slide already prints; a headline holds a name or a figure. The sentence that starts
"GIFT Nifty" is written by code from market data and stands in every pre-market post: check its figures, do not ask to reword or delete
it. Slide 3 shows the cover's character or object again, in a new pose, and carries the follow footer: both are the editor's rule, so do not
ask for another picture there because it does not show the slide's subject. If slide 3 is among them, describe it in "slide3" in one full
sentence: what its picture shows, how it carries the words, whether every line reads in full.
Key: "desk": {{"figures": [{{"slide": 2, "figure": "25,728.55", "fact": "F01 or none", "ok": true}}],
"fixes": [{{"slide": 4, "change": "…"}}], "slide3": "…", "voice": "PASS or FAIL", "verdict": "PASS or FIX", "why": "one sentence"}}"""


def load(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


def number(name):
    return int(name[:2])


def due(slug):
    """→ {"changed": [slides], "pictures": [slides], "old": the last review} when only the changes need a look (engine/post_state.py)"""
    got = post_state.decide(slug)
    return {k: got[k] for k in ("changed", "own", "pictures", "old", "clip")} if got["action"] == "changed" else None


def combined_hash(files):
    """cold_read.export_hash from the per-file hashes"""
    import hashlib
    h = hashlib.sha256()
    for name in sorted(files):
        h.update(name.encode())
        h.update(bytes.fromhex(files[name]))
    return h.hexdigest()


def words(slug, skip):
    """the printed words of the slides whose picture is not sent"""
    d = ROOT / "studio/carousels" / slug
    spec = load(d / "carousel.json")
    out = []
    for n, s in enumerate(spec.get("slides") or [], 1):
        if n in skip:
            continue
        if n == 1:
            cover = repair_round.cover_of(d, spec)
            said = [repair_round.said(v) for v in repair_round.cover_lines(cover["option"]).values()] if cover else [s.get("title")]
        else:
            # the follow slide prints `line` and `cta`: its heading, which nobody sees, was read as a third telling (E-342)
            shown = [s["line"], s.get("cta")] if s.get("type") == "end" and s.get("line") else repair_round.printed(s).values()
            said = [json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v for v in shown]
            said += [s.get(k) for k in ("followLine", "follow3")]
        out.append(f"Slide {n}: " + " | ".join(str(x) for x in said if x))
    return "\n".join(out) or "(none)"


def asked_before(old, changed, now=None):
    """the first review's findings on the changed slides, for the desk (which knows the story), never for the blind reader. now: the words
    of those slides today; a quoted line that still stands was answered beside it"""
    def stands(c):
        line = repair_round.repair.flat(str(c.get("line") or ""))
        return bool(line) and line in repair_round.repair.flat(" ".join(map(str, now.get(c.get("slide"), ()))))
    now = now or {}
    out = [f"slide {c.get('slide')}: unclear “{c.get('line')}”" + (" (the reader's question; that line stands on purpose, other words on the slide were "
           "rewritten to answer it, and your reading above says whether they do)" if stands(c) else "")
           for c in old.get("confusions") or [] if c.get("slide") in changed]
    out += [f"{r.get('figure')} told twice (slides {r.get('slides')})" for r in cold_read.told_twice(old)]
    desk = old.get("desk") if isinstance(old.get("desk"), dict) else {}
    out += [f"slide {f.get('slide')}: {f.get('change')}" for f in desk.get("fixes") or [] if isinstance(f, dict)]
    return "; ".join(out)[:1500] or "nothing in words"


def printed_now(d, nums):
    """{slide: its printed values today}"""
    slides = load(d / "carousel.json").get("slides") or []
    return {n: [x for v in repair_round.printed(slides[n - 1]).values() for x in (v if isinstance(v, list) else [v])] for n in nums if 1 < n <= len(slides)}


UNCHANGED = re.compile(r"(?i)\b(?:still (?:reads|stands|says|prints)|unchanged|has(?: not|n['’]t) changed|same (?:words|line))\b[^.]*\breview\b|"
                       r"\breview\b[^.]*\b(?:still (?:reads|stands|says|prints)|unchanged|has(?: not|n['’]t) changed|same (?:words|line))\b")


def answered_beside(old, new, changed):
    """a desk fix whose only ground is that a line the READER once asked about has not changed, when the reader of this same look follows
    the slide: the question was answered beside the line. "Replace the unclear dek, which still reads exactly as the last review flagged
    it" stopped a post its reader had just given 5 of 5 (evening-2026-12-19-v2, E-416). A line the desk itself asked for, a figure
    without its fact, or any other ground still counts → the notes of what was let go"""
    desk = new.get("desk") if isinstance(new.get("desk"), dict) else {}
    fixes = [f for f in desk.get("fixes") or [] if isinstance(f, dict)]
    was = old.get("desk") if isinstance(old.get("desk"), dict) else {}
    on = lambda rows, n: any(isinstance(x, dict) and x.get("slide") == n for x in rows or [])  # noqa: E731
    gone = [f for f in fixes if (n := f.get("slide")) in changed and UNCHANGED.search(str(f.get("change") or ""))
            and len(re.findall(r"[.!?](?:\s|$)", str(f["change"]).strip())) <= 1
            and on(old.get("confusions"), n) and not on(was.get("fixes"), n) and not on(new.get("confusions"), n)
            and not any(n in (r.get("slides") or []) for r in new.get("repeats") or [] if isinstance(r, dict))
            and not any(isinstance(x, dict) and x.get("slide") == n and not x.get("ok") for x in desk.get("figures") or [])]
    if gone:
        desk["fixes"] = [f for f in fixes if f not in gone]
        desk["answered"] = gone
        if not desk["fixes"] and str(desk.get("voice", "")).upper().startswith("PASS"):
            desk["verdict"] = "PASS"
    return [f"slide {f['slide']}: the reader follows it now, so an unchanged line is no finding" for f in gone]


def since(slug, job):
    """what the round changed on these slides. The first review saw the rest of them: run 14 of premarket-2026-12-23 was stopped for a
    picture it had passed eight minutes earlier (E-183). A wrong or misleading line blocks wherever it stands"""
    d = ROOT / "studio/carousels" / slug
    row = repair_round.current(d).get("stages", {}).get("review") or {}
    done = "; ".join(post_state.fixed_since(d) or [str(x) for x in row.get("fixed") or []])[:900]
    if not done and 1 in job["changed"] and 1 not in job["pictures"] and job["old"].get("cover") and \
            job["old"]["cover"] == post_state.cover_id(d, load(d / "carousel.json")):       # no round changed it: the clip was set again (E-506)
        done = "slide 1's clip, under the same words"
    return f"- changed since that review: {done}. It saw and passed the rest of these slides, " \
        f"{'the other pictures' if job['pictures'] else 'their pictures'} included: open that again only for a wrong figure, date or name, or for a line that misleads;\n" \
        if done else ""


def own_words(job):
    """slides that print the last review's own words: their figures are checked, their pictures are not sent"""
    n = ", ".join(map(str, job.get("own") or []))
    return f"- slide(s) {n} print the finished words that review wrote, given above as words: check their figures too, and name them only " \
        "for a wrong figure, date or name, or for a line that misleads;\n" if n else ""


def parts(slug, job, attached):
    """(the blind reading, everything after it, [(label, picture)] for each). attached: the pictures travel in the message
    (cold_read's inline review); else the prompt names the files to Read"""
    d = ROOT / "studio/carousels" / slug
    n = job["changed"]
    frames = {int(f.stem): f for f in cold_read.frames(d)}
    these = "slide " + str(n[0]) if len(n) == 1 else "slides " + ", ".join(map(str, n))

    def rel(p):
        return str(Path(p).relative_to(ROOT))
    how = ", attached above." if attached else " (Read each file, no other until told):\n" + "\n".join(f"- {rel(frames[i])}" for i in n)
    first = reviewer_words.reader(early_checks.reader(READ, slug), slug).format(total=len(frames), these=these, how=how, others=words(slug, n),
                        after="Reply with " if attached else "Your answer starts with this reading: ")
    shown = [(f"Slide {i}", frames[i]) for i in n]
    rest, more, keys = "", [], ["desk"]
    if job["pictures"]:
        import sameness
        sameness.brief(slug)
        recent = d / "recent.jpg"
        L = sameness.ledger()
        ids = list(dict.fromkeys(e for p in sameness.recent(slug, 10) for e in L["posts"].get(p, {}).get("elements", [])))
        rest += FRESH.format(pictures=", ".join(map(str, job["pictures"])), recent=", attached." if attached else f": Read {rel(recent)}.",
                             vocab="; ".join(sameness.name(L, e) for e in ids[:80]) or "(none yet)",
                             rest="; ".join(sameness.name(L, e) for e in sameness.resting(slug)) or "(none)")
        more.append(("Recent posts", recent))
        keys.append("freshness")
    import art_direction
    choice, first_pictures = art_direction.ask_choice(slug, job["pictures"], attached)          # nothing while its switch is off
    if choice:
        rest += choice
        more += first_pictures
        keys.append("picture_choice")
    pack = cold_read.desk_pack(slug)
    rest += reviewer_words.desk(DESK, slug).format(these=these, changes=since(slug, job) + own_words(job), asked=asked_before(job["old"], n, printed_now(d, n)),
                        pack=": the pack is at the end of this message" if attached else f": now Read {rel(pack)}")
    if motion_open(slug):
        strip = d / "cold-read/loop-strip.jpg"
        text = cold_read.motion_part(slug)[1]
        rest += text.replace(f"Read {rel(strip)}:", '"Cover loop", attached, shows') if attached else text
        more.append(("Cover loop", strip))
        keys.append("motion")
    rest += "\n\nThen reply with ONLY one JSON object holding the key(s) " + ", ".join(f'"{k}"' for k in keys) + \
        ("." if attached else " beside the reading's own keys, all in that one object.")
    if attached:
        rest += "\n\n=== DESK PACK ===\n" + pack.read_text()
    return (first, shown), (rest, more)


def motion_open(slug):
    """the loop has no passing look yet: it was refused, or set again since"""
    return post_state.clip_unseen(slug)


def clip_parts(slug, attached):
    """the one short question when only the cover's clip is new: its strip and one frame at reading size, no story, no facts"""
    d = ROOT / "studio/carousels" / slug
    strip, frame = d / "cold-read/loop-strip.jpg", next(f for f in cold_read.frames(d) if int(f.stem) == 1)
    text = cold_read.motion_part(slug)[1].split("PART 4 — the ", 1)[1].replace(" Add one more key to the same JSON object:", "\nReply with ONLY one JSON object:")
    text = text.replace('"motion": {', '{"motion": {', 1) + "}"
    if attached:
        import small_review
        if small_review.on(slug):
            frame = small_review.small(frame, d / "cold-read", small_review.SLIDE_W)
        text = text.replace(f"Read {strip.relative_to(ROOT)}:", '"Cover loop", attached, shows')
    seen = '"Slide 1", attached, is one frame of it. ' if attached else f"Read {frame.relative_to(ROOT)}: one frame of it. "
    return ((CLIP.format(seen=seen) + "\n\n" + text[0].upper() + text[1:], [("Slide 1", frame), ("Cover loop", strip)]),)


def with_clip(old, new):
    """the review as it stands, with the look at the clip"""
    left = {"export", "reader", "at", "files", "looks", "facts", "rules", "cover"}
    return {**{k: v for k, v in old.items() if k not in left}, "motion": new["motion"],
            "recheck": {"slides": [1], "clip": True, "first": str(old.get("export"))[:16]}}


def merged(old, new, job):
    """the first review where nothing changed, the new one where something did"""
    changed = {*job["changed"], *job.get("own", ())}

    def kept(rows):
        return [x for x in rows or [] if isinstance(x, dict) and x.get("slide") not in changed]
    out = {k: new.get(k) for k in ("what", "why", "soWhat", "score")}
    out["confusions"] = kept(old.get("confusions")) + list(new.get("confusions") or [])
    out["repeats"] = [r for r in old.get("repeats") or [] if not changed & set(r.get("slides") or [])] + list(new.get("repeats") or [])
    was, now = (x.get("desk") if isinstance(x.get("desk"), dict) else {} for x in (old, new))
    now = {k: v for k, v in now.items() if k not in ("rule", "slide3") or v}          # "slide3": "" of a look at slide 5 wiped the first look's sentence (E-211)
    seen = {k: was[k] for k in ("rule", *(() if 3 in job["changed"] else ("slide3",))) if was.get(k)}      # slide_review.py's record; "own": its picture stands (E-309)
    out["desk"] = {**seen, **now, "figures": kept(was.get("figures")) + list(now.get("figures") or []),
                   "fixes": kept(was.get("fixes")) + list(now.get("fixes") or []),
                   **({"clearer": kept(was.get("clearer")) + list(now.get("clearer") or [])} if now.get("clearer") or was.get("clearer") else {})} if now else {}
    if out["desk"] and "question" not in out["desk"] and kept([was.get("question")]):          # the first look's word on a question that still stands (E-503)
        out["desk"]["question"] = was["question"]
    # a picture called lost and not drawn again is still lost when only the words beside it were changed (E-655)
    first = [r for r in (old.get("desk") or {}).get("pictures") or [] if isinstance(r, dict) and r.get("slide") not in job["pictures"] and str(r.get("point")).lower() == "lost"] if isinstance(old.get("desk"), dict) else []
    if out["desk"] and first:
        out["desk"]["pictures"] = first + [r for r in out["desk"].get("pictures") or [] if r not in first]
    was = old.get("freshness") if isinstance(old.get("freshness"), dict) else {}
    if job["pictures"]:
        now = new.get("freshness") if isinstance(new.get("freshness"), dict) else {}
        gone = {str(h.get("element")).lower() for h in was.get("resting_hits") or []}
        same = [e for e in was.get("elements") or [] if str(e).lower() not in gone]
        out["freshness"] = {**now, "elements": same + [e for e in now.get("elements") or [] if e not in same]} if now.get("elements") else {}
    else:
        out["freshness"] = was
    if isinstance(new.get("motion"), dict):
        out["motion"] = new["motion"]
    return {**out, "recheck": {"slides": sorted(job["changed"]), **({"own": job["own"]} if job.get("own") else {}), "first": str(old.get("export"))[:16]}}


class Refused(RuntimeError):
    pass


def ask(slug, job):
    """→ (reply, saved-call key, reused): one Sonnet request through the role server, saved before it is read"""
    import studio_role
    inline = getattr(cold_read, "inline", None)              # the pictures in the message, when that switch is in this engine and on
    attached = bool(inline and inline(slug))
    turns = clip_parts(slug, attached) if job.get("clip") else parts(slug, job, attached)
    files = [p for _, shown in turns for _, p in shown]
    if attached:
        body = {"messages": [{"text": t, "images": [{"label": a, "path": str(p.relative_to(ROOT))} for a, p in shown]} for t, shown in turns]}
        import small_review
        if small_review.on(slug) and not job.get("clip"):
            body["messages"] = small_review.shrink(body["messages"], ROOT / "studio/carousels" / slug / "cold-read")
        files = [ROOT / im["path"] for m in body["messages"] for im in m["images"]]
        brief = json.dumps(body, ensure_ascii=False)
    else:
        brief = turns[0][0] if job.get("clip") else turns[0][0] + "\n\nWhat follows is only for AFTER that reading, which stays as you wrote it." + turns[1][0]

    def send():
        got = studio_role.call_role_server("cold-reader", brief)
        if got.get("error"):
            raise Refused(str(got["error"]))
        return got
    return paid_calls.ask(ROOT / "studio/carousels" / slug, "recheck", "claude-sonnet", brief, send, files)


def answer(reply, clip=False):
    if clip:
        from json_mend import mend
        got = mend((reply.get("results") or [reply.get("result", "")])[-1]) or {}
        if not (isinstance(got.get("motion"), dict) and str(got["motion"].get("review") or "").strip()):
            raise ValueError("the reviewer said nothing of the clip")
        return {"motion": got["motion"]}
    if isinstance(reply.get("results"), list):               # one answer a message: the later one never rewrites the reading
        return cold_read.merge(reply["results"])
    return cold_read.parse(reply.get("result", ""))


def note(slug, status, reply, reused, **kw):
    import step_result as sr
    calls = [] if reused else [sr.call("claude", "cold-reader+recheck", model=str(reply.get("model") or ""), **sr.measured(reply.get("usage")),
                                       **({"rc": 1, "error": kw["error"]} if kw.get("error") else {}))]
    try:
        sr.record(slug, sr.StepResult("review", status, calls=calls, **kw))
    except (OSError, ValueError) as exc:
        print(f"(step row not written: {exc})", file=sys.stderr)


def run(slug, job):
    """the review's exit codes: 0 PASS · 1 findings · 3 the reviewer could not answer · 4 held"""
    d = ROOT / "studio/carousels" / slug
    held = cold_read.audit_gate(d) + cold_read.money_gate(slug)
    if held:
        print("Review held (no call): " + "; ".join(held))
        return 4
    if not os.environ.get("RM_STUDIO_ROLE_SOCKET"):
        return cold_read.run(slug)
    print("Second review: the cover's clip only; the first review stands for every word" if job.get("clip") else
          f"Second review: slide(s) {', '.join(map(str, job['changed']))} only; the first review stands for the rest")
    try:
        reply, key, reused = ask(slug, job)
    except RuntimeError as exc:                              # the provider said no, or this request already left in this run
        print(f"The fresh reader could not run: {exc}")
        note(slug, "failed", {}, isinstance(exc, paid_calls.Unresolved), error=str(exc))
        return 3
    try:
        new = answer(reply, bool(job.get("clip")))
    except ValueError:
        paid_calls.settle(d, [key], False)                   # unreadable: it may be asked again
        raise
    paid_calls.settle(d, [key], bool(new.get("desk") or job.get("clip")))
    for x in [] if job.get("clip") else answered_beside(job["old"], new, job["changed"]):
        print(x)
    if new.get("picture_choice"):                        # before the review is saved: it speaks of the slides as they are printed
        import art_direction
        for x in art_direction.choose(slug, new["picture_choice"], job["pictures"]):
            print(x)
    data, reader = with_clip(job["old"], new) if job.get("clip") else merged(job["old"], new, job), reply.get("model", "claude")
    cold_read.standing_motion(slug, data)
    if isinstance(data.get("desk"), dict):
        import art_direction
        data["desk"] = art_direction.picture_fixes(slug, data["desk"])
    bad = judge(slug, data, reader, cold_read.save(slug, data, reader))
    note(slug, "failed" if bad else "done", reply, reused, problems=bad, outputs=[f"studio/carousels/{slug}/cold-read.json"])
    return 1 if bad else 0


def stand(slug, decision):
    """no call: the last review speaks for the slides it saw. The same exit codes as run()"""
    d = ROOT / "studio/carousels" / slug
    held = cold_read.audit_gate(d) + cold_read.money_gate(slug)
    if held:
        print("Review held (no call): " + "; ".join(held))
        return 4
    if decision["action"] == "reuse":
        old = decision["old"]
        bad = judge(slug, old, old.get("reader", "claude"), old)
    elif decision["action"] == "hold":
        bad = [f"held, no review bought: {decision['why']}"]
    else:
        bad = [f["what"] if not f.get("slide") else f"slide {f['slide']}: {f['what']}" for f in decision["open"]]
    print("\n".join(bad) if decision["action"] != "reuse" else f"{len(bad)} finding(s) still open")
    note(slug, "failed" if bad else "done", {}, True, problems=bad)
    return 1 if bad else 0


def judge(slug, data, reader, rec):
    """one whole answer → everything it leaves open, each part saved where its gate reads it"""
    d = ROOT / "studio/carousels" / slug
    reader_bad = cold_read.verdict(d, rec)
    bad = list(reader_bad)
    seen = cold_read.save_motion(slug, data.get("motion")) if "motion" in data else None
    if motion_open(slug):
        bad.append(f"cover loop: {seen or 'not reviewed'}")
    bad += [got for _, ok, got, _ in cold_read.save_fresh(slug, data["freshness"], reader) if not ok]
    gates = cold_read.audit_gate(d) + cold_read.money_gate(slug)
    ok, fixes = cold_read.save_desk(slug, data["desk"], reader_bad, reader, gates)
    bad += [f"engine: {g}" for g in gates] + [f"desk: slide {f.get('slide')}: {f.get('change')}" for f in fixes]
    bad += [] if ok or fixes or reader_bad or gates else ["desk: no PASS"]
    if hasattr(cold_read, "save_defects"):
        cold_read.save_defects(slug, data, gates)
    print("\n".join(bad) if bad else f"Review: PASS (score {rec.get('score')})")
    return bad
