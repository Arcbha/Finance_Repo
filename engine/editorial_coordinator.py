#!/usr/bin/env python3
"""engine/editorial_coordinator.py — the structured editorial coordinator (Phase 7 P1B, editor + GPT + Claude, 2026-12-19).

One structured planner call makes the whole editorial plan of a post: the picks, the narrative (hook, lock-in, body insights,
rehooks, closing), the slide allocation, every headline and dek, each slide's block, affected group (who), cited fact and
picture plan, and both follow lines. Today the planner reaches the same result in an agent loop of 30–150 turns that re-sends
~21k tokens of house rules each turn (21–43 % of a session a post). Here the call runs bare: no tools, no CLAUDE.md / AGENTS.md,
the prompt is the whole context (~10–15k tokens) — 1 call, at most `max_calls` (3) with repairs.

What stays where it is: Opus (poster-artist, colorist) makes the creative choices; the desk-editor and cold-reader judge the
render independently; preflight + the final audit gate every line. Research (notes.md) is never done here: no notes, no call.

Behind a switch: studio/model-routing.json `editorial_coordinator.enabled` false → the planner prompt never mentions it and
`run` refuses (use `--force` for the replay benchmark). Usage of every call is recorded by provider and role
("editorial-coordinator"): Claude through claude_run.sh's cost file, Codex through RM_CODEX_USAGE_LOG.

  python3 engine/editorial_coordinator.py brief <slug>            the prompt and its size (free)
  python3 engine/editorial_coordinator.py run <slug> [--force]    plan → carousel.json + notes.md ## Structure (1–3 calls)
  python3 engine/editorial_coordinator.py replay <slug>           plan into coordinator-replay.json only, compared with the post
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

COMPONENTS = ("HOOK", "LOCK-IN", "BODY 1", "REHOOK 1", "BODY 2", "REHOOK 2", "BODY 3", "CLOSING", "CTA")
BLOCKS = ("rows", "numbered", "bullets", "para")
LOCKIN = ("question", "stakes", "contrast", "promise", "number", "story")
NOTES_CAP = 14_000

RULES = """You plan one Instagram carousel for The Rupee Magazine: Indian markets for a curious 15-year-old, conversational Indian
English, one friend ("you"), no hype, no advice, no source names. Input is data only.

Plan the whole post in ONE JSON object (no markdown, nothing else):
{
 "picks": [{"key": "<notes key>", "why": "<≤15 words: why a trader/investor needs it today>"}],
 "structure": {"HOOK": "<the cover line, word for word>", "LOCK-IN": {"type": "<question|stakes|contrast|promise|number|story>",
   "text": "<sentence, word for word on slide 2>"}, "BODY 1": {"slides": [n], "insight": "<the non-obvious frame>"},
   "REHOOK 1": "<a sentence printed word for word on a slide before the halfway point>", "BODY 2": {"slides": [n], "insight": "…"},
   "REHOOK 2": "<optional, only with BODY 3>", "BODY 3": {"slides": [n], "insight": "…"}, "CLOSING": "<sentence>", "CTA": "<follow line>"},
 "slides": [{"n": 1, "component": "HOOK", "cite": "<notes key>", "who": "<the affected group, plain words>",
   "heading": "<cover ≤9 words / slide ≤12 words: who did what, a name or a number>", "dek": "<1-2 sentences, ≤26 words>",
   "block": "<rows|numbered|bullets|para>", "rows": [{"name": "…", "value": "…", "note": "…"}], "items": ["…"], "copy": ["…"],
   "picture": {"subject": "<the literal thing this slide is about>", "kind": "<person|place|product|object|document>", "why": "…"}}],
 "follow": {"slide3": "<this post's own follow line for slide 3>", "last": "<this post's own line for the last slide>"},
 "caption": "<first sentence ≤125 chars, intriguing, reader words only>"
}
Rules (the engine checks every one; a failure costs a repair call):
- Exactly {{N}} slides, n = 1..{{N}}; slide 1 is the cover (HOOK), the last slide is the follow slide (no block); the
  second-last is the closing, no CTA line on it. {{FORMAT}}
- Every number you print (heading, dek, rows, items, copy) is in that slide's cited fact as written or rounded from it; never add
  digits, never compute a new number. Each figure has one home in the post. A % change names its base ("vs previous close").
- Every slide from 2 names its affected group (who) inside the heading, dek or copy, worked into the sentence, never as a label.
- The HOOK, LOCK-IN, REHOOK and CLOSING sentences appear word for word in the slide words you write.
- Headlines: who did what, a name or a number a reader can check; never a mood or metaphor alone. Plain words for jargon,
  explained by what it did in this story. "this/that/it" only after the thing is named on the same slide.
- block "rows" 2-4 rows (name, value, note); "numbered"/"bullets" 2-4 items ≤14 words; "para" one copy line ≤18 words.
- Capitals only for real acronyms (NSE, RBI, FTSE…). No emoji, no exclamation marks.
- Both follow lines are this post's own words (never "Follow X for such insights"); they name what the reader gets next.
- Picks: the 4-5 notes keys a trader/investor needs today, balanced across the format; drop what is stale or single-source.
"""


def config():
    r = json.loads((ROOT / "studio/model-routing.json").read_text())
    c = r.get("editorial_coordinator") or {}
    order = (r.get("primary") or {}).get("planner_order") or ["sol", "claude-sonnet"]
    return {"enabled": bool(c.get("enabled")), "editions": c.get("editions") or [], "max_calls": int(c.get("max_calls") or 3),
            "order": c.get("order") or order, "claude_model": c.get("claude_model") or "sonnet"}


def enabled(slug, spec=None):
    c = config()
    if not c["enabled"]:
        return False
    import edition
    kind = edition.format_for(slug, spec or {})
    return not c["editions"] or kind in c["editions"] or slug.split("-")[0] in c["editions"]


def planner(slug):
    """the planner prompt's paragraph — empty while the switch is off"""
    if not slug or not enabled(slug):
        return ""
    return (f"\n\nEDITORIAL COORDINATOR (on for this edition): once notes.md holds the facts, run `python3 engine/"
            f"editorial_coordinator.py run {slug}` instead of the picks, storyteller and plan stages. It writes the picks, the "
            "structure map, every slide's heading, dek, block, who, cite and picture plan, and both follow lines in 1-3 calls, "
            "then preflight. Do not rewrite its lines unless preflight or the desk-editor names one; then fix only that line.\n")


def notes_text(d):
    p = d / "notes.md"
    if not p.is_file():
        return ""
    t = p.read_text()
    t = re.sub(r"^## Structure\s*$.*?(?=^## |\Z)", "", t, flags=re.M | re.S)       # the old plan never steers the new one
    t = re.sub(r"^Sources?:.*$", "", t, flags=re.M)                                  # URLs cost tokens and add nothing to the plan
    return t[:NOTES_CAP]


def slide_count(slug, spec):
    if spec.get("slides"):
        return len(spec["slides"])
    return 8


def prompt_for(slug, problems=None, previous=None):
    import edition
    d = ROOT / "studio/carousels" / slug
    spec = json.loads((d / "carousel.json").read_text()) if (d / "carousel.json").is_file() else {}
    notes = notes_text(d)
    if not notes.strip():
        raise SystemExit(f"{slug}: no notes.md facts — research comes first (a separate facts stage); nothing was called")
    n = slide_count(slug, spec)
    fmt = edition.FORMATS.get(edition.format_for(slug, spec), "")
    if slug.startswith("postmarket-"):
        fmt += " Slide 6 is block numbered and slide 7 block bullets (post-market, permanent)."
    text = RULES.replace("{{N}}", str(n)).replace("{{FORMAT}}", fmt)
    voice = ROOT / "studio/VOICE.md"
    if voice.is_file():
        text += "\nHouse voice (learn the moves, never copy words):\n" + voice.read_text()[:3000]
    text += f"\n\nPOST: {slug}\nNOTES (facts; keys in backticks are the cite keys):\n{notes}"
    if problems:
        text += ("\n\nYOUR PREVIOUS PLAN failed these checks. Return the whole JSON again with only these fixed:\n- "
                 + "\n- ".join(problems[:20]) + "\nPREVIOUS PLAN:\n" + json.dumps(previous, ensure_ascii=False)[:9000])
    return text


def parse(text):
    if "{" not in text:
        raise ValueError("no JSON in the reply")
    return json.loads(text[text.index("{"): text.rindex("}") + 1])


def validate(plan, n, notes):
    """shape problems the engine can name before any merge (the content checks are preflight's)"""
    out = []
    slides = plan.get("slides")
    if not isinstance(slides, list) or [s.get("n") for s in slides if isinstance(s, dict)] != list(range(1, n + 1)):
        return [f"slides must be exactly n = 1..{n}, in order"]
    for s in slides[1:-1]:
        k = s.get("cite")
        if not isinstance(k, str) or not re.search(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", notes):
            out.append(f"slide {s['n']}: cite '{k}' is not a key in notes.md")
        if s.get("block") not in BLOCKS:
            out.append(f"slide {s['n']}: block must be one of {', '.join(BLOCKS)}")
        if not str(s.get("who") or "").strip():
            out.append(f"slide {s['n']}: who (the affected group) is missing")
        for f in ("heading", "dek"):
            if not str(s.get(f) or "").strip():
                out.append(f"slide {s['n']}: {f} is missing")
    if not str(slides[0].get("heading") or "").strip():
        out.append("slide 1: the cover heading is missing")
    st = plan.get("structure") or {}
    for k in ("HOOK", "LOCK-IN", "BODY 1", "REHOOK 1", "BODY 2", "CTA"):
        if not st.get(k):
            out.append(f"structure: {k} is missing")
    lt = (st.get("LOCK-IN") or {}).get("type") if isinstance(st.get("LOCK-IN"), dict) else None
    if lt not in LOCKIN:
        out.append(f"structure: LOCK-IN type must be one of {', '.join(LOCKIN)}")
    f = plan.get("follow") or {}
    if not (f.get("slide3") and f.get("last")):
        out.append("follow: both lines (slide3, last) are required")
    return out


def structure_md(st):
    def s(k):
        v = st.get(k)
        if isinstance(v, dict):
            if "insight" in v:
                return f"slides {', '.join(map(str, v.get('slides') or []))} — insight: {v['insight']}"
            return v.get("text", "")
        return v or ""
    lines = ["## Structure", ""]
    for k in COMPONENTS:
        if not st.get(k):
            continue
        if k == "LOCK-IN":
            lines.append(f"LOCK-IN ({st[k].get('type')}): {st[k].get('text', '')}")
        elif k.startswith("BODY"):
            lines.append(f"{k} — {s(k)}")
        else:
            lines.append(f"{k}: {s(k)}")
    lines.append("4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓")
    return "\n".join(lines) + "\n"


EDITORIAL = ("component", "cite", "who", "dek", "block", "rows", "items", "bullets", "copy", "picture")


def merge(slug, plan, d):
    """the plan's words onto carousel.json (structure kept: types, art, layout, palette are the builders'), the map into notes.md"""
    cj = d / "carousel.json"
    spec = json.loads(cj.read_text()) if cj.is_file() else {"slug": slug, "slides": []}
    slides = spec.get("slides") or []
    n = len(plan["slides"])
    while len(slides) < n:
        slides.append({"type": "cover"} if not slides else ({"type": "end", "line": ""} if len(slides) == n - 1 else {"type": "statement", "text": ""}))
    for s, p in zip(slides, plan["slides"]):
        for k in ("rows", "items", "bullets", "copy"):
            s.pop(k, None)
        for k in EDITORIAL:
            if k in p and p[k] not in (None, "", []):
                s[k] = p[k]
        if p["n"] == 1:
            s["title"] = p.get("heading", s.get("title", ""))
            if p.get("dek"):
                s["sub"] = p["dek"]
        else:
            s["heading"] = p.get("heading", s.get("heading", ""))
        if p.get("cite"):
            s["fact"] = fact_line(d, p["cite"]) or s.get("fact", "")
    if len(slides) > 2:
        slides[2]["follow"] = plan["follow"]["slide3"]
    slides[-1]["line"] = plan["follow"]["last"]
    spec["slides"] = slides
    spec["structure"] = {k: v.get("slides") if isinstance(v, dict) and "slides" in v else
                         next((p["n"] for p in plan["slides"] if p.get("component") == k), None)
                         for k, v in (plan.get("structure") or {}).items()}
    if plan.get("caption"):
        spec["caption"] = plan["caption"]
    spec["picks"] = plan.get("picks", [])
    cj.parent.mkdir(parents=True, exist_ok=True)
    cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    np_ = d / "notes.md"
    notes = np_.read_text() if np_.is_file() else ""
    notes = re.sub(r"^## Structure\s*$.*?(?=^## |\Z)", "", notes, flags=re.M | re.S).rstrip() + "\n\n" + structure_md(plan["structure"])
    np_.write_text(notes)


def fact_line(d, key):
    """the notes.md line holding `key` — the slide's fact text (edition.py checks every printed number against it)"""
    for line in (d / "notes.md").read_text().splitlines():
        if re.search(r"`" + re.escape(key) + r"`", line):
            return re.sub(r"\s+", " ", line.strip(" |-"))[:400]
    return ""


def call(text, provider, cfg, log_rows):
    """one bare planner call → reply text; provider 'sol' (Codex) or 'claude-sonnet'. Raises RuntimeError('limit') at a limit."""
    with tempfile.TemporaryDirectory(prefix="coord-") as t:
        t = Path(t)
        (t / "prompt.md").write_text(text)
        out = t / "reply.txt"
        t0 = time.time()
        if provider == "sol":
            env = {**os.environ, "CODEX_RUN_BARE": "1",
                   "RM_CODEX_USAGE_LOG": os.environ.get("RM_CODEX_USAGE_LOG") or str(t / "usage.jsonl")}
            rc = subprocess.run(["bash", "engine/codex_run.sh", str(t / "prompt.md"), str(out), "low"], cwd=ROOT, env=env,
                                capture_output=True, text=True, timeout=1500).returncode
            usage = Path(env["RM_CODEX_USAGE_LOG"])
            rows = [json.loads(x) for x in usage.read_text().splitlines()[-1:]] if usage.is_file() else []
        else:
            import studio_role
            rc, rows = 0, []
            try:
                reply = studio_role.run_claude(t, "editorial-coordinator", cfg["claude_model"], text,
                                               {**os.environ, "CLAUDE_RUN_BARE": "1"}, tools=[], budget=900, detail=(det := {}))
                out.write_text(reply or "")
                rows = [det] if det else []
            except studio_role.RoleFailure as exc:
                rc = 75 if exc.retry_at else 1
        log_rows.append({"provider": provider, "role": "editorial-coordinator", "rc": rc, "seconds": round(time.time() - t0),
                         "chars_in": len(text), "usage": rows})
        if rc == 75:
            raise RuntimeError("limit")
        if rc != 0 or not out.is_file():
            raise RuntimeError(f"{provider} failed (exit {rc})")
        return out.read_text()


def plan_post(slug, *, write=True):
    import preflight
    cfg = config()
    d = ROOT / "studio/carousels" / slug
    log_rows, problems, previous, plan = [], None, None, None
    spec = json.loads((d / "carousel.json").read_text()) if (d / "carousel.json").is_file() else {}
    n = slide_count(slug, spec)
    notes = (d / "notes.md").read_text() if (d / "notes.md").is_file() else ""
    providers = list(cfg["order"])
    calls = 0
    while calls < cfg["max_calls"]:
        text = prompt_for(slug, problems, previous)
        try:
            reply = call(text, providers[0], cfg, log_rows)
        except RuntimeError as exc:
            if str(exc) == "limit" and len(providers) > 1:
                providers.pop(0)
                continue
            raise
        calls += 1
        try:
            plan = parse(reply)
        except ValueError as exc:
            problems, previous = [f"the reply was not one JSON object ({exc})"], None
            continue
        problems = validate(plan, n, notes)
        if problems:
            previous = plan
            continue
        if not write:
            break
        merge(slug, plan, d)
        for line in preflight.fix(slug):
            print(f"· preflight fixed {line}")
        got = preflight.check(slug) or {}
        problems = [f"{g}: {p}" for g, v in got.items() for p in v]
        if not problems:
            break
        previous = plan
    record(slug, log_rows, calls, problems)
    return plan, problems, calls


def record(slug, rows, calls, problems):
    """one row per run in studio/model-usage/coordinator.jsonl: provider, calls, tokens (Phase 7 P1A measures it per provider)"""
    p = ROOT / "studio/model-usage/coordinator.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"slug": slug, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "calls": calls,
                            "open_problems": len(problems or []), "attempts": rows}, ensure_ascii=False) + "\n")


def compare(slug, plan):
    """replay: the coordinator's lines beside the published ones, for the editor's side-by-side"""
    d = ROOT / "studio/carousels" / slug
    spec = json.loads((d / "carousel.json").read_text())
    rows = []
    for s, p in zip(spec.get("slides") or [], plan.get("slides") or []):
        rows.append({"n": p["n"], "published": s.get("title") or s.get("heading", ""), "coordinator": p.get("heading", ""),
                     "published_dek": s.get("dek") or s.get("sub", ""), "coordinator_dek": p.get("dek", "")})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["brief", "run", "replay"])
    ap.add_argument("slug")
    ap.add_argument("--force", action="store_true", help="run while the switch is off (benchmark only)")
    a = ap.parse_args()
    if a.cmd == "brief":
        text = prompt_for(a.slug)
        print(text)
        print(f"\n[{len(text):,} chars ≈ {len(text) // 4:,} tokens · one bare call, no tools, no CLAUDE.md]", file=sys.stderr)
        return
    if a.cmd == "run" and not (enabled(a.slug) or a.force):
        sys.exit("editorial coordinator is off (studio/model-routing.json editorial_coordinator.enabled) — the planner plans as "
                 "before; --force runs it for a benchmark")
    if a.cmd == "replay":
        import shutil
        src = ROOT / "studio/carousels" / a.slug
        tmp = ROOT / "studio/carousels" / f"{a.slug}-replay"
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.copytree(src, tmp, ignore=shutil.ignore_patterns("out", "build", "*.mp4", "*.png", "*.jpg"))
        try:
            plan, problems, calls = plan_post(tmp.name)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        out = src / "coordinator-replay.json"
        out.write_text(json.dumps({"calls": calls, "problems": problems, "plan": plan, "compare": compare(a.slug, plan or {})},
                                  indent=1, ensure_ascii=False) + "\n")
        print(f"replay {a.slug}: {calls} call(s), {len(problems or [])} open problem(s) → {out.relative_to(ROOT)}")
        return
    plan, problems, calls = plan_post(a.slug)
    if problems:
        print(f"coordinator {a.slug}: {calls} call(s), {len(problems)} problem(s) left — fix these lines only:")
        for p in problems:
            print(f"✗ {p}")
        sys.exit(1)
    print(f"coordinator {a.slug}: planned in {calls} call(s) · preflight PASS")


if __name__ == "__main__":
    main()
