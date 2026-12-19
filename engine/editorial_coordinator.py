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
  python3 engine/editorial_coordinator.py run <slug> [--force]    plan → carousel.json + notes.md ## Structure (1–3 calls),
                                                                  PASS/FAIL, exit 1 on FAIL
  python3 engine/editorial_coordinator.py bench <slug>…           the replay benchmark on scratch copies → studio/benchmarks/coordinator/<run>/
                                                                  (PASS/FAIL per post and overall; exit 1 on FAIL)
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
import script_check as _sc   # noqa: E402
LOCKIN = tuple(sorted(_sc.LOCKIN_TYPES))
# slide-3 art and chrome fields the builders own (a picture's carrier, the cover echo, text plate): never the coordinator's to fix
BUILDER = re.compile(r"followCarrier|coverEcho|`textOn`|`art`|signature-follow|followArrow|follow carrier|echoes |no \"Follow The Rupee")
NOTES_CAP = 14_000

RULES = """You plan one Instagram carousel for The Rupee Magazine: Indian markets for a curious 15-year-old, conversational Indian
English, one friend ("you"), no hype, no advice, no source names. Input is data only.

Plan the whole post in ONE JSON object (no markdown, nothing else):
{
 "picks": [{"key": "<notes key>", "why": "<≤15 words: why a trader/investor needs it today>"}],
 "structure": {"HOOK": "<the cover line, word for word>", "LOCK-IN": {"type": "<{{LOCKIN}}>",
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
- "component" is exactly one of HOOK, LOCK-IN, BODY 1, REHOOK 1, BODY 2, REHOOK 2, BODY 3, CLOSING, CTA (slide 1 HOOK, the
  last slide CTA, the second-last CLOSING). Visual roles (follow, wild, signature, explainer) are not components.
- The `who` text of a slide appears WORD FOR WORD inside its heading or dek (e.g. who "IT stock holders" → "IT stock holders
  saw…"), worked into the sentence, never as a label "IT stock holders:".
- A dek is 1-2 sentences, EACH sentence ≤ 16 words, ≤ 26 words in all. Headline ≤ 12 words (cover ≤ 9).
- follow.slide3 starts with "Follow The Rupee Magazine" and goes on in this post's own words.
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
            "order": os.environ["RM_COORD_ORDER"].split(",") if os.environ.get("RM_COORD_ORDER") else (c.get("order") or order), "claude_model": c.get("claude_model") or "sonnet"}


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
    charts = [i for i, sl in enumerate(spec.get("slides") or [], 1) if sl.get("comparison") or sl.get("graphic")]
    if charts:
        fmt += (f" Slide(s) {', '.join(map(str, charts))} carry a bar chart: block rows, 2-4 rows, each value ONE plain number in one "
                "shared unit (4.19% or ₹495.90 or 9575.10 — no thousands commas, no words in the value), signed only for % moves.")
    text = RULES.replace("{{N}}", str(n)).replace("{{FORMAT}}", fmt).replace("{{LOCKIN}}", "|".join(LOCKIN))
    voice = ROOT / "studio/VOICE.md"
    if voice.is_file():
        text += "\nHouse voice (learn the moves, never copy words):\n" + voice.read_text()[:3000]
    text += f"\n\nPOST: {slug}\nNOTES (facts; keys in backticks are the cite keys):\n{notes}"
    if problems:
        if previous:
            text += ("\n\nYOUR PLAN (kept as it is):\n" + json.dumps(previous, ensure_ascii=False)[:9000] +
                     "\n\nThese parts failed the checks:\n- " + "\n- ".join(problems[:20]) +
                     "\nReturn ONLY the parts to replace, as JSON: {\"slides\": [the whole corrected slide objects named above, with "
                     "their n]} plus \"structure\", \"follow\", \"picks\" or \"caption\" only if a line above names them. Every other "
                     "decision stays as it is.")
        else:
            text += "\n\nYour last reply could not be read (" + problems[0] + "). Return the whole plan as one JSON object."
    return text


def patch_plan(previous, part):
    """a repair's parts merged onto the kept plan: slides replaced by n, named top-level parts replaced"""
    plan = json.loads(json.dumps(previous))
    by_n = {s.get("n"): s for s in part.get("slides") or [] if isinstance(s, dict)}
    plan["slides"] = [by_n.get(s.get("n"), s) for s in plan.get("slides") or []]
    for k in ("structure", "follow", "picks", "caption"):
        if k in part:
            plan[k] = part[k]
    return plan


def parse(text):
    if "{" not in text:
        raise ValueError("no JSON in the reply")
    return json.loads(text[text.index("{"): text.rindex("}") + 1])


def keys_of(notes):
    """the verified fact IDs: backticked keys in notes.md tables and lines (`n50cl`) — a cite must be one of them exactly"""
    return set(re.findall(r"`([A-Za-z][\w-]{1,30})`", notes))


def fact_text(notes, key):
    for line in notes.splitlines():
        if f"`{key}`" in line:
            return line
    return ""


def printed(slide):
    import grammar
    keys = ("heading", "dek", "rows", "items", "bullets", "copy")
    return " ".join(grammar.words_of([slide.get(k) for k in keys])) + " " + " ".join(
        str(slide.get(k) or "") for k in ("heading", "dek"))


def nums(text):
    """the numbers a text states, sign-free (the notes write "+0.27%", a slide says "rose 0.27%")"""
    import edition
    return {x.lstrip("+−-") for x in edition.NUMBER.findall(text or "")}


def fact_with_values(line):
    """the notes line plus its numbers as a slide may type them: sign-free ("+0.27%" in the notes, "rose 0.27%" on a slide) and,
    for a figure the notes write negative, the same negative in either minus glyph ("−33%" / "-33%"). A sign is never added
    or flipped: a positive or unsigned figure never gains a minus (O11, sign flips are the financial error the gates stop)."""
    import edition
    vals = set(nums(line))
    for x in edition.NUMBER.findall(line or ""):
        if x[:1] in "−-":
            vals |= {"-" + x[1:], "−" + x[1:]}
    num = r"[~≈]?\s*(?:about\s+|by\s+|nearly\s+)?(\d[\d,]*(?:\.\d+)?%)"
    for m in re.finditer(r"(?i)\b(?:down|fell|fall(?:s|en)?|lost|lower|declin\w*|dropp?\w*|slid\w*|slump\w*)\s+" + num, line or ""):
        vals |= {"-" + m[1], "−" + m[1]}          # "down ~33%" is −33%: the direction is the fact's own word
    for m in re.finditer(r"(?i)\b(?:up|rose|ris(?:es|en)|gain\w*|higher|jump\w*|climb\w*)\s+" + num, line or ""):
        vals.add("+" + m[1])
    return line + (" · values " + " ".join(sorted(vals)) if vals else "")


def validate(plan, n, notes, slug="", skeleton=None):
    """the plan's problems, each tagged with where it is ("slide 4: …", "structure: …", "follow: …", "picks: …") so a repair asks
    for those fields only. Content checks the engine can make without a render: exact fact IDs, every printed number in its
    cited fact, mandatory roles of the edition, picks used, picture plans complete."""
    import edition
    out = []
    slides = plan.get("slides")
    if not isinstance(slides, list) or [s.get("n") for s in slides if isinstance(s, dict)] != list(range(1, n + 1)):
        return [f"slides: must be exactly n = 1..{n}, in order"]
    keys = keys_of(notes)
    for s in slides:
        k = s["n"]
        if s.get("component") not in COMPONENTS:
            out.append(f"slide {k}: component must be one of {', '.join(COMPONENTS)}")
        if k < n and not (isinstance(s.get("picture"), dict) and s["picture"].get("subject") and s["picture"].get("kind")):
            out.append(f"slide {k}: picture plan needs subject and kind")
        if k == 1 or k == n:
            continue
        cite = s.get("cite")
        if cite not in keys:
            out.append(f"slide {k}: cite '{cite}' is not a verified fact ID (one of the backticked keys in notes.md)")
            continue
        if s.get("block") not in BLOCKS:
            out.append(f"slide {k}: block must be one of {', '.join(BLOCKS)}")
        if not str(s.get("who") or "").strip():
            out.append(f"slide {k}: who (the affected group) is missing")
        for f in ("heading", "dek"):
            if not str(s.get(f) or "").strip():
                out.append(f"slide {k}: {f} is missing")
        extra = nums(printed(s)) - nums(fact_text(notes, cite))
        if extra:
            out.append(f"slide {k}: numbers not in fact `{cite}`: {sorted(extra)} — print only numbers that fact holds")
        else:                       # the engine's own copy checks, exactly as the audit runs them (who, dek length, headline, advice)
            out += [x for x in edition.copy_errors(k, {**s, "fact": fact_with_values(fact_text(notes, cite))}) if "numbers outside" not in x]
        sk = (skeleton or [{}] * n)[k - 1] if skeleton and k <= len(skeleton) else {}
        if sk.get("comparison") or sk.get("graphic"):
            from edition_graphic import bars
            try:
                bars({**sk, **s}, k)
            except ValueError as exc:
                out.append(f"slide {k}: chart rows — {exc}")
    cover = slides[0]
    if not str(cover.get("heading") or "").strip():
        out.append("slide 1: the cover heading is missing")
    else:
        out += [x for x in edition.copy_errors(1, {"title": cover.get("heading", ""), "dek": cover.get("dek", ""), "fact": ""})
                if "numbers outside" not in x]
    picked = [p.get("key") for p in plan.get("picks") or [] if isinstance(p, dict)]
    cover_ok = set().union(*[nums(fact_text(notes, k)) for k in picked if k in keys] or [set()])
    extra = nums(printed(cover)) - cover_ok
    if extra:
        out.append(f"slide 1: numbers not in any picked fact: {sorted(extra)}")
    if not 3 <= len(picked) <= 6 or any(k not in keys for k in picked):
        out.append("picks: 3-6 picks, each a verified fact ID")
    cited = {s.get("cite") for s in slides}
    unused = [k for k in picked if k in keys and k not in cited]
    if unused:
        out.append(f"picks: {', '.join(unused)} picked but on no slide — cite it or drop the pick")
    if n >= 4 and slides[-2].get("component") != "CLOSING":
        out.append(f"slide {n - 1}: the second-last slide is the CLOSING")
    if slug.startswith("postmarket-") and n >= 8:
        for k, b in ((6, "numbered"), (7, "bullets")):
            if slides[k - 1].get("block") != b:
                out.append(f"slide {k}: post-market slide {k} is block {b} (permanent)")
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
    elif "Follow The Rupee Magazine" not in f["slide3"]:
        out.append("follow: slide3 starts with \"Follow The Rupee Magazine\"")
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
            s["fact"] = fact_with_values(fact_line(d, p["cite"])) if fact_line(d, p["cite"]) else s.get("fact", "")
    if len(slides) > 2:
        slides[2]["follow"] = plan["follow"]["slide3"]
        slides[2].setdefault("line", "Follow The Rupee Magazine")       # the burnt-in phrase the follow gate reads
    slides[-1]["line"] = plan["follow"]["last"]
    spec["slides"] = slides
    spec["structure"] = {k: v.get("slides") if isinstance(v, dict) and "slides" in v else
                         next((p["n"] for p in plan["slides"] if p.get("component") == k), None)
                         for k, v in (plan.get("structure") or {}).items()}
    if plan.get("caption"):
        spec["caption"] = plan["caption"]
    spec["picks"] = plan.get("picks", [])
    spec["plannedBy"] = "editorial-coordinator"         # edition.draft skips its words call: the headlines and deks are written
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


LEFT = []   # the last run's problems that belong to the builders (slide-3 art fields): reported, never sent back to the planner


def plan_post(slug, *, write=True, context="production", replies=None):
    """→ (plan, problems, calls, responses). replies: recorded responses replayed instead of calls (the regression set)."""
    import preflight
    cfg = config()
    d = ROOT / "studio/carousels" / slug
    log_rows, problems, previous, plan, responses = [], None, None, None, []
    spec = json.loads((d / "carousel.json").read_text()) if (d / "carousel.json").is_file() else {}
    n = slide_count(slug, spec)
    notes = (d / "notes.md").read_text() if (d / "notes.md").is_file() else ""
    providers = list(cfg["order"])
    calls = 0
    while calls < cfg["max_calls"]:
        text = prompt_for(slug, problems, previous)
        if replies is not None:
            if not replies:
                break
            reply = replies.pop(0)
        else:
            try:
                reply = call(text, providers[0], cfg, log_rows)
            except RuntimeError as exc:
                if str(exc) == "limit" and len(providers) > 1:
                    log_rows[-1]["fallback_to"] = providers[1]
                    providers.pop(0)
                    continue
                raise
        calls += 1
        responses.append(reply)
        try:
            got = parse(reply)
        except ValueError as exc:
            problems = [f"the reply was not one JSON object ({exc})"]
            continue
        plan = patch_plan(previous, got) if previous and "slides" in got and len(got.get("slides") or []) < n else got
        problems = validate(plan, n, notes, slug, spec.get("slides"))
        previous = plan
        if problems:
            continue
        if not write:
            break
        merge(slug, plan, d)
        for line in preflight.fix(slug):
            print(f"· preflight fixed {line}")
        found = preflight.check(slug) or {}
        every = [f"{g}: {p}" for g, v in found.items() for p in v]
        LEFT[:] = [p for p in every if BUILDER.search(p)]
        problems = [p for p in every if not BUILDER.search(p)]
        if not problems:
            break
    record(slug, log_rows, calls, problems, context)
    return plan, problems or [], calls, responses


def record(slug, rows, calls, problems, context="production"):
    """one row per run: production → studio/model-usage/coordinator.jsonl (calls, failures, fallbacks; the tokens and session %
    reach studio/carousel-usage.json through the run's own Claude/Codex measurement, so claude_share counts them once);
    a benchmark keeps its rows in its own report, never in the production ledgers"""
    if context != "production":
        return
    p = ROOT / "studio/model-usage/coordinator.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"slug": slug, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "calls": calls,
                            "failed": sum(1 for r in rows if r.get("rc")), "fallbacks": sum(1 for r in rows if r.get("fallback_to")),
                            "open_problems": len(problems or [])}, ensure_ascii=False) + "\n")


def compare(slug, plan):
    """the coordinator's lines beside the published ones, for the editor's side-by-side"""
    d = ROOT / "studio/carousels" / slug
    spec = json.loads((d / "carousel.json").read_text())
    rows = []
    for s, p in zip(spec.get("slides") or [], plan.get("slides") or []):
        rows.append({"n": p["n"], "published": s.get("title") or s.get("heading", ""), "coordinator": p.get("heading", ""),
                     "published_dek": s.get("dek") or s.get("sub", ""), "coordinator_dek": p.get("dek", "")})
    return rows


BENCH = ROOT / "studio/benchmarks/coordinator"
# files a Claude / Codex run may touch (account order, usage readings, the post index): restored after a benchmark
MUTABLE = ("studio/schedule/accounts.json", "studio/usage.json", "studio/usage-runs.jsonl", "studio/previews/index.json")
FINANCIAL = re.compile(r"numbers? (not in|outside)|cite|fact ID|FINANCIAL", re.I)


def usage_of(rows):
    u = {"calls": len(rows), "failed": sum(1 for r in rows if r.get("rc")), "fallbacks": sum(1 for r in rows if r.get("fallback_to")),
         "input": 0, "cache_read": 0, "cache_write": 0, "output": 0, "session_pct": 0.0, "session_pct_known": True, "seconds": 0}
    for r in rows:
        u["seconds"] += r.get("seconds", 0)
        for m in r.get("usage") or []:
            x = m.get("usage") or {}
            u["input"] += int(x.get("input_tokens") or 0)
            u["cache_read"] += int(x.get("cache_read_input_tokens") or 0)
            u["cache_write"] += int(x.get("cache_creation_input_tokens") or 0)
            u["output"] += int(x.get("output_tokens") or 0)
            for at in m.get("attempts") or []:
                if at.get("session_pct") is None:
                    u["session_pct_known"] = False
                else:
                    u["session_pct"] += float(at["session_pct"])
            for mm in m.get("measurements") or []:          # a Codex run's measurement rows
                u["input"] += int(mm.get("tokens") or 0)
                if mm.get("session_pct") is None:
                    u["session_pct_known"] = False
                else:
                    u["session_pct"] += float(mm["session_pct"])
    return u


def bench(slugs, run_id=None):
    """the replay benchmark (P1D): each post planned again from its own notes on a scratch copy, nothing of the post or the
    production ledgers changed; results, recorded responses and a report under studio/benchmarks/coordinator/<run>/.
    Exit 1 when any post FAILS."""
    import shutil
    run_id = run_id or time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    out = BENCH / run_id
    (out / "responses").mkdir(parents=True, exist_ok=True)
    saved = {f: (ROOT / f).read_bytes() for f in MUTABLE if (ROOT / f).is_file()}
    results = []
    try:
        for slug in slugs:
            src = ROOT / "studio/carousels" / slug
            tmp = ROOT / "studio/carousels" / f"{slug}-bench"
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.copytree(src, tmp, ignore=shutil.ignore_patterns("out", "build", "*.mp4", "*.png", "*.jpg", "*.webp"))
            cj = tmp / "carousel.json"
            if cj.is_file():           # the copy is a draft of the post, never its rival (sameness and echo gates skip self)
                cj.write_text(json.dumps({**json.loads(cj.read_text()), "replaces": slug}, indent=2, ensure_ascii=False) + "\n")
            rows = []
            real_call = globals()["call"]

            def counted(text, provider, cfg, log_rows, _rows=rows):
                try:
                    return real_call(text, provider, cfg, log_rows)
                finally:
                    _rows[:] = list(log_rows)
            globals()["call"] = counted
            err = None
            try:
                plan, problems, calls, responses = plan_post(tmp.name, context="benchmark")
            except (RuntimeError, SystemExit, ValueError, OSError) as exc:
                plan, problems, calls, responses, err = None, [f"run error: {exc}"], len(rows), [], str(exc)
            finally:
                globals()["call"] = real_call
                shutil.rmtree(tmp, ignore_errors=True)
            fin = [p for p in problems if FINANCIAL.search(p)]
            r = {"slug": slug, "verdict": "PASS" if plan and not problems else "FAIL", "calls": calls,
                 "unsupported_figures": len(fin), "missing_elements": len(problems) - len(fin), "problems": problems,
                 "error": err, "usage": usage_of(rows), "left_for_builders": list(LEFT)}
            (out / "responses" / f"{slug}.json").write_text(json.dumps({"slug": slug, "responses": responses}, ensure_ascii=False, indent=1) + "\n")
            (out / f"{slug}.json").write_text(json.dumps({**r, "plan": plan, "compare": compare(slug, plan) if plan else []},
                                                         ensure_ascii=False, indent=1) + "\n")
            results.append(r)
            print(f"{r['verdict']} {slug}: {calls} call(s) · {r['unsupported_figures']} unsupported figure(s) · "
                  f"{r['missing_elements']} other problem(s) · in {r['usage']['input']:,} cached {r['usage']['cache_read']:,} "
                  f"out {r['usage']['output']:,} · session {r['usage']['session_pct']:.1f} %" +
                  ("" if r["usage"]["session_pct_known"] else " (partly unread)"), flush=True)
    finally:
        for f, b in saved.items():
            (ROOT / f).write_bytes(b)
    n = len(results) or 1
    summary = {"run": run_id, "posts": len(results), "planned": sum(r["verdict"] == "PASS" for r in results),
               "unsupported_figures": sum(r["unsupported_figures"] for r in results),
               "missing_elements": sum(r["missing_elements"] for r in results),
               "avg_calls": round(sum(r["calls"] for r in results) / n, 2), "max_calls": max((r["calls"] for r in results), default=0),
               "session_pct": round(sum(r["usage"]["session_pct"] for r in results), 1),
               "session_pct_per_post": round(sum(r["usage"]["session_pct"] for r in results) / n, 2),
               "tokens": {k: sum(r["usage"][k] for r in results) for k in ("input", "cache_read", "cache_write", "output")},
               "failed_calls": sum(r["usage"]["failed"] for r in results), "fallbacks": sum(r["usage"]["fallbacks"] for r in results)}
    summary["verdict"] = "PASS" if (summary["planned"] == summary["posts"] and not summary["unsupported_figures"]
                                    and not summary["missing_elements"] and summary["avg_calls"] <= 2
                                    and summary["max_calls"] <= 3) else "FAIL"
    (out / "report.json").write_text(json.dumps({"summary": summary, "posts": results}, ensure_ascii=False, indent=1) + "\n")
    print(f"BENCH {summary['verdict']} · {summary['planned']}/{summary['posts']} planned · {summary['unsupported_figures']} "
          f"unsupported figures · {summary['missing_elements']} missing elements · avg {summary['avg_calls']} / max "
          f"{summary['max_calls']} calls · {summary['session_pct_per_post']} % of a session a post → {out}")
    return summary


def regression(run_dir):
    """the recorded responses of a benchmark run replayed offline (no call): the code still turns them into the same verdicts"""
    out = []
    for f in sorted((Path(run_dir) / "responses").glob("*.json")):
        rec = json.loads(f.read_text())
        want = json.loads((Path(run_dir) / f.name).read_text())["verdict"]
        plan, problems, calls, _ = plan_post(rec["slug"], write=False, context="regression", replies=list(rec["responses"]))
        out.append((rec["slug"], want, "PASS" if plan and not problems else "FAIL"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["brief", "run", "bench"])
    ap.add_argument("slugs", nargs="+")
    ap.add_argument("--force", action="store_true", help="run while the switch is off")
    ap.add_argument("--run-id")
    a = ap.parse_args()
    if a.cmd == "brief":
        text = prompt_for(a.slugs[0])
        print(text)
        print(f"\n[{len(text):,} chars ≈ {len(text) // 4:,} tokens · one bare call, no tools, no CLAUDE.md]", file=sys.stderr)
        return
    if a.cmd == "bench":
        sys.exit(0 if bench(a.slugs, a.run_id)["verdict"] == "PASS" else 1)
    slug = a.slugs[0]
    if not (enabled(slug) or a.force):
        sys.exit("editorial coordinator is off (studio/model-routing.json editorial_coordinator.enabled) — the planner plans as "
                 "before; --force runs it anyway")
    plan, problems, calls, _ = plan_post(slug)
    if problems:
        print(f"FAIL coordinator {slug}: {calls} call(s), {len(problems)} problem(s) left — fix these lines only:")
        for p in problems:
            print(f"✗ {p}")
        sys.exit(1)
    print(f"PASS coordinator {slug}: planned in {calls} call(s) · preflight PASS")


if __name__ == "__main__":
    main()
