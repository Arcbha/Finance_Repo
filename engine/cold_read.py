#!/usr/bin/env python3
"""engine/cold_read.py — the fresh reader (editor 2026-12-16, E-105: "Establish a system this type of writing is improved further").

A model that never saw the brief, the notes or the sources looks only at the exported slides, as a reader on Instagram
would, and says what happened, why, and what it means for them, then lists every line it could not follow and every figure
it was told twice. The desk-editor's own "cold read" knows the story already; this one does not. The verdict is bound to
the exports' hash, so changing a slide asks for a new read.

  python3 engine/cold_read.py run <slug>        frames + a Claude Sonnet reader on the role server → cold-read.json
  python3 engine/cold_read.py brief <slug>      the reader's brief (chat runs: give it to a FRESH subagent, nothing else)
  python3 engine/cold_read.py save <slug> <reply.json|->   store a reader's JSON reply against the current exports
  python3 engine/cold_read.py check <slug>      PASS or the problems (jobs.py done requires PASS for posts from 2026-12-17)
  python3 engine/cold_read.py brief <slug> --combined   the same reader also does the blind freshness review (below)
  python3 engine/cold_read.py bench <slug…> [--run-id R]  the combined review replayed on shipped posts (nothing written to
                                                them) beside their own fresh read and freshness verdicts → studio/benchmarks/coordinator/R/blind/
  python3 engine/cold_read.py trend             the last 15 reads: scores, confusions, repeats (studio/cold-read-ledger.jsonl)

Combined blind review (Phase 8 P1, 2026-12-19; switch economics.budget.phases "7_blind_review", or the coordinator's trial_slugs):
the freshness review was a Flash worker stage of ~100 turns (≈ $0.12 a post) and a second look at the same pictures. Both reviews
are blind (pictures only), so one Sonnet call does them in order: first the reading from the slides alone, then the freshness
naming with recent.jpg. Separate verdicts: cold-read.json for the reader; sameness.md + the ledger (sameness.record) for freshness,
and the engine's own measured checks (Composition echo, resting elements, Fresh build) still judge it. The desk-editor, who
knows the story, stays a separate review; facts stay with the engine's two-source checks.
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "studio/cold-read-ledger.jsonl"
FROM = "2026-12-17"
PASS_SCORE = 4

BRIEF = """You are a FRESH READER of an Instagram carousel by The Rupee Magazine, an Indian markets page.
You have never seen this story. Look ONLY at these slide images, in order (Read each file):
{files}
Do not open any other file, search the web or run commands. Judge only what the slides show.

Then reply with ONLY this JSON object:
{{"what": "what happened, in your own words, one sentence",
  "why": "why it happened, as the slides explain it, one sentence",
  "soWhat": "what it means for an Indian investor like you, one sentence",
  "confusions": [{{"slide": 3, "line": "the exact words", "why": "what you could not follow: an unnamed 'this', a term never explained by what it did, a metaphor you had to decode, a jump the previous line did not set up"}}],
  "repeats": [{{"slides": [2, 7], "figure": "25,900.60", "why": "told twice, nothing new the second time"}}],
  "score": 1-5}}
score: 5 = a newcomer follows every slide at first read; 4 = follows, one small bump; 3 or less = had to guess somewhere.
Be strict and literal: if you had to guess what a line meant, it is a confusion. If you understood everything, leave both lists empty.
If a slide shows no readable text or an empty picture, list it as a confusion."""


FRESH = """

PART 2 — only AFTER your reading above is settled (it must rest on the slides alone): the FRESHNESS review.
The one other file you may now Read: {recent} — the last posts of this page, newest first.
Name every visual element of THIS post's slides in short plain phrases, its defining shape first, then where it sits: shapes and
props (sun disc on a horizon, coin stack), compositions (figure at the edge of a cliff), textures and effects (radial glow blob
in a corner, halftone), layout habits (headline over a giant numeral over body), worlds (time-of-day light world). Not colours,
not the fixed chrome (wordmark, follow slide, CTA pill, the house type).
Use these names when it is the same element: {vocab}
Resting for this post (seen in ≥ 2 of the last 5 posts, or flagged by the editor — never again, not even renamed): {rest}
Verdict FAIL when any element of this post is resting, or when the post as a whole reads as the same post again beside the recent
sheet (then name that shared thing as an element).
Add one more key to the same JSON object:
"freshness": {{"elements": ["…"], "resting_hits": [{{"slide": 4, "element": "…", "instead": "one fresh angle"}}],
"verdict": "PASS or FAIL", "why": "one sentence"}}"""


DESK = """

PART 3 — only AFTER parts 1 and 2 are written: the DESK FINAL. Now, and only now, Read {pack} — the verified facts and the
planned words. You are the desk editor who knows the story. Your fresh reading above stays as you wrote it. Judge the slides you
already saw against the pack:
- every figure printed on a slide matches a CONFIRMED fact in the pack (value, unit, date, period); name its fact key, or
  "none" when no fact holds it;
- dates and IST times are right; nothing stale (no festival, results day or event that has already gone by);
- each slide says one clear thing a first-time investor follows; every company by its full listed name; no hype, no advice
  (no buy/sell/target, nothing SEBI would read as a tip); the source outlet is never named;
- the cover's claim is paid off; slide 3 carries the follow footer; the post ends on the closing slide then the solo follow slide.
At most 3 fixes, each naming the slide and the exact change. Add one more key to the same JSON object:
"desk": {{"figures": [{{"slide": 2, "figure": "25,728.55", "fact": "F01 or none", "ok": true}}],
"fixes": [{{"slide": 4, "change": "…"}}], "voice": "PASS or FAIL", "verdict": "PASS or FIX", "why": "one sentence"}}"""


MOTION = """

PART 4 — the COVER LOOP. Read {strip}: frames of slide 1's loop, left to right. The cover's planned action: "{action}".
Still: "{still}". At phone size, is that action what you see? Fail it for a hole, a half-object left behind, a torn strip, a
moving ground or background, a sliding crop, or no visible action at all. Add one more key to the same JSON object:
"motion": {{"review": "pass: <what you see moving, in a sentence>" or "fail: <what is wrong>"}}"""


def motion_part(slug):
    """the loop's review rides in the same call when slide 1 plays a shot loop (gate "Cover motion reviewed")"""
    try:
        s1 = json.loads((folder(slug) / "carousel.json").read_text())["slides"][0]
    except (OSError, ValueError, KeyError, IndexError):
        return None
    if not (isinstance(s1.get("clip"), dict) and str(s1["clip"].get("src", "")).endswith("/loop.mp4")):
        return None
    pdir = ROOT / "studio/posters" / (s1.get("poster") or f"{slug}-cover")
    try:
        mo = json.loads((pdir / "poster.json").read_text()).get("motion") or {}
    except (OSError, ValueError):
        return None
    if not (pdir / "loop-strip.jpg").is_file() or not mo.get("action"):
        return None
    own = folder(slug) / "cold-read"            # the reviewer reads only inside the post's own folder (studio_role.run_review)
    own.mkdir(exist_ok=True)
    (own / "loop-strip.jpg").write_bytes((pdir / "loop-strip.jpg").read_bytes())
    return pdir, MOTION.format(strip=(own / "loop-strip.jpg").relative_to(ROOT), action=mo["action"], still=mo.get("still", "—"))


def save_motion(slug, mo):
    """PART 4's verdict → poster.json motion.review (read by the audit's "Cover motion reviewed")"""
    got = motion_part(slug)
    review = str((mo or {}).get("review") or "").strip()
    if not got or not review:
        return None
    pj = got[0] / "poster.json"
    p = json.loads(pj.read_text())
    p.setdefault("motion", {})["review"] = review
    pj.write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n")
    return review


def desk_pack(slug):
    """PR 4: what the desk needs and the blind reader must not see first, in a file read only for part 3"""
    sys.path.insert(0, str(ROOT / "engine"))
    import editorial_coordinator as ec
    d = ROOT / "studio/carousels" / slug
    notes = (d / "notes.md").read_text() if (d / "notes.md").is_file() else ""
    idx, status = ec.fact_index(ec.numbered(notes)), ec.fact_status(ec.numbered(notes))
    spec = json.loads((d / "carousel.json").read_text())
    lines = [f"# Desk pack — {slug}", "", "## Confirmed facts (only these may print a figure)"]
    flat = {k: " ".join(str(v).split()) for k, v in idx.items()}
    lines += [f"- {k}: {flat[k][:260]}" for k in idx if status.get(k, "confirmed") == "confirmed"] or ["- none"]
    other = [f"- {k} ({status[k]}): {flat[k][:200]}" for k in idx if status.get(k, "confirmed") != "confirmed"]
    if other:
        lines += ["", "## Not confirmed (may say what happened, never print its numbers)", *other]
    lines += ["", "## Planned words, slide by slide"]
    for i, sl in enumerate(spec.get("slides") or [], 1):
        words = [str(sl.get(k)) for k in ("heading", "title", "dek", "sub", "body", "followLine", "follow3") if sl.get(k)]
        block = sl.get("block") if isinstance(sl.get("block"), dict) else {}
        words += [str(x) for x in (block.get("items") or block.get("rows") or [])][:6]
        cite = sl.get("cite") or sl.get("fact") or ""
        lines.append(f"{i}. " + " | ".join(w[:240] for w in words) + (f"  [cites {cite}]" if cite else ""))
    f = d / "desk-pack.md"
    f.write_text("\n".join(lines) + "\n")
    return f


def audit_gate(d):
    """PR 5 (plan of 2026-12-21: "require final rendered audit PASS before publication readiness"): [] when audit.txt is a
    PASS written after the current exports and carousel.json; else why not. The desk final never certifies unaudited slides,
    and the combined review is not paid for until the engine's own audit passes (code before model)."""
    a = d / "audit.txt"
    if not a.is_file():
        return ["no audit.txt — run python3 engine/carousel.py <slug> first"]
    text = a.read_text(errors="ignore")
    # the review itself closes the end stage's gates (◌: freshness, the loop's motion review), so only ✗ rows hold it
    # (2026-12-22 night: a PASS-only rule made the end stage wait for itself)
    if not text.startswith("PASS") and (any(ln.startswith("✗ ") for ln in text.splitlines())
                                        or not any(ln.startswith("◌ ") for ln in text.splitlines())):
        return ["audit.txt is not PASS: fix the engine's failing gates before the review"]
    try:
        newest = max([p.stat().st_mtime for p in exports(d)] + [(d / "carousel.json").stat().st_mtime])
    except (OSError, ValueError) as exc:
        return [f"cannot compare the audit with the exports: {exc}"]
    if a.stat().st_mtime < newest - 5:
        return ["audit.txt is older than the exports or carousel.json — re-run the audit"]
    return []


def money_gate(slug):
    """the engine's financial verification, independent of any model verdict (preflight.financial: a printed figure no
    cited fact holds). A desk PASS never overrides it."""
    sys.path.insert(0, str(ROOT / "engine"))
    try:
        import preflight
        return preflight.financial(preflight.check(slug) or {})
    except Exception as exc:  # noqa: BLE001 — an unreadable post is not a pass
        return [f"preflight could not read the post: {type(exc).__name__} {exc}"]


def save_desk(slug, desk, reader_bad, reader="claude", gates=()):
    """the desk half of a combined reply → desk.md '## Final' in the form jobs.py done reads. PASS only when the desk passes AND
    the fresh read passes (the desk never passes a post whose fresh read fails, E-105) AND every printed figure has a fact."""
    d = ROOT / "studio/carousels" / slug
    desk = desk if isinstance(desk, dict) else {}
    fixes = [f for f in (desk.get("fixes") or []) if isinstance(f, dict)][:3]
    unbacked = [f for f in (desk.get("figures") or []) if isinstance(f, dict)
                and (not f.get("ok") or str(f.get("fact", "none")).strip().lower() in ("", "none"))]
    for f in unbacked[: max(0, 3 - len(fixes))]:
        fixes.append({"slide": f.get("slide"), "change": f"{f.get('figure')} has no confirmed fact — cite one or remove it"})
    voice_ok = str(desk.get("voice", "")).upper().startswith("PASS")
    desk_ok = str(desk.get("verdict", "")).upper().startswith("PASS") and not fixes and voice_ok and bool(desk)
    gates = list(gates)                      # PR 5: the engine's audit + financial verdicts, which no model answer overrides
    ok = desk_ok and not reader_bad and not gates
    n = max(1, len(fixes) + (1 if reader_bad else 0) + len(gates)) if not ok else 0
    at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = ["", f"## Final · combined review ({at})", "",
             f"Reviewer: {reader}, one structured call (cold_read.py, PR 4): fresh read, freshness, then this desk final.",
             f"Export: {export_hash(d)[:16]}", ""]
    if not desk:
        lines.append("- the reviewer returned no desk part")
    for f in fixes:
        lines.append(f"- Fix slide {f.get('slide')}: {str(f.get('change', ''))[:300]}")
    for g in gates:
        lines.append(f"- Engine (independent of this review): {str(g)[:300]}")
    lines += ["", f"Why: {str(desk.get('why', ''))[:300]}",
              "Cold read: " + ("PASS" if not reader_bad else f"FAIL — {len(reader_bad)} problem(s) in cold-read.json"),
              "Voice: " + ("PASS" if voice_ok else "FAIL"),
              "Verdict: " + ("PASS" if ok else f"{n} fix" + ("es" if n > 1 else ""))]
    with (d / "desk.md").open("a") as fh:
        fh.write("\n".join(lines) + "\n")
    return ok, fixes


def combined(slug):
    """the blind review is on for this post: its phase switch, the controlled trial's slugs, or RM_BLIND_REVIEW=1 (bench)"""
    if os.environ.get("RM_BLIND_REVIEW") in ("0", "1"):
        return os.environ["RM_BLIND_REVIEW"] == "1"
    sys.path.insert(0, str(ROOT / "engine"))
    try:
        import post_budget
        import editorial_coordinator
        return post_budget.phase_on("7_blind_review", slug) or slug in editorial_coordinator.config()["trial_slugs"]
    except (ImportError, OSError, ValueError, KeyError):
        return False


def fresh_part(slug):
    sys.path.insert(0, str(ROOT / "engine"))
    import sameness
    d = ROOT / "studio/carousels" / slug
    if not (d / "recent.jpg").is_file():
        sameness.brief(slug)
    if not (d / "recent.jpg").is_file():
        return None
    L = sameness.ledger()
    ids = []
    for p in sameness.recent(slug, 10):
        ids += [e for e in L["posts"].get(p, {}).get("elements", []) if e not in ids]
    rest = sameness.resting(slug)
    return FRESH.format(recent=(d / "recent.jpg").relative_to(ROOT),
                        vocab="; ".join(sameness.name(L, e) for e in ids[:80]) or "(none yet)",
                        rest="; ".join(sameness.name(L, e) for e in rest) or "(none)")


def save_fresh(slug, fr, reader):
    """the freshness half of a combined reply → the ledger + sameness.md; the engine's gate rows"""
    sys.path.insert(0, str(ROOT / "engine"))
    import sameness
    els = [str(e).replace(";", ",").strip() for e in (fr.get("elements") or []) if str(e).strip()]
    if not els:
        return [("Sameness review", False, "the combined reviewer named no elements", "")]
    sameness.record(slug, "; ".join(els))
    hits = fr.get("resting_hits") or []
    verdict_ = "PASS" if str(fr.get("verdict", "")).upper().startswith("PASS") and not hits else "FAIL"
    lines = [f"# Freshness review — {slug}", "",
             f"Reviewer: {reader}, blind (pictures only), in the same call as the fresh read (cold_read.py, Phase 8 P1).", "",
             "Elements:", *[f"- {e}" for e in els], "",
             "Resting hits:", *([f"- slide {h.get('slide')}: {h.get('element')} → {h.get('instead')}" for h in hits] or ["- none"]),
             "", f"Why: {fr.get('why', '')}", "", f"Verdict: {verdict_}"]
    (ROOT / "studio/carousels" / slug / "sameness.md").write_text("\n".join(lines) + "\n")
    return [r for r in sameness.problems(slug) if r[0] == "Sameness review"]


def folder(slug):
    d = ROOT / "studio/carousels" / slug
    if not (d / "carousel.json").is_file():
        sys.exit(f"no carousel {slug}")
    return d


def exports(d):
    out = sorted(p for p in (d / "out").glob("[0-9][0-9].*") if p.suffix in (".png", ".jpg", ".mp4"))
    if not out:
        raise ValueError("no exports in out/ — render first")
    return out


def export_hash(d):
    h = hashlib.sha256()
    for p in exports(d):
        h.update(p.name.encode())
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def frames(d):
    """one still per slide for the reader: PNGs as they are, a video slide's settled last frame"""
    fd = d / "cold-read"
    fd.mkdir(exist_ok=True)
    files = []
    for p in exports(d):
        f = fd / (p.stem + ".png")
        if p.suffix == ".mp4":
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.3", "-i", str(p), "-frames:v", "1", str(f)], check=True)
        else:
            f.write_bytes(p.read_bytes())
        files.append(f)
    return files


def brief(slug, both=False):
    d = folder(slug)
    text = BRIEF.format(files="\n".join(f"- {f.relative_to(ROOT)}" for f in frames(d)))
    part = fresh_part(slug) if both else None
    if part:
        text = text.replace("Do not open any other file,", "Do not open any other file (exceptions: PARTS 2 to 4 below),") + part
        text += DESK.format(pack=desk_pack(slug).relative_to(ROOT))   # PR 4: the desk final rides in the same call
        mp = motion_part(slug)
        if mp:
            text += mp[1]
    return text


def parse(text):
    text = str(text)
    if "{" not in text:
        raise ValueError("the reader returned no JSON")
    data = json.loads(text[text.index("{"): text.rindex("}") + 1])
    for k in ("what", "why", "soWhat"):
        if not isinstance(data.get(k), str):
            raise ValueError(f"the reader's reply has no '{k}'")
    data.setdefault("confusions", [])
    data.setdefault("repeats", [])
    return data


def save(slug, data, reader="unknown"):
    d = folder(slug)
    rec = {"export": export_hash(d), "reader": reader, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **data}
    (d / "cold-read.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    row = {"slug": slug, "at": rec["at"], "reader": reader, "score": data.get("score"),
           "confusions": len(data.get("confusions") or []), "repeats": len(data.get("repeats") or []),
           "pass": not verdict(d, rec)}
    with LEDGER.open("a") as f:
        f.write(json.dumps(row) + "\n")
    return rec


def verdict(d, rec):
    out = []
    for k in ("what", "why", "soWhat"):
        if len(re.findall(r"\w+", str(rec.get(k, "")))) < 6:
            out.append(f"the reader could not say {k} in a sentence")
    for c in rec.get("confusions") or []:
        out.append(f"slide {c.get('slide')}: ‘{str(c.get('line', ''))[:60]}’ — {str(c.get('why', ''))[:90]}")
    for r in rec.get("repeats") or []:
        out.append(f"slides {r.get('slides')}: {r.get('figure')} told twice")
    try:
        if int(rec.get("score") or 0) < PASS_SCORE:
            out.append(f"reader score {rec.get('score')} < {PASS_SCORE}")
    except (TypeError, ValueError):
        out.append("the reader gave no score")
    return out


def problems(d):
    """[] when the current exports have a passing fresh read"""
    p = d / "cold-read.json"
    try:
        rec = json.loads(p.read_text()) if p.is_file() else None
        current = export_hash(d)
    except (OSError, ValueError) as exc:
        return [f"cannot verify the fresh read: {exc}"]
    if not rec:
        return ["no fresh read — run `python3 engine/cold_read.py run <slug>` after the final render"]
    if rec.get("export") != current:
        return ["the fresh read is for older exports — the slides changed since; run `cold_read.py run <slug>` again"]
    return ["fresh reader: " + x for x in verdict(d, rec)]


def applies(slug, spec):
    sys.path.insert(0, str(ROOT / "engine"))
    import grammar
    return grammar.post_date(slug, spec) >= FROM


def run(slug):
    path = os.environ.get("RM_STUDIO_ROLE_SOCKET")
    both = combined(slug)
    if both:                                  # PR 5: the desk final certifies only audited slides — no call before a fresh PASS
        held = audit_gate(folder(slug)) or money_gate(slug)
        if not held:
            text = brief(slug, True)
            if "PART 2" not in text:
                held = ["Combined review requires freshness material before calling Sonnet"]
        if held:
            print("Review held (no call): " + "; ".join(held))
            import step_result as sr
            try:
                sr.record(slug, sr.StepResult("review", "blocked", problems=held, error=held[0]))
            except (OSError, ValueError):
                pass
            return 4
    else:
        text = brief(slug, False)
    if not path:
        print("No role server in this run. In a chat: give the brief below to a FRESH subagent (it must not have seen the "
              "story), then `python3 engine/cold_read.py save " + slug + " <reply.json>`.\n\n" + text)
        return 2
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(1900)
        client.connect(path)
        client.sendall(json.dumps({"role": "cold-reader", "brief": text}, ensure_ascii=False).encode() + b"\n")
        with client.makefile("rb") as stream:
            reply = json.loads(stream.readline())
    if reply.get("error"):
        print(f"The fresh reader could not run: {reply['error']}")
        import step_result as sr
        try:
            sr.record(slug, sr.StepResult("review", "failed", calls=[sr.call("claude", "cold-reader", rc=1, error=reply["error"])],
                                          error=str(reply["error"])))
        except (OSError, ValueError):
            pass
        return 3
    data = parse(reply.get("result", ""))
    rec = save(slug, data, reply.get("model", "claude"))
    bad = verdict(folder(slug), rec)
    print("\n".join(bad) if bad else f"Fresh read: PASS (score {rec.get('score')}) — {rec['what']}")
    if both:
        reader_bad = list(bad)
        mr = save_motion(slug, data.get("motion"))
        if mr is not None:
            print(f"Cover loop reviewed (same call): {mr}")
            if not mr.lower().startswith("pass"):
                bad = bad + [f"cover loop: {mr}"]
        rows = save_fresh(slug, data.get("freshness") or {}, reply.get("model", "claude"))
        for gate, ok, seen, _ in rows:
            print(f"Freshness review recorded (blind, same call) — {gate}: {'PASS' if ok else 'FAIL'} · {seen}")
            bad = bad + ([] if ok else [seen])
        gates = audit_gate(folder(slug)) + money_gate(slug)
        desk_ok, fixes = save_desk(slug, data.get("desk"), reader_bad, reply.get("model", "claude"), gates)
        bad = bad + [f"engine: {g}" for g in gates]
        print(f"Desk final recorded (same call) — {'PASS' if desk_ok else f'{len(fixes)} fix(es)'}")
        bad = bad + [f"desk: slide {f.get('slide')}: {f.get('change')}" for f in fixes] + \
            ([] if desk_ok or fixes or reader_bad else ["desk: no PASS"])
        print("Do not start the freshness agent or the desk-editor's final for this post: fix these findings in one round, "
              "re-render, then run this review once more.")
    import step_result as sr
    try:
        sr.record(slug, sr.StepResult("review", "failed" if bad else "done",
                                      calls=[sr.call("claude", "cold-reader" + ("+freshness" if both else ""),
                                                     model=str(reply.get("model") or ""))],
                                      problems=bad, outputs=[f"studio/carousels/{slug}/cold-read.json"]
                                      + ([f"studio/carousels/{slug}/sameness.md"] if both else [])))
    except (OSError, ValueError) as exc:
        print(f"(step row not written: {exc})", file=sys.stderr)
    return 1 if bad else 0


def bench(slugs, run_id=None):
    """Phase 8 P1: one Sonnet call per shipped post (Read only, inside the post's folder) doing both blind reviews; compared with
    the post's own cold-read.json and sameness.md. PASS = valid JSON with both halves for every post, usage measured."""
    import time
    sys.path.insert(0, str(ROOT / "engine"))
    import editorial_coordinator as ec
    import sameness
    import studio_role
    run_id = run_id or time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    out = ROOT / "studio/benchmarks/coordinator" / run_id / "blind"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for slug in slugs:
        d = folder(slug)
        t0, det, row = time.time(), {}, {"slug": slug}
        try:
            text = brief(slug, both=True).replace("studio/carousels/", f"{ROOT}/studio/carousels/")
            raw = studio_role.run_claude(d, "cold-reader", "sonnet", text, {**os.environ, "CLAUDE_RUN_VISION": str(d)},
                                         tools=["Read"], budget=900, detail=det)
            data = parse(raw)
            fr = data.get("freshness") or {}
            L = sameness.ledger()
            mine = {sameness.match(L, sameness.key(e))[0] for e in fr.get("elements") or []} - {None}
            shipped = set(L["posts"].get(slug, {}).get("elements", []))
            old = json.loads((d / "cold-read.json").read_text()) if (d / "cold-read.json").is_file() else {}
            sm = d / "sameness.md"
            old_v = re.search(r"^Verdict:\s*(PASS|FAIL)", sm.read_text(), re.M) if sm.is_file() else None
            row.update({"ok": bool(fr.get("elements")) and fr.get("verdict") in ("PASS", "FAIL"),
                        "score": data.get("score"), "score_shipped": old.get("score"),
                        "confusions": len(data.get("confusions") or []), "confusions_shipped": len(old.get("confusions") or []),
                        "fresh_verdict": fr.get("verdict"), "fresh_verdict_shipped": old_v.group(1) if old_v else None,
                        "elements": len(fr.get("elements") or []), "elements_shipped": len(shipped),
                        "elements_shared": len(mine & shipped)})
            (out / f"{slug}.json").write_text(json.dumps({"reply": data, "raw": raw[-20000:]}, indent=1, ensure_ascii=False) + "\n")
        except (studio_role.RoleFailure, ValueError, OSError, KeyError) as exc:
            row.update({"ok": False, "error": str(exc)[:300]})
        u = ec.usage_of([{"provider": "claude", "usage": [det] if det else []}])
        c = u["providers"].get("claude", {})
        row.update({"seconds": round(time.time() - t0), "claude_pct": c.get("session_pct"), "claude_state": c.get("state"),
                    "tokens": {k: u[k] for k in ("input", "cache_read", "cache_write", "output")}})
        rows.append(row)
        print(f"{slug}: {'ok' if row['ok'] else 'FAIL'} · score {row.get('score')} (shipped {row.get('score_shipped')}) · fresh "
              f"{row.get('fresh_verdict')} (shipped {row.get('fresh_verdict_shipped')}) · elements {row.get('elements')} "
              f"({row.get('elements_shared')} shared of {row.get('elements_shipped')}) · Claude {row['claude_pct']} % ({row['claude_state']})"
              + (f"\n  ✗ {row['error']}" if row.get("error") else ""))
    measured = all(r["claude_state"] == "measured" for r in rows)
    report = {"run": run_id, "label": os.environ.get("RM_BENCH_LABEL", ""), "posts": rows,
              "verdict": "PASS" if rows and all(r["ok"] for r in rows) and measured else "FAIL",
              "consumption": "measured" if measured else "partial"}
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(f"blind-review bench {run_id}: {report['verdict']} ({report['consumption']} usage)")
    return report


def trend(n=15):
    rows = [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()] if LEDGER.is_file() else []
    for r in rows[-n:]:
        print(f"{r['at'][:10]} {r['slug']:<32} score {r.get('score')} · confusions {r['confusions']} · repeats {r['repeats']} · "
              f"{'PASS' if r['pass'] else 'FAIL'}")
    if not rows:
        print("no fresh reads yet")


def main(argv):
    if len(argv) < 2 or argv[1] not in ("run", "brief", "save", "check", "trend", "bench"):
        sys.exit(__doc__)
    cmd = argv[1]
    if cmd == "bench":
        args, rid = [a for a in argv[2:]], None
        if "--run-id" in args:
            i = args.index("--run-id")
            rid = args[i + 1]
            del args[i:i + 2]
        return 0 if bench(args, rid)["verdict"] == "PASS" else 1
    if cmd == "trend":
        return trend()
    slug = argv[2]
    if cmd == "brief":
        print(brief(slug, "--combined" in argv))
        return 0
    if cmd == "save":
        src = argv[3] if len(argv) > 3 else "-"
        text = sys.stdin.read() if src == "-" else Path(src).read_text()
        rec = save(slug, parse(text), argv[4] if len(argv) > 4 else "subagent")
        bad = verdict(folder(slug), rec)
        print("\n".join(bad) or "Fresh read: PASS")
        return 1 if bad else 0
    if cmd == "check":
        bad = problems(folder(slug))
        print("\n".join(bad) or "Fresh read: PASS")
        return 1 if bad else 0
    import recheck                       # after a repair round the second review looks at the changed slides only
    job = recheck.due(slug)
    return recheck.run(slug, job) if job else run(slug)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
