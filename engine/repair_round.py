#!/usr/bin/env python3
"""engine/repair_round.py — the controller's one limited repair round (2026-12-23).

Until now a failed render, loop or review ended the controller: a test stopped, a live post went to the open-ended planner (tests
4-10 of premarket-2026-12-22: up to 108 requests each). Every finding now has one owner, and only two of them are worked on here:

  code    engine/autofix.py (ink, layout, the follow footer), a currency sign copied from the slide's own fact, unprinted row notes
  copy    ONE DeepSeek call for all the slides whose words still fail; figures stay locked, Sol's headline and dek open only when
          the finding names them (repair.unlocked). At most one such call per build request, whichever stage needs it first
  left    cover, picture, animation, facts, plan, engine: named with the owner; no model is started for them

Only the changed slides are recomposed. The failed stage then runs once more: a render costs nothing; a second Sonnet review is
bought only when every finding was dealt with and the new render has no open gate. A repair that adds a failing gate, or leaves the
render worse, is rolled back. What is left is printed and saved, and the post waits there for the next build request.

  studio/carousels/<slug>/.repair-round.json    the round of this build request: per stage what was fixed and what is left
  python3 engine/repair_round.py <slug>         prints it · produce.py run calls after_failure()
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import paid_calls  # noqa: E402
import repair  # noqa: E402

STAGES = ("render", "loop", "review")
BODY = {"rows": "rows", "numbered": "items", "bullets": "bullets", "para": "copy"}
SYSTEM = """You fix the words of a few slides of ONE Instagram carousel for Indian retail investors (The Rupee Magazine).
Return ONLY a JSON object, no prose: {"slides": {"<n>": {"set": {"<field>": <new value>}, "why": "<one line>"}}}.
Each slide lists what is wrong with it and the fields you may change. Change only what clears those findings; leave every other
field out of "set".
Rules: every figure exactly as the slide or its facts print it (no new number, no rounding, no new date), and keep every figure
unless a finding asks to remove it; keep a figure's direction; keep company names in full and the slide's `who` in the words;
never name or hint at a news outlet; plain full sentences a 12-year-old could repeat; a heading is at most 12 words and says what
happened; a dek is 1-2 sentences, at most 26 words and 16 words a sentence, and never repeats the heading; respect word_limit over
heading, dek and body together; sentence case, no emoji, no exclamation, no advice to buy or sell. Lists keep their number of
entries; for rows only the `name` may change, in the same order."""
NOT_WORDS = re.compile(r"supply a cited|cite must match|source reference|missing approved fact|not in the fact table", re.I)
PICTURE = re.compile(r"\b(picture|image|photo|art|artwork|illustration|animation|loop|crop)\b", re.I)


def folder(slug):
    return ROOT / "studio/carousels" / slug


def read(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


# ---- the round's record: one per build request

def state_file(d):
    return Path(d) / ".repair-round.json"


def current(d):
    """this build request's round; a round of an earlier request (or, outside a build, of an earlier session) is over"""
    got = read(state_file(d))
    if paid_calls.request_id():
        return got if got.get("req") == paid_calls.request_id() else {}
    return got if got and not paid_calls.dead(got) else {}


def save(d, stage, row, asked=None):
    got = current(d)
    stages = {**got.get("stages", {}), stage: row}
    asked = got.get("asked", False) if asked is None else asked
    paid_calls.write_json(state_file(d), {**paid_calls.stamp(), "asked": asked, "stages": stages})


# ---- findings: {slide, owner, what, drop}

def finding(owner, what, slide=None, drop=()):
    return {"owner": owner, "slide": slide, "what": " ".join(str(what).split())[:300], "drop": sorted(drop)}


def words_owner(d, spec, n):
    """copy when the engine composes the slide's words, else who does own them"""
    import compose
    S = spec["slides"]
    if not isinstance(n, int) or not 1 <= n <= len(S):
        return "plan"
    if n == 1:
        return "cover"
    return "copy" if compose.composable(S[n - 1], n, len(S)) and not (Path(d) / "build" / f"custom-{n}.html").exists() else "plan"


def audit_findings(d, spec):
    """the ✗ rows of the audit this render wrote"""
    import autofix
    out = []
    for gate, line in autofix.failing(d).items():
        kind, text = repair.kind(gate), line[1:].strip()
        nums = repair.slides_for(gate, line, len(spec["slides"]))
        if kind == "copy" and nums:
            for n in nums:
                gate_, _, said = repair.about(text, n).partition(" · ")
                rows = [x.strip() for x in said.split("; ") if x.strip()]
                words = [x for x in rows if not NOT_WORDS.search(x)]
                if words:
                    out.append(finding(words_owner(d, spec, n), f"{gate_} · {'; '.join(words)}", n))
                if len(words) < len(rows):         # a missing source is no rewrite
                    out.append(finding("facts", f"{gate_} · {'; '.join(x for x in rows if x not in words)}", n))
        elif kind == "mechanical":
            out.append(finding("layout", text.split(" · want ")[0]))
        else:
            out.append(finding("plan" if kind == "copy" else "art or engine", text.split(" · want ")[0]))
    return out


def printed(s):
    return {k: s[k] for k in ("heading", "dek", BODY.get(s.get("block"), "copy")) if s.get(k)}


def editable(s, figure):
    """the figure sits in words a repair may change (never a table's value)"""
    text = printed(s)
    if isinstance(text.get("rows"), list):
        text["rows"] = [r.get("name") for r in text["rows"] if isinstance(r, dict)]
    return bool(figure) and figure <= repair.numbers(text)


def review_findings(d, spec):
    """the Sonnet review's findings on the slides as they are now; None when there is no verdict on them (the call failed)"""
    import cold_read
    rec = read(Path(d) / "cold-read.json")
    try:
        if not rec or rec.get("export") != cold_read.export_hash(Path(d)):
            return None
    except (OSError, ValueError):
        return None
    S, out = spec["slides"], []

    def slide(n):
        return S[n - 1] if isinstance(n, int) and 1 <= n <= len(S) else {}
    for c in rec.get("confusions") or []:
        n, line, why = c.get("slide"), str(c.get("line", "")), str(c.get("why", ""))
        owner = words_owner(d, spec, n)
        seen = PICTURE.search(line) or re.match(r"the (picture|image|photo)", why, re.I)
        out.append(finding("art or engine" if owner == "copy" and seen else owner, f"reader: “{line}” — {why}", n))
    for r in rec.get("repeats") or []:
        told = str(r.get("figure", ""))
        fig = repair.numbers(told) if len(re.findall(r"[A-Za-z]{2,}", told)) <= 3 else set()     # a repeated idea names dates too
        at = [n for n in sorted({x for x in r.get("slides") or [] if isinstance(x, int)}, reverse=True)
              if words_owner(d, spec, n) == "copy" and slide(n).get("type") != "end" and (not fig or editable(slide(n), fig))]
        out.append(finding("copy" if at else "plan", f"{r.get('figure')} is told twice (slides {r.get('slides')}): remove it here and "
                           "say something new from the slide's facts", at[0] if at else None, fig if at else ()))
    desk = rec.get("desk") if isinstance(rec.get("desk"), dict) else {}
    for f in desk.get("fixes") or []:
        n, change = f.get("slide"), str(f.get("change", ""))
        owner = words_owner(d, spec, n)
        out.append(finding("art or engine" if owner == "copy" and PICTURE.search(change) else owner, f"desk: {change}", n))
    for f in desk.get("figures") or []:
        if isinstance(f, dict) and (not f.get("ok") or str(f.get("fact", "none")).strip().lower() in ("", "none")):
            fig, n = repair.numbers(str(f.get("figure", ""))), f.get("slide")
            ok = words_owner(d, spec, n) == "copy" and editable(slide(n), fig)
            out.append(finding("copy" if ok else "facts", f"desk: {f.get('figure')} has no confirmed fact: remove it", n, fig if ok else ()))
    fresh = rec.get("freshness") if isinstance(rec.get("freshness"), dict) else {}
    for h in fresh.get("resting_hits") or []:
        out.append(finding("art or engine", f"seen in recent posts: {h.get('element')} → {h.get('instead')}", h.get("slide")))
    if fresh and not str(fresh.get("verdict", "")).upper().startswith("PASS") and not fresh.get("resting_hits"):
        out.append(finding("art or engine", f"freshness: {fresh.get('why') or 'no PASS'}"))
    motion = str((rec.get("motion") or {}).get("review") or "") if isinstance(rec.get("motion"), dict) else ""
    if motion and not motion.lower().startswith("pass"):
        out.append(finding("animation", f"cover loop: {motion}", 1))
    if not any(f["owner"] == "copy" for f in out):       # a low mark with nothing named to rewrite is the story, not a line
        out += [finding("plan", x) for x in cold_read.verdict(Path(d), {**rec, "confusions": [], "repeats": []})]
        if desk and not desk.get("fixes") and not (str(desk.get("verdict", "")).upper().startswith("PASS")
                                                   and str(desk.get("voice", "")).upper().startswith("PASS")):
            out.append(finding("plan", f"desk: no PASS and no fix named: {desk.get('why', '')}"))
    out += [finding("facts", g) for g in cold_read.money_gate(Path(d).name)]
    return out


# ---- the fixes

def with_sign(s):
    """a figure printed without the currency sign its own fact gives it ("3,500 crore" for "₹3,500 crore") → the fact's form, when
    the fact has that number in one form only. → the figures changed"""
    fact = str(s.get("fact") or "").split(" · values ")[0]
    forms = {}
    for cur, num in re.findall(r"(₹|\$|Rs\.? ?)?(?<![\d.,])(\d[\d,]*(?:\.\d+)?)(?![\d]|[.,]\d)", fact):
        forms.setdefault(num, set()).add(cur)
    done = []

    def fix(text):
        for num, curs in forms.items():
            cur = next(iter(curs))
            if len(curs) == 1 and cur:
                if cur.startswith("Rs"):
                    text = re.sub(rf"₹\s?(?={re.escape(num)}(?![\d%]|[.,]\d))", "", text)
                new = re.sub(rf"(?<![\d.,₹$])(?<!Rs )(?<!Rs)(?<!Rs\. ){re.escape(num)}(?![\d%]|[.,]\d)", lambda m: cur + num, text)
                if new != text:
                    done.append(cur + num)
                    text = new
        return text
    for k in ("heading", "dek", "kicker"):
        if isinstance(s.get(k), str):
            s[k] = fix(s[k])
    for k in ("items", "bullets", "copy", "rows"):
        if isinstance(s.get(k), list):
            s[k] = [fix(x) if isinstance(x, str) else {a: fix(b) if a in ("name", "value", "text") and isinstance(b, str) else b
                                                       for a, b in x.items()} if isinstance(x, dict) else x for x in s[k]]
    for k in s.get("lockedCopy") or {}:
        s["lockedCopy"][k] = s.get(k)
    return done


def code_fixes(spec, found):
    """what code can settle in the words themselves → {slide: note}"""
    out = {}
    for f in found:
        if f["owner"] != "copy":
            continue
        s = spec["slides"][f["slide"] - 1]
        if "numbers outside fact" in f["what"]:
            got = with_sign(s)
            if got:
                out[f["slide"]] = "currency sign from the fact: " + ", ".join(sorted(set(got)))
        if f["what"].startswith("Words per slide") and any(isinstance(r, dict) and r.get("note") for r in s.get("rows") or []):
            s["rows"] = [{k: v for k, v in r.items() if k != "note"} if isinstance(r, dict) else r for r in s["rows"]]
            out[f["slide"]] = "row notes dropped (never printed)"
    return out


def still_wrong(spec, n, f):
    """a copy finding code_fixes may have settled: judged again without a render"""
    import edition
    import slide_build
    s = spec["slides"][n - 1]
    if "numbers outside fact" in f["what"]:
        return any("numbers outside fact" in x for x in edition.copy_errors(n, {**s, "fact": s.get("fact") or ""}))
    if f["what"].startswith("Words per slide"):
        return slide_build.visible_words(s) > slide_build.slide_word_limit(s)
    return True


def complaints(spec, n, pack):
    """every offline check on one slide, without its counts, so before and after can be compared"""
    import edition
    import slide_build
    S = spec["slides"]
    s = S[n - 1]
    got = slide_build.problems(n, s, S[n - 2], S[n] if n < len(S) else None, pack, slide_build.layouts())
    got = got + edition.copy_errors(n, {**s, "fact": s.get("fact") or ""})
    return {re.sub(r"\d[\d,.]*", "#", x) for x in got}


def opened(s, found):
    """locked fields this round may change: named or quoted by a finding, or holding a figure it asks to remove"""
    drop = {x for f in found for x in f["drop"]}
    return repair.unlocked(s, [f["what"] for f in found]) | {k for k in s.get("lockedCopy") or {} if drop & repair.numbers(s.get(k) or "")}


def request(spec, per_slide, pack):
    import slide_build
    rows = []
    for n, found in sorted(per_slide.items()):
        s = spec["slides"][n - 1]
        what = [f["what"] for f in found]
        body = BODY.get(s.get("block"))
        may = [k for k in ("heading", "dek") if s.get(k) and (k not in (s.get("lockedCopy") or {}) or k in opened(s, found))]
        rows.append({"n": n, "findings": what, "may_change": may + ([body] if s.get(body) else []),
                     "word_limit": slide_build.slide_word_limit(s), "words_now": slide_build.visible_words(s), "who": s.get("who"),
                     "slide": printed(s), "facts": [pack[c].get("text") for c in slide_build.cites(s) if c in pack] or [s.get("fact")]})
    return "Slides to fix:\n" + json.dumps(rows, ensure_ascii=False, indent=1) + "\n\nReturn the JSON object now."


def send(message):
    """one tool-free DeepSeek call → [{slide: answer}, usage]"""
    import flash_agent
    r = flash_agent.call([{"role": "user", "content": message}], SYSTEM, max_tokens=4000, draft_only=True, think=False)
    text = "".join(b.get("text", "") for b in r.get("content") or [] if b.get("type") == "text")
    m = re.search(r"\{.*\}", text, re.S)
    try:
        data = json.loads(m.group(0)) if m else {}
    except ValueError:
        data = {}
    return [data.get("slides") if isinstance(data.get("slides"), dict) else {}, r.get("usage") or {}]


def copy_fixes(d, spec, per_slide):
    """the round's one model call → ({slide: note}, {slide: why its answer was refused})"""
    import slide_build
    pack = slide_build.facts(Path(d).name)
    message = request(spec, per_slide, pack)
    (answer, usage), key, reused = paid_calls.ask(d, "repair-round", "deepseek", [SYSTEM, message], lambda: send(message))
    done, refused = {}, {}
    for n, found in sorted(per_slide.items()):
        s = spec["slides"][n - 1]
        got = answer.get(str(n))
        patch = got.get("set") if isinstance(got, dict) else None
        if isinstance(patch, dict):
            body = BODY.get(s.get("block"))
            patch = {k: v for k, v in patch.items() if v != s.get(k)}
            if set(patch) - {"heading", "dek", body}:
                refused[n] = "changed a field that is not printed"
                continue
            if body in patch and (not isinstance(patch[body], list) or len(patch[body]) != len(s.get(body) or [])):
                refused[n] = "changed the number of entries"
                continue
        drop = {x for f in found for x in f["drop"]}
        sources = [pack[c].get("text") or "" for c in slide_build.cites(s) if c in pack] + [s.get("fact") or ""]
        clean, why = repair.check_patch(s, patch, sources, opened(s, found), drop)
        if not why:
            before, old = complaints(spec, n, pack), json.loads(json.dumps(s))
            repair.apply(s, clean)
            lost = repair.numbers(printed(old)) - repair.numbers(printed(s)) - drop
            worse = complaints(spec, n, pack) - before
            kept = [f for f in found if f["drop"] and set(f["drop"]) & repair.numbers(printed(s))]
            why = f"lost figure(s) {sorted(lost)[:3]}" if lost else "adds: " + sorted(worse)[0] if worse else \
                "the figure is still there" if kept else ""
            if why:
                spec["slides"][n - 1] = old
        if why:
            refused[n] = why
        else:
            done[n] = f"{', '.join(clean)} rewritten"
    paid_calls.settle(d, [key], bool(done))
    slide_build.log_row(Path(d).name, "repair-round", 0 if reused else 1,
                        {} if reused else {"input": int(usage.get("input_tokens") or 0), "output": int(usage.get("output_tokens") or 0)},
                        "left" if refused else "ok", "; ".join(f"slide {n}: {w}" for n, w in {**done, **refused}.items()))
    return done, refused


# ---- the pieces that touch the build (replaced in the tests)

def compose_slides(slug, nums):
    r = subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), slug, "--slides", ",".join(map(str, sorted(nums)))],
                       cwd=ROOT, capture_output=True, text=True)
    return "" if r.returncode == 0 else ((r.stderr or r.stdout).strip().splitlines() or [f"exit {r.returncode}"])[-1][:200]


def mechanical(slug):
    """engine/autofix.py without its own render → what it did"""
    r = subprocess.run([sys.executable, str(ROOT / "engine/autofix.py"), slug, "--no-audit"], cwd=ROOT, capture_output=True, text=True)
    return [x for x in r.stdout.splitlines() if x.strip() and not x.startswith("nothing mechanical")][:12] if r.returncode == 0 else []


def render(slug):
    """one render + audit → its open ✗ rows"""
    import produce_end
    rc, _ = produce_end.render(slug)
    return produce_end.failing(slug, since=produce_end.render.started) + produce_end.crashed(slug, rc)


def retire_review(d):
    """a review speaks of the slides it saw. Left in place, a failed or older one turns "Sameness review" into a ✗ that stops the
    next render, and the new review is only paid for once no ✗ stands: the post could never pass again (premarket-2026-12-22)."""
    d = Path(d)
    old = d / "sameness.md"
    if not old.is_file():
        return False
    old.replace(d / "sameness.prev.md")
    import sameness
    L = sameness.ledger()
    if L["posts"].pop(d.name, None) is not None:
        sameness.save(L)
    return True


# ---- the round

def after_failure(slug, stage, d=None):
    """→ {"retry": run the failed stage again, "fixed": [...], "left": [{owner, slide, what}], "asked": a model was called}"""
    d = Path(d or folder(slug))
    cj = d / "carousel.json"
    row = current(d).get("stages", {}).get(stage)
    if stage not in STAGES or not cj.is_file():
        return None
    if row and not (row.get("status") == "running" and paid_calls.dead(row)):
        return {"retry": False, "fixed": [], "left": row.get("left") or [finding("engine", f"{stage} failed again after its repair round")],
                "asked": False}
    before = cj.read_text()
    spec = json.loads(before)
    if stage == "review":
        found = review_findings(d, spec)
        if found is None:
            return None                         # the reviewer never answered: nothing to repair, the stage reports why
        open_rows = []
    else:
        import produce_end
        open_rows = produce_end.failing(slug)
        found = audit_findings(d, spec)
        if not found:
            return None                         # a crash or a refused loop, not a defect of the slides
    save(d, stage, {"status": "running", **paid_calls.stamp()})
    fixed, asked = [], False
    if any(f["owner"] == "layout" for f in found):
        fixed += mechanical(slug)
        spec = json.loads(cj.read_text())
    notes = code_fixes(spec, found)
    changed = set(notes)
    fixed += [f"slide {n}: {w}" for n, w in notes.items()]
    per_slide, left = {}, [f for f in found if f["owner"] not in ("copy", "layout")]
    for f in found:
        if f["owner"] == "copy" and (f["slide"] not in notes or still_wrong(spec, f["slide"], f)):
            per_slide.setdefault(f["slide"], []).append(f)
    if per_slide and current(d).get("asked"):
        left += [f for fs in per_slide.values() for f in fs]
    elif per_slide:
        save(d, stage, {"status": "running", **paid_calls.stamp()}, asked=True)      # before it leaves: at most one a request
        asked = True
        try:
            done, refused = copy_fixes(d, spec, per_slide)
        except Exception as exc:  # noqa: BLE001 — no answer: the round ends with what code fixed
            done, refused = {}, {n: f"no answer ({type(exc).__name__})" for n in per_slide}
        changed |= set(done)
        fixed += [f"slide {n}: {w}" for n, w in done.items()]
        left += [{**f, "what": f"{f['what']} [repair refused: {refused[n]}]"} for n, fs in per_slide.items() if n in refused for f in fs]
    if changed:
        cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
        broke = compose_slides(slug, changed)
        if broke:
            cj.write_text(before)
            compose_slides(slug, changed)
            fixed, left = [], [finding("engine", f"compose failed, the repair was taken back: {broke}")] + found
    if fixed:
        if stage == "review":
            retire_review(d)
        now = render(slug)
        name = [r.lstrip("✗ ").strip() for r in open_rows]
        if any(f["owner"] == "animation" for f in found):
            name.append("Cover motion reviewed")            # the review's own finding, not something the repair opened
        new = [r for r in now if r.lstrip("✗ ").strip() not in name]
        if new:                                 # worse than before: the saved words and layout come back
            cj.write_text(before)
            compose_slides(slug, range(2, len(spec["slides"]) + 1))
            render(slug)
            fixed, left = [], [finding("engine", f"the repair was taken back, it opened: {'; '.join(new)[:200]}")] + found
        else:
            left += [finding("layout" if repair.kind(r.lstrip("✗ ").strip()) == "mechanical" else "engine", f"still open: {r}")
                     for r in now if not any(r.lstrip("✗ ").strip() in f["what"] for f in left)]
    elif not left:
        left = found or [finding("engine", f"{stage} failed and named nothing to repair")]
    out = {"retry": bool(fixed) and not left, "fixed": fixed, "left": left, "asked": asked}
    save(d, stage, {"status": "done", **{k: out[k] for k in ("fixed", "left", "asked")}})
    return out


def lines(result):
    return [f"{f['owner']}: " + (f"slide {f['slide']}: " if f.get("slide") else "") + f["what"] for f in result["left"]]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for name, r in read(state_file(folder(sys.argv[1]))).get("stages", {}).items():
        print(f"{name}: {r.get('status')}\n  fixed: " + ("; ".join(r.get("fixed") or []) or "—")
              + "\n  left: " + ("; ".join(lines({"left": r.get("left") or []})) or "—"))
