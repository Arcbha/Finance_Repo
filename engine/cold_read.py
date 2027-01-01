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

Inline review (2026-12-23, switch economics.budget.phases "11_inline_review"; engine/claude_stream.py): the same questions, asked
without the Read tool. The slides travel full size inside message 1 (a shrunken sheet would lose the 28 px type), so the reading
costs one model request instead of one per batch of files. Message 2 (last posts, loop frames, desk pack) is sent only after the
blind reading has come back, so the reader cannot have seen the facts. Every finding of the review and the engine's own gates goes
into <post>/review.json as one list by slide.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import early_checks  # noqa: E402
import post_state  # noqa: E402
import reviewer_words  # noqa: E402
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
At most 3 fixes, each naming the slide and the exact change. Wording you propose is checked by code: it uses only figures of
CONFIRMED facts, keeps the slide's `who`, when the pack gives one, in its words, at most 16 words a sentence and 2 sentences in a dek, stays within the slide's
word limit given in the pack, and prints no figure another inner slide already prints; a headline holds a name or a figure. The
sentence that starts "GIFT Nifty" is written by code from market data and stands in every pre-market post: check its figures, do not ask
to reword or delete it. Slide 3 shows the cover's character or object again, in a new pose, and carries the follow footer: both are the editor's rule, so do not
ask for another picture there because it does not show the slide's subject. Also describe, for the review record, in one full sentence each:
"slide3" (what slide 3's picture shows, how it carries the words, whether every line reads in full) and "rule" (the house rule
above you checked hardest and what on which slide met or broke it). Add one more key to the same JSON object:
"desk": {{"figures": [{{"slide": 2, "figure": "25,728.55", "fact": "F01 or none", "ok": true}}],
"fixes": [{{"slide": 4, "change": "…"}}], "slide3": "…", "rule": "…", "voice": "PASS or FAIL", "verdict": "PASS or FIX", "why": "one sentence"}}"""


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
    try:
        made = json.loads((pdir / "loop.json").read_text())
    except (OSError, ValueError):
        made = {}
    if made.get("model") == "soft-motion" and made.get("action"):       # judged on what the free loop shows (engine/soft_motion.py)
        mo = {**mo, "action": made["action"], "still": "everything but the named subject"}
    own = folder(slug) / "cold-read"            # the reviewer reads only inside the post's own folder (studio_role.run_review)
    own.mkdir(exist_ok=True)
    (own / "loop-strip.jpg").write_bytes((pdir / "loop-strip.jpg").read_bytes())
    return pdir, MOTION.format(strip=(own / "loop-strip.jpg").relative_to(ROOT), action=mo["action"], still=mo.get("still", "—"))


def clip_seen(pdir):
    return hashlib.sha256((pdir / "loop-strip.jpg").read_bytes()).hexdigest()[:16]


def motion_passed(pdir, motion=None):
    """the reviewer passed this very clip. The pass of an earlier cut says nothing of the one shown now: PhonePe's cover was set again, its
    old pass stood, and nobody was asked about the clip (evening-2026-12-24-v2). Records from before `reviewed` was kept still count"""
    if motion is None:
        try:
            motion = json.loads((Path(pdir) / "poster.json").read_text()).get("motion") or {}
        except (OSError, ValueError):
            return False
    strip = Path(pdir) / "loop-strip.jpg"
    return str(motion.get("review") or "").lower().startswith("pass") and \
        (not motion.get("reviewed") or not strip.is_file() or motion["reviewed"] == clip_seen(pdir))


def standing_motion(slug, data):
    """a clip that passed is not judged anew while it is the same clip: test 30 of midday-2026-12-21-v2 failed one that had passed three
    times, and a second clip would have been bought (E-200)"""
    got, mo = motion_part(slug), data.get("motion")
    review = str((mo or {}).get("review") or "") if isinstance(mo, dict) else ""
    if not got or not review or review.lower().startswith("pass"):
        return
    was = json.loads((got[0] / "poster.json").read_text()).get("motion") or {}
    if was.get("reviewed") == clip_seen(got[0]) and str(was.get("review") or "").lower().startswith("pass"):
        print(f"Cover loop: this same clip passed before; that look stands (now said: {review[:200]})")
        data["motion"] = {"review": was["review"], "now": review[:300]}


def save_motion(slug, mo):
    """PART 4's verdict → poster.json motion.review (read by the audit's "Cover motion reviewed")"""
    got = motion_part(slug)
    review = str((mo or {}).get("review") or "").strip()
    if not got or not review:
        return None
    pj = got[0] / "poster.json"
    p = json.loads(pj.read_text())
    p.setdefault("motion", {}).update(review=review, reviewed=clip_seen(got[0]))
    pj.write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n")
    return review


def desk_context(slug):
    """{fact: its why, background and comparison}, each found in the fact's own article (clear_copy.carry). The slide writer is told to use
    them and the desk never saw them: it refused "investors welcomed the expansion into aerospace and defence", "costly oil strained the
    import bill" and Regulation 15 as unverified, all three in the articles (test 53, E-306)"""
    import clear_copy
    if not clear_copy.on(slug):
        return {}
    import fact_pack
    texts = fact_pack.source_texts(slug)               # a pack saved before E-316 may still hold a why its article never gives
    return {r["id"]: [f"  {k}: {v}" for k, v in clear_copy.context(clear_copy.own_reason(dict(r), texts)).items()]
            for r in clear_copy.pack_rows(slug) if r.get("id")}


def desk_pack(slug):
    """PR 4: what the desk needs and the blind reader must not see first, in a file read only for part 3"""
    sys.path.insert(0, str(ROOT / "engine"))
    import editorial_coordinator as ec
    import slide_build
    d = ROOT / "studio/carousels" / slug
    notes = (d / "notes.md").read_text() if (d / "notes.md").is_file() else ""
    idx, status = ec.fact_index(ec.numbered(notes)), ec.fact_status(ec.numbered(notes))
    spec = json.loads((d / "carousel.json").read_text())
    lines = [f"# Desk pack — {slug}", *reviewer_words.pack_head(slug), "", "## Confirmed facts (only these may print a figure)"]
    around = desk_context(slug)
    if any(around.values()):
        lines.append("A background or compare line under a fact stands in the fact's own article: a slide may say it, its figures are not printed. A why was found near the fact: "
                     "check that it can be this fact's cause (right period, right company) before you accept a slide that says so.")
    flat = {k: " ".join(str(v).split()) for k, v in idx.items()}
    for k in idx:
        if status.get(k, "confirmed") == "confirmed":
            lines += [f"- {k}: {flat[k][:260]}", *around.get(k, [])]
    lines += [] if lines[-1].startswith(("- F", "  ")) else ["- none"]
    other = [f"- {k} ({status[k]}): {flat[k][:200]}" for k in idx if status.get(k, "confirmed") != "confirmed"]
    if other:
        lines += ["", "## Not confirmed (may say what happened, never print its numbers)", *other]
    lines += ["", "## Planned words, slide by slide"]
    for i, sl in enumerate(spec.get("slides") or [], 1):
        words = [str(sl.get(k)) for k in ("heading", "title", "dek", "sub", "body", "followLine", "follow3") if sl.get(k)]
        block = sl.get("block") if isinstance(sl.get("block"), dict) else {}
        words += [str(x) for x in (block.get("items") or block.get("rows") or [])][:6]
        more = reviewer_words.pack_words(sl, slug)
        cite = sl.get("cite") or sl.get("fact") or ""
        room = f"  [{slide_build.visible_words(sl)} of at most {slide_build.slide_word_limit(sl)} words]" if 1 < i < len(spec["slides"]) else ""
        lines.append(f"{i}. " + " | ".join([w[:240] for w in words] + more) + (f"  [cites {cite}]" if cite else "") + room)
    import art_direction
    lines += art_direction.review_notes(slug, spec)          # what each picture had to show (nothing while its switch is off)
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


MONTHS = "January February March April May June July August September October November December".split()
LABEL = re.compile(r"\W*\d{1,2} [A-Z][a-z]+(?: 20\d\d)?\s*[·•|–-]\s*(?:Open|Close|Midday|Evening)\W*")


def without_label(desk, slug=""):
    """the desk listed the cover's own date label ("24 December · Evening") among the figures and found no fact for it. Code writes that label,
    no fact holds it, and the post stopped with a reader at 5 of 5 (evening-2026-12-24-v2, E-551) → the desk's answer without that row.
    The day alone ("26 December") on slide 1, which the desk itself calls right, is the same label (midday-2026-12-26-v6, E-558)"""
    if not isinstance(desk, dict) or not isinstance(desk.get("figures"), list):
        return desk
    day = re.search(r"20\d\d-(\d\d)-(\d\d)", str(slug))
    own = f"{int(day[2])} {MONTHS[int(day[1]) - 1]}" if day else None
    label = lambda f: LABEL.fullmatch(str(f.get("figure") or "")) or own and f.get("ok") and str(f.get("slide")) == "1" and str(f.get("figure")).strip() == own  # noqa: E731
    return {**desk, "figures": [f for f in desk["figures"] if not (isinstance(f, dict) and label(f))]}


def save_desk(slug, desk, reader_bad, reader="claude", gates=()):
    """the desk half of a combined reply → desk.md '## Final' in the form jobs.py done reads. PASS only when the desk passes AND
    the fresh read passes (the desk never passes a post whose fresh read fails, E-105) AND every printed figure has a fact."""
    d = ROOT / "studio/carousels" / slug
    desk = without_label(desk, slug) if isinstance(desk, dict) else {}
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


def inline(slug):
    """the review's pictures travel in the message (RM_INLINE_REVIEW=0|1 overrides the switch)"""
    if os.environ.get("RM_INLINE_REVIEW") in ("0", "1"):
        return os.environ["RM_INLINE_REVIEW"] == "1"
    sys.path.insert(0, str(ROOT / "engine"))
    import post_budget
    return post_budget.phase_on("11_inline_review", slug)


def swap(text, *pairs):
    """the inline wording of a file-reading prompt; a prompt that changed under us fails loudly instead of asking for a file"""
    for old, new in pairs:
        if old not in text:
            raise ValueError(f"the review prompt no longer says {old[:60]!r}")
        text = text.replace(old, new)
    return text


def attached(picture, folder_, width):
    """a sheet at the width the reviewer can use (a 2400 px sheet is cut to the model's limit anyway)"""
    from PIL import Image
    out = folder_ / f"{picture.stem}-inline.jpg"
    im = Image.open(picture).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(out, quality=85)
    return out


def inline_messages(slug, both):
    """the inline review's messages, at reading size where that switch is on (engine/small_review.py)"""
    import small_review
    got = whole_messages(slug, both)
    return small_review.shrink(got, folder(slug) / "cold-read") if small_review.on(slug) else got


def whole_messages(slug, both):
    """[blind reading, everything that needs more than the slides] — engine/claude_stream.py's message list, paths repo-relative"""
    d = folder(slug)
    first = swap(early_checks.reader(BRIEF, slug), (", in order (Read each file):\n{files}\nDo not open any other file, search the web or run commands. Judge",
                         ", attached above in order under their slide numbers. Judge")).replace("{{", "{").replace("}}", "}")
    out = [{"text": first, "images": [{"label": f"Slide {int(f.stem)}", "path": str(f.relative_to(ROOT))} for f in frames(d)]}]
    part = fresh_part(slug, rebuild=True, inline=True) if both else None
    if not part:
        return out
    key = ("Add one more key to the same JSON object:", "Key of this answer's JSON object:")
    recent = d / "recent.jpg"
    text = swap(part, ("\n\nPART 2 — only AFTER your reading above is settled (it must rest on the slides alone): the FRESHNESS review.",
                       "Your blind reading is saved and stays as it is. Now judge the same slides against what you could not see before."
                       "\n\nPART 1: the FRESHNESS review."),
                (f"The one other file you may now Read: {recent.relative_to(ROOT)} —", "The sheet \"Recent posts\" above shows"),
                ("Add one more key to the same JSON object:", key[1]))
    text += swap(reviewer_words.desk(DESK, slug), ("PART 3 — only AFTER parts 1 and 2 are written: the DESK FINAL. Now, and only now, Read {pack} — the verified facts and the\n"
                        "planned words.", "PART 2: the DESK FINAL. The desk pack below holds the verified facts and the planned words."),
                 ('name its fact key, or\n  "none" when no fact holds it;', "the engine has already\n  matched every "
                  'figure in code, so list in "figures" ONLY the ones you judge wrong, "ok": false, or leave the list empty;'),
                 ('"fact": "F01 or none", "ok": true', '"fact": "F01 or none", "ok": false'), key).replace("{{", "{").replace("}}", "}")
    pictures = [{"label": "Recent posts", "path": str(attached(recent, d / "cold-read", 1680).relative_to(ROOT))}]
    pairs = d / "cold-read" / "measured-pairs.jpg"
    if "Measured pairs" in text and pairs.is_file():
        pictures.append({"label": "Measured pairs", "path": str(pairs.relative_to(ROOT))})
    keys = ["freshness", "desk"]
    mp = motion_part(slug)
    if mp:
        strip = d / "cold-read/loop-strip.jpg"
        text += swap(mp[1], ("PART 4 — the COVER LOOP. Read " + str(strip.relative_to(ROOT)) + ":",
                             'PART 3: the COVER LOOP. "Cover loop" above shows'), key)
        pictures.append({"label": "Cover loop", "path": str(strip.relative_to(ROOT))})
        keys.append("motion")
    text += "\n\nReply with ONLY one JSON object holding the keys " + ", ".join(f'"{k}"' for k in keys) + "."
    text += "\n\n=== DESK PACK ===\n" + desk_pack(slug).read_text()
    return out + [{"text": text, "images": pictures}]


def merge(results):
    """the blind reading from reply 1; only the later parts from reply 2, so it can never rewrite the reading"""
    from json_mend import mend
    data = parse(results[0]) if results else parse("")
    for k in ("freshness", "desk", "motion"):
        data.pop(k, None)
    second = (mend(results[1]) or {}) if len(results) > 1 else {}
    kept = second.get("picture_choice")                      # asked only after a corrected picture (art_direction.ask_choice)
    return {**data, **{k: second[k] for k in ("freshness", "desk", "motion") if isinstance(second.get(k), dict)}, **({"picture_choice": kept} if isinstance(kept, list) else {})}


def ask_inline(slug, both):
    """→ (reply dict, saved-call key, reused). The same slides and facts asked again get the saved answer, no second payment."""
    import paid_calls
    import studio_role
    messages = inline_messages(slug, both)

    def send():                                             # a saved answer needs no room, so it is asked about only here
        import reading_room
        import spend_guard
        try:
            fits = reading_room.fit(messages)
        except spend_guard.Stop as why:                       # both halves or none (E-726)
            raise ReviewFailed({"error": str(why)}) from None
        got = studio_role.call_role_server("cold-reader", json.dumps({"messages": fits}, ensure_ascii=False))
        if got.get("error"):
            raise ReviewFailed(got)
        return got
    pictures = [ROOT / im["path"] for m in messages for im in m["images"]]
    return paid_calls.ask(folder(slug), "review", "claude-sonnet", messages, send, pictures)


def ask_reading(slug, text):
    """ask_inline for the review that opens the files its brief names: it was paid for again when a run died before its stage was
    noted as done (crash rehearsal of premarket-2026-12-23, E-145)"""
    import paid_calls
    import studio_role

    def send():
        got = studio_role.call_role_server("cold-reader", text)
        if got.get("error"):
            raise ReviewFailed(got)
        return got
    named = sorted(set(re.findall(r"studio/[\w./-]*\w", text)))
    return paid_calls.ask(folder(slug), "review", "claude-sonnet", text, send, [ROOT / f for f in named])


class ReviewFailed(RuntimeError):
    def __init__(self, reply):
        super().__init__(str(reply.get("error")))
        self.reply = reply


def defects(data, gates=()):
    """every finding of one review as one list in slide order (slide 0 = the whole post)"""
    out = []

    def add(slide, area, what, fix=""):
        slides = slide if isinstance(slide, list) else [slide]
        nums = [int(s) for s in slides if str(s).strip().isdigit()]
        out.append({"slide": nums[-1] if nums else 0, "area": area, "what": " ".join(str(what).split())[:300],
                    **({"fix": " ".join(str(fix).split())[:300]} if fix else {})})
    rows = lambda part, k: [x for x in ((data.get(part) if part else data) or {}).get(k) or [] if isinstance(x, dict)]  # noqa: E731
    for c in rows(None, "confusions"):
        add(c.get("slide"), "reader", f"“{c.get('line', '')}”: {c.get('why', '')}")
    for r in rows(None, "repeats"):
        add(r.get("slides"), "repeat", f"{r.get('figure')} told on slides {r.get('slides')}: {r.get('why', '')}")
    for h in rows("freshness", "resting_hits"):
        add(h.get("slide"), "freshness", h.get("element"), h.get("instead"))
    for f in rows("desk", "figures"):
        if not f.get("ok"):
            add(f.get("slide"), "desk", f"{f.get('figure')} does not match a confirmed fact (named: {f.get('fact', 'none')})")
    for f in rows("desk", "fixes"):
        add(f.get("slide"), "desk", f.get("change"))
    motion = str((data.get("motion") or {}).get("review") or "")
    if motion and not motion.lower().startswith("pass"):
        add(1, "motion", motion)
    for g in gates:
        m = re.search(r"slide (\d+)", str(g))
        add(m.group(1) if m else 0, "engine", g)
    return sorted(out, key=lambda x: x["slide"])


def save_defects(slug, data, gates=()):
    d = folder(slug)
    found = defects({**data, "repeats": told_twice(data, d)} if reviewer_words.on(slug) else data, gates)
    (d / "review.json").write_text(json.dumps({"slug": slug, "export": export_hash(d)[:16], "defects": found}, indent=1,
                                              ensure_ascii=False) + "\n")
    print(f"{len(found)} finding(s), by slide → studio/carousels/{slug}/review.json")
    for x in found:
        print(f"  {'post' if not x['slide'] else 'slide ' + str(x['slide'])} · {x['area']}: {x['what']}"
              + (f" → {x['fix']}" if x.get("fix") else ""))
    return found


ECHO = """
Code measured this post's composition, with no words, close to posts you will see on the recent sheet: {pairs}. {where}
For each pair, name as one of your elements what the two slides share, in plain words that fit both (a layout or a picture's place
counts: "photo band across the top over the headline"). If that element is in the resting list, it is a resting hit."""


def echo_part(slug, inline=False):
    """the measured pairs the freshness half must answer, and their side-by-side sheet (free, engine/sameness.py) → (text, sheet) or ("", None)"""
    sys.path.insert(0, str(ROOT / "engine"))
    import sameness
    pairs = sameness.asked(slug)      # all are named: a fourth close post the reviewer never heard of failed the review (E-576). The sheet shows the closest three
    if not pairs:
        return "", None
    sheet = sameness.pair_sheet(slug, pairs[:3], folder(slug) / "cold-read" / "measured-pairs.jpg")
    said = "; ".join(f"this post's slide {int(a)} against {o} slide {int(b)} (measured {s})" for o, _, a, b, s in pairs)
    each = "each pair" if len(pairs) <= 3 else "the closest three pairs"
    where = (f'The sheet "Measured pairs" above shows {each}, this post on the left.' if inline else
             f"You may also Read {sheet.relative_to(ROOT)}: {each} side by side, this post on the left.") if sheet else ""
    if sheet and len(pairs) > 3:
        where += " The other posts stand in the sheet of the last posts."
    return ECHO.format(pairs=said, where=where), sheet


def fresh_part(slug, rebuild=False, inline=False):
    sys.path.insert(0, str(ROOT / "engine"))
    import sameness
    d = ROOT / "studio/carousels" / slug
    # a sheet left by an earlier build shows the wrong "last posts"; making it again is code, no model
    if rebuild or os.environ.get("RM_PAID_FRESH") == "1" or not (d / "recent.jpg").is_file():
        sameness.brief(slug)
    if not (d / "recent.jpg").is_file():
        return None
    L = sameness.ledger()
    ids = []
    for p in sameness.recent(slug, 10):
        ids += [e for e in L["posts"].get(p, {}).get("elements", []) if e not in ids]
    rest = sameness.resting(slug)
    part = FRESH.format(recent=(d / "recent.jpg").relative_to(ROOT),
                        vocab="; ".join(sameness.name(L, e) for e in ids[:80]) or "(none yet)",
                        rest="; ".join(sameness.name(L, e) for e in rest) or "(none)")
    asked, _ = echo_part(slug, inline)
    return part.replace("\nAdd one more key to the same JSON object:", asked + "\nAdd one more key to the same JSON object:", 1) if asked else part


def save_fresh(slug, fr, reader):
    """the freshness half of a combined reply → the ledger + sameness.md; the engine's gate rows"""
    sys.path.insert(0, str(ROOT / "engine"))
    import sameness
    f = ROOT / "studio/carousels" / slug / "carousel.json"
    fr = sameness.house_end(fr, json.loads(f.read_text()) if f.is_file() else {})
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
    text = reviewer_words.reader(early_checks.reader(BRIEF, slug), slug).format(files="\n".join(f"- {f.relative_to(ROOT)}" for f in frames(d)))
    part = fresh_part(slug) if both else None
    if part:
        text = text.replace("Do not open any other file,", "Do not open any other file (exceptions: PARTS 2 to 4 below),") + part
        text += reviewer_words.desk(DESK, slug).format(pack=desk_pack(slug).relative_to(ROOT))   # PR 4: the desk final rides in the same call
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
    rec = {"export": export_hash(d), "reader": reader, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **data,
           **post_state.basis(d)}
    (d / "cold-read.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    row = {"slug": slug, "at": rec["at"], "reader": reader, "score": data.get("score"),
           "confusions": len(data.get("confusions") or []), "repeats": len(data.get("repeats") or []),
           "pass": not verdict(d, rec)}
    with LEDGER.open("a") as f:
        f.write(json.dumps(row) + "\n")
    return rec


def introduces(s, phrase):
    """the slide prints this only to say who a company is: "AE Group, a Spanish aircraft-parts maker" (every slide has to: a reader never guesses)"""
    flat = lambda x: re.sub(r"[^a-z0-9,]+", " ", str(x or "").lower())  # noqa: E731
    text = flat(" ".join(json.dumps(s[k], ensure_ascii=False) for k in ("heading", "dek", "copy", "rows", "items", "bullets") if s.get(k)))
    p = re.sub(r"^(?:an?|the) ", "", flat(phrase).strip())
    return bool(p) and not re.search(r"\d", p) and text.count(p) == 1 and bool(re.search(rf", (?:an?|the) {re.escape(p)}\b", text))


AMOUNT = re.compile(r"(?i)\W*(?:(?:up to|about|nearly|almost|over|around|more than) )?(?:₹|rs\.? ?|\$|usd ?)?(\d[\d,]*(?:\.\d+)?) ?(?:%|(?:lakh |thousand )?(?:crore|cr|lakh|million|billion|bn|per ?cent))?\W*")


def prints(s, told):
    """does the slide print this amount? None: what is told is no plain amount, so the slide may say it in words"""
    m = AMOUNT.fullmatch(str(told or ""))
    if not m:
        return None
    digits = m[1].replace(",", "")
    digits = digits.rstrip("0").rstrip(".") if "." in digits else digits
    text = json.dumps({k: s.get(k) for k in ("kicker", "heading", "dek", "copy", "rows", "items", "bullets", "hero", "foot", "line", "cta")}, ensure_ascii=False)
    return bool(re.search(rf"(?<![\d.]){re.escape(digits)}{'0*' if '.' in digits else '(?:[.]0+)?'}(?!\d|\.\d)", text.replace(",", "")))


def never_shown(s, told):
    """the follow slide prints its `line` and `cta`, never its heading: a look told the heading as words found it a third telling, and a
    finished post stopped (midday-2026-12-20-v2, E-342). True when what is said to repeat stands in that heading alone"""
    if s.get("type") != "end" or not s.get("line"):
        return False
    of = lambda *x: set(re.findall(r"[a-z]{4,}|\d[\d.,]*", " ".join(map(str, x)).lower()))  # noqa: E731
    idea, shown, hidden = of(told), of(s["line"], s.get("cta") or ""), of(s.get("heading") or "")
    return bool(idea) and len(idea & shown) < len(idea) / 3 and len(idea & hidden) > len(idea & shown)


def told_twice(rec, d=None):
    """the reader's repeats, without the two follow calls: the house puts one on slide 3 and one on the last slide of every post
    (engine/CAROUSEL.md § Slide 3), and the repair was asked to remove the one on slide 3 (premarket-2026-12-23, E-164). Nor the cover
    and the ONE body slide that tells its story: the cover previews it (the audit's own rule, editorial.post_repeat_issues; E-168)"""
    def preview(r):
        at = {x for x in r.get("slides") or [] if isinstance(x, int)}
        return len(at) == 2 and 1 in at
    slides = []
    if d and (Path(d) / "carousel.json").is_file():
        slides = json.loads((Path(d) / "carousel.json").read_text()).get("slides") or []

    def telling(r):                                 # without the slides that only introduce the company by it (test 39, E-236)
        # 120 and 60 crore were read as the next slide's 180 crore told twice, and nothing could be removed (midday-2026-12-25-v4, E-487)
        body = [x for x in r.get("slides") or [] if isinstance(x, int) and 1 < x <= len(slides)]
        summed = [x for x in body if prints(slides[x - 1], r.get("figure")) is False] if any(prints(slides[x - 1], r.get("figure")) for x in body) else []
        at = [x for x in r.get("slides") or [] if not (isinstance(x, int) and 1 < x <= len(slides)
                                                       and (x in summed or introduces(slides[x - 1], r.get("figure")) or never_shown(slides[x - 1], r.get("figure"))))]
        return r if len(at) == len(r.get("slides") or []) else {**r, "slides": at}
    kept = [t for r in rec.get("repeats") or [] for t in [telling(r)] if t is r or len(t["slides"]) > 1]
    return [r for r in kept if not preview(r) and not re.match(r"\W*follow\b[^\d]*$", str(r.get("figure") or ""), re.I)]


IN_DOUBT = re.compile(r"(?i)\bwhether\b|\bwhose\b|\beither\b|\bwhich (?:one|of|company|day|date|year)\b|\b(?:could|can|might) (?:also )?(?:be read|mean)\b|"
                      r"\btwo (?:ways|meanings|different)\b|\bwrong|mislead|misread|contradict|inaccura|mismatch|does(?: not|n[’']t) (?:match|add up|follow)|"
                      r"\b(?:do|did)(?: not|n[’']t) (?:know|understand)\b|\bno idea\b|\b(?:could|can)(?: ?not|n[’']t)\b|\bcompan(?:y|ies)[’']? names?\b|\bunexplained\b|\b(?:not|never|nor|isn[’']t|aren[’']t) (?:\w+ )?(?:explained|expanded|named|given|introduced|said|told)\b|"
                      r"\b(?:does not|doesn[’']t|never) (?:say|name|explain)|\bneither\b|\b(?:sound(?:s|ed)?|reads?) (?:as if|like)\b|\b(?:could|might|may) (?:sound|read|seem)\b|"
                      r"\bcan[’']?t\b|\bcannot\b|\bdiffer|\bnot the same\b|\b(?:sum|total)\b|\bleaves? (?:out|me)\b|\black(?:s|ing)?\b|\bambiguous|\boverstat|\bsuggests? (?:that )?every|\bpromises more\b|\bcertain\b|"
                      r"\bguess (?:who|if|the (?:year|date|amount|price|size|period))\b|\bto compare\b|\bcalled a\b|\b(?:rise|gain|profit)\b.*\b(?:fall|fell|loss)\b|\b(?:fall|fell|loss)\b.*\b(?:rise|rose|gain|profit)\b|\btwo reads\b|\bassumed\b|"
                      r"\bno \w+(?: \w+){0,3} (?:is|are|was|says?|gives?|explains?|shows?)\b|\bunclear\b|\bclash|\bjumps?\b|\bnothing (?:about|to)\b|₹|%|\$|(?<!slide )(?<!slides )\b\d")


def latest(d):
    """the post's saved reading, {} when there is none"""
    try:
        rec = json.loads((Path(d) / "cold-read.json").read_text())
    except (OSError, ValueError):
        return {}
    return rec if isinstance(rec, dict) else {}


def minor_question(d, rec):
    """the one small question a post may be ready with, or None (Archit, 2026-12-26: "Allow one minor reader question only when
    comprehension is confirmed and the reader score is at least 4/5. Financial inaccuracies, misleading claims, missing material
    context and genuine ambiguity remain blocking."; E-503). The desk, which holds the facts, says in the same review whether the blind
    reading had the line right and nothing the facts hold is missing (reviewer_words.QUESTION); a review that does not say so keeps the
    question open. Code only ever refuses: a figure, a cause, two readings, the cover, or anything else still open is never minor"""
    asked, desk = rec.get("confusions") or [], rec.get("desk")
    if len(asked) != 1 or not isinstance(asked[0], dict) or told_twice(rec, d) or not isinstance(desk, dict):
        return None
    c, said = asked[0], desk.get("question") if isinstance(desk.get("question"), dict) else {}
    try:
        good = int(rec.get("score") or 0) >= PASS_SCORE and int(c.get("slide") or 0) > 1 and int(said.get("slide") or 0) == int(c["slide"])
    except (TypeError, ValueError):
        return None
    good = good and said.get("kind") == "minor" and said.get("understood") is True and said.get("missing") in ("", "none", None)
    good = good and all(len(re.findall(r"\w+", str(rec.get(k, "")))) >= 6 for k in ("what", "why", "soWhat"))
    good = good and all(str(desk.get(k, "")).upper().startswith("PASS") for k in ("verdict", "voice")) and not desk.get("fixes") \
        and all(f.get("ok") is True for f in desk.get("figures") or [] if isinstance(f, dict))
    return c if good and not IN_DOUBT.search(str(c.get("why") or "")) else None


def verdict(d, rec):
    out = []
    for k in ("what", "why", "soWhat"):
        if len(re.findall(r"\w+", str(rec.get(k, "")))) < 6:
            out.append(f"the reader could not say {k} in a sentence")
    for c in [] if minor_question(d, rec) else rec.get("confusions") or []:
        out.append(f"slide {c.get('slide')}: ‘{str(c.get('line', ''))[:60]}’ — {str(c.get('why', ''))[:90]}")
    for r in told_twice(rec, d):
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
    return ["fresh reader: " + x for x in verdict(d, rec)] + post_state.stale_facts(d, rec)


def applies(slug, spec):
    sys.path.insert(0, str(ROOT / "engine"))
    import grammar
    return grammar.rules_date(slug, spec) >= FROM


def run(slug):
    path = os.environ.get("RM_STUDIO_ROLE_SOCKET")
    both = combined(slug)
    direct = bool(path) and inline(slug)
    text = ""
    if both:                                  # PR 5: the desk final certifies only audited slides — no call before a fresh PASS
        held = audit_gate(folder(slug)) or money_gate(slug)
        if not held and direct:
            if not fresh_part(slug):
                held = ["Combined review requires freshness material before calling Sonnet"]
        elif not held:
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
    elif not direct:
        text = brief(slug, False)
    if not path:
        print("No role server in this run. In a chat: give the brief below to a FRESH subagent (it must not have seen the "
              "story), then `python3 engine/cold_read.py save " + slug + " <reply.json>`.\n\n" + text)
        return 2
    key, reused = None, False
    try:
        reply, key, reused = ask_inline(slug, both) if direct else ask_reading(slug, text)
    except ReviewFailed as exc:
        reply = exc.reply
    except RuntimeError as exc:               # paid_calls.Unresolved: this review already left in this run
        reply = {"error": str(exc)}
    if reply.get("error"):
        print(f"The fresh reader could not run: {reply['error']}")
        import step_result as sr
        try:
            sr.record(slug, sr.StepResult("review", "failed", calls=[sr.call("claude", "cold-reader", rc=1, error=reply["error"],
                                                                                         **sr.measured(reply.get("usage")))],
                                          error=str(reply["error"])))
        except (OSError, ValueError):
            pass
        return 3
    import paid_calls
    try:
        data = merge(reply.get("results") or []) if direct else parse(reply.get("result", ""))
    except ValueError:
        paid_calls.settle(folder(slug), [key], False)         # unreadable: the same review may be asked again
        raise
    paid_calls.settle(folder(slug), [key], not both or bool(data.get("desk") and data.get("freshness")))
    standing_motion(slug, data)
    import art_direction
    if isinstance(data.get("desk"), dict):
        data["desk"] = art_direction.picture_fixes(slug, data["desk"])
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
    save_defects(slug, data, gates if both else ())
    import step_result as sr
    try:
        sr.record(slug, sr.StepResult("review", "failed" if bad else "done",
                                      calls=[] if reused else [
                                          sr.call("claude", "cold-reader" + ("+freshness" if both else ""),
                                                  model=str(reply.get("model") or ""), **sr.measured(reply.get("usage")))],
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
    import paid_calls
    import recheck
    d = folder(slug)
    passed = d / ".review-passed.json"   # this build's review passed these very slides, but its run died before the stage was noted
    now = {"req": paid_calls.request_id(), "export": export_hash(d) if exports(d) else ""}        # as done: no second look (E-145)
    if now["req"] and now["export"] and passed.is_file() and json.loads(passed.read_text()) == now and not problems(d) and not audit_gate(d):
        print("The review of these slides already passed in this build: no call")
        return 0
    step = post_state.decide(slug)
    post_state.note(slug, step)
    print(f"Review: {step['action']} · {step['why']}")
    if step["action"] in post_state.FREE:
        code = recheck.stand(slug, step)
    else:
        code = recheck.run(slug, step) if step["action"] == "changed" else run(slug)
        if code in (0, 1):
            post_state.looked(slug, step)
    if code == 0 and now["export"]:
        paid_calls.write_json(passed, now)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
