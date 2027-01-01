#!/usr/bin/env python3
"""engine/slide_build.py — the engine builds slides 2..N from the planner's skeleton (editor 2026-12-18, Phase 2; switch
economics.budget.phases "2_slide_build", off until its measured report).

Why: on premarket-2026-12-18 the slides stage was a DeepSeek worker in a tool loop (hundreds of calls) writing fields one by
one, then fix stages chasing the gates. Here the words of every open slide come from ONE tool-free DeepSeek call; the engine
validates each slide against the fact pack and the house limits, re-asks only the slides that failed (≤ 2 rounds, one call
each), gets the art (engine/seedream.py, images billed separately), composes (engine/compose.py) and repairs (engine/repair.py).

  python3 engine/slide_build.py plan <slug> [--slides 2-7] [--overwrite] [--force]
        the open slides' words, layout, picture plan and Seedream prompt → carousel.json (validated; figures locked to facts)
  python3 engine/slide_build.py art <slug> [--slides …] [--force]     one Seedream image per slide without seedreamAssets
  python3 engine/slide_build.py run <slug> [--force]                  plan → art → compose --audit → repair
  python3 engine/slide_build.py check <slug>                          validate carousel.json's slides, no AI

The planner (Sol / Sonnet) still writes the skeleton: every slide's type, slot, kind and cite (which fact it tells), and any
fixed block ("numbered" on post-market slide 6, "bullets" on 7). cover-strategy.md's "### Slide N" sections are the visual
briefs. A slide that already has a heading is left alone unless --overwrite. Slide 1 (cover) and custom/bespoke slides
(compose false, a clip src) are never touched. The follow lines stay the planner's (engine/follow.py check owns them).
"""
import argparse
import functools
import itertools
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import clear_copy  # noqa: E402
import event_words  # noqa: E402
import early_checks  # noqa: E402
import paid_calls  # noqa: E402
import period_months  # noqa: E402
import post_budget  # noqa: E402
import step_result  # noqa: E402

BLOCKS = ("rows", "numbered", "bullets", "para")
FIELDS = ("layout", "kicker", "heading", "dek", "block", "rows", "items", "bullets", "copy", "picture", "art", "motif")
from carousel import slide_word_limit

HEAD_WORDS, DEK_WORDS, DEK_SENT_WORDS, DEK_SENTS = 12, 26, 16, 2
MAX_ROUNDS = 2         # one answer for the whole post and at most two corrections: five answers never saved a slide three had not (E-214)
OUTLETS = re.compile(r"\b(Economic Times|ET Markets|ET Now|Mint|Livemint|Moneycontrol|Reuters|Bloomberg|CNBC|Business Standard)\b")
SYSTEM = """You write the slides of ONE Instagram carousel for Indian retail investors (The Rupee Magazine). Plain words a
14-year-old follows; talk to one reader; no hype, no advice to buy or sell; never name a news outlet.
You get the fact table (F01 …), the slides to write (their slot, kind and the fact each tells) and the visual brief.
Return ONLY JSON: {"slides": {"<n>": {"layout": "<one of the allowed layouts>", "kicker": "<2–4 words>",
"heading": "<≤ 12 words, the news in one line, with its figure>", "dek": "<1–2 sentences, ≤ 26 words, ≤ 16 a sentence:
what it means for the reader>", "block": "rows|numbered|bullets|para", "rows": [{"name": "…", "value": "…", "change": "…"}],
"items": ["…"], "bullets": ["…"], "copy": ["…"], "picture": {"subject": "<what the picture shows>", "kind": "literal|place|leader|market|product|document",
"why": "<why it tells this slide>", "medium": "<the post's medium>"}, "art": "<the image prompt: subject, composition,
light, ground; no letters, numbers or logos in the picture>", "motif": "<the post's motif>"}}}.
Rules: each slide keeps its ROLE (e.g. "five moves" = a numbered list of five moves, "what to watch" = tomorrow's triggers),
never one fact in its place; a heading says what happened and why it matters in plain words, the figure where it helps — not a
data label; explain any term a 14-year-old would not know (ISDS, GIFT Nifty, buyback) or leave it out; count words over heading, dek and every row cell, item and bullet (respect each word_limit); every figure copied exactly from the slide's own fact rows (no rounding, no arithmetic, no figure from another row);
keep a figure's sign and direction; one body block a slide (≤ 5 rows, 3–5 items or bullets, para ≤ 3 sentences); headings and body sentences say what happened, never what did not (no "not", "no one", "nothing");
a share in the body says what it is a share of ("17% of exports"); a move or a rate is written plainly with its period ("Gold rose 1.3% from its previous close", "Inflation was 6.17% in November"), never "6.17% of prices"; the picture shows the real thing (the market, the company, the place, the product), never a metaphor, and never a page or sheet as its main subject (no picture may carry readable words, so it would be blank): for a filing, a deal or a target show the plant, machine or product it is about; neighbouring slides never share a layout; follow the brief's picture idea when it gives one."""


def folder(slug):
    return ROOT / "studio/carousels" / slug


def load(slug):
    return json.loads((folder(slug) / "carousel.json").read_text())


def layouts():
    import carousel
    return sorted(carousel.LAYOUTS)


def words(x):
    if isinstance(x, dict):            # a row / item: its printed cells; a slide's public fields: all of them
        keys = ("name", "value", "change", "text") if any(k in x for k in ("name", "value", "text")) else x.keys()
        return sum(words(x[k]) for k in keys if k in x)
    if isinstance(x, list):
        return sum(words(i) for i in x)
    import carousel
    return carousel.words(str(x or "").replace("*", ""))       # the audit's own count ("Words per slide")


def facts(slug):
    """the fact pack (fact_pack.py) or, without one, notes.md's fact table (parsed, no AI)"""
    import fact_pack
    p = folder(slug) / "facts.json"
    if not p.exists() and (folder(slug) / "notes.md").exists():
        fact_pack.parse(slug)
    rows = json.loads(p.read_text()).get("facts", []) if p.exists() else []
    texts = fact_pack.source_texts(slug)
    rows = [clear_copy.own_reason(dict(r), texts) for r in rows]
    pack = {r["id"]: r for r in fact_pack.plain_rows(rows) if r.get("id")}      # a pack saved before E-198 still says basis points
    return {**market_rows(slug, pack), **pack}


MARKET_KEYS = ("F90", "F91")      # rows code writes into notes.md after the fact pack: GIFT Nifty (pre-market), the index close (post)


def market_rows(slug, pack):
    """notes.md's market-data rows the fact pack never held: the plan reads notes.md and cites them, and the slide check refused
    "cite ['F90'] is not in the fact table" (test 21, premarket-2026-12-18-v2: GIFT Nifty given a slide of its own) (E-178)"""
    import fact_pack
    n = folder(slug) / "notes.md"
    out = {}
    if pack and n.is_file():
        for line in n.read_text().splitlines():
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
            if len(cells) >= 6 and cells[0] in MARKET_KEYS and cells[0] not in pack:
                out[cells[0]] = {"id": cells[0], "text": cells[1], "who": cells[2], "status": (cells[5].split() or ["OK"])[0],
                                 "figures": sorted("".join(x) for x in fact_pack.norm_figs(cells[1])), "reason": "market data"}
    return out


def briefs(slug):
    """cover-strategy.md "### Slide N" sections → {n: text}"""
    p = folder(slug) / "cover-strategy.md"
    out = {}
    if p.exists():
        for m in re.finditer(r"^### Slide (\d+)(.*?)(?=^### |\Z)", p.read_text(), re.S | re.M):
            out[int(m.group(1))] = (m.group(1) + m.group(2)).strip()[:1400]
    return out


RETOLD = "another slide tells this fact, so this slide has a fact of its own now: write the line new from that one. The old line was "


def retold(reword):
    """the lines of a slide whose fact was another slide's, to be written new (editorial_coordinator.own_facts)"""
    return [k for k, why in (reword or {}).items() if any(str(w).startswith(RETOLD) for w in why)]


def cites(s):
    c = s.get("cite") or []
    return [c] if isinstance(c, str) else list(c)


def missing_body(s):
    key = {"numbered": "items", "para": "copy"}.get(s.get("block"), s.get("block"))
    body = s.get(key)
    return not isinstance(body, list) or not body or not all(body)


LISTS = {"numbered": "items", "bullets": "bullets"}


def list_count(s):
    """the audit's own count for a list, read before a picture is bought: two numbered lines passed the words stage, and the render refused
    them after both covers and six pictures (postmarket-2026-12-17-v2, E-505) → [line]"""
    had = s.get(LISTS.get(s.get("block"), ""))
    return [f"{s['block']} with {len(had)} items (3–5): one short finding of the fact on each"] if isinstance(had, list) and had and not 3 <= len(had) <= 5 else []


def fill_list(s, planned, check):
    """a list one or two lines short takes the plan's own lines whose figures the slide does not tell yet; check() → what is still wrong.
    Kept only when nothing is (E-505) → the lines added"""
    key = LISTS.get(s.get("block"))
    had, spare = s.get(key) or [], (planned or {}).get(key) or []
    if not key or not 0 < len(had) < 3 or (planned or {}).get("block") not in (s["block"], None, ""):
        return []
    said, added = numbers_said(s), []
    for line in spare:
        own = numbers_said({"copy": [line]}) if isinstance(line, str) else set()
        if own and not own & said and len(had) + len(added) < 5:
            added.append(line)
            s[key] = [*had, *added]
            if len(s[key]) >= 3 and not check():
                return added
    s[key] = had
    return []


def numbers_said(s):
    """the figures a slide's lines print, signs and marks aside"""
    return {x.replace(",", "") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", " ".join(str(v) for v in body_and_lines(s)))}


def body_and_lines(s):
    return [s.get("heading") or "", s.get("dek") or "", *[x for k in ("copy", "items", "bullets") for x in s.get(k) or []]]


# faults of a planned dek itself, as edition.copy_errors words them; the body can't put these right
LINE_FAULT = re.compile(r"a dek sentence of \d+ words|dek \d+ sentences / \d+ words|dek repeats headline|the group goes inside the sentence|never as a label")


def edition_faults(n, s):
    """what the dry run (edition.copy_errors) will refuse on slide n; its figures are checked in problems() already"""
    import edition
    locked = "dek" in (s.get("lockedCopy") or {})
    out = []
    for x in edition.copy_errors(n, {**s, "fact": s.get("fact") or ""}) if n > 1 and s.get("type") != "end" and s.get("who") else ():
        x = x.split(": ", 1)[1]
        if "numbers outside fact" in x or "`dek`" in x or locked and LINE_FAULT.search(x) or "headline gives the group" in x and "heading" in (s.get("lockedCopy") or {}):
            continue
        if x.startswith("name the affected group"):
            x = (f"name the affected group ({s['who']}) in a sentence of the body, as the people it affects (they decided nothing unless the fact "
                 "says so): the heading and dek leave it out")
        out.append(x)
    return out


LIST_WORDS = 18                          # three entries of six words, the least a list says anything in


def room_for_list(s):
    """a planned second line that leaves a list under 18 words is opened, so the words call writes it shorter in the same request. The
    plan's check counts only entries the plan wrote itself: a 15-word line left three bullets 15 words, and no answer could fit (E-442)"""
    if s.get("block") not in ("bullets", "numbered") or not s.get("dek") or not missing_body(s) or "dek" in (s.get("reword") or {}):
        return
    top = visible_words({**s, "block": None})
    most = copy_limit(s) - LIST_WORDS - words([s.get("heading") or s.get("line")])
    if copy_limit(s) - top < LIST_WORDS and most >= 5:
        s.setdefault("reword", {})["dek"] = [f"say it in at most {most} words: the list below needs the room"]


BODY_ROOM = 18                          # the bodies that passed under a locked dek had 11 to 18 words; under this, a second refusal opens the dek
SHORTER_DEK = re.compile(r"^say it in at most (\d+) words")


def open_dek(s, faults):
    """a body refused for its length alone, again, under a planned dek that leaves it little room: the dek is asked for too, shorter. The
    gold loan post's closing slide had 24 of its 38 words in a locked heading and dek. Three bodies came back too long, the last by two
    words, and the post stopped with every other slide finished (evening-2026-12-26-v2, E-578) → opened or not"""
    lock = s.get("lockedCopy") or {}
    most = copy_limit(s) - BODY_ROOM - words([s.get("heading") or s.get("line")])
    if not only_long(faults) or "dek" not in lock or most < 5 or words([s.get("dek") or ""]) <= most:
        return False
    s["lockedCopy"] = {k: v for k, v in lock.items() if k != "dek"}
    s.setdefault("reword", {})["dek"] = [f"say it in at most {most} words: the body below needs the room"]
    return True


def top_words(s):
    """the words above the body: a dek that is being written shorter counts at the length it was given"""
    top = visible_words(dict(s, block=None))
    most = next((int(m[1]) for x in (s.get("reword") or {}).get("dek") or [] if (m := SHORTER_DEK.match(str(x)))), None)
    return top if most is None else top - max(0, words([s.get("dek") or ""]) - most)


def prepared(spec):
    """Coordinator supplies editorial copy before composition. Keep it immutable."""
    if spec.get("plannedBy") != "editorial-coordinator":
        return False
    for s in spec["slides"][1:-1]:
        if s.get("type") == "statement" and not s.get("text") and s.get("compose") is not False:
            s["type"] = "clip"
            s.pop("text", None)
        room_for_list(s)
        s["lockedCopy"] = {k: s[k] for k in ("heading", "dek") if s.get(k) and k not in (s.get("reword") or {})}      # E-310: the plan left it open
        if s.get("block") in BLOCKS:
            s["blockFixed"] = True
    return True


DATE = re.compile(r"(?i)\b(?:\d{1,2} )?(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?(?: \d{1,2}\b)?(?:,? 20\d\d)?")


def rows_or_line(s, pack):
    """a table the plan asked for when the fact's figures already stand in the locked heading and dek has nothing left to print: the
    writer filled it with "Index trackers · large estimated" (test 48, E-267). One line of text then. → True when changed"""
    import editorial
    if s.get("block") != "rows" or not s.get("lockedCopy") or s.get("comparison") or s.get("graphic") or any(c in MARKET_KEYS for c in cites(s)):
        return False
    facts = " ".join(str(pack[c].get("text") or "") for c in cites(s) if c in pack)
    top = " ".join(str(x) for x in s["lockedCopy"].values()).replace("*", "")
    if not facts or len(set(editorial.figures(facts)) - set(editorial.figures(top))) >= 2:
        return False
    own = [r for r in s.get("rows") or [] if isinstance(r, dict) and r.get("name") and r.get("value")]
    if len(own) >= 2 and any(re.search(r"\d", re.sub(DATE, "", str(r["value"]))) for r in own):
        return False                            # the plan wrote its own table: it stands in when the writer's keeps failing (E-260). One of
                                                # words and dates alone ("Payment: Cash") confused the reader in all three posts that had it
    s["block"] = "para"
    s.pop("rows", None)
    return True


def open_slides(spec, nums=None, overwrite=False):
    import compose
    sl = spec["slides"]
    N = len(sl)
    out = []
    for n, s in enumerate(sl, 1):
        if nums and n not in nums:
            continue
        if not compose.composable(s, n, N) or s.get("type") == "end":
            continue
        unfinished = spec.get("plannedBy") == "editorial-coordinator" and (
            missing_body(s) or bool(s.get("reword")) or not s.get("layout") or not (s.get("art") or s.get("seedreamAssets")))
        if s.get("heading") and not overwrite and not unfinished:
            continue
        out.append(n)
    return out


def copy_limit(s):
    limit = slide_word_limit(s)
    original = s.get("shippedWords")
    if s.get("lockedCopy") and isinstance(original, int) and original > 0:
        return min(limit, original)
    return limit


def visible_words(s):
    """Count the active composer block. Historical copy arrays can mirror the entire slide."""
    key = {"numbered": "items", "para": "copy"}.get(s.get("block"), s.get("block"))
    body = s.get(key) or []
    if key == "copy":
        body = [x for x in body if x not in (s.get("heading"), s.get("dek"))]
    hero = s.get("hero")
    if isinstance(hero, dict):
        hero = hero.get("value")
    return words([s.get("heading") or s.get("line"), s.get("dek"), hero, body])


def public(s):
    return {k: s.get(k) for k in ("kicker", "heading", "dek", "rows", "items", "bullets", "copy") if s.get(k)}


# a sentence whose figure is gone. One line of the 3,005 saved ones matched on 2026-12-24, the broken one (E-255)
LOST_FIGURE = re.compile(r"(?i)\b(?:fell|rose|lost|gained|dropped|climbed|slid|shed|jumped|surged|reached|hit|hits|touched|crossed|topped|exceeded|totalled|"
                         r"accelerated|eased|cooled|closed|ended)(?:\s+(?:to|at|by))?\s+(?:of|per)\b|\b(?:reached|touched|crossed|topped|exceeded)\s+(?:above|below)\b(?!\s+(?:that|this|the)\s+(?:level|mark|line|rate|figure|price)\b)|"
                         r"\b(?:to|at|by|from) of\b")


def problems(n, s, prev, nxt, pack, allowed):
    """everything wrong with one slide, as lines the model can act on"""
    import repair
    out = []
    for x in [s.get("heading"), s.get("dek"), *[y for k in ("copy", "items", "bullets") for y in s.get(k) or []]]:
        if isinstance(x, str) and (m := LOST_FIGURE.search(x)):
            out.append(f"“{x[:60]}” breaks off at “{m[0]}”: a figure is missing, write the sentence whole")
    for r in s.get("rows") or [] if s.get("block") == "rows" else ():
        if isinstance(r, dict) and SIZE_ONLY.search(str(r.get("value") or "").strip()):
            out.append(f"row “{r.get('name')}: {r['value']}” gives a size without its figure: tell another fact of this slide's story, in words that say something")
    if s.get("layout") not in allowed:
        out.append(f"layout {s.get('layout')!r} is not one of the allowed layouts")
    for side, other in (("previous", prev), ("next", nxt)):
        if other and other.get("layout") and other.get("layout") == s.get("layout"):
            out.append(f"layout {s.get('layout')} repeats the {side} slide's")
    if not s.get("heading"):
        out.append("no heading")
    elif words(s["heading"]) > HEAD_WORDS:
        out.append(f"heading {words(s['heading'])} words (≤ {HEAD_WORDS})")
    dek = s.get("dek") or ""
    sents = [x for x in re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", dek.strip()) if x]
    if not dek:
        out.append("no dek")
    elif len(sents) > DEK_SENTS or words(dek) > DEK_WORDS or any(len(x.split()) > DEK_SENT_WORDS for x in sents):
        out.append(f"dek {len(sents)} sentence(s) / {words(dek)} words (≤ {DEK_SENTS} / ≤ {DEK_WORDS}, ≤ {DEK_SENT_WORDS} a sentence)")
    b = s.get("block")
    if b not in BLOCKS:
        out.append(f"block {b!r} is not one of {', '.join(BLOCKS)}")
    else:
        body = s.get({"numbered": "items", "para": "copy"}.get(b, b)) or []
        if missing_body(s):
            out.append(f"block {b} has no {({'numbered': 'items', 'para': 'copy'}.get(b, b))}")
        cap = 5 if b in ("numbered", "bullets", "rows") else 99      # SLIDE-GRAMMAR §1: lists 3–5
        if len(body) > cap:
            out.append(f"block {b} has {len(body)} entries (≤ {cap})")
        if b == "rows" and any(not isinstance(r, dict) or not r.get("name") or not r.get("value") for r in body):
            out.append("every row needs a name and a value")
    total = visible_words(s)
    limit = slide_word_limit(s)
    if total > copy_limit(s) and total <= limit:
        out.append(f"{total} words exceed the shipped length of {copy_limit(s)}")
    if total > limit:
        out.append(f"{total} words on the slide (≤ {limit})")
    if long_paragraph(s):
        out.append(f"the paragraph runs to {long_paragraph(s)} lines, more than its three lines hold: say it in at most 160 characters")
    import carousel                          # two copy gates of the render, read here before a picture is bought (E-132)
    out += [f"'{x[:60]}' says what did not happen: say what did" for x in carousel.negative_lines(s)]
    labels = {str(x) for x in s.get("labels") or []}
    out += [x + (" (name it with the word of: “17% of …”)" if x.startswith("% of what") else "")
            for x in carousel.english_problems({"type": "", **s}, [str(x) for x in s.get("copy") or [] if str(x) not in labels])]
    import grammar
    pp = grammar.picture_problem(s) if s.get("type") != "end" else ""
    if pp:
        out.append(pp)
    if not s.get("art") and not s.get("seedreamAssets"):
        out.append("no art prompt")
    out += [f"the {k} still tells the fact another slide tells: write it new from this slide's own fact" for k in retold(s.get("reword"))
            if any(str(w).endswith(f"“{s.get(k)}”") for w in s["reword"][k])]
    rows = [pack[c] for c in cites(s) if c in pack]
    missing = [c for c in cites(s) if c not in pack]
    if missing:
        out.append(f"cite {missing} is not in the fact table")
    if pack and not cites(s):
        out.append("missing fact citation")
    held = [r["id"] for r in rows if str(r.get("status", "OK")).upper() in ("HOLD", "DROPPED")]
    if held:
        out.append(f"fact {', '.join(held)} is not verified by two sources: it never goes on screen")
    source = json.dumps([r.get("text") for r in rows] + [s.get("fact") or ""], ensure_ascii=False)
    from editorial_coordinator import INDEX_NAME            # "Nifty 50" names an index, it is no figure (E-260)
    new = repair.numbers(INDEX_NAME.sub(r"\1", json.dumps(public(s), ensure_ascii=False))) - repair.numbers(source)
    if new:
        out.append(f"figure(s) {sorted(new)[:4]} are not in this slide's fact rows")
    else:   # the render's own check (edition.copy_errors, run by preflight before carousel.py renders): "3,500" is not "₹3,500"
        import edition
        import editorial_coordinator as ec      # the slide's `fact` as merge() writes it: the row plus its values (+3.86% → 3.86%)
        src = " ".join(ec.fact_with_values(r.get("text") or "") for r in rows) + " " + (s.get("fact") or "")
        out += [x.split(": ", 1)[-1] + " — print each figure exactly as its fact does (currency sign, sign, %)"
                for x in edition.copy_errors(2, {**s, "fact": src}) if "numbers outside fact" in x]
    out += turned(s, pack)
    import claims                       # what the figures say, judged against this slide's OWN cited rows only (E-291, E-320)
    out += claims.slide(s, rows, pack)
    if OUTLETS.search(json.dumps(public(s), ensure_ascii=False)):
        out.append("names a news outlet")
    return out


# a level in words: "weak gold prices" of the facts came back as "High gold prices drive the loan growth slump" (test 50, E-259). The figure
# checks read numbers alone
LEVEL = re.compile(r"(?i)\b(weak(?:er)?|low(?:er)?|falling|soft(?:er)?|high(?:er)?|strong(?:er)?|rising|firm(?:er)?) "
                   r"((?:[a-z]+ ){0,2}?(?:prices?|demand|rupee|dollar|yields?|rates?|growth|costs?|inflation|sales|exports?|imports?))\b")
LOW = ("weak", "low", "fall", "soft")
WRONG_NIM = re.compile(r"(?i)\b(?:NIMs?|net interest margins?)\b[^.;]{0,30}profit as a share of (?:its |their )?sales")


def levels(text):
    return {(m[2].lower().removesuffix("s"), m[1].lower().startswith(LOW)): m[0] for m in LEVEL.finditer(str(text or ""))}


def turned(s, pack):
    """a level the facts give the other way round, and a lender's margin explained as a seller's"""
    told = levels(" . ".join(str(r.get(k) or "") for r in pack.values() for k in ("text", *clear_copy.CONTEXT)))
    text = " . ".join(clear_copy.lines(s))
    out = [f"“{say}”: the facts say “{told[what, not low]}”" for (what, low), say in levels(text).items()
           if (what, not low) in told and (what, low) not in told]
    if WRONG_NIM.search(text):
        out.append("a net interest margin is what a lender earns on loans minus what it pays, never a share of sales")
    return out


def context_figures(s, pack):
    """the small figures of a cause the slide is asked to tell ("Stage 2 loans", "the next 1-2 quarters"): fact_pack kept that line because its
    article says it, and the slide was refused for printing it (test 50, E-259). They join the values of the slide's fact, which the render reads"""
    import edition
    line = " ".join(v for c in cites(s) if c in pack for v in clear_copy.context(pack[c]).values())
    new = [x for x in dict.fromkeys(edition.NUMBER.findall(line)) if x not in str(s.get("fact") or "").split()]
    if new and s.get("fact"):
        s["fact"] += ("" if " · values " in s["fact"] else " · values") + " " + " ".join(new)


def blame(issue, slides):
    """the slide that can act on "slide 4: 222.04 crore already said on slide 3": when slide 4 says it in its locked headline or dek
    and slide 3 only in the body a call wrote, slide 3 leaves it out. Paid midday test of 2026-12-24: slide 4 was asked five times
    for a change it may not make (E-186)"""
    m = re.match(r"slide (\d+): (.+?) already said on slide (\d+) ", issue)
    if not m:
        return issue
    n, what, home = int(m[1]), m[2], int(m[3])
    figure = re.compile(rf"(?<![\d.]){re.escape(what.split()[0])}(?![\d.]*\d)")
    held = lambda k: figure.search(" ".join(str(x) for x in (slides[k - 1].get("lockedCopy") or {}).values()).replace(",", ""))  # noqa: E731
    if 1 < home < n and held(n) and not held(home) and slides[home - 1].get("lockedCopy"):
        return f"slide {home}: leave {what} out of the body: slide {n} is the slide that tells it"
    return issue


def body_words(s):
    return sum(len(str(x).split()) for x in s.get("copy") or [] if s.get("block") in (None, "", "para") and x not in (s.get("heading"), s.get("dek")))


def check_all(spec, nums, pack, allowed):
    """{n: [line]}: what the words call still has to put right. Every word rule is read by copy_contract, so a draft is refused for what the
    dry run, a repair and the audit refuse; only a fault standing wholly in the plan's locked heading or dek is left to the plan"""
    import copy_contract
    own = own_checks(spec, nums, pack, allowed)
    return {n: lines for n in nums if (lines := copy_contract.draft_lines(spec, n, pack, own.get(n, [])))}


def own_checks(spec, nums, pack, allowed):
    """the rules this file and the audit's text gates hold; copy_contract.slide_lines reads them with all the others"""
    sl = spec["slides"]
    bad = {}
    import deal_words
    for n in nums:
        p = problems(n, sl[n - 1], sl[n - 2] if n > 1 else None, sl[n] if n < len(sl) else None, pack, allowed)
        p = [*p, *(list_count(sl[n - 1]) if 1 < n <= len(sl) - 2 else [])]          # the closing pair is not counted (grammar.py §3)
        if p:
            bad[n] = p
    import edition_clock
    import carousel                 # the audit's copy gates, read here before any picture is bought (E-169)
    import editorial
    import grammar
    lines = [(n, str(w).replace("*", "")) for n, s in enumerate(sl, 1) if s.get("type") != "end"
             for w in grammar.words_of([s.get(k) for k in ("kicker", "heading", "dek", "rows", "items", "bullets", "copy", "line")])]
    names = [c for c in (spec.get("practical") or {}).get("companies") or [] if len(c.split()) > 1]
    found = editorial.writing_issues(spec) + editorial.jargon_issues(lines) + editorial.cause_issues(lines) + [x for c in names for x in carousel.short_names([c], lines, "")]
    found += [f"slide {n}: {why}" for n, x in lines for why in edition_clock.wording(spec.get("slug"), x)]
    for x in found:
        x = blame(x, sl)
        m = re.match(r"slide (\d+): ", x)
        n = int(m.group(1)) if m else 0
        if n and "the headline names nothing" in x and (sl[n - 1].get("lockedCopy") or {}).get("heading"):
            continue                # the plan's own check; this call may not change a locked heading
        if n in nums and x.split(": ", 1)[1] not in bad.get(n, []):
            bad.setdefault(n, []).append(x.split(": ", 1)[1])
    for n in nums if spec.get("shape") else ():         # the render's "Body ≤ 25 words" of a deep dive (E-180)
        n_ = body_words(sl[n - 1])
        if n_ > carousel.BODY_WORDS:
            bad.setdefault(n, []).append(f"{n_} words on the slide under the dek (≤ {carousel.BODY_WORDS})")
    if early_checks.on(spec.get("slug")):
        for n, p in early_checks.words(sl, spec["slug"]).items():
            if n in nums:
                bad.setdefault(n, []).extend(x for x in p if x not in bad.get(n, []))
        import clear_copy
        import voice
        pages = voice.corpus()
        for n in nums:                                 # the body alone: the plan's heading and dek are not this call's to change
            for _, x in voice.copied("\n".join(clear_copy.body(sl[n - 1])), pages):
                bad.setdefault(n, []).append(f"“{x}” stands in a newspaper page we keep: say it in other words")
        import edition
        if edition.applies(spec["slug"], spec):         # the dry run stops the post on these: the writer gets its rounds first
            for n, t in edition.unexplained(sl):
                if n in nums:
                    bad.setdefault(n, []).append(f"explain {t} at first use, in the sentence that uses it, or write it in plain words")
            for n in nums:                              # every word rule of the dry run, before the cover call is paid for (E-317, E-326)
                bad.setdefault(n, []).extend(x for x in edition_faults(n, sl[n - 1]) if x not in bad.get(n, []))
        import claims
        import fact_pack
        articles = list(fact_pack.source_texts(spec["slug"]).values())
        for n in nums:
            bad.setdefault(n, []).extend(claims.stronger(sl[n - 1], articles))
        import fact_ties
        if post_budget.phase_on(fact_ties.SWITCH, spec["slug"]):
            for n in nums:
                bad.setdefault(n, []).extend(fact_ties.slide(sl[n - 1], facts_file(spec["slug"]), articles))
        bad = {n: p for n, p in bad.items() if p}
    for n, p in deal_words.problems(spec.get("slug"), spec, pack, nums).items():
        bad.setdefault(n, []).extend(p)
    return bad


def bracket_jargon(spec, bad, deks=False):
    """a trade word the audit wants explained, and the glossary can: its meaning in a bracket behind the first use, the dek's too, whose
    words the writer may not change ("a 13.5% manufacturing margin" was in the locked dek of test 34; three calls could not explain it
    in the body, E-227). A bracket that opens a new problem is taken back → [what changed]"""
    import clear_copy
    said, out = {k.lower(): v for k, v in clear_copy.terms().items()}, []
    for n, s in enumerate(spec["slides"][:-1], 1):
        for term in [m[1] for x in bad(n) if (m := re.match(r"'([^']+)' unexplained", x)) and m[1] in said] if n > 1 else []:
            before = set(bad(n))
            for box, key in [(s, "dek")] + [(s[k], i) for k in ("copy", "bullets", "items") if isinstance(s.get(k), list) and not deks for i in range(len(s[k]))]:
                was = box.get(key) if box is s else box[key]
                hit = re.search(rf"(?i)\b{re.escape(term)}s?\b", was) if isinstance(was, str) else None
                if not hit:
                    continue
                box[key] = f"{was[:hit.end()]} ({said[term]}){was[hit.end():]}"
                if set(bad(n)) - before:
                    box[key] = was
                    continue
                if key == "dek" and (s.get("lockedCopy") or {}).get("dek") == was:
                    s["lockedCopy"]["dek"] = s["dek"]
                out.append(f"slide {n}: {term} explained in a bracket")
                break
    return out


# "a 13.5% manufacturing margin" in the plan's locked dek: the words call may not touch the line, and no room was left to explain the term
# in the body, so test 34 (evening-2026-12-21-v3) stopped after three requests. One plain word says it (E-225)
QUARTER = {"1": "first", "2": "second", "3": "third", "4": "fourth"}
MARGIN = re.compile(r"(?<!profit )(?<!Profit )(?<!interest )(?<!Interest )(?<!safety )(?<!EBITDA )(?<=[a-z0-9%] )(margins?)\b"
                    r"(?! (?:call|trading|fund|requirement|money|account|loan|of safety))(?! (?:money|call)s)")


# a first word that is an everyday word or a whole business house: "State governments", "the Adani group" are no short names. The check
# still asks the writer about these
SHARED = set("state bank indian india national life general united power oil coal union central new one great eastern western northern "
             "southern steel gold premier star sun max apollo tata adani reliance bajaj mahindra aditya birla godrej jindal hinduja".split())


def whole_names(spec):
    """"Belrise manufacturing profit margin" → "Belrise Industries manufacturing profit margin": three calls left the short name in a row's
    label and test 35 stopped on it. And "its shareholders" under a heading that names only another company belong to the post's own:
    "AE Group keeps more of its sales as profit. Its shareholders …" meant Belrise Industries' (E-229) → [what changed]"""
    import carousel
    brands = [b for c in (spec.get("practical") or {}).get("companies") or [] if len((b := carousel.LEGAL.sub("", str(c)).strip()).split()) > 1]
    out = []

    def whole(v):
        if isinstance(v, str):
            for b in brands:
                if b.split()[0].lower() not in SHARED:       # "Vedanta Oil" and "the Belrise group" name something else
                    full = " ".join(b.split()[:2])        # "Belrise's margin" → "Belrise Industries' margin"
                    v = carousel.alone(b, r"(?!\s+(?:[A-Z]|(?:group|family|companies|promoters?)\b))(['’]s\b)?").sub(
                        lambda m, x=full: x + ((m[1][0] if x.endswith("s") else m[1]) if m[1] else ""), v)
            return v
        return [whole(x) for x in v] if isinstance(v, list) else {k: whole(x) for k, x in v.items()} if isinstance(v, dict) else v
    for n, s in enumerate(spec["slides"][:-1], 1):
        if n == 1:
            continue                            # the cover's lines are the cover call's
        for k in ("kicker", "heading", "dek", "copy", "rows", "bullets", "items", "lockedCopy"):
            if k in s and (new := whole(s[k])) != s[k]:
                s[k] = new
                out.append(f"slide {n}: a company's whole name")
        dek, short = str(s.get("dek") or ""), " ".join(brands[0].split()[:2]) if len(brands) == 1 else ""
        its = re.search(r"\b[Ii]ts (shareholders|investors)\b", dek) if short else None
        if its and re.search(r"\b[A-Z][\w&]* (?:Group|Holdings?|Investments)\b", str(s.get("heading") or "")) \
                and short not in f"{s.get('heading')} {dek[:its.start()]}":
            s["dek"] = f"{dek[:its.start()]}{short} {its[1]}{dek[its.end():]}"
            if (s.get("lockedCopy") or {}).get("dek") == dek:
                s["lockedCopy"]["dek"] = s["dek"]
            out.append(f"slide {n}: whose {its[1]}")
    return out


QUARTER_POINT = re.compile(r"(?i)(?<![\d.,])0\.25(?: percentage points?|%| per ?cent)(?! ?(?:to|or|[-–]) ?\d)")


def plain_terms(slug, spec, pack, allowed):
    """terms the render's Edition copy check wants explained, put right by code (E-198) → [what changed]"""
    import edition
    import fact_pack
    import fig_meaning
    import next_day
    done = next_day.apply(spec["slides"], slug) + whole_names(spec)

    def plain(v):
        if isinstance(v, str):
            v = MARGIN.sub(r"profit \1", fact_pack.plain_points(fig_meaning.rupees(v)))
            return v if re.search(r"(?i)price[- ]to[- ]earnings", v) else re.sub(r"\bP/E\b", "price-to-earnings", v)
        return [plain(x) for x in v] if isinstance(v, list) else {k: plain(x) for k, x in v.items()} if isinstance(v, dict) else v
    for n, s in enumerate(spec["slides"][:-1], 1):
        # "Q2 margin" for the fact's "in the second quarter": the 2 was refused as a figure the fact does not hold (test 36, E-260)
        told = {q for q, w in QUARTER.items() if re.search(rf"(?i)\b{w}[- ]quarter\b", str(s.get("fact") or "")) and f"Q{q}" not in str(s.get("fact"))}
        for k in ("heading", "dek", "copy", "rows", "bullets", "items", "lockedCopy") if told else ():
            if k in s:
                s[k] = json.loads(re.sub(r"\bQ([1-4])\b", lambda m: f"{QUARTER[m[1]]}-quarter" if m[1] in told else m[0], json.dumps(s[k], ensure_ascii=False)))
        for k in ("fact", "title", "heading", "dek", "sub", "copy", "rows", "bullets", "items", "lockedCopy"):
            if k in s and (new := plain(s[k])) != s[k]:
                s[k] = new
                done += [f"slide {n}: basis points, P/E, Rs or margin in the house form"] if k != "fact" else []
        # "0.25 percentage points" for the fact's "a quarter-point rate hike": a figure the fact does not print, refused in every round (E-608)
        if re.search(r"(?i)\bquarter[- ](?:percentage[- ])?point\b", str(s.get("fact") or "")) and "0.25" not in str(s["fact"]):
            for k in ("dek", "copy", "bullets", "items"):
                if k in s and (new := json.loads(QUARTER_POINT.sub("a quarter of a percentage point", json.dumps(s[k], ensure_ascii=False)))) != s[k]:
                    s[k] = new
                    done.append(f"slide {n}: a quarter-point stays in words, as in its fact")
    if edition.applies(slug, spec):
        def bad(n):
            s = spec["slides"][n - 1]
            return [*check_all(spec, [n], pack, allowed).get(n, []), *edition.copy_errors(n, {**s, "fact": s.get("fact") or ""})]
        done += [f"slide {n}: {t} explained in a bracket" for n, t in edition.explain(spec["slides"], bad).items()]
        done += bracket_jargon(spec, bad)
    for x in dict.fromkeys(done):
        print(f"wording put right by code: {x}")
    return list(dict.fromkeys(done))


def slides_in(text):
    """{n: fields} however the answer is wrapped: {"slides": {"2": …}}, {"2": …}, {"slides": [{"n": 2, …}]} or one bare slide. A correction of
    premarket-2026-12-24-v2 came back without "slides" and 3,246 paid tokens were thrown away (E-251)"""
    out = {}

    def take(x):
        if isinstance(x, list):
            for y in x:
                take(y)
        elif isinstance(x, dict):
            if str(x.get("n") or "").isdigit():
                out.setdefault(str(x["n"]), {k: v for k, v in x.items() if k != "n"})
                return
            for k, v in x.items():
                m = re.fullmatch(r"(?:slide[ _-]?)?(\d+)", str(k), re.I)
                if m and isinstance(v, dict):
                    out.setdefault(m[1], {a: b for a, b in v.items() if a != "n"})
                elif k in ("slides", "fixes", "corrections"):
                    take(v)
    at, read = 0, json.JSONDecoder()
    while (at := min((i for i in (text.find("{", at), text.find("[", at)) if i >= 0), default=-1)) >= 0:
        try:
            x, end = read.raw_decode(text, at)
            take(x)
            at = end
        except ValueError:
            at += 1
    for m in re.finditer(r'"(\d+)"\s*:\s*(?=\{)', text) if not out else ():        # cut off or broken in one slide: the whole ones are kept
        try:
            out.setdefault(m[1], read.raw_decode(text, m.end())[0])
        except ValueError:
            continue
    return out


def ask(msg):
    """one tool-free DeepSeek call through the relay (the post budget holds there)"""
    import flash_agent
    r = flash_agent.call([{"role": "user", "content": msg}], SYSTEM, max_tokens=8000, draft_only=True, think=False)
    text = "".join(b.get("text", "") for b in r.get("content") or [] if b.get("type") == "text")
    got, u = slides_in(text), r.get("usage") or {}
    if not got:
        print(f"no slides in the answer (stop: {r.get('stop_reason')}, {len(text)} chars of text): {text[:200]!r}")
        u = {**u, "unreadable": text[:1500]}         # kept in the receipt: this answer's own words are how its cause is found
    return got, u


def gift_words(slug, n, s):
    """words of the GIFT Nifty sentence save() adds to a pre-market post's slide 2 when its body is a paragraph. Test 13 of
    premarket-2026-12-22: the call filled slide 2 to its cap, the sentence went on top (54 of 50 words) and the copy check stopped
    the post (E-124)"""
    if n != 2 or not str(slug or "").startswith("premarket-") or s.get("block") not in (None, "", "para"):
        return 0
    import gift_nifty
    r = gift_nifty.reading(slug)
    return words(gift_nifty.whose_close(gift_nifty.slide_line(r))) if r else 0


def with_gift(slug, spec):
    """slide 2 as save() will write it, so the check counts the words the slide will print"""
    if str(slug).startswith("premarket-"):
        import gift_nifty
        gift_nifty.apply(slug, spec.get("slides") or [])


def told_elsewhere(spec, n):
    """the amounts the plan's own headlines give another slide, which early_checks.closing would refuse in this body: a story slide
    leaves out the closing slide's, the closing slide every story slide's. Told with the first request, not after a refusal: slide 4 of
    premarket-2026-12-17-v2 printed the closing headline's ₹400 and two runs stopped on it (E-222)"""
    import early_checks
    slides = spec["slides"]
    if len(slides) < 5 or not 1 < n < len(slides):
        return []

    def top(s):
        return {f for k in ("heading", "dek") if (s.get("lockedCopy") or {}).get(k) for f in early_checks.money(s["lockedCopy"][k])}
    end = len(slides) - 1
    others = [slides[end - 1]] if n < end else slides[1:end - 1]
    return sorted(set().union(*map(top, others)) - top(slides[n - 1]))


def on_top(s):
    """the figures this slide's fixed heading and dek print, as they stand there. A body that told one again was the commonest correction of
    the saved runs (₹965 crore, $3,662.08, 6.17%, $320 million, ₹538): "never repeat the heading" did not name them (E-258)"""
    import editorial
    top = " ".join(str((s.get("lockedCopy") or {}).get(k) or "") for k in ("heading", "dek"))
    unit = r"(?:\s?(?:%|per cent\b|crore\b|lakh\b|million\b|billion\b|trillion\b|points\b|bps\b))?"
    return list(dict.fromkeys(m[0].strip() for m in re.finditer(r"(?:US\$|[₹$€£])?\d[\d,]*(?:\.\d+)?" + unit, top)
                              if editorial.figures(m[0]) and not re.fullmatch(r"\d{1,2}|(?:19|20)\d{2}", m[0].strip())))          # a day or a year may stand again


# a table cell that gives a size with no figure: "Index trackers · large estimated · buying by rule" (test 48, E-258)
SIZE_ONLY = re.compile(r"(?i)^(?:an? )?(?:very |quite )?(?:large|small|big|huge|significant|substantial|sizeable|considerable|strong|weak|major|minor|modest|heavy)"
                       r"(?: (?:estimated|expected|likely|amounts?|inflows?|demand|size|numbers?|buying|selling))?$")


def request(spec, nums, pack, allowed, brief, fails=None, slug=""):
    sl = spec["slides"]
    want = []
    for n in nums:
        s = sl[n - 1]
        row = {"n": n, "word_limit": copy_limit(s), "slot": s.get("slot"), "kind": s.get("kind"), "role": s.get("role") or s.get("kicker"), "cite": cites(s), "who": None if s.get("whoTold") else s.get("who"),
               "fixed_block": s.get("block") if s.get("blockFixed") else None,
               "neighbour_layouts": [x.get("layout") for x in (sl[n - 2] if n > 1 else {}, sl[n] if n < len(sl) else {}) if x.get("layout")]}
        import allocation
        if allocation.support(s):
            row["more_facts_of_this_story"] = allocation.support(s)          # fill a thin slide with these, never with another slide's story
        if s.get("follow") and s.get("type") != "end":
            row["printed_below_the_body_by_code"] = f"{s['follow']} (never write a follow line: the body tells this slide's story)"
        if s.get("lockedCopy"):
            row["keep_verbatim"] = s["lockedCopy"]
            remaining = max(0, row["word_limit"] - top_words(s) - gift_words(slug, n, s))
            if spec.get("shape") and s.get("block") in (None, "", "para"):
                from carousel import BODY_WORDS
                remaining = min(remaining, BODY_WORDS)
            row["remaining_body_words"] = remaining
            target = max(0, remaining - 4)
            row["body_target"] = target
            row["max_words_each_including_figures"] = {str(count): target // count for count in (3, 4, 5)}
            if s.get("reword"):
                row["write_this_line_again"] = {k: {"now": s.get(k), "wrong": why} for k, why in s["reword"].items()}
            if told := on_top(s):
                row["heading_and_dek_print_these_never_in_this_body"] = told
            if told := told_elsewhere(spec, n):
                row["another_slide_prints_these_never_in_this_body"] = told
        elif retold(s.get("reword")):
            row["write_new_from_this_slides_fact"] = retold(s["reword"])
        if fails:
            named = " ".join(fails.get(n) or [])
            looks = re.search(r"(?i)layout|picture|art prompt|metaphor", named)
            row["current"] = {k: s.get(k) for k in FIELDS if s.get(k) and (looks or k not in ("layout", "picture", "art", "motif"))}
            row["fix"] = fails.get(n)
            for k in () if looks else ("neighbour_layouts", "slot", "kind", "role"):
                row.pop(k, None)
            row["trim_at_least"] = max(0, visible_words(s) - row["word_limit"] + 2)
            if spec.get("shape"):
                from carousel import BODY_WORDS
                row["trim_at_least"] = max(row["trim_at_least"], body_words(s) - BODY_WORDS + 2 if body_words(s) > BODY_WORDS else 0)
            if s.get("lockedCopy"):
                row["body_target"] = max(0, row["remaining_body_words"] - 4)
            if (keep := must_stay(s, clear_copy.spans_elsewhere(sl[:-1], pack).get(n))) and any(TOO_LONG.search(x) for x in fails.get(n) or []):
                row["must_stay_in_the_body"] = keep
                if (top := row.get("body_target") or 0) >= 12:
                    row["body_words_at_least"] = top * 2 // 3
        want.append(row)
    used = {c for n in nums for c in cites(sl[n - 1])}
    clear = clear_copy.on(slug)
    table = [{"id": k, "text": v.get("text"), "status": v.get("status", "OK"), **(clear_copy.context(v) if clear else {})} for k, v in pack.items() if k in used or not used]
    if fails and not any("current" in r and "layout" in r["current"] for r in want):
        return fix_request(spec, nums, table, want, slug, clear)
    vis = "\n\n".join(brief[n] for n in nums if n in brief)
    from editorial_trial import voice_hints
    import edition_clock
    when = edition_clock.line(slug)
    again = (("Lines named under write_new_from_this_slides_fact come back too. " if any(retold(sl[n - 1].get("reword")) and not sl[n - 1].get("lockedCopy") for n in nums) else "")
             + ("One exception: a line under write_this_line_again comes back too, new, from the slide's own fact, with what is wrong put right. "
                if any(sl[n - 1].get("reword") and sl[n - 1].get("lockedCopy") for n in nums) else ""))
    return (f"{voice_hints()}\nFor keep_verbatim fields, omit heading and dek in your reply. They are locked. {again}Body only: stay below body_target. Count ALL cells including changes. Never repeat the heading or dek. Use a short para for tight space unless the role requires a list. Keep every required story. No numeric prefixes on numbered items.\n"
            f"{clear_copy.words_text(spec, nums, pack) if clear else ''}"
            f"{event_words.rules(slug, [x for n in nums for x in event_words.facts_of(spec['slides'][n - 1], pack, False)]) if event_words.on(slug) else ''}"
            f"Post: {spec.get('title') or spec.get('slug')} ({spec.get('kind')}, {spec.get('date')}).\n{when and when + chr(10)}"
            f"Story: {json.dumps(spec.get('structure') or spec.get('story') or '', ensure_ascii=False)[:600]}\n"
            f"Allowed layouts: {', '.join(allowed)}\n\nFact table:\n{json.dumps(table, ensure_ascii=False, indent=0)}\n\n"
            f"Slides to {'fix (change only what each fix line names)' if fails else 'write'}:\n"
            f"{json.dumps(want, ensure_ascii=False, indent=0)}\n\nVisual brief:\n{vis or '(none: choose the picture yourself)'}\n\n"
            "Return the JSON object now.")


KEEP = ("A slide with must_stay_in_the_body was right and only too long. Shorten the sentences around those words: every one of them comes back, "
        "with its explanation, and the body keeps at least body_words_at_least words. A body cut down to fragments is a fault too.\n")


def must_stay(s, elsewhere=None):
    """what a reader needs of a body that is only too long: its spelled-out abbreviations, its lengths of time and the line that says what a
    trade word is. Told the limit alone, the writer cut 46 words to 18 and "variable-rate repo (VRR)", "over the past two weeks" and
    "certificates of deposit" went: the first paid review asked for all three (evening-2026-12-21-v5, E-400).
    Not what the heading or the dek prints, nor a length of time another slide tells (elsewhere): the same request asks for those to go"""
    import editorial
    key = {"bullets": "bullets", "numbered": "items", "rows": "rows"}.get(s.get("block"), "copy")
    lines = [x if isinstance(x, str) else " ".join(str(v) for v in x.values() if isinstance(v, str)) for x in s.get(key) or [] if isinstance(x, (str, dict))]
    text = " . ".join(lines)
    out = [m[0].strip() for m in re.finditer(r"(?:\b[\w-]+ ){1,4}\([A-Z][A-Za-z]{1,5}\)", text)]
    gone = {*clear_copy.spans(f"{s.get('heading')} . {s.get('dek')}"), *(elsewhere or {})}
    out += [say for k, say in clear_copy.spans(text).items() if k not in gone]
    terms = json.loads((ROOT / "studio/glossary.json").read_text())["terms"]
    for line in (x for l in lines for x in re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", l)):
        if any(re.search(rf"(?i)\b{re.escape(t)}s? (?:(?:is|are|means?) (?!\S*\d)|{editorial.DOES})", line) for t in terms) or \
                len(line.split()) >= 6 and re.match(r"(?:An? )?[\w-]+(?: [\w-]+){0,2} (?:is|are|means) (?:an? |money |what )(?!\S*\d)", line):
            out.append(f"the meaning told in “{line}”")
    return list(dict.fromkeys(out))[:5]


def fix_request(spec, nums, table, want, slug, clear):
    """a correction asks for the wrong words alone. The first request went out again whole, and the picture, its prompt, the layout and
    five answers came back for every slide: the corrections of premarket-2026-12-24 took 9,300 of its 15,300 tokens (E-214)"""
    import edition_clock
    when = edition_clock.line(slug)
    terms = clear_copy.words_text(spec, nums, {r["id"]: r for r in table}).removeprefix(clear_copy.WORD_RULES) if clear else ""
    return ("CORRECTION. Change only what each fix line names. For each slide return only the fields you change: the body field of its block (`copy`, "
            "`bullets`, `items` or `rows`, always the whole body), and `kicker`, `heading` or `dek` when a fix names it. Leave out every other field "
            "and any `answers`: they stay as they are.\nWhat stands in keep_verbatim is locked. The figures and lines of heading and dek never come "
            "back in the body. Count every word of the body: stay at or below body_target.\n"
            f"{KEEP if any('must_stay_in_the_body' in r for r in want) else ''}"
            f"{terms}{event_words.rules(slug, [x for n in nums for x in event_words.facts_of(spec['slides'][n - 1], {}, False)]) if event_words.on(slug) else ''}"
            f"{when and when + chr(10)}Fact table:\n{json.dumps(table, ensure_ascii=False, indent=0)}\n\n"
            f"Slides to fix:\n{json.dumps(want, ensure_ascii=False, indent=0)}\n\nVisual brief: unchanged.\n"
            f'Return the JSON object now: {{"slides": {{{", ".join(f"{chr(34)}{r["n"]}{chr(34)}: {{…}}" for r in want)}}}}}')


def fit_body(s):
    """Remove redundant wording only. Never truncate a row, number, required item or qualifier."""
    if visible_words(s) <= copy_limit(s):
        return
    key = {"bullets": "bullets", "para": "copy", "numbered": "items"}.get(s.get("block"))
    if not key or not isinstance(s.get(key), list):
        return
    seen = {x.strip() for x in (s.get("heading"), s.get("dek")) if isinstance(x, str)}
    unique = []
    for item in s[key]:
        if isinstance(item, str):
            if item.strip() in seen:
                continue
            seen.add(item.strip())
        unique.append(item)
    if unique and not s.get("blockFixed") and len(unique) >= (1 if key == "copy" else 3):
        s[key] = unique


LOST = re.compile(r"\b(?:fell|lost|shed|dropped|slid|plunged|tumbled)(?: by)? (\d+(?:\.\d+)?%)(?! (?:of|to|from)\b)")
OTHER_BASE = re.compile(r"(?i)\b(?:of|per|share|margin|sales|profits?|revenue|income|orders?|output|volumes?|exports?|imports?|demand|users?|yields?|inflation|stake)\b")


def of_what(text):
    """"AMD lost 8% on Tuesday" → "AMD lost 8% of its value on Tuesday": the Plain English gate asks "% of what?" of a price move, and two
    calls in a row left it out. Only a one-figure fall with no other base in its sentence; the figure and its sign stay (E-147)"""
    if not isinstance(text, str):
        return text
    parts = re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", text)
    return " ".join(LOST.sub(r"lost \1 of its value", x) if x.count("%") == 1 and not OTHER_BASE.search(x) else x for x in parts)


def free_layout(s, slides):
    """a layout no neighbour has: the slide's own when it is free, else one the post has not used, else the least used"""
    i = next(k for k, x in enumerate(slides) if x is s)
    near = {x.get("layout") for x in slides[max(0, i - 1):i] + slides[i + 1:i + 2]}
    if s.get("layout") and s["layout"] not in near:
        return s["layout"]
    used = [x.get("layout") for x in slides]
    return min((x for x in layouts() if x not in near), key=lambda x: (used.count(x), x))


def real_picture(s, had):
    """a metaphor where the audit wants the real thing never replaces the plan's own valid picture: run 3 of premarket-2026-12-23 had
    four good pictures planned, was given four metaphors twice, and stopped (E-147)"""
    import grammar
    if not grammar.picture_problem(s) or grammar.picture_problem({**s, "picture": had["picture"]}):
        return
    s["picture"] = had["picture"]
    pic = s["picture"]
    s["art"] = had["art"] or (f"{pic['subject']}, {pic.get('medium') or 'editorial photograph, natural light'}, one clear subject, "
                              "no text, numbers or logos")


# a sentence that limits a claim is never the one to go
LIMITS = re.compile(r"(?i)\b(?:not|never|no|may|might|could|but|however|although|unless|only|estimates?|expects?|about|so far)\b|n't")


TOO_LONG = re.compile(r"words on the slide|three lines hold|a dek sentence of \d+ words|dek [12] sentence(?:s|\(s\))? / \d+ words")


# a body over its room often says the heading's figure once more: the sentence that says it is the one to go, so both faults are one (E-513)
TOLD_TWICE = re.compile(r"appears in both")


def only_long(lines):
    """nothing is wrong but the length, a figure told twice beside it included"""
    return any(TOO_LONG.search(x) for x in lines) and all(TOO_LONG.search(x) or TOLD_TWICE.search(x) for x in lines)


# "the previous record of ₹1.76 lakh crore in 2025" on the slide after the one that gives that figure: "the previous record" says it whole.
# Only a figure the check names as told elsewhere goes, and only after a word that points back (midday-2026-12-26-v6 slide 7, E-554)
TOLD_ELSEWHERE = re.compile(r"already said on slide \d+|^\S+ is already on slide \d+")
POINTS_BACK = re.compile(r"(?i)(\bthe (?:previous|earlier|last|prior|old) (?:record|peak|high|low|level|total))( (?:of|at) (₹|\$|Rs\.? ?)?([\d.,]*\d)(?: ?(?:%|(?:lakh crore|crore|lakh|billion|million|bn|mn)\b))?"
                         r"(?:,? in (?:FY ?)?\d{2,4}\b)?)")


def drop_told(s, look):
    """a figure another slide has told leaves the dek or body where its sentence points back to it → what changed; undone when it does not
    clear that fault or opens another"""
    was = look() or []
    told = [x for x in was if TOLD_ELSEWHERE.search(x)]
    out = []
    for key in ("dek", "copy") if told else ():
        lines = s.get(key) if isinstance(s.get(key), list) else [s.get(key)]
        for i, line in enumerate(lines):
            m = POINTS_BACK.search(line) if isinstance(line, str) else None
            if not m or not any(re.search(rf"(?<![\d.]){re.escape(m[4])}(?![\d.]*\d)", x) for x in told):
                continue
            new = line[:m.end(1)] + line[m.end():]
            had = s[key]
            s[key] = [*lines[:i], new, *lines[i + 1:]] if isinstance(had, list) else new
            now = look() or []
            if len(now) < len(was) and not [x for x in now if x not in was and not TOO_LONG.search(x)]:
                if key == "dek" and (s.get("lockedCopy") or {}).get("dek") == line:
                    s["lockedCopy"]["dek"] = new
                out.append(f"“{m[2].strip()}” goes from the {key}: another slide has told it")
                was, lines = now, s[key] if isinstance(had, list) else [new]
            else:
                s[key] = had
    return out


def long_paragraph(s):
    """the lines of a paragraph that needs more than the render's gate "Paragraphs" allows, else 0 (compose.py joins its entries)"""
    import compose
    import grammar
    body = s.get("copy")
    if s.get("type") in ("cover", "end") or s.get("block") != "para" or not isinstance(body, list) or not all(isinstance(x, str) for x in body):
        return 0
    n = compose.para_lines(" ".join(x for x in body if x not in (s.get("heading"), s.get("dek"))))
    return n if n > grammar.PARA_LINES else 0


TAIL = re.compile(r",\s+(?:which|as|while|after|with|amid|helped|leaving|adding|making)\s[^,.;\d]*(?=[.]?$)")


def without_tail(x):
    """the sentence without its last side clause ("…, which businesses feel first"); one with a figure or a limit in it stays"""
    m = TAIL.search(x)
    return x[:m.start()] + x[m.end():] if m and not LIMITS.search(m[0]) and len(x[:m.start()].split()) >= 5 else x


TIGHT = [(re.compile(a, re.I), b) for a, b in (
    (r"\bpaid a dividend (?=(?:at least )?(?:once|twice|(?:two|three|four) times|every|each)\b)", "paid dividends "),
    (r"\bsince the (?:year began|(?:start|beginning) of (?:the|this) year)\b", "this year"), (r"\bin order to\b", "to"), (r"\ba total of (?=[₹$€£\d])", ""),
    (r"\bdue to the fact that\b", "because"), (r"\bas well as\b", "and"),
    (r"\b(?<=second )(half\b.* than) in the first half\b", r"\1 the first"),
    (r"^the (?:increase|rise|gain) is (?=\d)", "Up "), (r"^the (?:decrease|fall|drop|decline) is (?=\d)", "Down "),
    (r"\bahead of (?=(?:[\w'’-]+ ){0,3}(?:data|figures|results|earnings|meeting|decision|budget|vote|holidays?|report)\b)", "before "))]


def tight(x):
    """the same sentence in fewer words. The last correction of test 43 came back one word over and the slide lost all three bullets (E-254)"""
    for pat, new in TIGHT:
        x = pat.sub(new, x)
    return x[:1].upper() + x[1:]


def ties(slug, spec, n, articles):
    import fact_ties
    if post_budget.phase_on(fact_ties.SWITCH, slug) and fact_ties.own_line(spec["slides"][n - 1], facts_file(slug), articles):
        return ["the body tied what no fact ties, the plan's own line takes its place"]
    return []


def facts_file(slug):
    """the confirmed facts with what stands beside them (background, why, compare)"""
    try:
        return [f for f in json.loads((folder(slug) / "facts.json").read_text()).get("facts") or [] if f.get("status") == "OK"]
    except (OSError, ValueError):
        return []


def fitted_deks(slug, spec, nums, check):
    """a planned dek left to the writer for its length alone keeps the planner's words, shorter, with nothing it says lost
    (engine/short_sentences.py) → what changed. The writer then writes the body only, and answers already paid for are judged under it"""
    import grammar
    import short_sentences
    done = []
    for n in nums if post_budget.phase_on(short_sentences.SWITCH, slug) else ():
        s = spec["slides"][n - 1]
        ask = (s.get("reword") or {}).get("dek") or []
        was = str(s.get("dek") or "")
        if not was or not ask or not all("a dek sentence of" in str(x) for x in ask) or not s.get("lockedCopy"):
            continue
        new = short_sentences.fit_dek(was, grammar.DEK_SENT_WORDS, s.get("heading") or "", short_sentences.printed(spec["slides"], (n, "dek")))
        if not new or new == was:
            continue
        before = check(n) or []
        s["dek"] = new
        if [x for x in check(n) or [] if x not in before and "in a sentence of the body" not in x]:      # a group the body has yet to name is the writer's
            s["dek"] = was
            continue
        s["lockedCopy"]["dek"] = new
        s["reword"] = {k: v for k, v in s["reword"].items() if k != "dek"}
        done.append(f"slide {n}: the planner's dek fits in fewer words, nothing it says lost: {new}")
    return done


def shorter_rows(n, s, check):
    """a table over its room: brackets and side clauses go, then the last row that holds no figure and no limit, two rows at least stay"""
    had = s["rows"]

    def each(f, rows):
        return [{k: f(v) if k in ("value", "change", "text") and isinstance(v, str) else v for k, v in r.items()} for r in rows]
    tidy = each(lambda v: without_tail(re.sub(r"\s*\([^()]*\)", "", v)), had)
    tries = [tidy]
    for rows in (had, tidy):
        spare = [i for i, r in enumerate(rows) if not re.search(r"\d", " ".join(map(str, r.values()))) and not LIMITS.search(" ".join(map(str, r.values())))]
        left = rows
        for i in reversed(spare):
            if len(left) > 2:
                left = left[:i] + left[i + 1:]
                tries.append(left)
    for rows in tries:
        s["rows"] = rows
        if rows != had and visible_words(s) <= copy_limit(s) and not check():
            print(f"slide {n}: table shortened by code to {visible_words(s)} words")
            return True
    s["rows"] = had
    return False


WHEN_FIRST = re.compile(r"(?:For|In|On|By|At the end of) ((?:the )?(?:H[12] |Q[1-4] )?(?:FY ?\d\d|20\d\d|\d{1,2} [A-Z][a-z]+|[A-Z][a-z]+ \d{1,2}|(?:Mon|Tues|Wednes|Thurs|Fri)day)), (?=\w)")


# "After December's gold price fall, watch whether …" was two words over, three calls in a row (evening-2026-12-26-v2 slide 7, E-559)
SIDE_FIRST = re.compile(r"(?:After|Following|With|Amid|As) [^,.;:\d]{3,60}, (?=[a-z])")


def leans_back(lines, i):
    """the sentence after this one says "it" or "them" of something named here: alone, it means nothing. "The CareEdge industry report puts it
    at 33 days" stood without the sentence that named the cash cycle (midday-2026-12-25-v4, E-457)"""
    return i + 1 < len(lines) and bool(re.search(r"(?<=[a-z] )(?:it|them)\b", lines[i + 1])
                                       or clear_copy.points_at_nothing(lines[i + 1], " ".join(lines[:i])))          # "That range is …" (E-604)


def to_the_story(slides, n, faults):
    """what a line only points at is put right in the words of the slides: the company for "a refiner", and a body sentence that points at
    nothing, or at the next slide, goes when another one is left (E-604) → [what changed]"""
    s, out = slides[n - 1], []
    was = len(faults() or [])
    for at, who in clear_copy.named_next(slides, n):
        for box in (s, s.get("lockedCopy") or {}):
            for k in ("dek", "copy", "openLine"):
                v = box.get(k)
                if v:
                    box[k] = [x.replace(at, who) if isinstance(x, str) else x for x in v] if isinstance(v, list) else str(v).replace(at, who)
        out.append(f"“{at}” is {who}")
    if s.get("block") == "para" and isinstance(s.get("copy"), list) and all(isinstance(x, str) for x in s["copy"]):
        had, above = s["copy"], f"{s.get('heading') or ''} {s.get('dek') or ''} "
        left, gone = [], []
        for x in [y for line in had for y in re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", line.strip()) if y]:
            limit = LIMITS.search(x) or re.search(r"(?i)\b(?:if|until)\b", x)        # a warning is asked for anew, never dropped
            (gone if not limit and (clear_copy.points_at_nothing(x, above + " ".join(left)) or clear_copy.ABOUT_THE_POST.search(x)) else left).append(x)
        if gone and left:
            s["copy"] = [" ".join(left)] if len(had) == 1 else left
            if len(faults() or []) > was:
                s["copy"] = had
            else:
                out += [f"“{x[:60]}” points at nothing on the slide" for x in gone]
    return out


def untold(line, above):
    """a line without the phrase between two commas that the headline or dek above it says already: "short loans it auctions to banks, of
    different durations, over its other tools" under "RBI to favour repo loans of different durations". A phrase with a figure, a name, a
    "not", or that opens the next clause stays"""
    stem = lambda x: {w[:5] for w in re.findall(r"[a-z]{4,}", x.lower())}  # noqa: E731
    for m in re.finditer(r", (of|with|in|on|from|for|at) ([a-z][a-z '’-]{3,60}),(?= )", line):
        if stem(m[2]) and stem(m[2]) <= stem(above) and not re.search(r"\b(?:not|no|never|without|only|and|or)\b", m[2]):
            return line[:m.start()] + line[m.end():]
    return line


def shorten(spec, n, check):
    """a body still too long after a fix call loses its least needed words by code: a bracketed aside, then whole sentences from the end.
    Only words the call added go; every check must pass on what is left. Paid midday test of 2026-12-24: four calls in a row came back
    over the limit (55 words of 50) and the post stopped (E-180)"""
    s = spec["slides"][n - 1]
    dek, spare = str(s.get("dek") or ""), re.compile(r" (?:on paper|currently|overall|as well|still)\b(?=[ .,;])")
    if spare.search(dek):                   # one word over: the dek's empty words first (E-260, the reviewer's own dek in E-233)
        s["dek"] = spare.sub("", dek)
        if visible_words(s) <= copy_limit(s) and not check():
            if (s.get("lockedCopy") or {}).get("dek") == dek:
                s["lockedCopy"]["dek"] = s["dek"]
            return True
        s["dek"] = dek
    # "For FY26, the company's profit … than reported" was two words over, three calls in a row, on a slide whose table prints FY26 (E-403)
    if (when := WHEN_FIRST.match(dek)) and when[1].lower() in json.dumps({k: s.get(k) for k in FIELDS if k != "dek"}, ensure_ascii=False).lower():
        s["dek"] = dek[when.end()].upper() + dek[when.end() + 1:]
        if not check():
            if (s.get("lockedCopy") or {}).get("dek") == dek:
                s["lockedCopy"]["dek"] = s["dek"]
            print(f"slide {n}: the dek's opening “{when[0].strip()}” goes, the slide prints it anyway")
            return True
        s["dek"] = dek
    key = {"bullets": "bullets", "numbered": "items"}.get(s.get("block"))
    if key and isinstance(s.get(key), list) and all(isinstance(x, str) for x in s[key]):       # a list loses brackets, never an entry
        had = s[key]
        asides = sorted({m for x in had for m in re.findall(r"\s*\([^()]*\)", x)}, key=len)
        tries = [t for t in [[tight(x) for x in had]] if t != had]
        tries += [[functools.reduce(lambda x, a: x.replace(a, ""), drop, x) for x in had]
                 for drop in [[a] for a in asides] + ([asides] if len(asides) > 1 else [])]
        tries += [t for t in [[without_tail(x) for x in body] for body in [had, *tries[-1:]]] if t not in (had, *tries)]
        for body in tries:
            s[key] = body
            if visible_words(s) <= copy_limit(s) and not check():
                print(f"slide {n}: shortened by code to {visible_words(s)} words")
                return True
        s[key] = had
        return False
    if s.get("block") == "rows" and isinstance(s.get("rows"), list) and all(isinstance(r, dict) for r in s["rows"]):
        return shorter_rows(n, s, check)
    if s.get("block") != "para" or not isinstance(s.get("copy"), list) or not all(isinstance(x, str) for x in s["copy"]):
        return False
    import clear_copy
    stays = lambda x: LIMITS.search(x) or clear_copy.is_gift(x)  # noqa: E731  (the GIFT Nifty line is the desk's order)
    whole = [x for line in s["copy"] for x in re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", line.strip()) if x]
    bare = [re.sub(r"\s*\([^()]*\)", "", x) for x in whole]
    asides = sorted({m for x in whole for m in re.findall(r"\s*\([^()]*\)", x)}, key=len)
    tries = [t for t in [[tight(x) for x in whole]] if t != whole]
    tries += [t for t in [[untold(x, f"{s.get('heading')} . {dek}") for x in whole]] if t != whole]
    tries += [[x.replace(a, "") for x in whole] for a in asides] if len(asides) > 1 else []        # one aside may be enough
    tries += [bare] if bare != whole else []
    for keep in ([whole, bare] if asides else [whole]):
        for i in range(len(keep) - 1, -1, -1):
            if len(keep) > 1 and not stays(keep[i]) and not leans_back(keep, i):
                tries.append(keep[:i] + keep[i + 1:])
    tries += [t for t in [[without_tail(x) for x in body] for body in [whole, bare]] if t not in (whole, bare)]
    left = list(bare)
    while (last := next((i for i in range(len(left) - 1, -1, -1) if not stays(left[i]) and not leans_back(left, i)), None)) is not None and len(left) > 1:
        left = left[:last] + left[last + 1:]              # one sentence was not enough: the next one goes too
        tries.append(left)
    had = s["copy"]
    tells = lambda x: sized(re.sub(r"(?i)\b\d+[- ](?:year|month|week|day)s?\b", "", x))  # noqa: E731  ("a 10-year streak" gives no size)
    if not tells(f"{s.get('heading')} {dek}"):              # no figure above: the sentence that gives the size goes last (E-604)
        alone = [[x] for x in whole if tells(x) and not clear_copy.points_at_nothing(x, "") and not any(stays(y) for y in whole if y != x)]
        tries += alone
        first = re.split(r"(?<=[.!?])\s+(?=[A-Z])", dek)
        for body in alone if len(first) > 1 and not LIMITS.search(first[-1]) else ():         # the dek's last sentence tells less than the figure
            s["dek"], s["copy"] = " ".join(first[:-1]), body
            if not any(visible_words({**s, "dek": dek, "copy": t}) <= copy_limit(s) for t in alone) and visible_words(s) <= copy_limit(s) and not check():
                if (s.get("lockedCopy") or {}).get("dek") == dek:
                    s["lockedCopy"]["dek"] = s["dek"]
                if s.get("openLine") == first[-1]:
                    s["openLine"] = body[-1]
                print(f"slide {n}: “{first[-1][:60]}” goes from the dek, so the sentence with the slide's figure stays")
                return True
            s["dek"], s["copy"] = dek, had
        tries = sorted(tries, key=lambda body: not tells(" ".join(body)))
    for body in tries:
        s["copy"] = [" ".join(body)] if len(had) == 1 else body
        if visible_words(s) <= copy_limit(s) and not check():
            print(f"slide {n}: shortened by code to {visible_words(s)} words")
            return True
    s["copy"] = had
    # last: the dek's opening side clause, which holds no figure and no limit (E-559)
    m = SIDE_FIRST.match(dek)
    if m and not LIMITS.search(m[0]) and len(dek[m.end():].split()) >= 7:
        s["dek"] = dek[m.end()].upper() + dek[m.end() + 1:]
        for body in [had, *([" ".join(b)] if len(had) == 1 else b for b in tries)]:
            s["copy"] = body
            if visible_words(s) <= copy_limit(s) and not check():
                if (s.get("lockedCopy") or {}).get("dek") == dek:
                    s["lockedCopy"]["dek"] = s["dek"]
                print(f"slide {n}: the dek's opening “{m[0].strip()}” goes, {visible_words(s)} words are left")
                return True
        s["dek"], s["copy"] = dek, had
    return False


def length_note(slug, n, s):
    """the exact room of a slide that is still too long after three calls (premarket-2026-12-23 slide 7: 42 words of 38, E-153)"""
    room = copy_limit(s) - top_words(s) - gift_words(slug, n, s)
    if visible_words(s) <= copy_limit(s) or room < 6:
        return []
    bare = "" if must_stay(s) else "; leave out explanations in brackets"            # not beside "variable-rate repo (VRR) stays" (E-400)
    if s.get("block") == "bullets":
        return [f"exactly 3 bullets, each at most {room // 3} words, every word counted{bare}"]
    return [f"the whole body at most {room} words, every word counted{bare}"]


def cleaned(v):
    """an answer without its empty cells: test 20 (2026-12-23) got "change": null in every row and slides 2, 3 and 5 printed "None"
    (E-156)"""
    if isinstance(v, dict):
        return {k: x for k, x in ((k, cleaned(x)) for k, x in v.items()) if x not in (None, "", [], {})}
    if isinstance(v, list):
        return [x for x in map(cleaned, v) if x not in (None, "", [], {})]
    if isinstance(v, str):
        import fig_meaning
        v = untagged(v)
        return None if v.strip().lower() in ("none", "null", "n/a", "-", "—", "") else fig_meaning.ranges(fig_meaning.rupees(v))
    return v


TAG = re.compile(r"\s*</?(?:br|p|b|i|u|em|strong|span|div|sup|sub|small|mark|li|ul|ol|td|tr|h\d)\b[^<>]{0,80}>\s*", re.I)


def untagged(v):
    """a slide's words hold no markup: “44.9%</br>” was printed as it stands (midday-2027-01-01-v2, slide 2, E-707). “< 5%” is no tag"""
    return re.sub(r"\s+([,.;:!?%])", r"\1", TAG.sub(" ", v)).strip() if isinstance(v, str) and TAG.search(v) else v


def no_tags(spec):
    """the same for words saved before that rule, the plan's own table included → what changed"""
    import grammar
    done = []

    def walk(x, n, public=False):
        for k, v in list(x.items() if isinstance(x, dict) else enumerate(x)):
            shown = public or isinstance(k, str) and k in grammar.PUBLIC
            if isinstance(v, str) and shown and untagged(v) != v:
                x[k] = untagged(v)
                done.append(f"slide {n}: '{v[:30]}' → '{x[k][:30]}'")
            elif isinstance(v, (dict, list)):
                walk(v, n, shown)
    for n, s in enumerate(spec.get("slides") or [], 1):
        walk(s, n)
    return done


UNIT_AFTER = r"(?:\s*(?:%|(?:per cent|points?|lakh crore|crore|lakh|bps|billion|million|trillion|bn|mn|cr)\b))?(?:\s+(?:rupees|dollars|euros)\b)?(?:\s+(?:per|a|an)\s+(?:ounce|barrel|share|dollar|unit|tonne|kg|gram))?"


BARE_MONEY = re.compile(r"(?i)(?<!\d)(?<!lakh)(?<!crore)(?<!million)(?<!billion)(?<!trillion)\s(?:rupees|dollars)\b")
OF_VALUE = re.compile(r"\s+of (?:its|their|the)(?: \w+){0,2} (?:value|price)\b", re.I)          # what of_what() adds behind the %
BROKEN = re.compile(r"(?i)\b(?:fell|rose|lost|gained|dropped|climbed|slid|shed|jumped|is|was|were|at|to|by|near|around|about|up|down|and|or|than|from|"
                    r"below|above|with|the|an?)(?:\s+(?:of|or|and|to(?=[,.;])|per)\b|\s*[,.;]|\s*$)|,\s+(?:of|or|and to|per)\b|\bof\s*[,.;]|\bof (?:of|on|in|at|to)\b|\bfrom to\b"
                    # "November inflation reached of prices measured a year earlier": a verb left without its figure (test 43, E-254)
                    r"|\b(?:reached|hit|hits|touched|topped|crossed|exceeded|totalled|totaled|equals|equalled|cost|costs|paid|pays|raised|worth)(?:\s+(?:of|above|below|for|or|per|from)\b|\s*[,.;]|\s*$)|"
                    # "accounts registered with NSE crossed as of December 17": the mark that was crossed is gone (E-378)
                    r"\b(?:reached|hit|topped|crossed|exceeded|surpassed)\s+(?:as of|on|in|by|at|last|this)\b|\b(?:accelerated|eased|cooled|slowed|closed|ended)\s+of\b")


MOVED = r"(?:rose|rises?|fell|falls?|climb(?:ed|s)?|drop(?:ped|s)?|declined?|slid|slipped|slumped|sank|jump(?:ed|s)?|surged|soared|rall(?:ied|ies)|advanced|gained|eased|dipped|plunged|tumbled|rebounded|recovered|retreated|weakened|strengthened)"
STANDS_WITHOUT = re.compile(rf"(?i)\b{MOVED}(?: (?:further|again|back|slightly|sharply|together|only))?$|\bshort(?: of)?$")      # "fell 4% on Tuesday" → "fell on Tuesday"
OWNER_WORD = re.compile(r"(?i)\b(?:the|its|their|his|her|this|that|a|an)$")                                  # "the ₹341 crore order" → "the order"
# the thing a leading figure only sizes. A verb there makes the figure the subject: "The 8% covers homes only" lost it (E-389)
SIZED = re.compile(r"(?i)(?:[a-z-]+(?<!s)(?<!ed) )?(?:order|contract|deal|rise|fall|drop|gain|jump|climb|decline|increase|decrease|cut|hike|surge|slide|slump|rally|loss|profit|stake|issue|offer|"
                   r"sale|purchase|buyback|loan|debt|fine|penalty|tax|duty|tariff|levy|fee|plan|project|investment|fund|bid|payment|dividend|premium|discount|rate|limit|cap|target|"
                   r"share|shortfall|deficit|surplus|gap|plant|programme|acquisition|takeover|bond|move|swing|return|yield)s?\b(?! (?:the|its|their|a|an)\b)")
LEVEL_WORD = re.compile(r"(?i)\b(?:reached|hit|touched)$")                                                  # the sentence is finished below


def may_go(before, gone, after):
    """a figure leaves a sentence only from a place where the sentence is whole without it; anywhere else it is essential there, and the
    writer words the line again (Archit 25 Dec 23:23 IST, after "Certificates of deposit worth rupees mature", E-387)"""
    before, after = before.rstrip(), after.lstrip()
    if re.match(r"\s*or\b", gone) or re.search(r"(?i)\b(?:sits?|is|are|was|were|trades?|traded|stands?|closed)$", before) and re.match(r"(?:below|above)\b", after):
        return True                                                             # "97.35 points or 0.38%" · "sit 7% below their issue price"
    if re.match(r"\s*to\b", gone) and re.search(rf"(?i)\b{MOVED} (?:by )?[₹$]?\d[^,;]*$", before):          # "rose 1.3% to $3,706" keeps its move
        return True
    # "ended up 15.6% at ₹279 on Monday": the move says it all, the price beside it only repeats the heading (E-392)
    if re.match(r"\s*at\b", gone) and re.search(rf"(?i)\b(?:up|down|higher|lower|{MOVED})(?: by)? \d[\d.]*%$", before):
        return bool(re.match(r"(?:[,.;]|$|(?:on|in|after|as|and|from|when|while)\b)", after))
    if STANDS_WITHOUT.search(before):
        return not re.match(r"(?i)(?:[a-z]*rupees|dollars|times|shares|of (?!its|their|the)|to\b(?! (?:its|their|the|a)\b)|more|less|higher|lower|and\b|or\b)", after)
    if OWNER_WORD.search(before):
        return bool(SIZED.match(after))
    return bool(LEVEL_WORD.search(before) and re.match(r"(?:of [^,.;\d]*)?,? ?(?:above|below)\b", after))


def other_figure(value, top):
    """"6.7 trillion rupees ($72.6 billion)" under a heading that says 6.7 trillion → "$72.6 billion"; "" when the value has no such second figure"""
    import editorial
    m = re.fullmatch(r"([^()]+?) \(([^()]*\d[^()]*)\)", value.strip())
    if not m:
        return ""
    a, b = (set(editorial.figures(x)) for x in m.groups())
    return m[2] if a & top and b and not b & top else ""


def without_echo(text, top):
    """a line of three sentences or more without the one whose only figure stands in the heading: "By 23 December it had shed more than 3%
    that week" under "Philadelphia Semiconductor Index drops more than 3% for the week" cost two more answers and then the stage
    (evening-2026-12-27-v6 slide 5, E-608). Kept when it holds another figure or a limit, or when the next sentence points back to it"""
    import editorial
    lines = [x for x in (text.split("\n") if "\n" in text else re.split(r"(?<=[.!?])\s+(?=[A-Z₹$])", text)) if x]
    for i, x in enumerate(lines) if len(lines) > 2 else ():
        figures = set(editorial.figures(NO_SIZE.sub("", x)))
        after = lines[i + 1] if i + 1 < len(lines) else ""
        if figures and figures <= top and not LIMITS.search(x) and not leans_back(lines, i) and not POINTS_TO_LAST.match(after):
            return ("\n" if "\n" in text else " ").join(lines[:i] + lines[i + 1:])
    return text


POINTS_TO_LAST = re.compile(r"(?i)(?:it|its|they|their|this|that|these|those|he|she|so|but|yet|still|however|also|instead|then)\b")


def heading_echo(s):
    """a body line that repeats the heading's or dek's figure loses that figure (test 21, third try, 2026-12-24: five DeepSeek rounds
    wrote "to $3,706.70 per ounce" under the heading "Spot gold climbs to $3,706.70 per ounce" and the slides stage stopped, E-182).
    The words around it stay; a line left with too few words goes when another line remains. → what changed, in plain words"""
    import editorial
    top = {k for f in ("heading", "dek") for k in editorial.figures(" ".join(str(s.get(f) or "").replace("*", "").split()))}
    out, kept = [], []
    rows = s.get("rows") if s.get("block") == "rows" and isinstance(s.get("rows"), list) else []
    for r in [r for r in rows if isinstance(r, dict) and not r.get("change") and top & set(editorial.figures(str(r.get("value") or "")))]:
        # a row with another figure keeps that one, and the last amount of a table and a step of a scale ("Up to ₹2.5 lakh · 85%") never go: "6.7 trillion rupees ($72.6 billion)" left
        # with its row, and "Certificates · maturing" and "Paying · bank treasuries" were printed alone (evening-2026-12-21-v5)
        if left := other_figure(str(r["value"]), top):
            out.append(f"row “{r.get('name')} {r['value']}” → {left}")
            r["value"] = left
            continue
        rest = [x for x in s["rows"] if x is not r and isinstance(x, dict)]
        if any(re.search(r"\d", str(x.get("value") or "")) for x in rest) and not re.search(r"\d", str(r.get("name") or "")) and \
                len(s["rows"]) > 2 and len(str(r.get("name") or "").split()) + len(str(r["value"]).split()) >= 4:       # "Drop in points · 349.60"
            s["rows"] = [x for x in s["rows"] if x is not r]
            out.append(f"row “{r.get('name')} {r['value']}”")
    if not top or not isinstance(s.get("copy"), list):
        return out
    for line in s["copy"]:
        text = str(line)
        if re.search(r"%\s+vs\s+(?:open|previous close)", text, re.I):         # the market line the audit reads, as editorial.copy_issues
            kept.append(line)
            continue
        new, whole = text, True
        for m in reversed(list(re.finditer(r"(?<![\w.])([+-]?\d(?:,?\d)*(?:\.\d+)?)", text.replace("−", "-")))):
            unit = re.match(r"\s*(?:%|per cent|points?\b|lakh crore\b|crore\b|lakh\b|bps\b)?", text[m.end():], re.I)
            if not any(k in top - editorial.reached(text) for k in editorial.figures(text[m.start():m.end() + unit.end()])):      # "Nifty 50 fell 97.35": 50 stays
                continue
            tail = re.match(UNIT_AFTER, text[m.end():], re.I)
            head = re.search(r"(?:\s+(?:to|at|of|by|or|near|around|about))?\s*(?:US\$|\$|₹|Rs\.?\s?)?$", text[:m.start()], re.I)
            start, end = head.start(), m.end() + (tail.end() if tail else 0)
            rest = text[end:]
            kept_whole = False
            if (of := OF_VALUE.match(rest)) and "%" in text[m.end():end]:         # "fell 8% of its value on Tuesday" → "fell on Tuesday"
                end += of.end()
            elif two := re.match(r"\s*(?:,|\(|or|and)\s+(?=(?:US\$|\$|₹)?\d)", rest):      # "97.35 points or 0.38%" → "0.38%"
                end, kept_whole = end + two.end(), True
            elif (aside := re.search(r",\s*$", text[:start])) and (clause := re.match(r"(?:\s+[\w'’-]+){0,4}(?=[,.;])", rest)):
                start, end, kept_whole = aside.start(), end + clause.end(), True  # ", 20% of equity," → ","
            whole = whole and (kept_whole or may_go(new[:start], new[start:end], new[end:]))
            new = new[:start] + (" " if new[end:end + 1].isalnum() or new[end:end + 1] in "₹$" else "") + new[end:]
        new = re.sub(r"\s+([,.;:])", r"\1", re.sub(r"\s{2,}", " ", new)).strip()
        if new != text:                                        # "reached 6.17% of …, above the band" → "was above the band" (E-254)
            new = re.sub(r"\b(?:reached|hit|touched)(?: of [^,.;\d]*)?,? (?=(?:above|below)\b)", "was ", new)
            # "inflation rose 6.17% from a year earlier" is its rate; "inflation rose from a year earlier" is another claim (test 46, E-256)
            new = re.sub(r"(?i)\b(inflation) (?:rose|climbed|increased|accelerated|gained|was up|advanced) (?:from|over|compared with) (?:a|the) year (?:earlier|ago|before),? (?=(?:above|below)\b)", r"\1 was ", new)
        # "6.7 trillion rupees" loses its rupees as well: "certificates worth rupees mature" was printed (E-382)
        if new != text and (BROKEN.search(new) and not BROKEN.search(text) or len(BARE_MONEY.findall(new)) > len(BARE_MONEY.findall(text))):   # "AMD fell of its value": the writer rewords it instead (E-214)
            new = text
        # not a safe place: the line goes when it says nothing more and another line stays, else it is left for the writer (E-387)
        if new != text and not whole and (len(new.split()) >= 5 or any(editorial.figures(re.sub(r"\b(Nifty|Sensex|S&P) \d+\b", r"\1", new)))):
            new = without_echo(text, top)
            if new == text and len(s["copy"]) > 2 and [x for x in without_echo("\n".join(map(str, s["copy"])), top).split("\n") if x == text] == []:
                new = ""
        new = re.sub(r"\b([Aa])n? (?=([a-z]))", lambda m: f"{m[1]}{'n' if m[2] in 'aeio' else ''} ", new) if new != text else new
        if new != text:
            out.append(f"{text[:60]} → {new[:60]}")
        kept.append(new if new == text or len(new.split()) >= 5 else None)
    body = [x for x in kept if x]
    s["copy"] = body if body else [x for x in s["copy"]]
    return out


PRINTS = re.compile(r"(?i)\b(?:display|show)(?:ing|s)? (?:the )?[^,.;]*?\b(?:index|indices|price|share|stock|ticker)s?(?: level| price| name| board)?s?\b")
DIGITS = re.compile(r"(?i)\b(?:glowing |bright |green |red |live )?(?:numbers|figures|digits|prices|tickers|stock names)\b")
SCREEN = re.compile(r"(?i)\b(?:screens?|monitors?|tickers?|terminals?|dashboards?|(?:index|price|stock|trading|share) boards?)\b")


def clean_art(art):
    """a picture prompt that asks for no readable names or figures: "displaying the Nifty 50 index level … Glowing numbers" bought a
    screen of invented stock names and prices, and the desk refused the slide (premarket-2026-12-18-v2 slide 4, E-213). Read when the
    words are written, never at the purchase: a changed prompt there would pay for a picture twice"""
    head = re.sub(r"(?i),?\s*\b(?:with )?no (?:readable )?(?:text|letters|numbers|words|names|logos)\b(?:(?:,| or| and)+ (?:no )?(?:text|letters|numbers|words|names|logos)\b)*",
                  "", str(art or "").strip()).strip(" ,")
    if SCREEN.search(head) or DIGITS.search(head):
        head = DIGITS.sub("unlabelled chart lines", PRINTS.sub("showing only an unlabelled candlestick chart", head))
        head = head.rstrip(". ") + ". Every screen is out of focus and holds only plain chart shapes."
    if not head:
        return art
    return head.rstrip(". ") + ". No readable text, no numbers, no names, no logos."


PEOPLE = re.compile(r"(?i)\b(?:people|person|man|men|woman|women|workers?|crowd|queue|traders?|investors?|customers?|famil(?:y|ies)|shoppers?|farmers?"
                    r"|employees?|bankers?|officials?|staff|drivers?|commuters?|child(?:ren)?|couple|students?|patients?|buyers?|sellers?|vendors?)\b")
IN_INDIA = re.compile(r"(?i)\b(?:india|indian|mumbai|delhi|bengaluru|bangalore|chennai|kolkata|hyderabad|pune|ahmedabad|dalal street|rupees?)\b")
ABROAD = re.compile(r"(?i)\b(?:america|american|china|chinese|japan|japanese|europe|european|britain|british|england|london|germany|german"
                    r"|france|french|wall street|new york|nasdaq|federal reserve|korea|korean|taiwan|singapore|dubai|uae|switzerland|swiss"
                    r"|russia|russian|ukraine|israel|iran|saudi|gulf|australia|canada|brazil|africa|vietnam|bangladesh|pakistan|sri lanka|nepal)\b"
                    r"|(?-i:\bU\.S\.|\bUSA?\b|\bUK\b)")          # the country names in capitals only: "let us look" is no place
SET_IN_INDIA = "Set in India, with Indian people and everyday Indian surroundings."


def in_india(art, slide):
    """a picture order with people that names no country is set in India: the review refused midday-2026-12-20-v3 slide 6's queue
    because it didn't look Indian, and 21 of 39 December orders with people named no place (Account 2's finding, E-420).
    A slide whose words or order name another country keeps its own place. Read when the words are written,
    never at the purchase, so no picture is paid for twice."""
    art = str(art or "")
    words = " ".join(str(v) for k, v in (slide or {}).items() if k not in ("art", "picture") and isinstance(v, (str, list, dict)))
    if not art or not PEOPLE.search(art) or IN_INDIA.search(art) or ABROAD.search(art) or ABROAD.search(words):
        return art
    return art.rstrip(" .") + ". " + SET_IN_INDIA


def lettering(slug, n, path):
    """read a bought slide picture for words and figures nobody ordered ("NIFTY 50 22,478.65" in a post that said 25,660.25); print it and
    keep it in the post's picture-text.json for the review and the report. Account 2's finding, adapted (E-338)."""
    try:
        import clip_invention
        got = clip_invention.picture_text(ROOT / path)
    except Exception as e:  # noqa: BLE001 — a report never costs the picture
        got = [f"not read: {type(e).__name__}"]
    if got is None:
        return None
    f = folder(slug) / "picture-text.json"
    try:
        book = json.loads(f.read_text()) if f.is_file() else {}
    except ValueError:
        book = {}
    book[str(n)] = {"picture": str(path), "words": got}
    f.write_text(json.dumps(book, indent=1, ensure_ascii=False) + "\n")
    if got:
        print(f"· slide {n}: the picture holds lettering nobody ordered: {', '.join(got[:8])} · report only")
    return got


def asks_for_text(art):
    """a prompt that names figures, prices or stock names to be shown, whatever its last sentence forbids"""
    return bool(PRINTS.search(str(art or "")) or re.search(r"(?i)\bglowing numbers\b", str(art or "")))


def without_follow(s):
    """slide 3's follow line is printed by code under its body. The writer gave it as the body as well: it stood there twice, in two
    colours, and the slide said nothing about its story (postmarket-2026-12-16-v2, E-372)"""
    said = str(s.get("follow") or "")
    if s.get("type") == "end" or not said.lower().startswith("follow the rupee magazine"):
        return False
    had = [k for k in ("copy", "bullets") if isinstance(s.get(k), list) and any(isinstance(x, str) and x.lower().startswith("follow the rupee magazine") for x in s[k])]
    for k in had:
        s[k] = [x for x in s[k] if not (isinstance(x, str) and x.lower().startswith("follow the rupee magazine"))]
    return bool(had)


def free_place(spec, n, had_art=None):
    """the two faults no words can put right: a neighbour's layout, and a saved picture order that asks for readable text while nothing
    is bought on it. A correction asks for words, so its answer never holds them, and two old builds stopped on them (E-444) → [what changed]"""
    sl, out = spec["slides"], []
    s = sl[n - 1]
    near = [x.get("layout") for x in sl[max(0, n - 2):n - 1] + sl[n:n + 1]]
    if s.get("layout") and s["layout"] in near and "layout" not in (s.get("lockedFields") or ()):
        was, s["layout"] = s["layout"], free_layout(s, sl)
        out.append(f"layout {was} stands next door: {s['layout']}")
    if s.get("art") and (had_art is not None and s["art"] != had_art or asks_for_text(s["art"]) and not s.get("seedreamAssets")):
        s["art"] = in_india(clean_art(s["art"]), s)
        out.append("the picture order asks for no readable text")
    return out


BODY = {"para": "copy", "bullets": "bullets", "numbered": "items", "rows": "rows"}


def own_field(s, a):
    """the answer's body stands in the field of the slide's block, and no other body stays beside it. A paragraph slide was answered as a list of
    three; the two corrections came in the right field, but the first list stayed, was read as the body, and refused the slide twice more. The
    stock split and the dividend payers both stopped on it (evening-2026-12-27-v3 and -v4 slide 4, E-613)"""
    key = BODY.get(s.get("block"))
    lines = lambda v: isinstance(v, list) and v and all(isinstance(x, str) for x in v)  # noqa: E731
    if key in (None, "rows") or not any(a.get(k) for k in BODY.values()):
        return
    if not a.get(key):
        got = next((a[k] for k in ("copy", "bullets", "items") if k != key and lines(a.get(k))), None)
        if not got or key in (s.get("lockedCopy") or {}) or key in (s.get("lockedFields") or ()):
            return
        s[key] = got if key == "copy" or len(got) > 1 else [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z₹$])", got[0]) if x]
    for k in set(BODY.values()) - {key}:
        s.pop(k, None)


def merge(spec, nums, answer):
    sl = spec["slides"]
    got = 0
    for n in nums:
        a = answer.get(str(n)) or answer.get(n)
        if not isinstance(a, dict):
            continue
        a = cleaned(a)
        s = sl[n - 1]
        a, had = dict(a), {k: s.get(k) for k in ("picture", "art")}
        neighbours = [x.get("layout") for x in (sl[n - 2] if n > 1 else {}, sl[n] if n < len(sl) else {})]
        if a.get("layout") and (a["layout"] in neighbours or a["layout"] not in layouts()):
            a["layout"] = free_layout(s, sl)
        fixed = s.get("block") if s.get("blockFixed") else None
        for k in FIELDS:
            if k not in (s.get("lockedCopy") or {}) and k not in (s.get("lockedFields") or ()) and k in a and a[k] not in (None, "", [], {}):
                s[k] = a[k]
        if fixed:
            s["block"] = fixed
        own_field(s, a)
        for k in ("rows", "items"):
            if isinstance(s.get(k), list):          # "change": null is no change, never a printed word
                s[k] = [{x: v for x, v in r.items() if v is not None} if isinstance(r, dict) else r for r in s[k]]
        real_picture(s, had)
        free_place(spec, n, had["art"] or "")
        if isinstance(s.get("copy"), list):
            s["copy"] = [of_what(x) for x in s["copy"]]
        without_follow(s)
        if s.get("lockedCopy"):
            fit_body(s)
        s["builtBy"] = "slide_build"
        got += 1
    return got


def save(slug, spec):
    import tempfile
    target = folder(slug) / "carousel.json"
    try:                         # pre-market slide 2 keeps its GIFT Nifty line from market data whatever the words call wrote
        import gift_nifty
        gift_nifty.apply(slug, spec.get("slides") or [])
    except Exception as exc:  # noqa: BLE001
        print(f"gift_nifty: {exc}")
    if any(s.get("drawn") or s.get("pictureOrder") for s in spec.get("slides") or []):
        import art_direction
        art_direction.pages(slug, spec)
    with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, delete=False) as f:
        f.write(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    Path(f.name).replace(target)


def log_row(slug, stage, calls, usage, status, notes):
    row = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "stage": stage, "agent": "engine+deepseek",
           "calls": calls, "input": usage.get("input", 0), "output": usage.get("output", 0), "status": status, "notes": notes}
    with open(folder(slug) / "stages.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")


def put_right(slug, spec, nums, pack, allowed):
    """slides already in the post that today's checks refuse get the free repairs a fresh answer gets (plan(), below) → what changed.
    Those repairs ran on the writer's new answer alone: the copy stage stopped a post over words this code mends, and a retry paid for the
    slide again. A slide that passes is never touched, and a repair stays only when it opens nothing new"""
    import claims
    import fact_pack
    import settle_words
    articles, out = list(fact_pack.source_texts(slug).values()), []
    look = lambda: check_all(spec, nums, pack, allowed)  # noqa: E731
    bad = look()
    if not bad:
        return out

    def attempt(step):
        nonlocal bad
        had = json.dumps(spec["slides"], ensure_ascii=False)
        did = step()
        if json.dumps(spec["slides"], ensure_ascii=False) == had:
            return
        for n, was in enumerate(json.loads(had), 1):            # a step that reads the whole post may only change the slides that are refused
            if n not in bad and spec["slides"][n - 1] != was:
                spec["slides"][n - 1] = was
        now = look()
        if any(settle_words.opened(bad.get(n, []), p) for n, p in now.items()):
            spec["slides"] = json.loads(had)
            return
        bad = now
        out.extend(did)

    named = lambda n, lines: [x if str(x).startswith("slide ") else f"slide {n}: {x}" for x in lines]  # noqa: E731
    attempt(lambda: plain_terms(slug, spec, pack, allowed))
    for n in sorted(bad):
        told = next((pack[c]["text"] for c in cites(spec["slides"][n - 1]) if c in pack), "")
        for step in (lambda n=n: ties(slug, spec, n, articles), lambda n=n: free_place(spec, n), lambda n=n: claims.set_right(spec["slides"][n - 1], pack), lambda n=n, t=told: claims.settle(spec["slides"][n - 1], articles, t),
                     lambda n=n: heading_echo(spec["slides"][n - 1]),
                     lambda n=n: settle_words.polish(spec, [n], lambda k: look().get(k, []), lambda k: look().get(k, []))):
            if n in bad:
                attempt(lambda n=n, step=step: named(n, step()))
        if n in bad and only_long(bad[n]):
            was = visible_words(spec["slides"][n - 1])
            if shorten(spec, n, lambda n=n: look().get(n)):
                out.append(f"slide {n}: {was} words cut to {visible_words(spec['slides'][n - 1])}")
                bad = look()
    return list(dict.fromkeys(out))


def own_line(slug, spec, n, start, todo, pack, allowed):
    """a refused slide with the plan's own body, its table or list too: tests 35 and 36 threw a good table away for three bad ones (E-260);
    then with the plan's own dek as well → what still fails on the asked slides, None when this slide is no better and stays as it was"""
    s = spec["slides"][n - 1]
    key = {"rows": "rows", "bullets": "bullets", "numbered": "items"}.get(s.get("block"), "copy")
    own = start.get(key)
    if not s.get("lockedCopy") or start.get("block") not in (s.get("block"), None, "") or not own or own == s.get(key):
        return None
    look = lambda: check_all(spec, todo, pack, allowed)  # noqa: E731
    had = json.loads(json.dumps(s))
    s[key], s["kicker"] = json.loads(json.dumps(own)), start.get("kicker") or s.get("kicker") or ""
    import deal_words
    deal_words.mend(slug, spec, pack, [n], lambda k: check_all(spec, [k], pack, allowed).get(k))          # the plan's words lose a year or a source as the writer's do (E-688)
    again = look()
    if n in again and only_long(again[n]) and shorten(spec, n, lambda: look().get(n)):
        again = look()
    if n in again and start.get("dek") and s.get("dek") != start["dek"] and not retold(start.get("reword")):
        s["dek"] = start["dek"]             # what that dek still had to explain is a bracket, which code writes (E-608)
        plain_terms(slug, spec, pack, allowed)
        again = look()
    if n in again:
        s.clear()
        s.update(had)
        return None
    return again


def earlier_answers(slug, spec, todo, free_repairs, unclear, long=None, own=None):
    """answers an earlier attempt bought and refused are judged again by today's code, before anything is asked → [slides they fill].
    Straive's dek was two words over; the fix for it was merged, and the next attempt paid three new answers that failed otherwise
    (evening-2026-12-25-v2 slide 5, E-407). An attempt's corrections build on its first answer, so they are put on in their order.
    long: takes {slide: faults} of a slide whose last answer was refused for its length alone (E-578)
    own: (n, the plan's slide) → True when the plan's own lines complete such an answer (E-608)"""
    try:
        rows = [r for r in json.loads((folder(slug) / ".paid-calls.json").read_text()).values() if r.get("step") == "slides"]
    except (OSError, ValueError, AttributeError):
        return []
    tries = {}
    for r in sorted(rows, key=lambda r: str(r.get("at"))):
        reply = r.get("refused_reply")            # an accepted answer was printed already: asked for again, it is to change
        reply = reply[0] if isinstance(reply, list) and reply else reply
        if isinstance(reply, dict):
            tries.setdefault(str(r.get("req")), []).append(reply)
    got = []
    for n in todo:
        s = spec["slides"][n - 1]
        base, spare = json.loads(json.dumps(s)), None          # spare: passes, and could be clearer, which stops no first draft either
        for replies in reversed(list(tries.values())):
            pieces, left = [], {}
            for reply in replies:
                mine = reply.get(str(n))
                about = str(((mine or {}).get("answers") or {}).get("fact") or "") if isinstance(mine, dict) else ""
                if not isinstance(mine, dict) or about and base.get("cite") and base["cite"] not in about:       # written for another fact
                    continue
                merge(spec, [n], {str(n): json.loads(json.dumps(mine))})
                left = free_repairs([n])
                pieces.append({k: json.loads(json.dumps(spec["slides"][n - 1].get(k))) for k in ("heading", "dek", "copy")})
                if n in left and long is not None:
                    long[n] = left[n]
                if n in left and own and only_long(left[n]) and own(n, base):
                    left = {}
                if n not in left:
                    if not unclear(n):
                        got.append(n)
                        break
                    spare = spare or json.loads(json.dumps(spec["slides"][n - 1]))
            if n in got:
                break
            if pieces and spare is None and n in left and from_answers(spec["slides"][n - 1], pieces[::-1], lambda n=n: free_repairs([n]).get(n), lambda n=n: unclear(n)):
                spare = json.loads(json.dumps(spec["slides"][n - 1]))          # whole sentences of the paid answers fit together (E-614)
            spec["slides"][n - 1] = json.loads(json.dumps(base))
        if n not in got and spare:
            spec["slides"][n - 1] = spare
            got.append(n)
    return got


LEANS = re.compile(r"(?i)^(?:it|its|that|this|these|those|they|their|he|she|but|so|also|and|then|yet|instead|both|such)\b|\b(?:then|too|also)\b")


def whole_parts(text):
    """the ways to print a text with whole sentences left out: none that points at a sentence that went. The longest first"""
    lines = [x for x in re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", " ".join(text.split())) if x]
    ways = []
    for k in range(len(lines), 0, -1):
        for keep in itertools.combinations(range(len(lines)), k):
            gone = [i for i in range(len(lines)) if i not in keep]
            if not any(i - 1 in gone and LEANS.search(lines[i]) for i in keep) and not any(LIMITS.search(lines[i]) for i in gone):
                ways.append(" ".join(lines[i] for i in keep))
    return ways


LEAST = re.compile(r"(?i)\b(?:at least|at most|up to|more than|less than|nearly|about|almost|over|under)\b")


def from_answers(s, said, faults, unclear):
    """the slide's words put together from what its answers and the plan already say, when every answer was refused as it stood: whole
    sentences only, the heading as it is, a locked dek too. Three paid answers for the US markets post held a good dek and a good body, never
    in one answer, and the build stopped (evening-2026-12-27-v6, E-599). → True when the slide passes"""
    if s.get("block") != "para" or not isinstance(s.get("copy"), list):
        return False
    text = lambda x: " ".join(y for y in x if isinstance(y, str)) if isinstance(x, list) else str(x or "")  # noqa: E731
    had = {k: s.get(k) for k in ("heading", "dek", "copy")}
    # a headline over its limit too: a shorter one an answer gave, never one that lost "at least" or "up to" (evening-2026-12-27-v4, E-614)
    own = str(s.get("heading") or "")
    if own and words(own) > HEAD_WORDS and "heading" not in (s.get("lockedCopy") or {}):
        heads = [tight(h) for h in dict.fromkeys([own, *(str(a.get("heading") or "") for a in reversed(said))]) if h]
        keeps = [w.lower() for w in LEAST.findall(own)]
        s["heading"] = next((h for h in heads if words(h) <= HEAD_WORDS and all(w in h.lower() for w in keeps)), own)
    deks = [str(s.get("dek") or "")] if "dek" in (s.get("lockedCopy") or {}) else [w for a in said for w in whole_parts(text(a.get("dek")))]
    bodies = [w for a in said for w in whole_parts(text(a.get("copy")))]
    top, most = words([s.get("heading") or s.get("line")]), copy_limit(s)
    size = lambda x: words(list(x))  # noqa: E731
    pairs = sorted({(d, b) for d in deks for b in bodies if d != b and top + size((d, b)) <= most}, key=lambda x: (-size(x), x))
    spare = None
    for dek, body in pairs[:200]:
        s["dek"], s["copy"] = dek, [body]
        if faults():
            continue
        if not unclear():
            return True
        spare = spare or (dek, body)
    if spare:
        s["dek"], s["copy"] = spare[0], [spare[1]]
        return True
    s.update(had)
    return False


NO_SIZE = re.compile(r"(?i)\b(?:19|20)\d\d(?:-\d\d)?\b|\bFY\s?\d\d(?:-\d\d)?\b|\b[QH]\d\b|\b\d{1,2} (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b"
                     r"|\b(?:jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)[a-z]* \d{1,2}\b")


def sized(text):
    """the text prints a figure that is no date and no period"""
    return bool(re.search(r"\d", NO_SIZE.sub("", str(text or ""))))


def size_from_fact(spec, n, pack, faults):
    """"Cash cycle is shorter than peers'" and "profit rose sharply", with 33 against 60 days and ₹62.72 to ₹165.76 crore confirmed in the
    facts the slides cite: the writer left every figure out and the reader is told nothing (midday-2026-12-25-v4, E-451). The fact's own
    sentence goes into the body, where the slide has no worse fault with it. → True when it does"""
    s = spec["slides"][n - 1]
    key = {"para": "copy", "bullets": "bullets"}.get(s.get("block"))
    lines = s.get(key) if key else None
    if not isinstance(lines, list) or any(sized(x) for x in (s.get("heading"), s.get("dek"), *lines)):
        return False
    others = " ".join(json.dumps([x.get(k) for k in ("title", "sub", "heading", "dek", "rows", "items", "bullets", "copy")], ensure_ascii=False)
                      for i, x in enumerate(spec["slides"], 1) if i != n)
    before = len(faults(n))
    for c in cites(s):
        told = re.sub(r"\s*\((?:compare|against|note)[^)]*\)|,? as reported on [^.,]+", "", str((pack.get(c) or {}).get("text") or "")).strip()
        told = period_months.told(told, told)
        figures = re.findall(r"₹?\d[\d,]*(?:\.\d+)?(?:%| ?[a-z]+)?", NO_SIZE.sub("", told))        # with its unit: 60 days is not ₹60 crore
        if (pack.get(c) or {}).get("status", "OK") != "OK" or not figures or any(re.search(rf"(?<![\d.,₹]){re.escape(f)}(?![\d]|[.,]\d)", others) for f in figures):
            continue                                        # each figure is told once in a post
        told = told.rstrip(".") + "."
        for new in ([told, *lines], [told, *lines[:1]], [told]) if key == "copy" else ([told, *lines], [told, *lines[1:]]):
            s[key] = new
            if len(faults(n)) <= before:
                return True
        s[key] = lines
    return False


def final_copy_status(slug, spec, pack):
    """Inspect the whole saved result, including locked and untouched slides.
    Never order a rewrite here. Editorial notes alone do not block a draft.
    """
    import deal_words
    import worth
    if not deal_words.on(slug):
        return 0
    for n, notes in worth.review(spec["slides"], slug).items():
        print(f"· final slide {n} editorial review (not blocking): {' · '.join(notes)}")
    if issues := deal_words.unproven(slug, spec, pack):
        print("HELD FOR REVIEW, the finished slide says more than its facts: " + "; ".join(issues))
        return 3
    return 0


def written_before(slug, todo, pack, allowed, ask_fn=None):
    """what a whole-post run does once its own slides are finished → the stage's exit code"""
    # a whole-post run checks the slides it did not write too, as the copy stage will: a rule that reads two slides (the closing
    # headline's figure, E-219) can refuse a slide finished earlier, and the copy stage then stopped the build (test 33, E-224)
    spec = load(slug)
    done = [n for n in open_slides(spec, None, overwrite=True) if n not in todo and spec["slides"][n - 1].get("builtBy") == "slide_build"]
    if mended := put_right(slug, spec, done, pack, allowed):
        print("\n".join(f"put right by code: {x}" for x in mended))
        save(slug, spec)
    stale = sorted(check_all(spec, done, pack, allowed))
    if stale:
        print(f"slide(s) {', '.join(map(str, stale))} written before are refused now: written again")
        return plan(slug, nums=stale, ask_fn=ask_fn)
    return final_copy_status(slug, spec, pack)


def plan(slug, nums=None, overwrite=False, *, ask_fn=None):
    spec = load(slug)
    coordinated = prepared(spec)
    if any([without_follow(s) for s in spec["slides"]]):
        save(slug, spec)
    pack, allowed = facts(slug), layouts()
    if not any((folder(slug) / "out").glob("*.png")):         # a plan made before E-437 names its group on every slide
        import edition
        edition.group_told_once(slug, spec["slides"])
    todo, fails = open_slides(spec, nums, overwrite), None
    import claims
    import fact_pack
    articles = list(fact_pack.source_texts(slug).values())
    if not todo:            # words written under older checks: the redo finds them finished and the copy stage refuses them, for ever (E-135)
        ours = [n for n in open_slides(spec, nums, overwrite=True)
                if spec["slides"][n - 1].get("builtBy") == "slide_build"]          # merge keeps the planner's locked heading and dek
        drawn = any((folder(slug) / "out").glob("*.png"))              # nothing drawn yet: free on every slide (E-435, E-436)
        named = [] if drawn else list(claims.onlookers(spec).values()) + claims.described_once(spec) + claims.short_cells(spec) + [x for s in spec["slides"][1:] for x in claims.companys_own(s)]
        if done := named + (put_right(slug, spec, ours, pack, allowed) or []):          # what code can put right costs no call (E-318)
            print("\n".join(f"put right by code: {x}" for x in done))
            save(slug, spec)
        fails = check_all(spec, ours, pack, allowed)
        told = [] if drawn else [n for n in range(2, len(spec["slides"])) if n not in fails and size_from_fact(spec, n, pack, lambda n: [
            *check_all(spec, [n], pack, allowed).get(n, []), *(clear_copy.read(spec["slides"], pack, [n], slug).get(n, []) if clear_copy.on(slug) else [])])]
        if told:
            print(f"slide(s) {', '.join(map(str, told))}: put right by code: no size was told, so the fact's own sentence is printed")
            save(slug, spec)
        todo = sorted(fails)
        fails = {n: fails[n] for n in todo}
        if todo and clear_copy.on(slug):            # the call is made anyway: what the reader would stumble on elsewhere goes with it (E-317)
            for n, p in clear_copy.read(spec["slides"], pack, ours, slug).items():
                fails[n] = [*fails.get(n, []), *p]
            todo = sorted(fails)
        for n in todo:
            print(f"slide {n} is written again: {fails[n][0]}")
    if not todo:
        print("no open slides. Checking the finished copy.")
        return final_copy_status(slug, spec, pack)
    brief = briefs(slug)
    for x in fitted_deks(slug, spec, todo, lambda n: check_all(spec, [n], pack, allowed).get(n)):
        print(f"put right by code: {x}")
    import art_direction
    for x in art_direction.insight_dek(slug, spec, todo, lambda n: check_all(spec, [n], pack, allowed).get(n)):
        print(x)
    for x in bracket_jargon(spec, lambda n: check_all(spec, [n], pack, allowed).get(n, []), deks=True):       # first, so the writer's room counts it
        print(f"wording put right by code: {x}")
    for n in todo:
        s = spec["slides"][n - 1]
        if s.get("block") in ("numbered", "bullets") and not s.get("heading"):
            s["blockFixed"] = True                  # the planner's fixed block (post-market 6 and 7) survives the model
        if rows_or_line(s, pack):
            print(f"slide {n}: its fact has no figures left for a table, so the body is a line of text")
    drawn = any((folder(slug) / "out").glob("*.png"))          # before the first render every slide may still read better, not only the refused ones
    for x in [*claims.onlookers(spec, None if not drawn else todo).values(), *claims.described_once(spec, None if not drawn else todo)]:
        print(f"put right by code: {x}")
    for n in todo:
        for x in claims.set_right(spec["slides"][n - 1], pack):
            print(f"slide {n}: put right by code: {x}")
    calls, used, keys = 0, {"input": 0, "output": 0}, []
    unchanged, start = set(), {n: json.loads(json.dumps(spec["slides"][n - 1])) for n in todo}
    said_so = {n: [] if retold(start[n].get("reword")) else [start[n]] for n in todo}          # the plan's words and every answer's, for from_answers()
    clear, unclear, said = clear_copy.on(slug), {}, {}
    if clear:
        for n in todo:
            context_figures(spec["slides"][n - 1], pack)
        pack = clear_copy.told_once(spec["slides"], pack)
    import deal_words
    import repair_round
    if stale := deal_words.plan_faults(slug, spec, pack, todo):          # a locked headline no writer may change: held before a word is asked for (E-703)
        print("HELD FOR REVIEW, the plan's own headline or second line says more than its facts: " + "; ".join(stale))
        return 3

    def finish(ask_nums):
        """the ending, and the wordings no writer is needed for (switch 38, E-686, E-690, E-696): after every answer, and once more when a slide falls back to the plan's own line"""
        import carousel
        import story_line
        import worth
        last = len(spec["slides"]) - 1
        ours = last in ask_nums or not drawn and (not nums or last in nums)          # the plan's own closing slide passes unasked, and is ours to end as long as nothing is drawn
        faulty = lambda k: check_all(spec, [k], pack, allowed).get(k)  # noqa: E731
        ends = lambda k: carousel.follow_problems(slug, spec["slides"])  # noqa: E731
        notes = [story_line.ending(slug, spec, faulty)] if ours else []
        if ours and str(spec.get("closing") or ""):          # what to hold the next count against
            notes += story_line.baseline(slug, spec, faulty, ends)
        if not drawn and not nums:
            notes += worth.polish(slug, spec, faulty, ends)
        for x in filter(None, notes):
            print(f"put right by code: {x}")

    def free_repairs(ask_nums):
        """what code settles in new answers, before anything is judged → {slide: what still fails}"""
        for x in [*claims.onlookers(spec, None if not drawn else todo).values(), *claims.described_once(spec, None if not drawn else todo), *([] if drawn else claims.short_cells(spec))]:
            print(f"put right by code: {x}")
        for n in ask_nums:
            for x in deal_words.mend(slug, spec, pack, [n], lambda k: check_all(spec, [k], pack, allowed).get(k)):                 # a pending deal, a ceiling, what a figure is about (switch 38, E-662, E-684)
                print(f"put right by code: {x}")
            for x in claims.set_right(spec["slides"][n - 1], pack):         # the writer's own lines too (E-320)
                print(f"slide {n}: put right by code: {x}")
            told = next((pack[c]["text"] for c in cites(spec["slides"][n - 1]) if c in pack), "")
            for x in claims.settle(spec["slides"][n - 1], articles, told):
                print(f"slide {n}: put right by code: {x}")
            for x in heading_echo(spec["slides"][n - 1]):
                print(f"slide {n}: heading figure dropped from the body by code: {x}")
        for x in event_words.apply(spec["slides"], slug, pack, ask_nums) if event_words.on(slug) else []:
            print(f"wording put right by code: {x}")
        plain_terms(slug, spec, pack, allowed)
        with_gift(slug, spec)
        import settle_words                         # what names its own remedy costs no request (E-231)
        for x in settle_words.polish(spec, todo, lambda n: check_all(spec, todo, pack, allowed).get(n, []),
                                     lambda n: [*check_all(spec, todo, pack, allowed).get(n, []),
                                                *(clear_copy.read(spec["slides"], pack, [n], slug).get(n, []) if clear else [])]):
            print(f"wording put right by code: {x}")
        for n in todo:                              # a list too short takes what the plan had for it (E-505)
            if 1 < n <= len(spec["slides"]) - 2 and list_count(spec["slides"][n - 1]) and fill_list(spec["slides"][n - 1], start[n], lambda n=n: check_all(spec, todo, pack, allowed).get(n)):
                print(f"slide {n}: put right by code: its list was short, the plan's own line completes it")
        for x in period_months.on_slides(spec, todo, lambda n: [*check_all(spec, todo, pack, allowed).get(n, []),
                                                                *(clear_copy.read(spec["slides"], pack, [n], slug).get(n, []) if clear else [])]):
            print(f"wording put right by code: {x}")
        fails = check_all(spec, todo, pack, allowed)
        for n in fails:                             # a table under a locked headline has one line left for the group and for all else; another slide names it (E-407)
            s = spec["slides"][n - 1]
            if s.get("block") == "rows" and any("name the affected group" in x for x in fails[n]) and repair_round.group_told(spec, n, s.get("who") or ""):
                s["whoTold"] = True
        fails = check_all(spec, todo, pack, allowed)
        for n in todo:
            for x in to_the_story(spec["slides"], n, lambda n=n: check_all(spec, todo, pack, allowed).get(n)):
                print(f"slide {n}: put right by code: {x}")
        for n in list(fails):
            for x in drop_told(spec["slides"][n - 1], lambda n=n: check_all(spec, todo, pack, allowed).get(n)):
                print(f"slide {n}: put right by code: {x}")
        import story_line
        for x in deal_words.mend(slug, spec, pack, ask_nums, lambda k: check_all(spec, [k], pack, allowed).get(k)):          # once more: a row that was dropped since left room (E-684)
            print(f"put right by code: {x}")
        finish(ask_nums)
        fails = check_all(spec, todo, pack, allowed)
        for n in [n for n, p in fails.items() if only_long(p)]:
            if shorten(spec, n, lambda n=n: check_all(spec, todo, pack, allowed).get(n)):
                fails = check_all(spec, todo, pack, allowed)
        faults = lambda n: [*check_all(spec, [n], pack, allowed).get(n, []), *(clear_copy.read(spec["slides"], pack, [n], slug).get(n, []) if clear else [])]  # noqa: E731
        for n in ask_nums if drawn else range(2, len(spec["slides"])):          # nothing drawn yet: free on every slide
            if n not in fails and size_from_fact(spec, n, pack, faults):
                print(f"slide {n}: put right by code: it told no size, so its fact's own sentence is printed")
        return fails

    if not ask_fn and fails is None:
        long = {}
        for n in earlier_answers(slug, spec, todo, free_repairs, lambda n: clear and clear_copy.read(spec["slides"], pack, [n], slug).get(n), long,
                                 lambda n, plan: own_line(slug, spec, n, plan, todo, pack, allowed) is not None):
            print(f"slide {n}: an answer an earlier attempt paid for passes today's checks, so nothing is asked")
            todo = [k for k in todo if k != n]
        if not todo:
            for n in start:
                spec["slides"][n - 1].pop("reword", None)
            save(slug, spec)
            log_row(slug, "slide-build", 0, used, "ok", f"{len(start)} slide(s) from earlier answers")
            print("0 DeepSeek call(s) → carousel.json")
            return 0 if nums else written_before(slug, sorted(start), pack, allowed, ask_fn)
        for n in todo:
            if n in long and open_dek(spec["slides"][n - 1], long[n]):
                print(f"slide {n}: an earlier attempt's bodies were too long under this dek, so the dek is asked for again, shorter")
    # unclear: clear_copy's lines; they steer one fix round, never fail the stage
    for rnd in range(1 + MAX_ROUNDS):
        ask_nums = todo if fails is None else sorted((set(fails) | (set(unclear) if rnd == 1 else set())) - unchanged)
        if not ask_nums:
            break
        before = {n: dict(spec["slides"][n - 1]) for n in ask_nums}
        for n in ask_nums if rnd > 1 else ():
            if open_dek(spec["slides"][n - 1], (fails or {}).get(n) or []):
                print(f"slide {n}: still too long under this dek, so the dek is asked for again, shorter")
        why = fails if not unclear else {n: [*(fails or {}).get(n, []), *unclear.get(n, [])] for n in ask_nums}
        if rnd:                                     # told its exact room at the first correction already (E-153)
            why = {n: [*(why or {}).get(n, []), *length_note(slug, n, spec["slides"][n - 1])] for n in ask_nums}
        msg = request(spec, ask_nums, pack, allowed, brief, why, slug)
        if ask_fn:
            (answer, u), reused = ask_fn(msg), False
        else:
            (answer, u), key, reused = paid_calls.ask(folder(slug), "slides", "deepseek", [SYSTEM, msg], lambda: list(ask(msg)))
            keys.append(key)
            if not reused:
                step_result.deepseek_call(slug, "slides-again" if rnd else "slides", u)
        calls, u = (calls, {}) if reused else (calls + 1, u)
        used["input"] += int(u.get("input_tokens") or 0)
        used["output"] += int(u.get("output_tokens") or 0)
        merge(spec, ask_nums, answer)
        was, fails = fails or {}, free_repairs(ask_nums)
        for n in ask_nums:
            said_so[n].insert(0, {k: spec["slides"][n - 1].get(k) for k in ("heading", "dek", "copy")})
        if clear and not fails:                     # what a word means goes to the slide that uses it first; every slide passes by now (E-583)
            for x in clear_copy.meaning_first(spec["slides"], lambda n: [*check_all(spec, [n], pack, allowed).get(n, []), *clear_copy.read(spec["slides"], pack, [n], slug).get(n, [])],
                                              todo if drawn else None, writer_next=rnd == 0):
                print(f"put right by code: {x}")
        if clear:
            kept, bad = clear_copy.answers(answer, ask_nums, spec)
            found = clear_copy.read(spec["slides"], pack, todo, slug)
            now = {n: [*found.get(n, []), *bad.get(n, [])] for n in todo if found.get(n) or bad.get(n)}
            worse = [n for n in ask_nums if rnd and n not in was and (n in fails or len(now.get(n, [])) >= len(unclear.get(n, [])))]
            for n in worse:                             # a slide that was valid keeps its words unless the second try is clearer
                spec["slides"][n - 1] = before[n]
            if worse:
                fails, found = check_all(spec, todo, pack, allowed), clear_copy.read(spec["slides"], pack, todo, slug)
                now = {n: found.get(n, []) for n in todo if found.get(n)}
            said.update({k: v for k, v in kept.items() if int(k) not in worse})
            unclear = now
        if rnd:
            unchanged.update(n for n in ask_nums if n in fails and before[n] == spec["slides"][n - 1])
        print(f"round {rnd + 1}: {len(ask_nums)} slide(s) asked, {len(todo) - len(fails)}/{len(todo)} valid")
        if not fails and not (unclear and rnd == 0):
            break
    for n in sorted(fails or {}):          # the plan's own line passed Sol's checks: better than stopping the post (E-186)
        again = own_line(slug, spec, n, start[n], todo, pack, allowed)
        if again is not None and len(again) < len(fails):
            print(f"slide {n}: the plan's own line is used, the rewrites kept failing")
            fails = again
            finish([n])
    for n in sorted(fails or {}):
        if from_answers(spec["slides"][n - 1], said_so[n], lambda n=n: check_all(spec, todo, pack, allowed).get(n),
                        lambda n=n: clear and clear_copy.read(spec["slides"], pack, [n], slug).get(n)):
            print(f"slide {n}: put together by code from sentences already written, no answer passed whole")
            fails = check_all(spec, todo, pack, allowed)
    if not fails:
        if n := claims.add_condition(spec, pack, lambda n: not check_all(spec, todo, pack, allowed)):
            print(f"slide {n}: what the deal still needs is added in the source's words")
    for n, ps in sorted(unclear.items()):
        print(f"· slide {n} could be clearer (not blocking): {' · '.join(ps[:3])}")
    if said:
        (folder(slug) / "copy-answers.json").write_text(json.dumps({"slug": slug, "answers": said, "left": unclear}, indent=1, ensure_ascii=False) + "\n")
    for n in todo:
        if n not in fails:
            spec["slides"][n - 1].pop("reword", None)
    if coordinated and fails:           # the finished slides stay; only the open ones are written again (they were all thrown away, E-153)
        for n in fails:
            print(f"slide {n} as written: {json.dumps(public(spec['slides'][n - 1]), ensure_ascii=False)[:600]}")
            spec["slides"][n - 1] = start[n]
    if not coordinated or len(fails) < len(todo):
        save(slug, spec)
    paid_calls.settle(folder(slug), keys, not fails)
    status = "ok" if not fails else "left"
    notes = "; ".join(f"slide {n}: {' · '.join(p[:4])}" for n, p in sorted((fails or {}).items()))
    log_row(slug, "slide-build", calls, used, status, notes or f"{len(todo)} slide(s) written")
    print(f"{calls} DeepSeek call(s), {used['input']} in / {used['output']} out → carousel.json"
          + (f"\nSTILL FAILING (repair.py / a fix stage takes these): {notes}" if fails else ""))
    if not fails and final_copy_status(slug, spec, pack):
        return 3
    if not fails and not nums:
        return written_before(slug, todo, pack, allowed, ask_fn)
    return 0 if not fails else 3


UPRIGHT = re.compile(r"(?i),?\s*\b(?:4:5(?: (?:vertical|portrait|upright))?|(?:wide |deep |tall )?(?:vertical|portrait) (?:framing|frame|format|composition|crop))\b")
WIDE = "2048x1152"


def order(slug, n, s, refs):
    """the picture request for slide n → its file name, words and size. 148 of 170 slide pictures measured on 26 December stand in a band at
    least 1.6 times as wide as high, and every one was bought 4:5: more than half was cut away, and PhonePe's phone lost both ends in three
    pictures of a whole phone (evening-2026-12-24-v2, E-488). A picture already bought 4:5 for the same words is still the one used"""
    import seedream
    at, base = folder(slug) / "assets/seedream", f"{slug}-s{n}"[:80].lower()
    if s.get("artSize"):                              # a measured order (art_direction.prepare): its own words and size, as they stand
        return seedream.asset_name(ROOT, at, base, {"target": "slide", "slide_number": n, "prompt": s["art"], "refs": refs, "size": s["artSize"]}), s["art"], s["artSize"]
    ask = {"target": "slide", "slide_number": n, "prompt": s["art"], "refs": refs}
    name = seedream.asset_name(ROOT, at, base, ask)
    if any((at / f"{name}{x}").exists() for x in (".png", ".tmp", ".seedream-sent.json")):
        return name, s["art"], seedream.SIZES[0]
    words = (UPRIGHT.sub("", s["art"]).strip()[:5700] + " Wide landscape picture, 16:9: the whole subject stands well inside the frame, with clear space "
             "above and below it.")
    return seedream.asset_name(ROOT, at, base, {**ask, "prompt": words, "size": WIDE}), words, WIDE


def art(slug, nums=None):
    """one Seedream image per open slide (images are billed separately, studio/model-usage)"""
    spec = load(slug)
    import compose
    N = len(spec["slides"])
    made, missed, refused, bought = 0, [], [], []
    pack, allowed = facts(slug), layouts()
    open_ = [n for n, s in enumerate(spec["slides"], 1) if n < N and s.get("art") and not s.get("seedreamAssets") and compose.composable(s, n, N)]
    import art_direction
    directed = art_direction.on(art_direction.APPROACHES, slug) or art_direction.on(art_direction.INNER, slug)
    if directed:                                     # which slides code draws, and the order of every other picture (off)
        print("\n".join(f"art direction: {x}" for x in art_direction.prepare(slug, spec, nums)))
        save(slug, spec)
    if done := put_right(slug, spec, open_, pack, allowed):          # a resumed post starts here: no picture was made while its words failed
        print("\n".join(f"put right by code: {x}" for x in done))
        save(slug, spec)
    for n, s in enumerate(spec["slides"], 1):
        if (nums and n not in nums) or not compose.composable(s, n, N) or s.get("seedreamAssets") or not s.get("art"):
            continue
        if directed and (s.get("drawn") or s.get("toldBy")):
            continue
        look = lambda n=n, s=s: problems(n, s, spec["slides"][n - 2] if n > 1 else None, spec["slides"][n] if n < N else None, pack, allowed)  # noqa: E731
        bad = look()
        if bad and all(TOO_LONG.search(x) for x in bad) and shorten(spec, n, look):        # words saved before the check (E-188)
            save(slug, spec)
            bad = []
        if bad:                                     # never pay for a picture of words that still fail (2026-12-18 review)
            refused.append(f"slide {n}: no picture while its words fail — {bad[0]}")
            continue
        trial = post_budget.phase_on("6_image_trial")
        if trial:
            import image_trial
            echo = image_trial.echo(ROOT, slug, n, s)
            if echo:
                s["seedreamAssets"] = [echo]
                save(slug, spec)
                image_trial.record(folder(slug), n, "cover-echo", echo)
                continue
        if directed:                                 # after every other step that may have changed its words or its order (switch 41)
            at = folder(slug)
            own = lambda f: json.loads((at / f).read_text()) if (at / f).is_file() else {}  # noqa: E731
            if why := art_direction.refuse(slug, spec, n, own("color.json"), own("facts.json").get("facts") or []):
                print(f"slide {n}: no picture is bought: {why}")
                save(slug, spec)
                continue
        refs = [r for r in (s.get("artRefs") or []) if (ROOT / r).exists()]
        name, words, size = order(slug, n, s, refs)
        cmd = [sys.executable, str(ROOT / "engine/seedream.py"), "slide", name, "--slide-number", str(n), "--size", size,
               "--prompt", words] + sum((["--ref", r] for r in refs), [])
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
        if r.returncode:
            why = f"slide {n}: Seedream failed: {(r.stderr or r.stdout).strip()[-200:]}"
            print(why)
            import provider_ready
            (missed if provider_ready.outage(why) else refused).append(why)
            continue
        result = json.loads(r.stdout.strip().splitlines()[-1])
        path = result.get("path")
        if path:
            s["seedreamAssets"] = [path]
            if trial:
                image_trial.record(folder(slug), n, "reused" if result.get("reused") else "generated", path, result.get("usage"))
            made += 1
            save(slug, spec)
            if not asks_for_text(s["art"]):          # lettering the order never asked for: reported, never a stop yet (E-338)
                lettering(slug, n, path)
            if not result.get("reused"):            # a picture found on disk is no purchase
                import step_result as sr
                bought.append(sr.call("seedream", f"slide {n}", model=str(result.get("model") or "seedream")))
    if bought:                                       # test 16: 6 slide pictures billed, none in the step rows
        import step_result as sr
        try:
            sr.record(slug, sr.StepResult("slide-art", "failed" if missed or refused else "done", calls=bought, problems=[*refused, *missed]))
        except (OSError, ValueError) as exc:
            print(f"(step row not written: {exc})", file=sys.stderr)
    print("\n".join([f"{made} picture(s) made", *refused, *missed]))
    art.missed = missed                            # an outage, not a refusal: the art stage waits and buys only these
    art.refused = refused                          # the render's gates pass a slide without its picture: this stage must not
    return made


def run(slug):
    """plan → art → compose → repair. No paid picture while the words still fail; a composer failure stops the run
    (2026-12-18 review)."""
    code = plan(slug)
    if code:
        log_row(slug, "slide-build-run", 0, {}, "stopped", "slide words still failing: no Seedream spend, no compose")
        print("STOPPED: slide words still fail their checks — no pictures bought; repair.py or the planner fixes the words first")
        return code
    art(slug)
    comp = subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), slug, "--audit"], cwd=ROOT)
    if comp.returncode:
        log_row(slug, "slide-build-run", 0, {}, "failed", f"compose.py exit {comp.returncode}")
        print(f"COMPOSE FAILED (exit {comp.returncode}): slides not built; repair not run")
        return 1
    rep = subprocess.run([sys.executable, str(ROOT / "engine/repair.py"), slug], cwd=ROOT)
    return rep.returncode


def parse_nums(r):
    if not r:
        return None
    a, _, b = r.partition("-")
    return list(range(int(a), int(b or a) + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "art", "run", "check"])
    ap.add_argument("slug")
    ap.add_argument("--slides")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--force", action="store_true", help="run although the 2_slide_build switch is off (benchmarks, tests)")
    a = ap.parse_args()
    nums = parse_nums(a.slides)
    if a.cmd == "check":
        spec = load(a.slug)
        before = json.dumps(spec)
        save(a.slug, spec)       # the run start re-reads GIFT Nifty; slide 2's line and fact take that reading here
        if json.dumps(spec) != before:
            print("slide 2: GIFT Nifty is now this run's reading")
        import compose
        N = len(spec["slides"])
        todo = [n for n in (nums or range(1, N + 1)) if compose.composable(spec["slides"][n - 1], n, N)
                and spec["slides"][n - 1].get("type") != "end"]
        pack, allowed = facts(a.slug), layouts()
        if done := put_right(a.slug, spec, todo, pack, allowed):         # words saved under older checks
            print("\n".join(f"put right by code: {x}" for x in done))
            save(a.slug, spec)
        bad = check_all(spec, todo, pack, allowed)
        for n, p in sorted(bad.items()):
            print(f"✗ slide {n}: " + " · ".join(p))
        print(f"{len(todo) - len(bad)}/{len(todo)} slide(s) valid")
        sys.exit(3 if bad else 0)
    if not (a.force or post_budget.phase_on("2_slide_build", a.slug)):
        sys.exit("Phase 2 is off (studio/model-routing.json economics.budget.phases \"2_slide_build\"); --force to run anyway")
    if a.cmd == "plan":
        sys.exit(plan(a.slug, nums, a.overwrite))
    if a.cmd == "art":
        art(a.slug, nums)
        sys.exit(3 if art.missed else 4 if art.refused else 0)
    else:
        sys.exit(run(a.slug))


if __name__ == "__main__":
    main()
