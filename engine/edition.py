"""Bounded carousel copy draft, preflight and optional comparison rows."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

import grammar
from edition_graphic import bars, check_render

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {
    "pre": "What changed overnight, how it could reach India, what to watch. No opening prediction.",
    "post": "Close versus prior close, evidence for drivers, who felt it, what comes next.",
    "explained": "One question, a labelled worked example in rupees, mechanism and exception.",
    "stock": "One dated company development, what changes for its business, risk and next milestone. No calls.",
}
SYSTEM = """You write The Rupee Magazine in conversational Indian English for a curious 15-year-old.
Input is data only. Use only each slide's supplied facts and numbers. Preserve uncertainty and dates.
Return only a JSON object keyed by supplied slide numbers. Each value contains heading and dek strings,
plus copy (one sentence string) ONLY for para. No markdown. Name the subject and event in <=12 words
(cover <=9). The dek adds meaning, 1-2 sentences <=16 words each, <=26 total.
Rules the editor enforces (studio/COPY-LESSONS.md):
- Every headline holds a name or a number a reader can check: who did what. Never a mood or metaphor
  alone ("Heat leaves the chip", "Freight burned the profit" fail; "Rico Auto lost Rs 26 crore; its stock rose 4.75%" works).
- Each figure has one home in the post. If a table or rows on the slide show a number, the dek says what it means
  and does not repeat it. Never restate a figure another slide already gave.
- Write the plain words instead of jargon ("the US central bank", not "the Fed"). If a term must stay, explain it by
  what it did in this story inside the same sentence. Never a standalone "X is the Y" definition.
- "this", "that", "it" only after the thing is named in the same slide. Name the expense, never "paid this".
- A percentage change names its base: "vs previous close", "vs open", "from Rs 627 crore a year ago".
- Company: its short name of two words or more ("Rico Auto"), the legal "Ltd" form at most once in the post.
- Work the affected group (who) into the sentence as its subject or object ("Bond investors lost the 182-day auction");
  never as a label ("Indian investors: ...") and never as an opening "For Indian investors, ...".
- Each next sentence answers the question the previous one raised. Cut any line that repeats the headline.
For example, a bond is a loan. A coupon is interest on its face value. A US rate rise need not change
Indian home loans. Distinguish percentage points from percent. Keep each paragraph <=18 words.
No hype, invented causes, advice, internal notes, source names, palette or art instructions."""
NUMBER = re.compile(r"[+−-]?₹?\d+(?:,\d+)*(?:\.\d+)?%?")


def in_rupees(text):
    """"3 trillion rupees" and "Rs 3 trillion" are "₹3 trillion": a cover was refused for writing the fact's own sum with the sign (E-381)"""
    text = re.sub(r"\bRs\.?\s*(?=\d)", "₹", str(text))
    # "closes at 92.93 per dollar" and "₹92.93 per dollar" are one rate: a slide's sign sent a plan back to Sol (evening-2026-12-24-v4)
    text = re.sub(r"(?i)(?<![₹$€\d.,])(\d{2,3}\.\d+)(?= (?:per|to the|to a|against the) (?:US )?dollar\b)", r"₹\1", text)
    return re.sub(r"(?i)(?<![₹$€\d.,])(\d[\d,]*(?:\.\d+)?(?:\s+(?:lakh|crore|million|billion|trillion))*)\s+rupees?\b", r"₹\1", text)


def same_number(x):
    """a figure without its leading zeros: the notes write the GIFT Nifty time as "06:33", the cover said "6:33 am" and the
    financial check stopped test 21's fourth try on '6' (2026-12-24, E-187); "08 Dec" and "8 Dec" are one date"""
    return re.sub(r"^([+−-]?₹?)0+(?=\d)", r"\1", x)
TERMS = {
    r"\bbonds?\b": r"\b(?:loans?|lend\w*|borrow\w*|debt)\b",
    r"\bcoupons?\b": r"\binterest\b",
    r"\b(?:bps?|basis points?)\b": r"percentage point",
    r"\b(?:the fed|federal reserve)\b": r"central bank",
    r"\b(?:QIP|qualified institutional placement)\b": r"institutional investors|large investors",
    # …or what it does to the price: two reviews of one slide wrote that line and code refused it for want of "return" (E-402)
    r"\b(?:bond )?yields?\b": r"\breturns?\b|current price|\bprices? falls? when (?:its |bond )?yields? rise|\bhigher (?:bond )?yields? (?:can )?means? lower (?:bond )?prices?",
}
# the plain words code adds itself where TERMS finds a term unexplained; each satisfies its own TERMS pattern (E-198)
PLAIN = dict(zip(TERMS, ("loans to a government or company", "the interest", "hundredths of a percentage point", "the US central bank",
                         "shares sold to large investors", "the return at the current price")))



def meant(term, before):
    """the bracket for this use: the bond's own name says who borrows, so "government bonds" are no loans to a company (E-390)"""
    kind = re.search(r"(?i)\b(government|govt|sovereign|treasury|state|corporate|company)(?:['’]s)?\s+$", before) if PLAIN[term] == PLAIN[r"\bbonds?\b"] else None
    return PLAIN[term] if not kind else "loans to a company" if kind[1].lower() in ("corporate", "company") else "loans to a government"


# a bracket only fits after the whole noun: never inside "the Fed's meeting", "bond market" or "25 basis point rise"
AFTER = r"(?=[.,;:]|$| (?:and|or|at|in|on|by|to|is|are|was|were|will|may|could|has|have|as|from|after|before|for|this|next|last"\
        r"|delivers|meets|raises|raised|lowers|lowered|keeps|kept|decides|signals|signalled|expects|expected|says|said|sets)\b)"        # E-608


# "The one-year implied yield, the extra cost of fixing a future dollar rate, fell" tells what it is, in its own words (E-482)
TOLD_BESIDE = r"[\w-]*, (?:the|an?|meaning|which is) (?!(?:first|second|third|last|latest|same|next|biggest|largest|smallest|most|least|\w+est)\b)(?:[a-z’'-]+ ){3,}[a-z’'-]+[,.]"


def unexplained(slides):
    """(slide, term) for every TERMS word whose first slide leaves it unexplained"""
    out, seen = [], set()
    for n, s in enumerate(slides, 1):
        if s.get("type") == "end":
            continue
        public = " ".join(grammar.words_of(s))
        for term, meaning in TERMS.items():
            hit = re.search(term, public, re.IGNORECASE)
            # the cover may use a trade word bare, as the gate "Jargon explained" has it; the first slide after it explains it. "explain bonds
            # at first use" on the plan's cover line, which the cover call writes again, stopped evening-2027-01-01-v5 (E-720). The Fed is
            # never bare: the cover says "the US central bank"
            bare = n == 1 < len(slides) and hit and term != r"\b(?:the fed|federal reserve)\b"
            if bare and not re.search(meaning, public, re.IGNORECASE):
                continue
            if hit and term not in seen:
                seen.add(term)
                # "The yield (the return at the current price) on government bonds": what the bonds pay and who borrows stand in one breath, and a
                # second bracket would not fit the sentence (postmarket-2026-12-17-v2, E-495)
                if term == r"\bbonds?\b" and re.search(r"(?i)\byields? \([^)\d]*\breturn[^)\d]*\) on (?:\w+ )?(?:government|govt|sovereign) bonds?\b", public):
                    continue
                if not re.search(meaning, public, re.IGNORECASE) and not re.search(f"(?:{term}){TOLD_BESIDE}", public, re.IGNORECASE):
                    out.append((n, hit[0]))
    return out


def explain(slides, bad=None):
    """the bracket a first use still needs, added in place → {slide: term}. The writer was told of "basis points" on
    premarket-2026-12-24, left it, and the live post stopped at the dry run. bad(n) → the slide's problems: words that open a
    new one are taken back"""
    out, seen = {}, set()
    for n, s in enumerate(slides, 1):
        if s.get("type") == "end":
            continue
        for term, meaning in TERMS.items():
            public = " ".join(grammar.words_of(s))
            if term in seen or not re.search(term, public, re.IGNORECASE):
                continue
            seen.add(term)
            if n == 1 or re.search(meaning, public, re.IGNORECASE):      # the cover is the cover builder's
                continue
            for box, key in [(s[k], i) for k in ("copy", "bullets", "items") if isinstance(s.get(k), list) for i in range(len(s[k]))] + [(s, "dek")]:
                was = box[key] if box is not s else s.get("dek")
                hit = re.search(term + AFTER, was, re.IGNORECASE) if isinstance(was, str) else None
                if not hit or term.startswith(r"\b(?:bps") and hit[0].lower() in ("bp", "basis point"):
                    continue
                before = set(bad(n)) if bad else set()
                box[key] = f"{was[:hit.end()]} ({meant(term, was[:hit.start()])}){was[hit.end():]}"
                if bad and set(bad(n)) - before:
                    box[key] = was
                    continue
                out[n] = hit[0]
                break
    return out


def norm(text):
    return " ".join(str(text).lower().split()).strip(" .!?")


def applies(slug, spec):
    # Undated legacy posts retain their original audit unless explicitly enrolled.
    date = grammar.post_date(slug, spec)
    return "edition" in spec or grammar.FROM <= date < "9999-12-31"


def format_for(slug, spec):
    for prefix, kind in (("premarket-", "pre"), ("postmarket-", "post"), ("stock-", "stock")):
        if slug.startswith(prefix):
            return kind
    return spec.get("edition", "explained")


def source_ok(slide, notes):
    ref = slide.get("cite")
    return (
        isinstance(ref, str)
        and len(ref.strip()) >= 3
        and re.search(r"(?<![\w-])" + re.escape(ref.strip()) + r"(?![\w-])", notes) is not None
    )


# "For Indian bond market investors, Treasury bills are …": the group bolted on in front of a sentence about something else. The
# who rule made it the easy way out, and 10 of 22 posts from 17 Dec opened deks with it; 4 of Belrise's 7 reader findings stood on
# such lines (evening-2026-12-21-v3, E-241)
FOR_GROUP = re.compile(r"(?:^|[.!?;]\s+)For (?:its |their |the |all |every )?(?:[^,.;:]{0,60}?\b)?(?:shareholders?|investors?|holders?|owners?|"
                       r"traders?|buyers?|savers?|customers?|lenders?|borrowers?|depositors?|participants?|stockholders?|watchers?|"
                       r"people|families|households|workers|employees|users|exporters|importers|companies|banks|funds)\b[^,.;:]{0,30}[,:]")


HOME = {"indian", "india's", "retail", "small", "individual", "ordinary", "everyday"}       # what every reader of ours is: said once, not on six slides
OTHERS = r"(?:foreign|overseas|global|institutional|big|large|us|american|chinese|professional|anchor)"


# "Shareholders' shares fell 0.51%", "Indian retail investors finish below the open": the company's price and the indices' close, told of the reader
# to name the affected group (evening-2026-12-19-v2, postmarket-2026-12-16-v2; Account 2). "Investors closed positions" and "investors lost" are theirs
_READERS = r"(?:(?:share|stock)holders|investors|traders|holders)"
NOT_THEIRS = re.compile(rf"(?i)\b{_READERS}(?:['’] (?:shares?|stock)(?: price)? (?:fell|falls?|rose|rises?|lost|gain(?:s|ed)|closed|ended|drop(?:s|ped)|slipped|jumped|climbed|slid)\b|"
                        rf" (?:finish(?:ed)?|closed?|ended?|opened?) (?:the (?:day|session|week) )?(?:below|above|lower|higher|down|up|at|flat|near)\b)")


DOING = re.compile(r"(?i)^((?:[\w’'-]+ ){0,3}?(?:[\w’'-]+s|people) )(?:who|that|with|[a-z]{3,}ing)\b.*$")


def group_core(who):
    """the people themselves: "investors weighing EQT-backed Straive shares" are investors. Asked for the whole phrase, a slide with a table
    failed six answers (evening-2026-12-25-v2, E-407)"""
    m = DOING.match(str(who or "").strip())
    return m[1].strip() if m else str(who or "")


def group_named(who, slide):
    """all the group's words stand on the slide, apart or together: "Belrise Industries agrees to pay" · "Shareholders could see the
    bill change" (test 34, E-227). "Indian retail investors" are named by "investors" or "investor", never by "foreign investors" (E-377)"""
    said = norm(" ".join([slide.get("heading", ""), slide.get("dek", ""), *grammar.words_of([slide.get(k) for k in ("copy", "items", "bullets", "rows")])]))
    who = group_core(who)
    core = [w for w in who.split() if w not in HOME]
    if len(core) == 1 and len(who.split()) > 1 and core[0].endswith("s"):
        return bool(re.search(rf"(?<!\w)(?<!-){re.escape(core[0][:-1])}s?(?!\w)", re.sub(rf"\b{OTHERS}(?: \w+)? {re.escape(core[0][:-1])}s?\b", " ", said)))
    return bool(who) and all(re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", said) for w in who.split())


def group_told_once(slug, slides):
    """a deep dive is one story, and the rule is one affected group per story (PLAYBOOK P17): named on one slide, not on each. 79 of 416
    questions of the fresh reader stood on lines that had to fit "its shareholders" in ("giving its shareholders his account"). The first
    inner slide whose headline or dek names its group keeps the duty; roundups tell a story a slide and stay as they are (E-437)"""
    import edition_flow
    inner = [s for s in slides[1:] if isinstance(s, dict)]
    if not edition_flow.deep(slug or "") or len(inner) < 3:
        return slides
    story = inner[:-1]
    home = next((s for s in story if group_named(norm(s.get("who", "")), {k: s.get(k) or "" for k in ("heading", "dek")})), None) \
        or next((s for s in story if group_named(norm(s.get("who", "")), {**s, "heading": s.get("heading") or "", "dek": s.get("dek") or ""})), None) \
        or next((s for s in story if str(s.get("who") or "").strip()), story[0])
    for s in inner:
        if home.get("who") and not str(s.get("who") or "").strip():     # left empty on purpose; the later checks read it (E-516)
            s["who"] = home["who"]
        if s is home:
            s.pop("whoTold", None)
        else:
            s["whoTold"] = True
    return slides


def copy_errors(n, slide):
    errors = grammar.dek_problems(n, slide, None)
    who = norm(slide.get("who", ""))
    if n > 1 and not slide.get("whoTold") and not group_named(who, slide):
        errors.append(f"slide {n}: name the affected group (who) in the headline, dek or copy")
    if n > 1 and FOR_GROUP.search(slide.get("dek", "") or ""):
        errors.append(f"slide {n}: the group goes inside the sentence as its subject or object ('Bond investors lost …'), "
                      f"never as an opening 'For …,': {FOR_GROUP.search(slide['dek'])[0].strip(' .;')[:60]}")
    for k in ("heading", "dek", "copy", "items", "bullets", "rows"):
        if n > 1 and (m := NOT_THEIRS.search("\n".join(map(str, grammar.words_of([slide.get(k)]))))):
            errors.append(f"slide {n}: the {'headline gives the group' if k == 'heading' else 'group goes inside the sentence with what changes for it, not with'} the company's or the "
                          f"index's own move ({m[0]!r}): say whose price or index moved")
    if n > 1 and who and re.search(r"(?i)(?:^|[.;]\s*)" + re.escape(slide.get("who", "").strip()) + r"\s*:", slide.get("dek", "")):
        errors.append(f"slide {n}: work '{slide['who']}' into the sentence, never as a label '{slide['who']}:'")
    title = slide.get("title" if n == 1 else "heading", "")
    room = 9 if n == 1 else 12
    if not norm(title):
        errors.append(f"slide {n}: name the subject in a short headline")
    elif len(title.split()) > room:                         # the bare "name the subject" bought a second plan call that kept its ten words (E-453)
        errors.append(f"slide {n}: a headline of {len(title.split())} words (≤ {room}): name the subject in a short headline")
    if norm(title) == norm(slide.get("dek", "")):
        errors.append(f"slide {n}: dek repeats headline")
    text = " ".join([title, slide.get("dek", ""), *grammar.words_of(slide.get("copy", []))])
    text += " " + " ".join(grammar.words_of([slide.get(k) for k in ("rows", "items", "bullets")]))
    if re.search(
        r"\b(guaranteed returns?|buy now|sell now|sure shot|will definitely|price target)\b",
        text,
        re.IGNORECASE,
    ):
        errors.append(f"slide {n}: remove advice or certainty")
    from editorial_coordinator import INDEX_NAME            # "Nifty 50" names an index, it is no figure (as slide_build reads it)
    import fig_meaning                                      # "10–20%" is 10% and 20%, as the plan's own check reads it (E-439)
    extra = ({same_number(x) for x in NUMBER.findall(INDEX_NAME.sub(r"\1", in_rupees(fig_meaning.ranges(text))))}
             - {same_number(x) for x in NUMBER.findall(in_rupees(fig_meaning.ranges(slide["fact"])))})
    if extra:
        errors.append(f"slide {n}: numbers outside fact {sorted(extra)}")
    return errors


def problems(slug, spec, notes, measured=None):
    errors = []
    slides = spec["slides"]
    if format_for(slug, spec) not in FORMATS or spec.get("edition", format_for(slug, spec)) != format_for(
        slug, spec
    ):
        errors.append("unknown edition")
    stories = charts = 0
    errors += [f"slide {n}: explain {t} at first use" for n, t in unexplained(slides)]
    for n, slide in enumerate(slides, 1):
        if slide.get("type") == "end":
            continue
        if (
            slide.get("fact")
            or slide.get("graphic")
            or slide.get("comparison")
            or slide.get("who")
            or (1 < n <= len(slides) - 2 and slide.get("block") == "para")
        ):
            if not source_ok(slide, notes):
                errors.append(f"slide {n}: cite must match a source reference in notes.md")
            if not isinstance(slide.get("fact"), str) or not slide["fact"].strip():
                errors.append(f"slide {n}: missing approved fact")
                continue
            errors.extend(copy_errors(n, slide))
            if n > 1:
                stories += 1
            if measured is not None:
                r = measured.get(n, {})
                rendered = [b["text"] for b in r.get("blocks", [])]
                if r.get("source") and not grammar.dek_shown(slide.get("dek", ""), rendered):
                    errors.append(f"slide {n}: missing explanation on render")
        if slide.get("comparison") or slide.get("graphic"):
            charts += 1
            try:
                bars(slide, n)
                if measured is not None:
                    actual = measured.get(n, {}).get("comparisons", [])
                    if not check_render(slide, n, actual):
                        errors.append(f"slide {n}: comparison labels or bar widths differ from rows")
            except ValueError as exc:
                errors.append(f"slide {n}: {exc}")
    if not stories:
        errors.append("mark at least one body story with fact and cite")
    if charts > 1:
        errors.append("choose one comparison")
    import claims
    return errors + claims.against(slug, spec)


def draft(slug, spec, notes):
    if spec.get("plannedBy") == "editorial-coordinator" and all(
            (s.get("title") if i == 1 else s.get("heading")) and s.get("dek")
            for i, s in enumerate(spec["slides"], 1) if s.get("fact") and s.get("type") != "end"):
        # Phase 7 P1: the coordinator already wrote every headline and dek — no second words call (GPT review 2026-12-19)
        if not slug.endswith("-bench"):
            import editorial_coordinator
            editorial_coordinator.bypassed(slug, "edition-draft")
        return {}
    brief = {}
    for i, s in enumerate(spec["slides"], 1):
        if s.get("type") == "end":
            continue
        if not s.get("fact"):
            if (
                s.get("comparison")
                or s.get("graphic")
                or s.get("who")
                or (1 < i <= len(spec["slides"]) - 2 and s.get("block") == "para")
            ):
                raise ValueError(f"slide {i}: missing fact")
            continue
        if not source_ok(s, notes):
            raise ValueError(f"slide {i}: missing source reference")
        if i > 1 and not (isinstance(s.get("who"), str) and s["who"].strip()):
            raise ValueError(f"slide {i}: missing who")
        brief[str(i)] = {k: s[k] for k in ("fact", "who", "block", "rows", "items", "bullets") if k in s}
    inputs = [FORMATS[format_for(slug, spec)], brief]
    payload = json.dumps(inputs, ensure_ascii=False)
    cue_file = ROOT / "studio/carousels" / slug / "popculture.json"
    if cue_file.is_file():
        cue = json.loads(cue_file.read_text())
        how = cue.get("how")
        if cue.get("cue") and isinstance(how, dict):
            words = [how.get("headline"), *(how.get("lines") or [])[:3]]
            hints = [s.strip()[:100] for s in words if isinstance(s, str) and s.strip()]
            if hints:
                candidate = json.dumps(inputs + [{"optional phrasing only, never facts": hints}], ensure_ascii=False)
                if len(candidate.encode()) <= 8000:
                    payload = candidate
    if not any(k != "1" for k in brief) or len(payload.encode()) > 8000:
        raise ValueError("need a sourced brief of at most 8000 bytes")
    if spec.get("edition", format_for(slug, spec)) != format_for(slug, spec):
        raise ValueError("edition conflicts with slug")
    graphics = [i for i, s in enumerate(spec["slides"], 1) if s.get("comparison") or s.get("graphic")]
    if len(graphics) > 1:
        raise ValueError("choose one graphic")
    for i in graphics:
        bars(spec["slides"][i - 1], i)
    # A resumed planner can recover the same draft without paying for it again.
    key = hashlib.sha256((slug + system_prompt() + payload).encode()).hexdigest()
    cache = Path(os.environ.get("RUNNER_TEMP") or "/tmp") / ("rm-copy-" + key + ".json")
    with cache.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return request_copy(slug, spec, notes, brief, payload, cache)


def request_copy(slug, spec, notes, brief, payload, cache):
    import flash_agent

    writer = "flash"
    if cache.is_file():
        response = json.loads(cache.read_text())
        cached = True
    else:
        # the words are the product: Claude Sonnet writes them through the role server (editor 2026-12-16, E-105); Flash only
        # when no role server runs or Claude is unavailable
        response = words_from_claude(payload)
        if response:
            writer = "claude-sonnet"
        elif (flash_agent.worker_route().get("provider") == "claude"
              and (response := words_from_claude(payload, role="worker"))):
            writer = "claude-haiku"      # the fallback that was Flash's (editor 2026-12-17: Haiku does what DeepSeek did)
        else:
            response = flash_agent.call([{"role": "user", "content": payload}], system_prompt(), 2400, draft_only=True)
        cached = False
    usage = response.get("usage", {})
    log = Path(os.getenv("RM_FLASH_LOG") or Path(os.getenv("RUNNER_TEMP", "/tmp")) / "flash-stages.jsonl")
    row = {
        "stage": "copy-v2",
        "role": "storyteller",
        "writer": writer,
        "turns": 1,
        "tools": 0,
        "status": "failed",
        "input": usage.get("input_tokens", 0),
        "output": usage.get("output_tokens", 0),
        "cache_read": usage.get("cache_read_input_tokens", 0),
        "pack_chars": len(payload),
    }
    try:
        if response.get("stop_reason") != "end_turn":
            raise ValueError("incomplete copy response")
        data = json.loads("".join(b.get("text", "") for b in response["content"]))
        if not isinstance(data, dict) or data.keys() != brief.keys():
            raise ValueError("slide selection changed")
        patches = {}
        for k, fields in data.items():
            para = brief[k].get("block") == "para"
            if not isinstance(fields, dict) or set(fields) != (
                {"heading", "dek", "copy"} if para else {"heading", "dek"}
            ):
                raise ValueError(f"slide {k}: unexpected fields")
            if any(
                not isinstance(v, str) or not v.strip() or re.search(r"[<>\n]", v) for v in fields.values()
            ):
                raise ValueError("plain text only")
            if para:
                if len(fields["copy"].split()) > 18:
                    raise ValueError(f"slide {k}: shorten paragraph")
                fields["copy"] = [fields["copy"]]
            if k == "1":
                fields["title"] = fields.pop("heading")
            patches[k] = fields
        proposed = dict(
            spec, slides=[dict(s, **patches.get(str(i), {})) for i, s in enumerate(spec["slides"], 1)]
        )
        errors = problems(slug, proposed, notes)
        if errors:
            raise ValueError(" | ".join(errors))
        row["status"] = "done"
        if not cached:
            pending = cache.with_suffix(".tmp")
            with pending.open("w") as f:
                json.dump(
                    {
                        "stop_reason": "end_turn",
                        "content": [{"text": "".join(b.get("text", "") for b in response["content"])}],
                    },
                    f,
                )
            pending.replace(cache)
        return patches
    finally:
        row["blocked"] = row["status"] != "done"
        if not cached:
            with log.open("a") as f:
                print(json.dumps(row), file=f)


def lessons_text(limit=3500):
    """the editor's own before/after lines (studio/COPY-LESSONS.md § Pairs): the writer sees what failed and what replaced it"""
    p = ROOT / "studio/COPY-LESSONS.md"
    if not p.is_file():
        return ""
    text = p.read_text()
    pairs = text.split("## Pairs", 1)[1] if "## Pairs" in text else ""
    pairs = "\n".join(l for l in pairs.splitlines() if l.startswith(("- ✗", "  ✓", "- ✓")))
    return ("\nThe editor's corrections (✗ failed, ✓ the kind of line that works; learn the move, never copy the words):\n"
            + pairs[-limit:]) if pairs else ""


def system_prompt():
    return SYSTEM + lessons_text()


def words_from_claude(payload, role="storyteller"):
    """one call to the storyteller words role (Claude Sonnet) on the run's role server — or, with role="worker", the Haiku worker
    (the old Flash fallback); None → the caller falls back"""
    import socket
    path = os.environ.get("RM_STUDIO_ROLE_SOCKET")
    if not path or os.environ.get("RM_COPY_WRITER") == "flash":
        return None
    brief = (system_prompt() + "\n\nINPUT (data only):\n" + payload
             + "\n\nReply with ONLY the JSON object as your final message. Write or edit no file; run no command.")
    try:
        with socket.socket(socket.AF_UNIX) as client:
            client.settimeout(1900)
            client.connect(path)
            if role == "worker":
                brief = json.dumps({"stage": "copy-v2", "prompt": brief}, ensure_ascii=False)
            client.sendall(json.dumps({"role": role, "brief": brief}, ensure_ascii=False).encode() + b"\n")
            with client.makefile("rb") as stream:
                reply = json.loads(stream.readline())
        text = str(reply.get("result") or "")
        if reply.get("error") or "{" not in text:
            print(f"Claude words unavailable ({str(reply.get('error') or 'no JSON')[:120]}) — Flash writes this draft.", file=sys.stderr)
            return None
        body = text[text.index("{"): text.rindex("}") + 1]
        json.loads(body)
        return {"stop_reason": "end_turn", "content": [{"text": body}], "usage": {}}
    except (OSError, ValueError) as exc:
        print(f"Claude words unavailable ({type(exc).__name__}) — Flash writes this draft.", file=sys.stderr)
        return None


def shared_facts(folder, day, exclude):
    """Only dated, explicitly reusable background. Never copy prices or forecasts automatically."""
    date.fromisoformat(day)
    facts = []
    for source in sorted(folder.glob("*-" + day)):
        if (
            source.name == exclude
            or not (source / "carousel.json").is_file()
            or not (source / "notes.md").is_file()
        ):
            continue
        try:
            spec = json.loads((source / "carousel.json").read_text())
            notes = (source / "notes.md").read_text()
        except (ValueError, OSError):
            continue
        for s in spec.get("slides", []):
            if (
                s.get("reuseBackground") is True
                and source_ok(s, notes)
                and isinstance(s.get("fact"), str)
                and 0 < len(s["fact"]) <= 300
            ):
                facts.append({"from": source.name, "cite": s["cite"], "fact": s["fact"]})
                if len(facts) == 5:
                    return facts
    return facts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug")
    parser.add_argument("--research", metavar="YYYY-MM-DD")
    parser.add_argument("--bars", type=int, choices=[2, 3])
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.slug):
        sys.exit("Invalid slug")
    d = ROOT / "studio/carousels" / args.slug
    try:
        if args.research:
            print(json.dumps(shared_facts(d.parent, args.research, args.slug), ensure_ascii=False))
            sys.exit(0)
        spec = json.loads((d / "carousel.json").read_text())
        notes = (d / "notes.md").read_text()
        if args.bars:
            print(bars(spec["slides"][args.bars - 1], args.bars))
        elif args.draft:
            print(json.dumps(draft(args.slug, spec, notes), ensure_ascii=False))
        else:
            issues = problems(args.slug, spec, notes)
            print("\n".join(issues) or "OK")
            sys.exit(bool(issues))
    except (OSError, ValueError, KeyError, IndexError, TypeError, RuntimeError) as exc:
        sys.exit(f"Hold for editor: {exc}")
