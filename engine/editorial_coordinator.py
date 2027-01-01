#!/usr/bin/env python3
"""engine/editorial_coordinator.py — the structured editorial coordinator (Phase 7 P1B, editor + GPT + Claude, 2026-12-19).

One structured planner call makes the whole editorial plan of a post: the picks, the narrative (hook, lock-in, body insights,
rehooks, closing), the slide allocation, every headline and dek, each slide's block, affected group (who), cited fact and
picture plan, and both follow lines. Today the planner reaches the same result in an agent loop of 30–150 turns that re-sends
~21k tokens of house rules each turn (21–43 % of a session a post). Here the call runs bare: no tools, no CLAUDE.md / AGENTS.md,
the prompt is the whole context (~10–15k tokens) — 1 call, at most 2 with its one correction.

What stays where it is: Opus (poster-artist, colorist) makes the creative choices; the desk-editor and cold-reader judge the
render independently; preflight + the final audit gate every line. Research (notes.md) is never done here: no notes, no call.

Behind a switch: studio/model-routing.json `editorial_coordinator.enabled` false → the planner prompt never mentions it and
`run` refuses (use `--force` for the replay benchmark). Usage of every call is recorded by provider and role
("editorial-coordinator"): Claude through claude_run.sh's cost file, Codex through RM_CODEX_USAGE_LOG.

  python3 engine/editorial_coordinator.py brief <slug>            the prompt and its size (free)
  python3 engine/editorial_coordinator.py run <slug> [--force]    plan → carousel.json + notes.md ## Structure (1–2 calls),
                                                                  PASS/FAIL, exit 1 on FAIL
  python3 engine/editorial_coordinator.py ledger <dir>…           every run's consumption by provider (Claude, Codex apart)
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
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import early_checks  # noqa: E402
import edition_clock  # noqa: E402
import clear_copy  # noqa: E402  (first drafts a newcomer can follow; its switch is off unless the post is listed)
import event_words  # noqa: E402
import fig_meaning  # noqa: E402
import paid_calls  # noqa: E402
import post_budget  # noqa: E402
import short_sentences  # noqa: E402
import call_limits  # noqa: E402  (PR 4: the plan step's call cap and fallback rule)
import edition_plan  # noqa: E402  (what a deep dive or post-market plan carries beyond this one; nothing for other editions)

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
 "picks": [{"key": "<a verified fact ID>", "why": "<≤15 words: why a trader/investor needs it today>"}],
 "structure": {"HOOK": "<the cover line, word for word>", "LOCK-IN": {"type": "<{{LOCKIN}}>",
   "text": "<sentence, word for word on slide 2>"}, "BODY 1": {"slides": [n], "insight": "<the non-obvious frame>"},
   "REHOOK 1": "<a sentence printed word for word on a slide before the halfway point>", "BODY 2": {"slides": [n], "insight": "…"},
   "REHOOK 2": "<required with BODY 3, else left out>", "BODY 3": {"slides": [n], "insight": "…"}, "CLOSING": "<sentence>", "CTA": "<follow line>"},
 "slides": [{"n": 1, "component": "HOOK", "cite": "<a verified fact ID>", "who": "<the affected group, plain words>",
   "heading": "<cover ≤9 words / slide ≤12 words: who did what, a name or a number>", "dek": "<1-2 sentences, ≤26 words>",
   "block": "<rows|numbered|bullets|para>", "rows": [{"name": "…", "value": "…", "note": "<≤ 4 words, or leave out>"}], "items": ["…"], "copy": ["…"],
   "picture": {"subject": "<the literal thing this slide is about>", "kind": "<literal|place|leader|market|product|document|metaphor>", "why": "…"}}],
 "follow": {"slide3": "<this post's own follow line for slide 3>", "last": "<this post's own line for the last slide, ≤ 12 words>"},
 "caption": "<first sentence ≤125 chars, intriguing, reader words only>"
}
Rules (the engine checks every one; a failure costs a repair call):
- "component" is exactly one of HOOK, LOCK-IN, BODY 1, REHOOK 1, BODY 2, REHOOK 2, BODY 3, CLOSING, CTA (slide 1 HOOK, the
  last slide CTA, the second-last CLOSING). Visual roles (follow, wild, signature, explainer) are not components.
- The `who` text of a slide appears WORD FOR WORD inside its heading or dek (e.g. who "IT stock holders" → "A weaker rupee
  lifts what IT stock holders earn from US sales"), as the one who gains, pays, waits or decides: never the empty "<group> saw …",
  no two slides built the same way, never as a label "IT stock holders:".
- A dek is 1-2 sentences, EACH sentence ≤ 16 words, ≤ 26 words in all. Headline ≤ 12 words (cover ≤ 9).
- follow.slide3 starts with "Follow The Rupee Magazine" and goes on in this post's own words, ≤ 12 words in all.
- picture.kind is one of literal, place, leader, market, product, document, metaphor; "metaphor" only on slide 3 — every
  other slide shows the real thing (the market, the company, its leader, the place, the product). No picture may carry readable
  words, so a filing, contract or target is shown by the plant, machine or product it is about, never by a page.
- Slide 2 is the dense payoff: it prints the key figure of its cited fact. On a pre-market post the engine adds the GIFT Nifty
  line (fact F90, NSE market data) to slide 2 itself: never print GIFT Nifty figures anywhere, and keep slide 2's copy short.
- Pre/post-market roundups go wide: each story slide (2 to the second-last minus one) cites a different fact, and no one
  company takes more than two story slides. The closing takes a fact of its own too, while one is left.
- Exactly {{N}} slides, n = 1..{{N}}; slide 1 is the cover (HOOK), the last slide is the follow slide (no block); the
  second-last is the closing, no CTA line on it. {{FORMAT}}
- Every number you print (heading, dek, rows, items, copy) is in that slide's cited fact as written or rounded from it; never add
  digits, never compute a new number. Each figure has one home in the post. A % change names its base ("vs previous close").
- Every slide from 2 names its affected group (who) inside the heading, dek or copy, as the subject or object of a sentence
  ("Bond investors lost …"); never as a label and never as an opening "For <group>, …".
- The HOOK, LOCK-IN, REHOOK and CLOSING sentences appear word for word in the slide words you write.
- Headlines: who did what, a name or a number a reader can check; never a mood or metaphor alone. Plain words for jargon,
  explained by what it did in this story. "this/that/it" only after the thing is named on the same slide.
- block "rows" 2-4 rows (name, value, note); "numbered"/"bullets" 3-5 items ≤14 words (closing slide: 2-4); "para" one copy line ≤18 words.
- Every slide's words together (heading + dek + body) fit its cap: 50 on slides 2 and 3 and on a BODY slide, 38 on any other. With 3-5 items, keep
  each item short (≤ 7 words) and the dek one sentence.
- Capitals only for real acronyms (NSE, RBI, FTSE…). No emoji, no exclamation marks.
- Both follow lines are this post's own words (never "Follow X for such insights"); they name what the reader gets next. Slide 3's names
  only things slides 1-3 have told: "for how aircraft orders become sales" before any order was mentioned lost the reader. The last
  slide prints follow.last and that slide's own dek (one sentence, no figures), ≤ 24 words together: one of them says "Follow The
  Rupee Magazine", and they share a real word with the story slides.
- Picks: the 4-5 notes keys a trader/investor needs today, balanced across the format; drop what is stale or single-source.
"""

# P1 (fresh-read findings, O26): every shipped post since 17 Dec scored ≤ 3 on the blind read — figures with no yardstick,
# terms a 15-year-old can't follow, the same figure told on two slides. Off until B4; then trial slugs, then on.
COPY_RULES = """- Every figure has a yardstick on the same slide: what it was before, a peer, a total, or what it means for one person
  ("₹8,000 crore, about a year of the group's port profit"). A bare number a reader cannot size fails.
- Every term a 15-year-old would not know (TEU, FPI, GIFT Nifty, basis points, capex, yield…) is explained in ≤ 8 plain words
  the first time it is printed, on that slide; after that it is used as is.
- A figure is told ONCE: the cover's number is not repeated on slide 2, and no two slides print the same figure. Slide 2 answers
  the cover's question with a NEW fact.
- No slide may say the opposite of another (rose here, fell there; first here, second there). Read your slides in order.
"""


def copy_rules_on(slug=""):
    if os.environ.get("RM_COPY_RULES") in ("0", "1"):
        return os.environ["RM_COPY_RULES"] == "1"
    c = json.loads((ROOT / "studio/model-routing.json").read_text()).get("editorial_coordinator") or {}
    return bool(c.get("copy_rules")) or slug in (c.get("copy_rule_slugs") or [])


def told_twice(plan):
    """the same figure on two slides (the cover's on slide 2 included; the cover's may come back once, later, with context) —
    the fresh read's most common complaint"""
    slides = [s for s in plan.get("slides") or [] if isinstance(s, dict)]
    seen, echoed, out = {}, set(), []
    for s in slides[:-1]:
        figs = {}
        for y in nums(INDEX_NAME.sub(r"\1", printed(s))):
            x = re.sub(r"[^\d.]", "", y).strip(".")
            big = len(x.split(".")[0].lstrip("0")) >= 3 or re.search(r"[₹%$]", y)
            if big and not re.fullmatch(r"20\d\d", x):
                figs.setdefault(x, y)            # "₹8,000" and "8,000 crore" are one figure; small bare counts and years are not
        for x, y in sorted(figs.items()):
            if x in seen:
                if seen[x] == 1 and s["n"] > 2 and x not in echoed:
                    echoed.add(x)                # the cover's figure, once, explained later
                else:
                    out.append(f"slide {s['n']}: {y} is already told on slide {seen[x]} — give this slide its own fact")
            seen.setdefault(x, s["n"])
    return out


def config():
    r = json.loads((ROOT / "studio/model-routing.json").read_text())
    c = r.get("editorial_coordinator") or {}
    order = (r.get("primary") or {}).get("planner_order") or ["sol", "claude-sonnet"]
    return {"enabled": bool(c.get("enabled")), "editions": c.get("editions") or [], "max_calls": int(c.get("max_calls") or 3),
            "trial_slugs": c.get("trial_slugs") or [],
            "order": os.environ["RM_COORD_ORDER"].split(",") if os.environ.get("RM_COORD_ORDER") else (c.get("order") or order), "claude_model": c.get("claude_model") or "sonnet"}


def enabled(slug, spec=None):
    c = config()
    import edition_flow
    if edition_flow.on(slug):
        return True
    import post_budget
    if post_budget.controller_trial(slug):    # the controller's plan stage is this call: its own list is enough (E-142)
        return True
    if slug in c["trial_slugs"]:          # B4: one named live post with the switch otherwise off (GPT review 2026-12-19)
        return True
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
            "structure map, every slide's heading, dek, block, who, cite and picture plan, and both follow lines in 1-2 calls, "
            "then preflight. Do not rewrite its lines unless preflight or the desk-editor names one; then fix only that line. "
            "If it prints FAIL, fix only the lines it lists. If it could not run at all, `python3 engine/jobs.py block "
            f"{slug} \"plan: <its reason>\"` and stop: never plan with storyteller or worker stages instead (no silent "
            "fallback, engine/call_limits.py).\n")


def notes_text(d):
    p = d / "notes.md"
    if not p.is_file():
        return ""
    t = p.read_text()
    t = re.sub(r"^## Structure\s*$.*?(?=^## |\Z)", "", t, flags=re.M | re.S)       # the old plan never steers the new one
    t = re.sub(r"^Sources?:.*$", "", t, flags=re.M)                                  # URLs cost tokens and add nothing to the plan
    return numbered(t)[:NOTES_CAP]


def slide_count(slug, spec):
    import reserve_stories
    short = reserve_stories.slides_of(slug)              # the facts stage found fewer stories than eight slides need
    if short:
        return short
    if spec.get("slides"):
        return len(spec["slides"])
    return 8


EVERY_WHO = """- Every slide from 2 names its affected group (who) inside the heading, dek or copy, as the subject or object of a sentence
  ("Bond investors lost …"); never as a label and never as an opening "For <group>, …".
"""
# a deep dive never hears this older line: beside ONE_WHO it brought "valuation watchers", "order watchers" and "chart watchers", one a slide (E-516)
WORD_WHO = RULES[RULES.index("- The `who` text of a slide"):RULES.index("- A dek is 1-2 sentences")]
ONE_WHO = """- One slide from 2 on fills "who": the one where the news reaches those people. It names them in its heading or dek with what changes for them
  ("Bond investors lost …"); never as a label, never as an opening "For <group>, …". The other slides leave "who" empty and tell what
  happened to the company, the regulator or the price; never invent a group, never add shareholders to a sentence that isn't about them.
"""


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
    fmt += edition_plan.format_note(slug)
    charts = [i for i, sl in enumerate(spec.get("slides") or [], 1) if sl.get("comparison") or sl.get("graphic")]
    if charts:
        fmt += (f" Slide(s) {', '.join(map(str, charts))} carry a bar chart: block rows, 2-4 rows, each value ONE plain number in one "
                "shared unit (4.19% or ₹495.90 or 9575.10 — no thousands commas, no words in the value), signed only for % moves.")
    text = (RULES + (COPY_RULES if copy_rules_on(slug) else "")).replace("{{N}}", str(n)).replace("{{FORMAT}}", fmt).replace("{{LOCKIN}}", "|".join(LOCKIN))
    import edition_flow
    if edition_flow.deep(slug):                           # one story, one affected group: named once, where the news reaches it (E-437)
        text = text.replace(WORD_WHO, "").replace(EVERY_WHO, ONE_WHO)
    text += edition_plan.rules(slug)
    if clear_copy.on(slug):
        text += clear_copy.plan_text(slug)
    if event_words.on(slug):
        text += event_words.rules(slug, fact_index(notes).values())
    if early_checks.on(slug):
        text = text.replace("company takes more than two story slides. The closing takes a fact of its own too, while one is left.",
                            "company takes more than two story slides; the closing looks ahead and tells no earlier slide's story again.")
        text += early_checks.plan_text(notes, slug)
    import codex_lean
    short = bool(problems and previous and isinstance(previous, dict)) and codex_lean.on(slug) and narrow(problems, previous)
    if not short:                                        # half of the saved plans came back to Sol for an echo it could not see (E-263)
        import follow
        used = follow.taken(slug)
        if used:
            text += ("\nClosing lines already used by the last posts; share no three words in a row with them (the brand and the readers' "
                     "name apart): " + " / ".join(used) + "\n")
    voice = ROOT / "studio/VOICE.md"
    if voice.is_file() and not short:
        text += "\nHouse voice (learn the moves, never copy words):\n" + voice.read_text()[:3000]
    if short:
        return text + correction(slug, notes, problems, previous, short)
    ids = sorted(fact_index(notes))
    when = edition_clock.line(slug)
    text += (f"\n\nPOST: {slug}{when and chr(10) + when}\nVERIFIED FACT IDS (cite and pick only these, exactly as written): {', '.join(ids)}"
             f"\nNOTES (facts; single-source, dropped and unverified lines are never cited):\n{notes}")
    if problems:
        if previous:
            text += ("\n\nYOUR PLAN (kept as it is):\n" + json.dumps(previous, ensure_ascii=False, separators=(",", ":"))[:9000] +
                     "\n\nThese parts failed the checks:\n- " + "\n- ".join(problems[:20]) +
                     "\nReturn ONLY the parts to replace, as JSON: {\"slides\": [the whole corrected slide objects named above, with "
                     "their n]} plus \"structure\", \"follow\", \"picks\"" + (", \"deep\"" if edition_plan.asks(slug) else "") +
                     " or \"caption\" only if a line above names them. Every other decision stays as it is.")
        else:
            text += "\n\nYour last reply could not be read (" + problems[0] + "). Return the whole plan as one JSON object."
    return text


PARTS = ("structure", "follow", "picks", "caption", "deep")


def narrow(problems, previous):
    """the slides and top-level parts the failed checks name → (slide numbers, part names), or None when a check names neither (then
    the whole plan goes back, as before)"""
    nums = {int(x) for p in problems for x in re.findall(r"\bslides? (\d+)", p)}
    nums |= {int(x) for p in problems for x in re.findall(r"\bslides? \d+ and (\d+)", p)}
    parts = {k for k in PARTS for p in problems if re.search(rf"\b{k}\b", p)}
    have = {sl.get("n") for sl in previous.get("slides") or [] if isinstance(sl, dict)}
    if not (nums & have or parts) or any(not re.search(r"\bslides? \d|" + "|".join(PARTS), p) for p in problems):
        return None
    return sorted(nums & have), sorted(parts)


def correction(slug, notes, problems, previous, named):
    """the lean correction (Archit's plan of 2026-12-24, step 5: "one targeted correction containing only rejected fields"): the
    rules above, then only the refused slides and parts and the facts they cite, never the whole notes, the house voice or the rest of
    the plan. Test 21's correction (2026-12-24) sent all of them again for two lines: 17,378 tokens."""
    nums, parts = named
    slides = [sl for sl in previous.get("slides") or [] if isinstance(sl, dict) and sl.get("n") in nums]
    idx = fact_index(notes)
    want = {c for sl in slides for c in codes_in(json.dumps(sl, ensure_ascii=False)) | {str(sl.get("cite") or "")}} & set(idx)
    facts = "\n".join(idx[k].strip() for k in sorted(want))
    when = edition_clock.line(slug)
    part = {"slides": slides, **{k: previous[k] for k in parts if k in previous}}
    return (f"\n\nPOST: {slug}{when and chr(10) + when}\nVERIFIED FACT IDS (cite and pick only these, exactly as written): "
            f"{', '.join(sorted(idx))}\nTHE FACTS THESE PARTS CITE:\n{facts or '(none)'}"
            "\n\nPARTS OF YOUR PLAN THAT FAILED THE CHECKS (the rest of the plan is kept as it is):\n"
            + json.dumps(part, ensure_ascii=False, separators=(",", ":"))[:6000]
            + "\n\nThe checks said:\n- " + "\n- ".join(problems[:20])
            + "\nReturn ONLY these parts, corrected, as JSON: {\"slides\": [the whole corrected slide objects, with their n]}"
            + "".join(f' plus "{k}"' for k in parts) + ". Change only what a check names.")


RISES, FALLS = r"rises|climbs|gains|jumps|advances|edges up", r"falls|slips|drops|eases|declines|edges down"
MOVE = re.compile(rf"^((?:Spot |Brent |Crude )?(?:Gold|gold|Silver|silver|Crude|crude|Oil|oil|Copper|copper)) ({RISES}|{FALLS})(?= (?:as|after|on|while|before)\b|$)")


def price_headlines(plan, notes):
    """"Gold rises as the dollar rally cools" named nothing a reader can check while its own fact said "Spot gold rose 0.1% to
    $3,662.08": the level goes into the headline as the fact prints it, or nothing changes (E-263). → the slides changed"""
    keys, done = fact_index(notes), []
    for x in plan.get("slides") or []:
        head, fact = str(x.get("heading") or ""), fact_with_values(str(fact_text(notes, x["cite"]))) if x.get("cite") in keys else ""
        m = MOVE.match(head)
        if not m or re.search(r"\d", head) or len(head.split()) > 10:
            continue
        verb = r"(?:rose|climbed|gained|jumped|advanced)" if re.fullmatch(RISES, m[2]) else r"(?:fell|slipped|dropped|eased|declined)"
        got = re.search(rf"\b{re.escape(m[1].split()[-1])}\b[^.;,]{{0,30}}? {verb}(?: [\d.]+%)? to ([$₹]\d[\d,]*(?:\.\d+)?)", fact, re.I)
        if got:
            x["heading"] = f"{m[0]} to {got[1]}{head[m.end():]}"
            done.append(x["n"])
    return done


LONG_DEK = re.compile(r"slide (\d+): a dek sentence of \d+ words")
# the cover call writes the cover's headline and is held to this same rule there (creative_director.cover_headlines): the plan's only points it
COVER_NOTE = re.compile(r"slide 1: (?:a dek sentence of \d+ words|the headline names nothing a reader can check)")
JOINT = re.compile(r"(?:, (?:but|and|while|so)| while) (?=(?:the|a|an|their|its|his|her|they|it|[A-Z])\b)")


LEAD = re.compile(r"^(?:After|Before|By|On|In|At|With|During|Since) [^,\d]{3,40}, (?=\w)")
REASON = re.compile(r"(?<!such)(?<!much)(?<!many)(?<!same)(?<!known) (?:as|because|while|after) [^,.;\d]{12,}(?=[.]?$)")


def short_deks(plan, problems, again, slug=""):
    """a dek sentence past its 16 words loses its last side clause, or becomes two sentences where it joins two. Test 45's plan was refused
    after two Sol calls with a 19-word sentence as one of two problems (E-264). again(plan) → the problems; kept only when nothing new opens"""
    import grammar
    import slide_build
    for n in [int(m[1]) for m in map(LONG_DEK.match, problems) if m]:
        x = next((s for s in plan["slides"] if s.get("n") == n), None)
        was = str((x or {}).get("dek") or "")
        sents = re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", was)
        i = max(range(len(sents)), key=lambda k: len(sents[k].split()))
        one = slide_build.tight(sents[i])
        tries = [one, slide_build.without_tail(one)]
        for t in dict.fromkeys([one, slide_build.without_tail(one)]):           # "After the split, shareholders …" · "… as funds track an index" (E-267)
            if lead := LEAD.match(t):
                tries.append(t[lead.end()].upper() + t[lead.end() + 1:])
            if len(cut := REASON.sub("", t).split()) >= 6:
                tries.append(" ".join(cut))
        if post_budget.phase_on(short_sentences.SWITCH, slug):                  # nothing it says lost comes before a clause cut off (E-616)
            fit = short_sentences.fit_dek(sents[i], grammar.DEK_SENT_WORDS, x.get("heading") or "", short_sentences.printed(plan["slides"], (plan["slides"].index(x) + 1, "dek")),
                                          3 - len(sents))
            tries = [t for t in (fit,) if t] + tries
        for m in JOINT.finditer(one) if len(sents) == 1 else ():
            tries.append(one[:m.start()] + ". " + one[m.end()].upper() + one[m.end() + 1:])
        for t in tries:
            if t == sents[i]:
                continue
            x["dek"] = " ".join([*sents[:i], t, *sents[i + 1:]])
            now = again(plan)
            if len(now) < len(problems) and set(now) <= set(problems):
                problems = now
                break
            x["dek"] = was
    return plan, problems


def cover_dek(plan, problems, again):
    """the plan's cover line is only a pointer: the cover call writes the printed one, held to the same 16 words (creative_director.py). One
    word too many there was the lone fault that bought a second Sol call on midday-2026-12-24-v2 and premarket-2026-12-24-v2 (E-504). The line
    splits at its own turn, or slide 2's first sentence takes its place; again(plan) judges each one"""
    if not any(LONG_DEK.match(p) and p.startswith("slide 1:") for p in problems):
        return plan, problems
    cover = next((s for s in plan["slides"] if s.get("n") == 1), {})
    was, two = str(cover.get("dek") or ""), str(next((s for s in plan["slides"] if s.get("n") == 2), {}).get("dek") or "")
    turned = re.sub(r", (?:but|and|so) (\w)(?=\w* \w)", lambda m: ". " + m[1].upper(), was, count=1)
    for t in dict.fromkeys([turned, re.split(r"(?<=[.!?])\s+", two)[0]]):
        if not t.strip() or t == was:
            continue
        cover["dek"] = t
        now = again(plan)
        if len(now) < len(problems) and set(now) <= set(problems):
            print(f"· slide 1: its line was too long, a shorter one points the cover call: {t}")
            return plan, now
    cover["dek"] = was
    return plan, problems


LONG_END = re.compile(r"follow\.last .*: \d+ words \(≤ 24")
TO_SEE = re.compile(r"\bto (?:see|learn|know|understand|find out) (?=(?:how|what|where|which|who|why|when)\b)")
NEW_READERS = re.compile(r"^New (?=(?:[\w-]+ ){0,2}(?:readers|investors|buyers|applicants|traders)\b)")


def shorter_end(plan, problems, again):
    """the last slide a word over: "to see how earnings change" becomes "for how earnings change", then "New IPO readers" "IPO readers". One word
    sent two plans back to Sol (midday-2026-12-17-v3, midday-2026-12-26-v6)"""
    trial = json.loads(json.dumps(plan))
    end, follow = trial["slides"][-1], trial["follow"]
    for key, rx, by in (("last", TO_SEE, "for "), ("dek", NEW_READERS, "")):
        box = follow if key == "last" else end
        was = str(box.get(key) or "")
        if (line := rx.sub(by, was, count=1)) == was:
            continue
        line = line[:1].upper() + line[1:]
        if key == "last" and end.get("heading") == was:
            end["heading"] = line
        box[key] = line
        now = again(trial)
        if len(now) < len(problems) and set(now) <= set(problems):
            print(f"· the last slide was a word or two over: {follow['last']} {end.get('dek') or ''}")
            return trial, now
    return plan, problems


LEGAL_TWICE = re.compile(r"^'(.+?)' \d+× — the legal name once at most")


def legal_once(plan, problems, again):
    """"Rail Vikas Nigam Limited" four times: the first stays, "Limited" goes from the others. No word of the story changes (E-504)"""
    from carousel import LEGAL
    for full in [m[1] for m in map(LEGAL_TWICE.match, problems) if m]:
        brand, trial, seen = LEGAL.sub("", full).strip(), json.loads(json.dumps(plan)), [0]
        pat = re.compile(rf"\b({re.escape(brand)})\s+(?:Ltd\b\.?|Limited\b)", re.I)

        def once(m):
            seen[0] += 1
            return m[0] if seen[0] == 1 else m[1]

        def walk(v):
            return pat.sub(once, v) if isinstance(v, str) else [walk(x) for x in v] if isinstance(v, list) else \
                {k: walk(x) if k in ("heading", "dek", *BODY, "name", "value", "change", "text") else x for k, x in v.items()} if isinstance(v, dict) else v
        trial["slides"] = [walk(s) for s in trial["slides"]]
        if isinstance(trial.get("caption"), str):
            trial["caption"] = walk(trial["caption"])
        now = again(trial)
        shape = lambda ps: {re.sub(r"\d+", "#", p) for p in ps}  # noqa: E731  (a dek a word shorter is the same fault, not a new one)
        if len(now) < len(problems) and shape(now) <= shape(problems):
            print(f"· {full}: the legal name stands once, '{brand}' after that")
            plan, problems = trial, now
    return plan, problems


# faults of one line's wording under a right fact: the slide words call, which writes that slide next anyway, writes the line too
REWORD = ((re.compile(r"a dek sentence of \d+ words|dek \d+ sentences / \d+ words|the dek repeats its headline|name the affected group|"
                      r"the group goes inside the sentence|slide \d+: '[^']+' unexplained"), "dek"),
          (re.compile(r"the headline (?:names nothing a reader can check|gives the group)"), "heading"),
          (re.compile(r"[‘“](?P<said>[^’”]{12,})[’”] is a standalone definition"), ""))


BODY = ("rows", "items", "bullets", "copy")
NOTES = ("house style: ", "clarity: ")


def body_to_words(plan, problems, n, again, slug, say=print):
    """a fault that stands in a slide's body alone: the slide words call writes that body from the same fact under the same rules, so the body goes
    and the planner is not asked again. Kept only when it closes a fault and what shows instead is wording that call settles
    (E-367, Account 2) → (plan, problems)"""
    import codex_lean
    import post_budget
    if not codex_lean.on(slug) or not post_budget.phase_on("2_slide_build", slug):
        return plan, problems
    hard = lambda ps: [p for p in ps if not p.startswith(NOTES)]  # noqa: E731  (a taste note counts neither way)
    for k in sorted({int(m[1]) for p in hard(problems) if (m := re.match(r"slide (\d+): ", p)) and 1 < int(m[1]) < n}):
        trial = json.loads(json.dumps(plan))
        x = next((x for x in trial["slides"] if x.get("n") == k), {})
        if not x.get("cite") or not any([x.pop(f, None) for f in BODY]):
            continue
        now = [p for p in again(trial) if not re.match(rf"slide {k}: \w+ with \d+ items", p)]
        new = set(hard(now)) - set(problems)
        if len(hard(now)) - len(new) < len(hard(problems)) and all(any(pat.search(p) for pat, _ in REWORD) for p in new):
            say(f"· slide {k}: its body is left to the slide words call, no second plan call: {[p for p in problems if p not in now][0][:120]}")
            plan, problems = trial, now
    return plan, problems


TOLD_AGAIN = re.compile(r"slide (\d+): (?:(?:main fact )?F\d+ is already slide \d+'s\b|tells slide \d+'s story again while another waits)")


def own_facts(plan, problems, n, again, slug, notes):
    """one fact on two slides while another has none bought a second Sol call for 8 of 33 saved first plans (Account 2, E-515). The later slide
    takes the untold fact nearest to what it said, and the slide words call, which writes that slide next anyway, writes its headline and dek
    from it. Only when the planner has nothing else to settle → (plan, problems, {slide: {field: [why]}})"""
    import allocation
    import codex_lean
    import post_budget
    import slide_build
    same = (plan, problems, {})
    due = sorted({int(m[1]) for p in problems if (m := TOLD_AGAIN.match(p))})
    if not due or any(not 1 < k < n for k in due) or not codex_lean.on(slug) or not post_budget.phase_on("2_slide_build", slug):
        return same
    good = fact_status(notes)
    facts = {k: allocation._said(row) for k, row in fact_index(notes).items() if re.fullmatch(r"F(?!9\d)\d+", k) and good.get(k, "confirmed") == "confirmed"
             and not re.search(r"\|\s*(?:HOLD|DROPPED)\b[^|]*\|?\s*$", row)}
    who = {k: ([c.strip() for c in row.strip("| ").split("|")] + ["", "", ""])[2] for k, row in fact_index(notes).items()}
    trial, moved = json.loads(json.dumps(plan)), {}
    slides = {s.get("n"): s for s in trial["slides"]}
    for k in due:
        s = slides[k]
        told = {x.get("cite") for x in trial["slides"][1:-1] if x is not s}
        spare = [f for f in facts if f not in told | {s.get("cite")}]
        if edition_plan.asks(slug) is False:                                # a roundup: a story nobody tells yet comes first
            fresh = {f for story in allocation.stories(notes) if not told & set(story) for f in story}
            spare = [f for f in spare if f in fresh] or spare
        if not spare:
            return same
        said = allocation.topic(f"{s.get('heading')} {s.get('dek')}")
        s["cite"] = max(spare, key=lambda f: len(said & allocation.topic(facts[f])))
        moved[k] = {f: [f"{slide_build.RETOLD}“{s[f]}”"] for f in ("heading", "dek") if s.get(f)}
        for f in (*BODY, "picture", "who", "openLine"):     # they belong to the old fact; `kind` is the slide's own, and without it the plan was refused (E-550)
            s.pop(f, None)
        s.update({"block": "para"}, **({"who": who[s["cite"]]} if who[s["cite"]] else {}))
    cited = {x.get("cite") for x in trial["slides"]}
    trial["picks"] = [p for p in trial.get("picks") or [] if not isinstance(p, dict) or p.get("key") in cited]
    edition_plan.effect_stands(trial, moved)
    now = [p for p in again(trial) if TOLD_AGAIN.match(p) or not ((m := re.match(r"slide (\d+): ", p)) and int(m[1]) in moved)]      # its lines are written new
    now = [p for p in now if not ((m := re.match(r"slide (\d+): \w+ with 0 items", p)) and not any(slides[int(m[1])].get(f) for f in BODY))]     # left to that call
    hard = [p for p in now if not p.startswith(NOTES)]
    if hard and left_to_words(trial, hard, slug, n) is None:          # a new wording point is that call's as well as an old one (E-603)
        return same
    for k in moved:
        print(f"· slide {k}: takes {slides[k]['cite']}, a fact no slide told; the slide words call writes it, no second plan call")
    return trial, now, moved


EXPLAIN = re.compile(r"\bexplain .+ at first use")


def terms_to_words(plan, slug, n):
    """a trade word no line explains is found only once the plan is merged; it bought postmarket-2026-12-16-v2 a second Sol call (7,251 tokens).
    The slide words call writes that dek again instead (E-367, Account 2)"""
    import codex_lean
    import edition
    import post_budget
    if not codex_lean.on(slug) or not post_budget.phase_on("2_slide_build", slug) or not edition.applies(slug, {}):
        return
    for k, term in edition.unexplained(plan["slides"][:n - 1]):
        x = plan["slides"][k - 1]
        if k > 1 and x.get("dek") and x.get("cite"):
            x.setdefault("reword", {}).setdefault("dek", []).append(f"explain {term} at first use, in the sentence that uses it, or write it in plain words")
            print(f"· slide {k}: {term} is left to the slide words call to explain, no second plan call")


def left_to_words(plan, problems, slug, n):
    """the first plan's faults, when every one is wording the slide words call can put right → {slide: {field: [why]}}, else None. In 18 of 19
    saved builds the first plan bought a second Sol call, 7,400 to 9,700 tokens on 24 December, often for one dek (E-310). A wrong fact, story,
    picture plan or closing line is the planner's, and so are the cover's words"""
    import codex_lean
    import post_budget
    if not codex_lean.on(slug) or not post_budget.phase_on("2_slide_build", slug):
        return None
    out = {}
    for x in problems:
        if x.startswith(("clarity: ", "house style: ", "slide 1: ")) and (x[0] != "s" or COVER_NOTE.match(x)) or plan.get("deep") and edition_plan.left_to_words(plan, x):
            continue                                        # a taste note, or a rule on the body that call writes and is held to
        m = re.match(r"slide (\d+): ", x)
        k = int(m[1]) if m else 0
        s = next((y for y in plan["slides"] if y.get("n") == k), None)
        hit = next(((f, h) for pat, f in REWORD if (h := pat.search(x))), None)
        if not s or not 1 < k < n or not hit:
            return None
        field = hit[0] or next((f for f in ("dek", "heading") if hit[1]["said"].rstrip(".…") in str(s.get(f) or "").replace("*", "")), "")
        if not field or not s.get("cite"):
            return None
        out.setdefault(k, {}).setdefault(field, []).append(x[m.end():])
    return out


def still_open(slides, problems):
    """the preflight reads the merged plan again: what it says of a line the words call is about to write is no new fault"""
    import slide_build
    left = {k: s["reword"] for k, s in enumerate(slides, 1) if s.get("reword")}
    new = {k for k, r in left.items() if slide_build.retold(r)}             # written whole from another fact
    return [p for p in problems if not ((m := re.search(r"\bslide (\d+): ", p)) and (m[1] == "1" and COVER_NOTE.match(p[m.start():]) or int(m[1]) in new or int(m[1]) in left and (EXPLAIN.search(p) or any(pat.search(p) for pat, _ in REWORD))))]


PREVIOUS_CLOSE = re.compile(r"(?i)(\d%) (below|above) (?:its|the|their) previous close\b")


TAIL = re.compile(r"(?i)\s+(?:updates?|news|coverage|stories|explainers?)\.?$")


def local_repairs(plan, problems, n, notes, slug, skeleton):
    """fixes that need no model call (GPT: repair only the invalid fields): a pick no slide cites is dropped when ≥ 3 picks
    stay, a price move takes the level its own fact prints, and a cover headline over its words is said shorter ("0.1% below its previous
    close" → "0.1% lower"), or gives way to the plan's own hook (evening-2026-12-24-v4 stopped on one word, E-453). Every other word or figure goes back to the planner."""
    if any("names nothing a reader can check" in p for p in problems) and price_headlines(plan, notes):
        problems = validate(plan, n, notes, slug, skeleton)
    if any(re.match(r"slide 1: a headline of \d+ words", p) for p in problems):      # E-453
        trial = json.loads(json.dumps(plan))
        cover = next((s for s in trial.get("slides") or [] if s.get("n") == 1), {})
        shorter = PREVIOUS_CLOSE.sub(lambda m: f"{m[1]} {'lower' if m[2].lower() == 'below' else 'higher'}", str(cover.get("heading") or ""))
        for line in dict.fromkeys([shorter, str((plan.get("structure") or {}).get("HOOK") or "").strip()]):
            cover["heading"] = line
            now = validate(trial, n, notes, slug, skeleton) if line else problems
            if len(now) < len(problems) and set(now) <= set(problems):
                print(f"· slide 1: the headline was too long, a shorter one takes its place: {line}")
                plan, problems = trial, now
                break
    if any(map(LONG_DEK.match, problems)):
        plan, problems = short_deks(plan, problems, lambda p: validate(p, n, notes, slug, skeleton), slug)
    plan, problems = cover_dek(plan, problems, lambda p: validate(p, n, notes, slug, skeleton))
    plan, problems = legal_once(plan, problems, lambda p: validate(p, n, notes, slug, skeleton))
    if any("slide 3's follow line repeats the last slide's head" in p for p in problems):      # "… order updates" beside "… earnings updates" (E-464)
        trial = json.loads(json.dumps(plan))
        was = str(trial["follow"]["last"])
        trial["follow"]["last"] = TAIL.sub(".", was)
        if trial["slides"][-1].get("heading") == was:
            trial["slides"][-1]["heading"] = trial["follow"]["last"]
        now = validate(trial, n, notes, slug, skeleton) if trial["follow"]["last"] != was else problems
        if len(now) < len(problems) and set(now) <= set(problems):
            print(f"· the last slide's line no longer repeats slide 3's: {trial['follow']['last']}")
            plan, problems = trial, now
    if any(LONG_END.search(p) for p in problems):
        plan, problems = shorter_end(plan, problems, lambda p: validate(p, n, notes, slug, skeleton))
    unused = [m[1] for p in problems for m in [re.match(r"picks: (.+) picked but on no slide", p)] if m]
    if unused and len(problems) == 1:
        drop = {k.strip() for k in unused[0].split(",")}
        kept = [p for p in plan.get("picks") or [] if not (isinstance(p, dict) and p.get("key") in drop)]
        if len(kept) >= 3:
            plan = {**plan, "picks": kept}
            return plan, validate(plan, n, notes, slug, skeleton)
    return plan, problems


def patch_plan(previous, part):
    """a repair's parts merged onto the kept plan: slides replaced by n, named top-level parts replaced"""
    plan = json.loads(json.dumps(previous))
    by_n = {s.get("n"): s for s in part.get("slides") or [] if isinstance(s, dict)}
    plan["slides"] = [by_n.get(s.get("n"), s) for s in plan.get("slides") or []]
    for k in ("structure", "follow", "picks", "caption", "deep"):
        if k in part:
            plan[k] = part[k]
    return plan


def parse(text):
    from fig_meaning import ranges, rupees
    text = ranges(rupees(text))              # a fact's "15-20%" is stored as "15% to 20%": the plan's own "15-20%" was refused (E-220 left it out)
    if "{" not in text:
        raise ValueError("no JSON in the reply")
    try:
        return json.loads(text[text.index("{"): text.rindex("}") + 1])
    except ValueError:
        from json_mend import mend
        got = mend(text)                     # brace slips only (C4); otherwise the repair call as before
        if isinstance(got, dict):
            return got
        raise


NOT_VERIFIED = re.compile(r"(?i)\b(?:drop(?:ped)?|one source|single[- ]source|unverified|not verified|missing|not found|do not)\b"
                          r"|(?i:sources?:?\s*[\w .-]{1,25}? only\b)")
HEADER_CELLS = {"key", "id", "#", "figure", "fact", "item", "metric", "field", "source", "value", "name"}
CODE = r"[A-Z]{1,3}\d{1,3}"             # F07, R12, FX3: the list-item fact codes desks write ("- F01 Nifty 50: …")


def numbered(notes):
    """a numbered fact table ("| 1 | Floor price ₹148 | …") gets citable IDs: R1, R2 … (a bare 1 is not an ID a reader can check)"""
    return re.sub(r"^\|\s*(\d{1,3})\s*\|", r"| R\1 |", notes or "", flags=re.M)


MARKET_DROP = re.compile(r"(?i)\bdrop(?:ped|s)?\s+(?:by\s+|of\s+|as much as\s+)?(?:about\s+|nearly\s+|~)?[+−-]?[₹$]?\d")


def status_text(line):
    """the part of a notes line that can mark a fact unusable: in a fact table the key, sources and status cells, never the
    fact or who column; elsewhere the line with market verbs taken out. Test 14 (2026-12-22): F07's fact "an ETF of chip
    stocks dropped 3.9%" read as a DROPPED mark, so the night's lead story lost its only fact and the plan cited a source link."""
    cells = line.split("|")
    if line.lstrip().startswith("|") and len(cells) >= 7:
        return " | ".join([cells[1]] + cells[4:])
    return MARKET_DROP.sub(" ", line)


def fact_index(notes):
    """the verified facts a slide may cite → {ID: its notes line(s)}. The ways desks write notes (Batch B, 2026-12-19):
    backticked keys (`n50cl`), an ID in a table's first column (F07, revQ2FY27), numbered rows (R1 after numbered()) and
    list items led by a code ("- F01 Nifty 50: …"; a later line led by the same code adds to it). Sections, rows and lines
    marked single-source, dropped, unverified or missing are never citable, and a sentence that drops a code ("Honasa (F08)
    DROPPED") takes it out wherever it was defined."""
    idx, skip, dropped = {}, False, set()
    for line in numbered(notes).splitlines():
        if line.startswith("#"):
            skip = bool(NOT_VERIFIED.search(line))
            continue
        probe = status_text(line)
        for sentence in re.split(r"(?<=[.;])\s+", probe):
            if re.search(r"(?i)\bdrop(?:ped)?\b", sentence):
                dropped |= codes_in(sentence)
        if skip or NOT_VERIFIED.search(probe):
            continue
        for k in re.findall(r"`([A-Za-z][\w-]{1,30})`", line):
            idx.setdefault(k, line)
        m = re.match(r"^\|\s*\**`?([A-Za-z][\w.-]{0,30})`?\**\s*\|", line)
        if m and m[1].lower() not in HEADER_CELLS:
            idx.setdefault(m[1], line)
        m = re.match(r"^\s*[-*]\s+\**(" + CODE + r")\b", line)
        if m and re.match(r"^\s*[-*]\s+\**" + CODE + r"\**\s*[—–:-]?\s*<?https?://\S+>?\s*$", line):
            m = None             # "- S12 — https://…" is a source link, not a fact (test 14: the plan cited S12, slides refused it)
        if m:
            idx[m[1]] = (idx[m[1]] + " " + line) if m[1] in idx else line
    return {k: v for k, v in idx.items() if k not in dropped}


SUPERSEDED = re.compile(r"(?i)(?<!FII/DII )(?<!DII )\bprovisional\b(?! data| figures? (?:from|by|of) NSE| FII| flows)|no longer match|"
                        r"supersed\w*|were intraday|do not ship as clos\w*")      # NSE's "FII/DII provisional" data is a figure


PACK_ROW = re.compile(r"^\|\s*F\d+\s*\|.*\|\s*OK\s*\|\s*$")


def verdict_lines(notes):
    """the note lines whose own words may lower a fact's status. The rows of our one-call fact pack are not among them: code checked each and
    wrote OK beside it, so "provisional" there is the news. The European Commission's "provisional application around summer 2027" was read
    as an unsure figure, and the one date of midday-2026-12-26-v9 could not be printed (E-577)"""
    lines = numbered(notes).splitlines()
    return [x for x in lines if not PACK_ROW.match(x)] if "one-call fact pack" in notes else lines


def codes_in(sentence):
    """the codes a sentence names, ranges spelled out ("F01–F04" → F01 F02 F03 F04)"""
    out = set(re.findall(r"\b(" + CODE + r")\b", sentence))
    for a, b in re.findall(r"\b([A-Z]{1,3}\d{1,3})\s*[–-]\s*([A-Z]{1,3}\d{1,3})\b", sentence):
        pa, pb = re.match(r"([A-Z]+)(\d+)", a), re.match(r"([A-Z]+)(\d+)", b)
        if pa[1] == pb[1] and int(pb[2]) - int(pa[2]) < 30:
            out |= {f"{pa[1]}{i:0{len(pa[2])}d}" for i in range(int(pa[2]), int(pb[2]) + 1)}
    return out


def provisional(notes):
    """facts the notes call provisional or superseded ("the 25,662.55 … values above were intraday pulls and no longer match"):
    still citable for what happened, never for a printed figure (B3, 2026-12-19: a superseded close passed the number check)"""
    out = set()
    for line in verdict_lines(notes):                  # a whole note line: "F01–F04 …: now read …; the values above … no longer match"
        if SUPERSEDED.search(line):
            out |= codes_in(line)
    return out


INDEX_NAME = re.compile(r"\b(Nifty(?: Midcap| Smallcap| Next)?|Midcap|Smallcap|Sensex|S&P|FTSE|Nikkei|BSE|MSCI \w+)\s+\d{2,3}\b(?![,.]\d)")        # "Nifty 50", never the 83 of "Sensex 83,165.62" (E-261)
DISPUTED = re.compile(r"(?i)\bdisagree\w*|\bconflict\w*|discrepan\w*|\bdisputed\b")


def fact_status(notes):
    """GPT review 2026-12-19 (B3): every fact carries a status — confirmed, provisional, superseded or disputed. Only a confirmed
    fact lends a figure to the page; the others may say what happened, never print its numbers."""
    status = {k: "confirmed" for k in fact_index(notes)}
    for line in verdict_lines(notes):
        codes = codes_in(line) | set(re.findall(r"`([A-Za-z][\w-]{1,30})`", line))
        if SUPERSEDED.search(line):
            tag = "superseded" if re.search(r"(?i)no longer match|supersed|were intraday", line) else "provisional"
        elif DISPUTED.search(line):
            tag = "disputed"
        else:
            continue
        for k in codes & set(status):
            if status[k] == "confirmed" or tag == "superseded":
                status[k] = tag
    return status


CLOSE_CLAIM = re.compile(r"(?i)\b(?:closed|closes|ended|settled|finished)\b(?:\s+\w+){0,4}?\s+(?:at|on|near)?\s*[₹$]?\d|closing (?:price|level|figure) (?:of|at|was)")
INTRADAY = re.compile(r"(?i)\bintraday\b|early trade|in trade\b|touched|\d{1,2}:\d{2} IST|\blive\b|latest|at the open")
PENDING = re.compile(r"(?i)\bnot (?:yet )?(?:signed|in force|taken effect|effective|approved|applied)|\bunsigned\b|\bawait\w*|"
                     r"\bpending\b|until both|no (?:\w+ ){0,4}has taken effect|still (?:waits?|needs?|lacks?)")
IN_EFFECT = re.compile(r"(?i)\b(?:are|is) (?:now )?exempt(?:ed)?\b|\btook effect\b|\bhas taken effect\b|\bis (?:now )?in force\b|"
                       r"\bnow (?:pay|pays|cost|costs) less\b|\bare now cheaper\b|\b(?:has|have) cut\b|\bskip the\b|\bavoid the\b")
NEGATED = re.compile(r"(?i)\b(?:no|none|not|never|nothing|yet)\b")
HEDGE = re.compile(r"(?i)\b(?:once|will|could|may|might|would|after|when|if|until|plan(?:ned|s)?|proposed|expected|set to|due to)\b")


def sentences_of(slide):
    return [x for _, t in segments(slide) for x in re.split(r"(?<=[.!?;])(?!(?<!;)\s+[a-z])\s+", t) if x.strip()]


def contradictions(plan, notes):
    """statements that fight across a post (GPT review 2026-12-19): one slide says a pact is pending while another says its
    benefit is in force; a slide calls an intraday figure the close. The sentence is named, the fix is the planner's."""
    out = []
    slides = [s for s in plan.get("slides") or [] if isinstance(s, dict)]
    pending = [s["n"] for s in slides if any(PENDING.search(x) for x in sentences_of(s))]
    for s in slides:
        for x in sentences_of(s):
            if pending and IN_EFFECT.search(x) and not HEDGE.search(x) and not PENDING.search(x) and not NEGATED.search(x):
                out.append(f"slide {s['n']}: \"{x[:90]}\" says it is in effect while slide {pending[0]} says it is pending — "
                           "write what applies now and what waits (once / will)")
        cite = s.get("cite")
        fact = fact_text(notes, cite) if isinstance(cite, str) and cite else ""
        if fact and INTRADAY.search(fact) and not re.search(r"(?i)\bclos(?:e|ed|ing)\b", fact):
            for x in sentences_of(s):
                if CLOSE_CLAIM.search(x) and not INTRADAY.search(x):
                    out.append(f"slide {s['n']}: \"{x[:90]}\" calls it a close, fact `{cite}` is intraday — say intraday or drop it")
    return out


SPELLED = re.compile(r"(?i)\b(?:a|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|"
                     r"sixty|seventy|eighty|ninety)[\s-]+(?:hundred|thousand|lakh|crore|million|billion|trillion)\b")


def keys_of(notes):
    """the verified fact IDs — a cite must be one of them exactly"""
    return set(fact_index(notes))


def fact_text(notes, key):
    return fact_index(notes).get(key, "")


def printed(slide):
    import grammar
    keys = ("heading", "dek", "rows", "items", "bullets", "copy")
    return " ".join(grammar.words_of([slide.get(k) for k in keys])) + " " + " ".join(
        str(slide.get(k) or "") for k in ("heading", "dek"))


def nums(text):
    """the numbers a text states, sign-free (the notes write "+0.27%", a slide says "rose 0.27%")"""
    import edition
    return {y for x in edition.NUMBER.findall(text or "") for y in (x.lstrip("+−-"), edition.same_number(x.lstrip("+−-")))}


APPROX = r"(?:~|≈|about|approximately|approx\.?|around|roughly|nearly|almost|some|over|close to)"
DOWN = r"(?:down|fell|fall(?:s|en)?|lost|lower|declin\w*|dropp?\w*|slid\w*|slump\w*|shed|sank|tumbl\w*|plung\w*)"
UP = r"(?:up|rose|ris(?:es|en)|gain\w*|higher|jump\w*|climb\w*|added|surg\w*|rall\w*|advanc\w*)"


def fact_with_values(line):
    """the notes line plus its numbers as a slide may type them: sign-free ("+0.27%" in the notes, "rose 0.27%" on a slide),
    each signed figure as the notes sign it, and a negative in either minus glyph ("−33%" / "-33%"). A sign comes only from
    the fact: its own sign, or its own direction word next to a % figure ("down ~33%" → −33%, "33% lower" → −33%). A sign is
    never added against the fact or flipped (O11; GPT review 2026-12-19: every relaxed rule has an opposing test)."""
    import edition
    vals = nums(line) | nums(fig_meaning.ranges(line))         # "₹404-425" holds ₹425 too (E-361)
    for x in edition.NUMBER.findall(line or ""):
        if x[:1] in "+−-":
            vals.add(x)
        if x[:1] in "−-":
            vals |= {"-" + x[1:], "−" + x[1:]}
    # "declined 349.60 points, or 1.40%": the % shares the verb of the points before it (F12 of premarket-2026-12-23-v9, E-171)
    num = APPROX + r"?\s*(?:by\s+)?(?:\d[\d,]*(?:\.\d+)?\s+points?,?\s+or\s+)?(\d[\d,]*(?:\.\d+)?%)"
    for words, sign in ((DOWN, "-"), (UP, "+")):
        for m in re.finditer(r"(?i)\b" + words + r"\s+" + num, line or ""):
            vals |= {"-" + m[1], "−" + m[1]} if sign == "-" else {"+" + m[1]}
        for m in re.finditer(r"(?i)(\d[\d,]*(?:\.\d+)?%)\s+" + words + r"\b", line or ""):
            vals |= {"-" + m[1], "−" + m[1]} if sign == "-" else {"+" + m[1]}
    return line + (" · values " + " ".join(sorted(vals)) if vals else "")


STOP = set("the a an and or of in on at to for from with by vs than its it is was were has had have this that their our your "
           "at about approximately approx around roughly nearly almost some over close".split())
LABEL_SKIP = re.compile(r"(?i)^(?:" + DOWN + "|" + UP + r"|closed|ended|traded|stood|hit|now|just|only|still|more|less|at)$")


def segments(slide):
    """each printed text of a slide on its own (a row reads "name value note"), so a label never runs across two texts"""
    out = [("prose", str(slide.get(k) or "")) for k in ("heading", "dek", "title")]
    for k in ("copy", "items", "bullets"):
        v = slide.get(k)
        out += [("prose", str(x)) for x in (v if isinstance(v, list) else [v] if v else [])]
    for r in slide.get("rows") or []:
        if isinstance(r, dict):
            out.append(("row", " ".join(str(r.get(k) or "") for k in ("name", "value", "note"))))
    return [(kind, t) for kind, t in out if t.strip()]


def label_before(text, start):
    """the word a printed figure belongs to: the last content word in the three words before it ("Profit −33%" → profit),
    never across another figure ("Nifty rose 0.27% to 25,966": 25,966 has no label of its own)"""
    import edition
    before = text[max(0, start - 40):start]
    prev = list(edition.NUMBER.finditer(before))
    before = before[prev[-1].end():] if prev else before
    for w in reversed(re.findall(r"[A-Za-z][A-Za-z&.'-]+", before)[-3:]):
        if w.lower() not in STOP and not LABEL_SKIP.match(w) and len(w) >= 3:
            return w.lower().strip(".'")
    return None


UNIT = {"paise", "paisa", "rupees", "points", "bps", "percent", "cent", "crore", "lakh", "million", "billion", "trillion"}   # a measure owns no figure

TIGHT = r"\s+(?:(?:[a-z]+)\s+){0,2}?(?:by\s+|at\s+|to\s+)?" + APPROX.replace("(?:", "(?:", 1) + r"?\s*([+−-]?₹?\d[\d,]*(?:\.\d+)?%?)"


DAY = re.compile(r"(?i)\b\d{1,2}(?:st|nd|rd|th)?(?=\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b)")
DATES = re.compile(r"\b\d{1,2}(?:st|nd|rd|th)?\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b(?:\s+\d{4})?")


def same_label(a, b):
    return a == b or a.rstrip("s") == b.rstrip("s")


def bound(low, lab):
    """the figures the fact ties to a label: the label, at most two words (a verb: "rose", "fell by"), then the figure"""
    # "the previous record of ₹1.76 lakh crore" is not this year's record: "a record ₹1.93" was refused for it (midday-2026-12-26-v6)
    old = lab.rstrip("s") in ("record", "high", "low", "peak")
    return [m[1].lstrip("+−-") for m in re.finditer(r"\b" + re.escape(lab.rstrip("s")) + r"s?" + TIGHT, low)
            if not (old and (re.search(r"\b(?:previous|earlier|prior|last|old) $", low[:m.start()]) or re.search(r"\byears?\b", m[0])))]


def bound_elsewhere(low, lab, bare):
    """another label the fact ties this figure to ("revenue fell 33%" when the slide says "profit −33%")"""
    for m in re.finditer(r"\b([a-z][a-z&'-]{2,})" + TIGHT, low):
        if re.search(r"\bplus\b", m[0]):                   # "0.2% of GDP plus 0.3% from arrears": what follows owns it (midday-2026-12-19-v3)
            continue
        if not same_label(m[1], lab) and m[1] not in STOP | UNIT and not LABEL_SKIP.match(m[1]) and m[2].lstrip("+−-") == bare:
            return m[1]
    return None


def figure_problems(k, slide, fact, key):
    """what the number check alone misses (GPT review 2026-12-19, D): a sign the fact never gives ("down ~33%" printed +33%,
    "rose 33%" printed −33%), a figure moved to another label ("revenue fell 33%, profit rose 10%" printed "Profit −33%"),
    and an approximation dropped in prose ("down ~33%" printed "fell 33%"). Units are the number check's: "33 basis points"
    never matches "33%"."""
    import edition
    vals = set(fact_with_values(fact).split(" · values ")[-1].split()) if " · values " in fact_with_values(fact) else set()
    low = DATES.sub(" date ", fact.lower())          # "18 Dec" is a date, never a figure a label owns
    low = re.sub(r"\b\d+-(week|day|month|year)\b", r"\1", low)          # nor is the 52 of "touched a 52-week high of ₹4,160.25" (E-603)
    out = []
    for kind, text in segments(slide):
        text = DAY.sub(lambda m: " " * len(m[0]), text)              # "On 18 December" beside "gains of over 18%" is no figure without its "over" (E-464)
        for m in edition.NUMBER.finditer(text):
            tok = m.group()
            bare = tok.lstrip("+−-")
            if bare not in vals:
                continue                      # the number check names a figure the fact lacks
            if tok[:1] in "+−-" and tok not in vals:
                out.append(f"slide {k}: \"{tok}\" carries a sign fact `{key}` does not give — print it as the fact signs it")
            lab = label_before(text, m.start())
            if lab and lab.rstrip("s") in low:
                owned, elsewhere = bound(low, lab), bound_elsewhere(low, lab, bare)
                # "trading 47% above their IPO price of ₹1,785" → "It sold shares at ₹1,785": a rate and a price never swap owners (E-175)
                if owned and bare not in owned and elsewhere and any(("%" in o) == ("%" in bare) for o in owned):
                    out.append(f"slide {k}: \"{lab} {tok}\" — fact `{key}` gives {lab} {owned[0]} and {bare} to "
                               f"{elsewhere}; a figure keeps its owner")
            if kind == "prose" and re.search(r"(?i)" + APPROX + r"\s*(?:by\s+)?[+−-]?" + re.escape(bare) + r"(?![\d%])", fact) \
                    and not re.search(r"(?i)" + APPROX + r"\s*(?:by\s+)?$", text[:m.start()].rstrip("+−- ")):
                out.append(f"slide {k}: fact `{key}` gives about {bare} — keep the approximation (~ or about) in the words")
    return list(dict.fromkeys(out))


# "tell the same story" is hard again (test 18, 2026-12-22: the soft pass let slides 4 and 6 both tell the Vedanta buyback, and
# the Sonnet review then failed the post after every picture was bought)
HELPERS = set("could would should will from with into over after before while that this than then have been were they their".split())
# an unexplained trade word on a slide the words call still writes: that call is told and explains it in the body. Paid midday test of
# 2026-12-24 stopped at the plan on one such line (E-190)
SOFT = re.compile(r"the dek repeats its headline|^house style: |^clarity: |^slide [2-7]: '[^']+' unexplained")


WEEK = re.compile(r"(?i)\bweek (?:of|starting|beginning|from)(?: on)?(?: (?:mon|tues|wednes|thurs|fri|satur|sun)day,?)? (\d{1,2}(?:st|nd|rd|th)? [a-z]+(?: \d{4})?|[a-z]+ \d{1,2}(?:, \d{4})?)(?!\w)")


def own_week(slug, text):
    """the dates of "the week starting 21 December" when that is the post's own week: a closing line has to say when, its fact says "this
    week", and two plans of four bought a second Sol call for it (E-362). Any other date stays its fact's"""
    day = (edition_clock.saved(slug) or edition_clock.build(slug) or {}).get("publication_date") if slug else ""
    if not day:
        return []
    day, out = date.fromisoformat(day), []
    monday = day - timedelta(days=day.weekday())
    for m in WEEK.finditer(str(text or "").replace("*", "")):
        said = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b|,", "", m[1])
        for f in ("%d %B %Y", "%d %b %Y", "%B %d %Y", "%b %d %Y"):
            try:
                when = datetime.strptime(said if re.search(r"\d{4}", said) else f"{said} {day.year}", f).date()
            except ValueError:
                continue
            if when in (monday, day, monday + timedelta(days=7)):          # a Sunday's post looks at the week that starts tomorrow
                out.append(m[1])
            break
    return out


def own_year(slug, text, fact):
    """"this calendar year" in the fact and "2026" on the slide of a post of 2026: the same year (midday-2026-12-26-v6, E-550)"""
    if not slug or not re.search(r"(?i)\bthis (?:calendar )?year\b", str(fact or "")):
        return []
    year = str((edition_clock.saved(slug) or edition_clock.build(slug) or {}).get("publication_date") or "")[:4]
    return [year] if year and re.search(rf"(?<![\d,.₹-]){year}(?![\d%]|[,.-]\d)", str(text or "")) else []


def validate(plan, n, notes, slug="", skeleton=None):
    """the plan's problems, each tagged with where it is ("slide 4: …", "structure: …", "follow: …", "picks: …") so a repair asks
    for those fields only. Content checks the engine can make without a render: exact fact IDs, every printed number in its
    cited fact, mandatory roles of the edition, picks used, picture plans complete."""
    import edition
    import share_words
    out = []
    slides = plan.get("slides")
    if not isinstance(slides, list) or [s.get("n") for s in slides if isinstance(s, dict)] != list(range(1, n + 1)):
        return [f"slides: must be exactly n = 1..{n}, in order"]
    keys = keys_of(notes)
    status = fact_status(notes)
    edition.group_told_once(slug, slides)
    for s in slides:
        k = s["n"]
        if s.get("component") not in COMPONENTS:
            out.append(f"slide {k}: component must be one of {', '.join(COMPONENTS)}")
        if k < n and not (isinstance(s.get("picture"), dict) and s["picture"].get("subject") and s["picture"].get("kind")):
            out.append(f"slide {k}: picture plan needs subject and kind")
        elif 1 < k < n:                                  # the audit's "Picture plan" rule, before any render (grammar.py §5)
            import grammar
            slot = "signature-follow" if k == 3 else s.get("slot")
            pp = grammar.picture_problem({**s, "slot": slot})
            if pp:
                out.append(f"slide {k}: {pp}")
        if k == 1 or k == n:
            continue
        cite = s.get("cite")
        if cite not in keys:
            out.append(f"slide {k}: cite '{cite}' is not a verified fact ID (one of the backticked keys in notes.md)")
            continue
        if not s.get("block") and post_budget.phase_on("2_slide_build", slug):       # the slide words call writes this body anyway (E-364)
            s["block"] = "rows" if s.get("rows") else "bullets" if s.get("items") or s.get("bullets") else "para"
        if s.get("block") not in BLOCKS:
            out.append(f"slide {k}: block must be one of {', '.join(BLOCKS)}")
        elif s["block"] in ("numbered", "bullets") and k <= n - 2:      # grammar.py "Body block" (test 7: bullets with 2 items)
            m = len(s.get("items") or s.get("bullets") or [])
            if not 3 <= m <= 5:
                out.append(f"slide {k}: {s['block']} with {m} items — 3-5 items on a story slide")
        if not str(s.get("who") or "").strip():
            out.append(f"slide {k}: who (the affected group) is missing")
        for f in ("heading", "dek"):
            if not str(s.get(f) or "").strip():
                out.append(f"slide {k}: {f} is missing")
        if sums := share_words.sums(slug, printed(s)):                     # two shares of one month added up by code (switch 38, E-712)
            s["worked"] = sorted({*(s.get("worked") or []), *sums})
        if dates := own_week(slug, printed(s)) + own_year(slug, printed(s), fact_text(notes, cite)):                    # code vouches for the post's own week, on the slide and in every later check
            s["worked"] = sorted({*(s.get("worked") or []), *dates})
        if SPELLED.search(printed(s)):
            out.append(f"slide {k}: write figures as digits (\"{SPELLED.search(printed(s))[0]}\"), so they can be checked")
        shown = edition.in_rupees(fig_meaning.ranges(printed(s)))                     # code writes a fact's "15-20%" as "15% to 20%"; the plan's is read alike (E-322)
        figs = nums(INDEX_NAME.sub(r"\1", shown))           # "Nifty 50" names an index, it is no figure
        st = status.get(cite, "confirmed")
        if st != "confirmed" and figs:
            out.append(f"slide {k}: fact `{cite}` is {st} in the notes — say what happened, print none of its figures "
                       f"({', '.join(sorted(figs))})")
        extra = nums(shown) - nums(edition.in_rupees(fig_meaning.ranges(fact_text(notes, cite)))) - nums(" ".join(s.get("worked") or []))      # claims.set_right() worked it out
        if extra:                                                                    # "₹3,225.70" is the fact's "₹3225.70" (E-603)
            bare = lambda x: re.sub(r"(?<=\d),(?=\d)", "", x)  # noqa: E731
            held = {bare(x) for x in nums(edition.in_rupees(fig_meaning.ranges(fact_text(notes, cite))))}
            extra = {x for x in extra if bare(x) not in held}
        if extra:
            out.append(f"slide {k}: numbers not in fact `{cite}`: {sorted(extra)} — print only numbers that fact holds")
        else:                       # the engine's own copy checks, exactly as the audit runs them (who, dek length, headline, advice)
            out += [x for x in edition.copy_errors(k, {**s, "fact": fact_with_values(fact_text(notes, cite))}) if "numbers outside" not in x]
            out += figure_problems(k, s, fact_text(notes, cite), cite)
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
    if slug.startswith(("premarket-", "postmarket-")):   # a roundup goes wide: premarket-2026-12-22 test 6 spent 4 of 7 slides
        seen = {}                                          # on one company (F04 twice, F06 twice); the closing may look back
        for x in slides[1:n - 2]:
            if x.get("cite"):
                seen.setdefault(x["cite"], []).append(x["n"])
        for cite, ks in seen.items():
            if len(ks) > 1:
                out.append(f"roundup: fact `{cite}` is cited on slides {', '.join(map(str, ks))} — one story slide per fact; "
                           "pick another verified fact for the others")
        # one story per slide: two facts from the same source article are the same story (test 7: Capri Global's placement and
        # its gold-loan book, both S04, on two slides). Only when the notes hold enough different stories to fill the slides.
        src = lambda c: tuple(sorted(set(re.findall(r"\bS\d{1,3}\b", fact_text(notes, c) or ""))))
        stories, by = {src(k) for k in keys if src(k)}, {}
        for x in slides[1:n - 2]:
            if x.get("cite") and src(x["cite"]):
                by.setdefault(src(x["cite"]), []).append(x["n"])
        if len(stories) >= len(slides[1:n - 2]) and not early_checks.on(slug):      # allocation.check knows a market wrap holds two
            for so, ks in by.items():
                if len(ks) > 1:
                    out.append(f"roundup: slides {', '.join(map(str, ks))} tell the same story (source {', '.join(so)}) — one "
                               "story slide per story; cite a fact from another story")
    try:                                             # the slide's word cap, counted as slide_build counts it (test 11 run 2:
        import carousel as _c                        # 3 bullets + a long dek = 40 and 51 words; the words call could not
        import slide_build as _sb                    # shorten them in 3 rounds and the controller stopped)
        for x in slides[1:n - 1]:
            y = {**x, "bullets": x.get("bullets") or x.get("items")} if x.get("block") == "bullets" else x
            # the slot merge() and slide_fields give slides 2 and 3: without it the plan was held to 38 words where the render
            # allows 50, and two of the last three plans paid a correction for it (E-171)
            y = {**y, "slot": y.get("slot") or {2: "data", 3: "signature-follow"}.get(x["n"])}
            total, cap = _sb.visible_words(y), _c.slide_word_limit(y)
            if x["n"] == 2 and slug.startswith("premarket-"):     # merge adds the GIFT Nifty line to slide 2 (test 13: 54 of 50)
                import gift_nifty
                r = gift_nifty.reading(slug)
                if r:
                    total += _c.words(gift_nifty.whose_close(gift_nifty.slide_line(r)))
            if total > cap:
                out.append(f"slide {x['n']}: {total} words on the slide (≤ {cap}) — shorten the dek or the items")
    except ImportError:
        pass
    for x in slides[:n - 1]:                         # a dek that only says its headline again (test 10, slide 3: "Global gold
        hw = {w for w in re.findall(r"[a-z]{4,}", str(x.get("heading") or "").lower())}      # trades near recent lows")
        dw = set(re.findall(r"[a-z]{4,}", str(x.get("dek") or "").lower()))
        said = {w for w in hw if w not in HELPERS}
        # the story's own names and its readers have to stand in both lines ("Vedanta Aluminium shareholders", rule `who`): no echo (E-263)
        hw -= {w.lower() for w in re.findall(r"\b[A-Z][A-Za-z]{3,}", str(x.get("heading") or ""))} | set(re.findall(r"[a-z]{4,}", str(x.get("who") or "").lower()))
        hw -= HELPERS                                # "could" in both lines is grammar, not an echo (premarket-2026-12-23-v9, E-171)
        if min(len(hw & dw) / max(len(hw), 1), len(said & dw) / max(len(said), 1)) >= 0.6 and len(hw) >= 3:
            out.append(f"slide {x['n']}: the dek repeats its headline ({', '.join(sorted(hw & dw))}) — say what it means for "
                       "the reader instead")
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
    try:                         # the audit's "Writing: named" rule on every headline, before any render (test 6: the cover's
        from editorial import definition_issues, glossary_terms, headline_issues, jargon_issues, referent_issues   # "Gold slips abroad, rupee matters at home" named nothing)
        import grammar               # line by line, as the render reads it: joined, a bullet's first word passed for a name (E-137)
        lines = [w for x in slides for w in grammar.words_of([x.get(k) for k in ("heading", "dek", "rows", "items", "bullets", "copy")])]
        lines += [fact_with_values(fact_text(notes, x["cite"])) for x in slides if x.get("cite") in keys]      # as the audit reads slide["fact"]
        out += headline_issues([(x["n"], x.get("heading", "")) for x in slides if x["n"] < n], lines)
        # the plan's heading and dek are locked, so a pointless "It …" or a glued definition in them is caught here (E-169)
        printed_lines = [(x["n"], [x[k] for k in ("heading", "dek") if isinstance(x.get(k), str) and x[k].strip()]) for x in slides if x["n"] < n]
        out += [f"slide {k}: {why}" for k, xs in printed_lines for x in xs for why in edition_clock.wording(slug, x)]
        out += referent_issues(printed_lines) + definition_issues(printed_lines, glossary_terms())
        ending = [(n, str(x)) for x in (slides[-1].get("dek"), (plan.get("follow") or {}).get("last")) if x]      # the last slide prints them
        out += jargon_issues([(k, x) for k, xs in printed_lines for x in xs] + ending)
    except ImportError:
        pass
    out += contradictions(plan, notes)
    import claims
    table = {k: {"id": k, "text": claims.bare(v)} for k, v in fact_index(notes).items()}
    for x in slides[:-1]:
        found = claims.slide(x, [table[x["cite"]]] if isinstance(x.get("cite"), str) and x["cite"] in table else [], table)
        out += [f"slide {x['n']}: {p}" for p in found if not any(p[-40:] in o for o in out)]
    if copy_rules_on(slug):
        out += told_twice(plan)
    if clear_copy.on(slug):
        out += clear_copy.plan_problems(plan, slug)
    if event_words.on(slug):                                   # steers a repair the plan needs anyway, never buys a call
        out += [f"clarity: slide {i}: {p}" for i, ps in event_words.read(plan.get("slides") or [], slug, fact_index(notes)).items() for p in ps]
    if early_checks.on(slug):
        import allocation
        out += allocation.check(plan, notes, slug) if early_checks.roundup(slug) else []
    f = plan.get("follow") or {}
    if not (f.get("slide3") and f.get("last")):
        out.append("follow: both lines (slide3, last) are required")
    elif "Follow The Rupee Magazine" not in f["slide3"]:
        out.append("follow: slide3 starts with \"Follow The Rupee Magazine\"")
    elif len(f["slide3"].split()) > 12:                  # carousel.py "Words per slide": a line is a headline, ≤ 12 words
        out.append(f"follow: slide3 is {len(f['slide3'].split())} words — 12 at most")
    if f.get("last") and slides:
        out += last_slide(slug, plan)
    if n >= 3 and not nums(printed(slides[1])):          # "Carousel framework": slide 2 is the dense payoff (data/proof)
        out.append("slide 2: the dense payoff — print its fact's key figure (slide 2 is the data slide)")
    return edition_plan.check(slug, plan, out)


def last_slide(slug, plan):
    """gate "Follow slide" on the plan's own words. It used to be read first at the render, after every picture was bought, and
    nothing told the planner what the slide needs (offline rehearsal of a brand-new midday post, 2026-12-23)"""
    import carousel
    end = plan["slides"][-1]
    told = [{"type": "statement", **{k: s.get(k) for k in ("heading", "dek", "copy", "items", "rows", "who") if s.get(k)}} for s in plan["slides"][:-1]]
    if len(told) > 2:                                    # the slide-3 line is held against the same history
        told[2]["copy"] = [*(told[2].get("copy") or []), plan["follow"].get("slide3") or ""]
    last = {"type": "end", "follow": True, "line": plan["follow"]["last"], "cta": end.get("dek") or ""}
    try:
        found = carousel.follow_problems(slug, [*told, last])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"last slide not checked: {exc}", file=sys.stderr)
        return []
    n = len(plan["slides"])
    return [f"slide {n} and follow.last (the last slide prints follow.last and slide {n}'s dek): {x}" for x in found if not x.endswith("on the slide")]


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


EDITORIAL = ("component", "cite", "who", "whoTold", "dek", "block", "rows", "items", "bullets", "copy", "picture")


def printed_rows(rows):
    """the plan's `note` in a cell the slide prints: compose.py draws name, value and change, so test 34's "Margin means profit as a
    share of sales" was written and never shown (E-227). A short note is the row's change; a longer one ends its value"""
    out = []
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict) and "note" in r:
            note, r = str(r["note"] or "").strip(), {k: v for k, v in r.items() if k != "note"}
            if note and len(note.split()) <= 4 and not r.get("change"):
                r["change"] = note
            elif note:
                r["value"] = f"{str(r.get('value') or '').rstrip(' .')}. {note}".lstrip(". ")
        out.append(r)
    return out


def merge(slug, plan, d):
    """the plan's words onto carousel.json (structure kept: types, art, layout, palette are the builders'), the map into notes.md"""
    cj = d / "carousel.json"
    spec = json.loads(cj.read_text()) if cj.is_file() else {"slug": slug, "slides": []}
    slides = spec.get("slides") or []
    n = len(plan["slides"])
    if len(slides) > n:                                   # a shorter edition: the last story slides go, the follow slide stays
        del slides[n - 1:-1]
    while 1 < len(slides) < n and slides[-1].get("type") == "end":
        slides.insert(-1, {"type": "statement", "text": ""})
    while len(slides) < n:
        slides.append({"type": "cover"} if not slides else ({"type": "end", "line": ""} if len(slides) == n - 1 else {"type": "statement", "text": ""}))
    for s, p in zip(slides, plan["slides"]):
        # a slide that tells another story drops the last one's picture (2026-12-23: test 11 of premarket-2026-12-22 kept "a
        # gold-loan counter" under "Capri Global raises money"); the same story reworded keeps the picture already paid for
        fact = fact_with_values(fact_line(d, p["cite"])) if p.get("cite") and fact_line(d, p["cite"]) else ""
        if s.get("heading") and p["n"] > 1 and s["heading"] != p.get("heading") and not (fact and str(s.get("fact") or "").startswith(fact)):
            for k in ("art", "artRefs", "seedreamAssets", "kicker"):       # the label too: "Acko IPO" stood over a tariff story
                s.pop(k, None)
        for k in ("rows", "items", "bullets", "copy", "reword", "whoTold"):
            s.pop(k, None)
        if p.get("reword"):
            s["reword"] = p["reword"]
        for k in EDITORIAL:
            if k in p and p[k] not in (None, "", []):
                s[k] = printed_rows(p[k]) if k == "rows" else p[k]
        # the plan writes a list as `items`; a bullets slide is read from `bullets` (slide_build.missing_body, compose.block,
        # grammar "Body block"): test 11 run 2's finished bullets on slides 4-5 looked empty and the words call rewrote them
        if s.get("block") == "bullets" and not s.get("bullets") and s.get("items"):
            s["bullets"] = s.pop("items")
        if p["n"] == 1:
            s["title"] = p.get("heading", s.get("title", ""))
            if p.get("dek"):
                s["sub"] = p["dek"]
            for k in ("block", "rows", "items", "bullets", "copy"):      # the cover prints its headline and dek alone: a body line no reader
                s.pop(k, None)                                         # sees failed the last audit ("… doesn't stand still", E-300)
        else:
            s["heading"] = p.get("heading", s.get("heading", ""))
        if p.get("cite"):
            s["fact"] = fact_with_values(fact_line(d, p["cite"])) if fact_line(d, p["cite"]) else s.get("fact", "")
            if p.get("worked") and " · values " in s["fact"]:
                s["fact"] += " " + " ".join(p["worked"])
    if early_checks.roundup(slug):
        import allocation
        allocation.record(slides, (d / "notes.md").read_text())
    # fields an earlier run left behind are not the plan's (2026-12-22 test 4: a worker's `cta` + follow `line` on the closing
    # slide failed "Carousel framework"); the last slide is the solo follow slide ("Closes on the follow slide")
    for s in slides[1:-1]:
        s.pop("cta", None)
        if str(s.get("line", "")).startswith("Follow"):
            s.pop("line", None)
    if len(slides) > 1:
        slides[1].setdefault("slot", "data")             # the dense payoff ("Carousel framework")
    slides[-1]["type"] = "end"
    slides[-1]["follow"] = True
    if len(slides) > 2:
        # slide 3's place in the post, known from the start. It was written after the slide words, so the words stage held slide 3 to
        # 38 words (the render allows 50) and refused the metaphor picture the plan may give it (rehearsal of v9, E-171)
        slides[2].setdefault("slot", "signature-follow")
        slides[2]["follow"] = plan["follow"]["slide3"]
        slides[2].setdefault("line", "Follow The Rupee Magazine")       # the burnt-in phrase the follow gate reads
    slides[-1]["line"] = plan["follow"]["last"]
    try:                         # pre-market: slide 2's GIFT Nifty row, line and fact from NSE market data (engine/gift_nifty.py)
        import gift_nifty
        gift_nifty.apply(slug, slides)
    except Exception as exc:  # noqa: BLE001
        print(f"gift_nifty: {exc}", file=sys.stderr)
    spec["slides"] = slides
    spec["structure"] = {k: v.get("slides") if isinstance(v, dict) and "slides" in v else
                         next((p["n"] for p in plan["slides"] if p.get("component") == k), None)
                         for k, v in (plan.get("structure") or {}).items()}
    edition_plan.apply(slug, plan, spec)
    if plan.get("caption"):
        spec["caption"] = plan["caption"]
    spec["picks"] = plan.get("picks", [])
    spec["plannedBy"] = "editorial-coordinator"         # edition.draft skips its words call: the headlines and deks are written
    cj.parent.mkdir(parents=True, exist_ok=True)
    cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    np_ = d / "notes.md"
    notes = np_.read_text() if np_.is_file() else ""
    notes = re.sub(r"^## Structure\s*$.*?(?=^## |\Z)", "", notes, flags=re.M | re.S).rstrip() + "\n\n" + structure_md(plan["structure"])
    np_.write_text(numbered(notes))         # R1 … in the notes too, so every cite is found where the audit looks
    try:                                    # P1 (O25): layout, medium, palette, chrome by the engine — no plan-fields stage
        import slide_fields
        slide_fields.fill(slug, d=d)
    except Exception as exc:                # never lose the plan over a filler fault; the gates still judge the build
        print(f"slide_fields: {exc}", file=sys.stderr)


def fact_line(d, key):
    """the notes.md line holding `key` — the slide's fact text (edition.py checks every printed number against it)"""
    line = fact_index((d / "notes.md").read_text()).get(key, "")
    return re.sub(r"\s+", " ", line.strip(" |-"))[:400]


def call(text, provider, cfg, log_rows):
    """one bare planner call → reply text; provider 'sol' (Codex) or 'claude-sonnet'. Raises RuntimeError('limit') at a limit."""
    error = ""
    with tempfile.TemporaryDirectory(prefix="coord-") as t:
        t = Path(t)
        (t / "prompt.md").write_text(text)
        out = t / "reply.txt"
        t0 = time.time()
        if via_role_server(provider):           # inside a build the planner holds no keys: the role server makes the call
            import studio_role
            import codex_lean
            got = studio_role.call_role_server("coordinator-call", json.dumps({"provider": provider, "prompt": text,
                                                                               **({"lean": True} if codex_lean.on(cfg.get("slug")) else {})},
                                                                               ensure_ascii=False))
            rc = 75 if got.get("retry_at") else (1 if got.get("error") else 0)
            out.write_text(got.get("result") or "")
            error = str(got.get("error") or "")[:400]
            rows = got.get("usage") or []       # for this post's own rows; the account totals come from the build's measurement
        elif provider == "sol":
            import codex_lean
            env = {**os.environ, "CODEX_RUN_BARE": "1", "RM_CODEX_ROLE": "editorial-coordinator", "CODEX_RUN_LEAN": str(int(codex_lean.on(cfg.get("slug")))),
                   "RM_CODEX_USAGE_LOG": os.environ.get("RM_CODEX_USAGE_LOG") or str(t / "usage.jsonl")}
            proc = subprocess.run(["bash", "engine/codex_run.sh", str(t / "prompt.md"), str(out), "low"], cwd=ROOT, env=env,
                                  capture_output=True, text=True, timeout=1500)
            rc, error = proc.returncode, (redact(proc.stderr[-400:]) if proc.returncode else "")
            usage = Path(env["RM_CODEX_USAGE_LOG"])
            rows = [json.loads(x) for x in usage.read_text().splitlines()[-1:]] if usage.is_file() else []
        else:
            import studio_role
            rc, det = 0, {}
            try:
                reply = studio_role.run_claude(t, "editorial-coordinator", cfg["claude_model"], text,
                                               {**os.environ, "CLAUDE_RUN_BARE": "1", **call_limits.call_env("plan")}, tools=[],
                                               budget=900, detail=det)
                out.write_text(reply or "")
            except studio_role.RoleFailure as exc:
                rc, error = (75 if exc.retry_at else 1), str(exc)[:400]
            rows = [det] if det else []          # a failed call keeps the session readings it made (never read as zero)
        log_rows.append({"provider": provider, "role": "editorial-coordinator", "rc": rc, "seconds": round(time.time() - t0),
                         **({"via": "role-server"} if via_role_server(provider) else {}),
                         "chars_in": len(text), "usage": rows, **({"error": error} if error else {})})
        if rc == 75:
            raise RuntimeError("limit")
        if rc != 0 or not out.is_file():
            raise RuntimeError(f"{provider} failed (exit {rc})")
        return out.read_text()


def redact(text):
    """an error tail for the ledger, never a credential (long token-like runs are cut)"""
    return re.sub(r"[A-Za-z0-9_\-\.=+/]{32,}", "[…]", text or "").strip()


def via_role_server(provider):
    """a build (RM_STUDIO_ROLE_SOCKET set) whose shell holds no key for this provider goes through the role server"""
    if not os.environ.get("RM_STUDIO_ROLE_SOCKET"):
        return False
    if provider == "sol":
        return not os.environ.get("CODEX_AUTH_JSON")
    return not any(os.environ.get(k) for k in ("OAUTH_SECRET", "KEY_SECRET", "CLAUDE_TOKEN_A", "CLAUDE_TOKEN_B"))


LEFT = []   # the last run's problems that belong to the builders (slide-3 art fields): reported, never sent back to the planner


def refused_yet_fine(slug, d, n, notes, skeleton):
    """the last run's refused plan answers, when today's checks accept them → [(receipt key, reply)], else []. Code learns to settle a line
    (E-391, E-395), and the next attempt bought the same plan again: 20,485 tokens on evening-2026-12-21-v5. Only while no
    facts were gathered since, and never when the plan is asked for afresh; every check runs again on what is taken"""
    rows = sorted(((k, r) for k, r in paid_calls.load(d).items() if r.get("step") == "plan"), key=lambda x: x[1].get("at", ""))
    from datetime import datetime, timedelta, timezone
    ist = timezone(timedelta(hours=5, minutes=30))
    clock = lambda x: datetime.fromisoformat(x) if "+" in x[10:] else datetime.fromisoformat(x).replace(tzinfo=ist)  # noqa: E731 (facts.json: IST)
    try:
        read = clock(json.loads((d / "facts.json").read_text())["at"])
        last = rows[-1][1]
        if os.environ.get("RM_PAID_FRESH") == "1":
            return []
        rows = [(k, r) for k, r in rows if (r.get("req"), r.get("attempt")) == (last.get("req"), last.get("attempt"))]
        if clock(rows[0][1]["at"]) < read:
            return []
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return []
    chain, plan = [], None
    for k, r in rows:
        if r.get("status") != "rejected" or not isinstance(r.get("refused_reply"), str):
            break
        try:
            got = parse(r["refused_reply"])
        except ValueError:
            break
        plan = patch_plan(plan, got) if plan and len(got.get("slides") or []) < n else got
        put_right(plan, slug, notes, quiet=True)
        problems = validate(plan, n, notes, slug, skeleton)
        plan, problems = local_repairs(plan, problems, n, notes, slug, skeleton)
        plan, problems = body_to_words(plan, problems, n, lambda p: validate(p, n, notes, slug, skeleton), slug, say=lambda x: None)
        plan, problems, _ = own_facts(plan, problems, n, lambda p: validate(p, n, notes, slug, skeleton), slug, notes)
        chain.append((k, r["refused_reply"]))
        if not problems or left_to_words(plan, problems, slug, n) is not None:
            return chain
    return []


def put_right(plan, slug, notes, quiet=False):
    """what code settles in a plan before it is judged"""
    import claims
    say = (lambda x: None) if quiet else print
    if event_words.on(slug):
        for x in event_words.apply(plan.get("slides") or [], slug, fact_index(notes)):
            say(f"· wording put right by code: {x}")
    table = {k: {"text": claims.bare(v)} for k, v in fact_index(notes).items()}
    for x in (plan.get("slides") or [])[:-1]:
        for why in claims.set_right(x, table) if isinstance(x, dict) else []:
            say(f"· put right by code: slide {x.get('n')}: {why}")
    if len(plan.get("slides") or []) > 2 and all(isinstance(x, dict) for x in plan["slides"]):
        edition_plan.effect_stands(plan)
    for x in hook_follows(plan) + pointer_rows(plan):
        say(f"· put right by code: {x}")
    if line := bridge(plan):
        say(f"· REHOOK 2 was left out: the line slide {plan['structure']['BODY 3']['slides'][0] - 1} already ends on takes its place: {line}")


def hook_follows(plan):
    """a second answer that only rewrites slide 1's question leaves the HOOK sentence of the first answer behind, and the plan was refused for the
    old wording (midday-2026-12-30-v2, E-633): the hook is what slide 1 now asks"""
    st, slides = plan.get("structure"), plan.get("slides") or []
    first = next((s for s in slides if isinstance(s, dict) and s.get("n") == 1), {})
    head = " ".join(str(first.get("heading") or "").split())
    old = " ".join(str((st or {}).get("HOOK") or "").split()) if isinstance(st, dict) else ""
    if not head or not old or old.rstrip(".?!") in " ".join(str(first.get(k) or "") for k in ("heading", "dek")):
        return []
    st["HOOK"] = head
    return [f"the hook follows slide 1's new question: {head}"]


POINTER = re.compile(r"(?i)^[^\d₹%]*\b(?:above|below|(?:see|in) (?:the )?(?:headline|title))$")


def pointer_rows(plan):
    """two rows of which one says "Latest total above" is no table: the row that has a value becomes the slide's one line (E-633)"""
    out = []
    for s in plan.get("slides") or []:
        rows = s.get("rows") if isinstance(s, dict) else None
        if not isinstance(rows, list) or len(rows) != 2 or not all(isinstance(r, dict) for r in rows):
            continue
        kept = [r for r in rows if not POINTER.match(str(r.get("value") or "").strip())]
        if len(kept) != 1 or not re.search(r"\d", str(kept[0].get("value"))) or s.get("copy"):
            continue
        s.pop("rows")
        s["block"], s["copy"] = "para", [f"The figure for {kept[0].get('name')} was {kept[0].get('value')}."]
        out.append(f"slide {s.get('n')}: a row that only pointed to the headline is gone: {s['copy'][0]}")
    return out


def bridge(plan):
    """a plan with a BODY 3 and no REHOOK 2 bought a second Sol call that answered with the closing line slide 5 already had (12,000 tokens,
    evening-2026-12-29-v4, E-626). That line is the rehook; a slide that ends on none still goes back to the planner"""
    st = plan.get("structure") if isinstance(plan.get("structure"), dict) else {}
    third = st.get("BODY 3") if isinstance(st.get("BODY 3"), dict) else {}
    first = next((k for k in third.get("slides") or [] if isinstance(k, int)), 0)
    if str(st.get("REHOOK 2") or "").strip() or first < 3:
        return ""
    line = next((str(s.get("openLine") or "").strip() for s in plan.get("slides") or [] if isinstance(s, dict) and s.get("n") == first - 1), "")
    if line:
        st["REHOOK 2"] = line
    return line


def handed_over(plan, problems, bodies):
    """a body already left to the slide words call is no fault of the next answer, which never saw it: the second plan of
    evening-2026-12-29-v4 was refused for the empty body code itself had taken out of the first (E-626)"""
    empty = {s.get("n") for s in plan.get("slides") or [] if s.get("n") in bodies and not any(s.get(f) for f in BODY)}
    return [p for p in problems if not ((m := re.match(r"slide (\d+): \w+ with 0 items", p)) and int(m[1]) in empty)]


def plan_post(slug, *, write=True, context="production", replies=None):
    """→ (plan, problems, calls, responses). replies: recorded responses replayed instead of calls (the regression set)."""
    import preflight
    cfg = config()
    d = ROOT / "studio/carousels" / slug
    log_rows, problems, previous, plan, responses, keys = [], None, None, None, [], []
    spec = json.loads((d / "carousel.json").read_text()) if (d / "carousel.json").is_file() else {}
    notes = (d / "notes.md").read_text() if (d / "notes.md").is_file() else ""
    if early_checks.roundup(slug) and write:
        import allocation
        allocation.settle(slug, notes)
    n = slide_count(slug, spec)
    providers = [p for p in cfg["order"] if p in call_limits.LIMITS["plan"].providers] or ["sol"]
    guard = call_limits.Guard(slug, "plan", cfg["max_calls"])   # PR 4: the cap lives in code; config may only lower it
    if replies is not None:                        # a replay asks nobody: every recorded reply is read, also from the 3-call days
        guard.max_calls = max(guard.max_calls, len(replies))
    calls, saved, bodies = 0, None, set()
    while calls < guard.max_calls:
        text = prompt_for(slug, problems, previous)
        if replies is None and providers[0] == "sol" and "claude-sonnet" in providers[1:]:
            import spend_guard
            if spend_guard.limits():                      # a guarded trial only: nothing can bound Sol's answer beforehand, Sonnet's can be (E-672)
                guard.fallback("sol", "claude-sonnet", "Sol is unavailable here: the length of its answer can't be limited beforehand")
                guard.calls += 1                          # Sol was never asked, so there is no call to give back
                providers = ["claude-sonnet"]
        if saved is None:
            saved = refused_yet_fine(slug, d, n, notes, spec.get("slides")) if (
                replies is None and write and context == "production") else []
        if saved:                                     # paid for before; it is judged again and costs no call
            key, reply = saved.pop(0)
            keys.append(paid_calls.restore(d, key))
            calls -= 1
            log_rows.append({"provider": providers[0], "role": "editorial-coordinator", "rc": 0, "seconds": 0, "usage": [], "reused": True})
            print("· a plan answer refused before passes today's checks: used again, no call")
        elif replies is not None:
            if not replies:
                break
            reply = replies.pop(0)
        else:
            def send():
                guard.before_call(providers[0])
                return call(text, providers[0], {**cfg, "slug": slug}, log_rows)
            try:
                if context == "production" and write:   # a crash after the planner answered replays the saved answer
                    reply, key, reused = paid_calls.ask(d, "plan", providers[0], text, send)
                    keys.append(key)
                    if reused:
                        log_rows.append({"provider": providers[0], "role": "editorial-coordinator", "rc": 0, "seconds": 0,
                                         "usage": [], "reused": True})
                else:
                    reply = send()
            except (paid_calls.Unresolved, call_limits.LimitReached, call_limits.FallbackRefused):
                raise                               # never a reason to ask another provider
            except RuntimeError as exc:
                # The first dispatch may move to the next provider and is not counted; a later failure ends the step.
                if calls + 1 >= guard.max_calls:
                    calls += 1
                    problems = [f"Planner provider failed on final attempt: {exc}"]
                    break
                if len(providers) > 1:
                    try:                        # loud, and refused unless call_limits allows it
                        guard.fallback(providers[0], providers[1], exc)
                    except call_limits.FallbackRefused as refused:
                        record(slug, log_rows, calls, [str(refused)], context, fallbacks=guard.fallbacks)
                        raise
                    if log_rows:
                        log_rows[-1].update({"fallback_to": providers[1], "fallback_why": str(exc)})
                    providers.pop(0)
                    continue
                raise
            for row in log_rows[-1:]:
                v = guard.after_call((row.get("usage") or [{}])[0] if row.get("usage") else {})
                if v:
                    row["violation"] = v
        calls += 1
        responses.append(reply)
        try:
            got = parse(reply)
        except ValueError as exc:
            problems = [f"the reply was not one JSON object ({exc})"]
            continue
        # a repair returns only the parts it replaces (slides by n, or just picks / structure / follow): patched onto the kept
        # plan; a whole plan (all n slides) replaces it. B1 (2026-12-19): a picks-only repair once replaced the whole plan.
        for x in got.get("slides") or []:
            if isinstance(x, dict):
                x.pop("worked", None)                                  # only code may say it worked a figure out
        plan = patch_plan(previous, got) if previous and len(got.get("slides") or []) < n else got
        put_right(plan, slug, notes)
        problems = validate(plan, n, notes, slug, spec.get("slides"))
        problems = handed_over(plan, problems, bodies)
        plan, problems = local_repairs(plan, problems, n, notes, slug, spec.get("slides"))
        written = {x["n"] for x in plan["slides"] if any(x.get(f) for f in BODY)}
        plan, problems = body_to_words(plan, problems, n, lambda p: validate(p, n, notes, slug, spec.get("slides")), slug)
        bodies |= written - {x["n"] for x in plan["slides"] if any(x.get(f) for f in BODY)}
        plan, problems, moved = own_facts(plan, problems, n, lambda p: validate(p, n, notes, slug, spec.get("slides")), slug, notes)
        previous = plan
        if problems and all(x.startswith("clarity: ") for x in problems):     # a repeated line rides along with a repair the plan
            for x in problems:                                                 # needs anyway; it never buys a planner call alone
                print(f"· plan note (not blocking): {x}")
            problems = []
        if problems and calls >= guard.max_calls and all(SOFT.search(x) or (plan.get("deep") and edition_plan.left_to_words(plan, x)) for x in problems):
            # the last call's only problems are taste rules (2026-12-22 night: story variety, a dek echoing its headline):
            # they are reported, never a reason for the post to stop (test 11 run 3 stopped at the plan on them)
            for x in problems:
                print(f"· plan note (not blocking): {x}")
            problems = []
        for x in plan.get("slides") or []:
            x.pop("reword", None)
        words = left_to_words(plan, problems, slug, n) if problems else None
        if words is not None:
            for k, fields in words.items():
                next(x for x in plan["slides"] if x["n"] == k)["reword"] = fields
                print(f"· slide {k}: its {' and '.join(fields)} left to the slide words call, no second plan call")
            for x in problems:
                print(f"· plan note (not blocking): {x}")
            problems = []
        if problems:
            continue
        for k, fields in moved.items():
            next(x for x in plan["slides"] if x["n"] == k)["reword"] = fields
        if not write:
            break
        import story_line
        plan, note = story_line.settle_order(slug, plan, {k: {"text": fact_text(notes, k)} for k in fact_index(notes)}, lambda p: validate(p, n, notes, slug, spec.get("slides")))          # switch 38, E-686
        if note:
            print(f"· {note}")
            previous = plan                                          # a further answer patches the slides by their new numbers
        import headline
        import worth
        faults_of = lambda p: validate(p, n, notes, slug, spec.get("slides"))  # noqa: E731
        plan, note = headline.choose(slug, plan, {k: {"text": fact_text(notes, k)} for k in fact_index(notes)}, faults_of)          # switch 38, E-713
        for note in [note, *worth.at_plan(slug, plan, faults_of)]:                                                          # E-714
            if note:
                print(f"· {note}")
        terms_to_words(plan, slug, n)
        merge(slug, plan, d)
        for line in preflight.fix(slug):
            print(f"· preflight fixed {line}")
        found = preflight.check(slug) or {}
        every = [f"{g}: {p}" for g, v in found.items() for p in v]
        LEFT[:] = [p for p in every if BUILDER.search(p)]
        problems = [p for p in every if not BUILDER.search(p)]
        problems = still_open(plan["slides"], problems)              # after any answer, also a second or a reused one (E-367)
        if not problems:
            break
    if keys:
        paid_calls.settle(d, keys, not problems)
    record(slug, log_rows, calls, problems, context, fallbacks=guard.fallbacks)
    return plan, problems or [], calls, responses


def record(slug, rows, calls, problems, context="production", fallbacks=()):
    """one row per run: production → studio/model-usage/coordinator.jsonl (calls, failures, fallbacks; the tokens and session %
    reach studio/carousel-usage.json through the run's own Claude/Codex measurement, so claude_share counts them once);
    a benchmark keeps its rows in its own report, never in the production ledgers"""
    if context != "production":
        return
    for rec in fallbacks or ():                  # PR 4: every provider switch on the fallback ledger, allowed or refused
        call_limits.record_fallback(rec)
    p = ROOT / "studio/model-usage/coordinator.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"slug": slug, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "calls": calls,
                            "failed": sum(1 for r in rows if r.get("rc")), "fallbacks": sum(1 for r in rows if r.get("fallback_to")),
                            "open_problems": len(problems or []),
                            # 8C (GPT review 2026-12-19): evening-19's Sol call failed with no reason on record — every call keeps it
                            "attempts": [{k: r[k] for k in ("provider", "rc", "seconds", "via", "error", "fallback_to", "fallback_why", "reused")
                                          if r.get(k) not in (None, "")} for r in rows]}, ensure_ascii=False) + "\n")
    import step_result as sr                     # the post's step ledger (CONTROLLER.md step contract, 2026-12-20)
    try:
        sr.record(slug, sr.StepResult("plan", "failed" if problems else "done", calls=sr.claude_calls(rows, "coordinator"),
                                      problems=list(problems or []), outputs=[f"studio/carousels/{slug}/carousel.json"],
                                      error=next((r.get("error") for r in rows if r.get("error")), ""),
                                      fallback=[{k: f[k] for k in ("from", "to", "why", "allowed")} for f in fallbacks]))
    except (OSError, ValueError) as exc:
        print(f"(step row not written: {exc})", file=sys.stderr)


def bypassed(slug, what):
    """B4 proof (GPT review 2026-12-19): a words call the coordinator plan made unnecessary, logged where the trial check reads"""
    p = ROOT / "studio/model-usage/coordinator.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"slug": slug, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "bypassed": what}) + "\n")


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
    """a run's consumption by provider (GPT review 2026-12-19, B): each call's session reading is measured, or it is not; a call
    with no reading is never counted as zero. state per provider: measured (every call read) · partial (some) · unavailable
    (none) — session_pct is then None (unavailable) or the read calls only (partial, a lower bound). Claude and Codex never
    add up into one figure."""
    u = {"calls": len(rows), "failed": sum(1 for r in rows if r.get("rc")), "fallbacks": sum(1 for r in rows if r.get("fallback_to")),
         "retries": 0, "input": 0, "cache_read": 0, "cache_write": 0, "output": 0, "seconds": 0, "providers": {}}
    for r in rows:
        u["seconds"] += r.get("seconds", 0)
        prov = "codex" if r.get("provider") == "sol" else "claude"
        p = u["providers"].setdefault(prov, {"calls": 0, "read": 0, "session_pct": 0.0, "readings": []})
        p["calls"] += 1
        pct, read = 0.0, False
        for m in r.get("usage") or []:
            x = m.get("usage") or {}
            u["input"] += int(x.get("input_tokens") or 0)
            u["cache_read"] += int(x.get("cache_read_input_tokens") or 0)
            u["cache_write"] += int(x.get("cache_creation_input_tokens") or 0)
            u["output"] += int(x.get("output_tokens") or 0)
            ats = m.get("attempts") or []
            u["retries"] += max(0, len(ats) - 1)          # claude_run.sh's account failover inside one call
            if ats and all(at.get("session_pct") is not None for at in ats):
                pct, read = pct + sum(float(at["session_pct"]) for at in ats), True
            for mm in m.get("measurements") or []:        # a Codex call: model rows carry tokens, the account row the 5-hour delta
                if mm.get("model") == "codex-account":
                    p["readings"].append(mm.get("reading"))
                    if mm.get("reading") == "measured" and mm.get("session_pct") is not None:
                        pct, read = pct + float(mm["session_pct"]), True
                        p["below_step"] = p.get("below_step", 0) + (float(mm["session_pct"]) == 0)   # whole-% reading: < 1 %
                    continue
                split = mm.get("attempt") or {}           # fresh / cached / output, when the CLI log gave the split
                if split:
                    for k in ("input", "cache_read", "output"):
                        u[k] += int(split.get(k) or 0)
                else:
                    u["input"] += int(mm.get("tokens") or 0)
        if read:
            p["read"] += 1
            p["session_pct"] += pct
    for p in u["providers"].values():
        p["state"] = "measured" if p["read"] == p["calls"] else "partial" if p["read"] else "unavailable"
        p["session_pct"] = round(p["session_pct"], 2) if p["read"] else None
    return u


def provider_totals(results):
    """the run's consumption by provider over its posts, with the weakest state any post had"""
    rank = {"measured": 0, "partial": 1, "unavailable": 2}
    out = {}
    for r in results:
        for prov, p in r["usage"]["providers"].items():
            t = out.setdefault(prov, {"calls": 0, "read": 0, "session_pct": 0.0, "state": "measured", "posts": 0})
            t["calls"] += p["calls"]
            t["read"] += p["read"]
            t["posts"] += 1
            t["session_pct"] += p["session_pct"] or 0
            t["below_step"] = t.get("below_step", 0) + p.get("below_step", 0)
            if rank[p["state"]] > rank[t["state"]]:
                t["state"] = p["state"]
    for t in out.values():
        t["session_pct"] = round(t["session_pct"], 2) if t["read"] else None
        t["per_post"] = round(t["session_pct"] / t["posts"], 2) if t["session_pct"] is not None and t["state"] == "measured" else None
    return out


def prompt_version():
    """what makes two runs comparable (GPT: same prompt, validation and rules for both providers): the rules text and this file"""
    import hashlib
    return hashlib.sha256((RULES + (COPY_RULES if copy_rules_on() else "") + Path(__file__).read_text()).encode()).hexdigest()[:12]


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
                  f"out {r['usage']['output']:,} · " + " · ".join(
                      f"{prov} {p['session_pct'] if p['session_pct'] is not None else '?'} % ({p['state']})"
                      for prov, p in r["usage"]["providers"].items()), flush=True)
    finally:
        for f, b in saved.items():
            (ROOT / f).write_bytes(b)
    n = len(results) or 1
    providers = provider_totals(results)
    summary = {"run": run_id, "prompt_version": prompt_version(), "order": config()["order"], "posts": len(results),
               "planned": sum(r["verdict"] == "PASS" for r in results),
               "unsupported_figures": sum(r["unsupported_figures"] for r in results),
               "missing_elements": sum(r["missing_elements"] for r in results),
               "avg_calls": round(sum(r["calls"] for r in results) / n, 2), "max_calls": max((r["calls"] for r in results), default=0),
               "providers": providers,
               "tokens": {k: sum(r["usage"][k] for r in results) for k in ("input", "cache_read", "cache_write", "output")},
               "failed_calls": sum(r["usage"]["failed"] for r in results), "fallbacks": sum(r["usage"]["fallbacks"] for r in results),
               "retries": sum(r["usage"]["retries"] for r in results),
               "left_for_builders": sum(len(r["left_for_builders"]) for r in results)}
    quality = (summary["planned"] == summary["posts"] and not summary["unsupported_figures"] and not summary["missing_elements"]
               and summary["avg_calls"] <= 2 and summary["max_calls"] <= 3)
    measured = bool(providers) and all(t["state"] == "measured" for t in providers.values())
    # two verdicts (GPT review 2026-12-19): the plan is valid here; a publishable edition is the controlled trial's to show
    summary["coordinator_verdict"] = "PASS" if quality else "FAIL"
    summary["consumption"] = "measured" if measured else "incomplete — not a PASS until every call is read"
    summary["production_verdict"] = "not run (plan-only benchmark; the controlled end-to-end trial gives it)"
    summary["verdict"] = "PASS" if quality and measured else "FAIL"
    (out / "report.json").write_text(json.dumps({"summary": summary, "label": os.environ.get("RM_BENCH_LABEL", ""), "posts": results}, ensure_ascii=False, indent=1) + "\n")
    print(f"BENCH {summary['verdict']} · {summary['planned']}/{summary['posts']} planned · {summary['unsupported_figures']} "
          f"unsupported figures · {summary['missing_elements']} missing elements · avg {summary['avg_calls']} / max "
          f"{summary['max_calls']} calls · " + " · ".join(
              f"{prov} {t['per_post'] if t['per_post'] is not None else '?'} % a post ({t['state']})" for prov, t in providers.items())
          + f" → {out}")
    return summary


def ledger(*dirs):
    """every benchmark run's consumption in one table (GPT review 2026-12-19, C: Batch A was 5 + 4 + 2 = 11 % of a session,
    not the 9 % first reported). Reads each run's report.json, old (one Claude figure) and new (by provider) alike."""
    runs = {}
    for d in dirs:
        for f in sorted(Path(d).glob("*/report.json")):
            rep = json.loads(f.read_text())
            s = rep["summary"]
            prov = s.get("providers") or {"claude": {"session_pct": s.get("session_pct"), "calls": sum(p["calls"] for p in rep["posts"]),
                                                     "state": "measured" if all(p["usage"].get("session_pct_known", True)
                                                                                for p in rep["posts"]) else "partial"}}
            runs[s["run"]] = {"run": s["run"], "label": rep.get("label") or runs.get(s["run"], {}).get("label", ""), "posts": [p["slug"] for p in rep["posts"]],
                              "verdicts": [p["verdict"] for p in rep["posts"]], "verdict": s["verdict"], "providers": prov,
                              "calls": sum(p["calls"] for p in rep["posts"]), "failed": s.get("failed_calls", 0),
                              "fallbacks": s.get("fallbacks", 0), "retries": s.get("retries", 0)}
    rows = sorted(runs.values(), key=lambda r: r["run"])
    total = {}
    for r in rows:
        for prov, p in r["providers"].items():
            t = total.setdefault(prov, {"session_pct": 0.0, "posts": 0, "calls": 0, "state": "measured"})
            t["session_pct"] += p.get("session_pct") or 0
            t["posts"] += len(r["posts"])
            t["calls"] += p.get("calls") or 0
            if p.get("state") != "measured":
                t["state"] = "partial (a run had unread calls: the total is a lower bound)"
    lines = ["# Coordinator benchmark ledger", "", "Generated by `python3 engine/editorial_coordinator.py ledger`. Session % is each "
             "call's own before/after reading of the 5-hour window (whole-percent readings: ±1 % a call). Claude and Codex are never "
             "added together.", "", "| run | label | posts | verdicts | calls | Claude % | Codex % | failed | fallbacks | retries |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    def cell(p):
        if not p:
            return "—"
        v = p.get("session_pct")
        return ("?" if v is None else f"{v:g}") + ("" if p.get("state") == "measured" else f" ({p.get('state')})")
    for r in rows:
        lines.append(f"| {r['run']} | {r['label']} | {', '.join(r['posts'])} | {', '.join(r['verdicts'])} | {r['calls']} | "
                     f"{cell(r['providers'].get('claude'))} | {cell(r['providers'].get('codex'))} | {r['failed']} | "
                     f"{r['fallbacks']} | {r['retries']} |")
    lines += ["", "Totals: " + " · ".join(f"{prov} {t['session_pct']:g} % of a session over {t['posts']} post-runs, {t['calls']} calls"
                                           f" ({t['state']})" for prov, t in total.items())]
    return "\n".join(lines) + "\n", total


def regression(run_dir):
    """the recorded responses of a benchmark run replayed offline (no call): the code still turns them into the same verdicts"""
    out = []
    for f in sorted((Path(run_dir) / "responses").glob("*.json")):
        rec = json.loads(f.read_text())
        want = json.loads((Path(run_dir) / f.name).read_text())["verdict"]
        plan, problems, calls, _ = plan_post(rec["slug"], write=False, context="regression", replies=list(rec["responses"]))
        out.append((rec["slug"], want, "PASS" if plan and not problems else "FAIL"))
    return out


def plan_key(slug, folder):
    """Fingerprint the exact validated output and planning inputs, including house rules."""
    import hashlib
    digest = hashlib.sha256()
    for data in (Path(__file__).read_bytes(), (folder / "carousel.json").read_bytes(),
                 (folder / "notes.md").read_bytes(), prompt_for(slug).encode()):
        digest.update(hashlib.sha256(data).digest())
    return digest.hexdigest()


def production_plan(slug, force=False):
    """Avoid paying for an identical successful trial plan on a sequential resume."""
    import edition_flow
    import post_budget
    if slug not in config()["trial_slugs"] and not edition_flow.on(slug) and not post_budget.controller_trial(slug):
        return plan_post(slug)[1:3]
    import preflight
    import step_result as sr
    folder = ROOT / "studio/carousels" / slug
    marker = folder / "coordinator-pass.sha256"
    if marker.is_file():
        if not force and (folder / "carousel.json").is_file() and (folder / "notes.md").is_file() and (
                marker.read_text().strip() == plan_key(slug, folder)):
            checks = preflight.check(slug) or {}
            bad = [x for g, lines in checks.items() for p in lines if not BUILDER.search(x := f"{g}: {p}")]
            if not (bad and still_open(json.loads((folder / "carousel.json").read_text()).get("slides") or [], bad)):
                sr.record(slug, sr.StepResult("plan", "skipped"))
                print("Reused unchanged coordinator plan; preflight passed.")
                return [], 0
        marker.unlink(missing_ok=True)
    plan, problems, calls, _ = plan_post(slug)
    if plan and not problems:
        marker.write_text(plan_key(slug, folder) + "\n")
    return problems, calls


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["brief", "run", "bench", "ledger"])
    ap.add_argument("slugs", nargs="+")
    ap.add_argument("--force", action="store_true", help="run while the switch is off")
    ap.add_argument("--run-id")
    a = ap.parse_args()
    if a.cmd == "brief":
        text = prompt_for(a.slugs[0])
        print(text)
        print(f"\n[{len(text):,} chars ≈ {len(text) // 4:,} tokens · one bare call, no tools, no CLAUDE.md]", file=sys.stderr)
        return
    if a.cmd == "ledger":            # ledger <run dirs…>: e.g. studio/benchmarks/coordinator/history + the bench branch's runs
        text, _ = ledger(*a.slugs)
        print(text, end="")
        return
    if a.cmd == "bench":
        sys.exit(0 if bench(a.slugs, a.run_id)["verdict"] == "PASS" else 1)
    slug = a.slugs[0]
    if not (enabled(slug) or a.force):
        sys.exit("editorial coordinator is off (studio/model-routing.json editorial_coordinator.enabled) — the planner plans as "
                 "before; --force runs it anyway")
    problems, calls = production_plan(slug, a.force)
    if problems:
        print(f"FAIL coordinator {slug}: {calls} call(s), {len(problems)} problem(s) left — fix these lines only:")
        for p in problems:
            print(f"✗ {p}")
        sys.exit(1)
    print(f"PASS coordinator {slug}: planned in {calls} call(s) · preflight PASS · layout, medium, palette and chrome colours "
          f"are filled by the engine (engine/slide_fields.py) — no plan-fields stage; after the colorist, "
          f"`python3 engine/slide_fields.py {slug}` fills the colours")


if __name__ == "__main__":
    main()
