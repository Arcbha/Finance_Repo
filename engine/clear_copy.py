#!/usr/bin/env python3
"""engine/clear_copy.py — a first draft a newcomer can follow (Archit, 2026-12-23; switch economics.budget.phase_slugs "15_clear_copy").

Why: the fresh reader passed none of the 12 saved posts. Its complaints repeat: a term nobody explained (GIFT Nifty, Brent, TEU), a
move with no cause ("the curbs are never explained"), a figure with nothing to size it, a story change with no label, the same
line twice. The fact table held bare figures, so neither the plan nor the slide words could say more without inventing it.

What it adds, all inside calls that are made anyway:
  facts   each row also brings `why`, `background` and `compare`, kept only when its own article says so (carry)
  words   the slide words call answers, per slide: what happened, why, why the reader should care, compared with what, which fact
  checks  code reads the draft for repeated lines, unexplained terms and abbreviations, a % move with no period, a cause or
          comparison the fact offers and the slide leaves out. They steer the plan's and the words call's own fix rounds and are
          printed; on their own they never stop a post and never start another planner call.

  python3 engine/clear_copy.py <slug> [...]     what the checks say about a saved post, no AI
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
PHASE = "15_clear_copy"
CONTEXT = ("why", "background", "compare")

FACT_RULES = """
Every fact row also carries three short fields, each taken from the same article, or "" when the article does not say it:
"why": the cause as the article states it, in ≤ 18 words, naming who acted ("the US limited sales of advanced AI chips to China").
"background": what a newcomer must know to follow the fact, ≤ 18 words: who the company or body is, what the rule covers, who may use it.
"compare": what the figure is measured against, ≤ 14 words: the earlier level, the previous close, last year, a total.
Never guess a cause, never join two events the article does not join. "text" stays one claim, as described above."""

WORD_RULES = """Before writing a slide, answer five questions for it from the fact table, and return them as "answers" beside its other fields:
{"what": "<what happened>", "why": "<the cause the fact table gives, or null>", "care": "<what it changes for an Indian investor>",
"compared_with": "<what the figure is measured against, or null>", "fact": "<the fact ID that supports it>"}. "answers" is never printed, and null belongs there alone: leave a row's empty cell out.
Then make the printed words carry those answers: the heading and dek already say part of them, so the body says what they leave out,
first the why, then the comparison, then what it changes for the reader. A fact's why, background and compare are verified: use them.
When a fact has no why, never invent one.
- kicker: 2–4 words naming this slide's own story, so a reader sees at once that the subject changed.
- A term in "Terms to explain" is explained in a few plain words where it first appears, inside the sentence: "GIFT Nifty (overnight
  Nifty futures) was at …". Never a separate "X is the …" sentence. Any other abbreviation gets the same treatment.
- A % move says since when: vs previous close, since last year, from what to what. A quarter names its year.
- Plain facts, no figure of speech ("into view", "news in hand"). Every table row states something definite. With two companies on a
  slide, name the one you mean: never "the group" or "its".
- The slide's group (who) stands inside a sentence as its subject or object ("Bond investors lost the 182-day auction"), never as an
  opening "For <group>, …" or a label "Group: …".
- The body never repeats a line or a figure of the heading or dek, nor of another slide.
- "It", "they", "this" only after the thing is named on the same slide. A list item names its subject: never "Buyback price." alone.
"""

PLAN_RULES = """- A fact's CONTEXT line (why, background, compare) is verified: the dek says the why or what it changes for the reader, never the
  headline again. Where a fact has no why, do not suggest one.
- When a slide starts an unrelated story, its headline names the new company or body and what it did, so it reads alone.
- Your headings and deks are printed as they stand; no later step may change them. So in them: no figure of speech ("a thinner cushion",
  "a reprieve", "on paper"), and after the cover no question. A forecast names who made it. A share or a rise names what it is a share of and, when its fact gives it, the level
  before it. A company, event or cause appears only if this slide or an earlier one has introduced it; so does the follow line's subject.
- No two slides share a headline or dek idea; the closing names what to watch and why it matters, not the earlier headlines.
"""

STOP = set("about after again also amid been before being could does each earlier every first from have here into its more most much "
           "over said says such than that their them then there these they this those through today under very were what when where "
           "which while will with would your indian india investors investor market markets shares share stocks stock".split())
MOVE = re.compile(r"(?i)(?<!-)\b(?:rise|rises|rose|risen|fall|falls|fell|fallen|gain|gains|gained|drop|drops|dropped|jump\w*|slip\w*|sink|sinks|"
                  r"sank|slid|slides?|plung\w*|surg\w*|climb\w*|shed|sheds|lost|loses|down|up|higher|lower|grew|grows|declin\w*|tumbl\w*)\b")
PERIOD = re.compile(r"(?i)\b(?:vs|versus|from|against|than|since|compared|previous|prior|last|yesterday|overnight|a year|year-on-year|yoy|qoq|"
                    r"session|trade|after the close|(?:first|second|third|\w+th) day|quarter|month|week|annual\w*|in a day|on (?:mon|tues|wednes|thurs|fri|satur|sun)day|on \d{1,2} [A-Z][a-z]+|"
                    r"months|years|this year|year[- ]to[- ]date|(?:in|through|to|by|for|during) (?:January|February|March|April|May|June|July|August|September|October|November|December))\b")
FIG = re.compile(r"[₹$€]?\s?\d[\d,]*(?:\.\d+)?\s?(?:%|crore|lakh|million|billion|trillion|cr\b|bn\b|mn\b)?")
# abbreviations a reader of Indian market news meets daily; anything else in capitals is explained once
KNOWN = set("US UK EU UN UAE AI CEO CFO MD IT TV IPO RBI SEBI NSE BSE GST EV GDP ETF OK AM PM IST INR USD SBI LIC HDFC ICICI TCS AMD "
            "ITC DLF ONGC NTPC BPCL HPCL IOC BMW IBM HCL UPI EMI SIP PAN ATM".split())
GENERIC = set("what watch next today market markets news story cues week open close look ahead tomorrow".split())


def on(slug):
    import post_budget
    return post_budget.phase_on(PHASE, slug)


def terms():
    """{term: plain words} — studio/glossary.json `first_draft`"""
    return json.loads((ROOT / "studio/glossary.json").read_text()).get("first_draft") or {}


def content(text):
    """the words that carry meaning, cut to five letters so "curbs" meets "curb" and "exporters" meets "exports\""""
    return {w[:5] for w in re.findall(r"[a-z]{4,}", str(text or "").lower().replace("’", "'")) if w not in STOP}


def figs(text):
    """the figures a reader would remember: a %, an amount or a count from 100 up; never a date, a year or an index name"""
    from fact_pack import NOT_FIGURES
    out = set()
    for m in FIG.findall(NOT_FIGURES.sub(" ", str(text).replace("*", ""))):
        x = re.sub(r"[^\d.%]", "", m).strip(".")
        if re.sub(r"\D", "", x) and not re.fullmatch(r"20\d\d", x) and (re.search(r"[%₹$€a-z]", m) or float(x) >= 100):
            out.add(x)
    return out


def topic(text):
    """content() without the names: two lines about one company are not the same line"""
    words = str(text).replace("*", "").split()
    return content(" ".join(w for i, w in enumerate(words) if i == 0 or not re.match(r"\W*[A-Z]", w)))


# ------------------------------------------------------------------ facts
def digest(text, limit):
    """fact_pack.digest keeps only paragraphs with a number, so the sentence that says why never reached the call: the opening and
    the paragraphs that give a cause come along, inside the same limit"""
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    cause = re.compile(r"(?i)\b(?:because|due to|after|amid|as investors|owing to|triggered|following|driven by|means|allows?|under the)\b")
    rank = lambda i: 0 if i < 2 else 1 if re.search(r"\d", paras[i]) and cause.search(paras[i]) else 2 if re.search(r"\d", paras[i]) else 3  # noqa: E731
    keep, size = set(), 0
    for i in sorted((i for i in range(len(paras)) if i < 2 or re.search(r"\d", paras[i]) or cause.search(paras[i])), key=lambda i: (rank(i), i)):
        if size + len(paras[i]) <= limit:
            keep.add(i)
            size += len(paras[i])
    return "".join(paras[i] + "\n" for i in sorted(keep))


def said(line, source):
    """the source says this in one place: two neighbouring sentences hold most of its words and every one of its figures"""
    want, need = content(line), figs(line)
    if len(want) < 2:
        return False
    sents = [s for s in re.split(r"(?<=[.!?])\s+|\n+", source) if s.strip()]
    for i in range(len(sents)):
        near = " ".join(sents[i:i + 2])
        if len(want & content(near)) >= 0.6 * len(want) and need <= figs(near):
            return True
    return False


# a passage that gives a reason, not only two facts side by side
REASON = re.compile(r"(?i)\b(?:because|due to|owing to|driv\w*|led by|trigger\w*|amid|as|after|follow\w*|on account of|thanks to|help\w*|boost\w*|weigh\w*|so that|"
                    r"in order to|aim\w*|under|result\w*|caus\w*|reflect\w*|concerns?|fears?|hopes?|cheer\w*|fuel\w*|prompt\w*|drag\w*|pressur\w*|lift\w*|spark\w*|"
                    r"on the back of|attribut\w*|cit(?:ed|es|ing)|blam\w*|reasons?|why|since|ahead of|support\w*|spur\w*|with|investors (?:sold|bought|dumped))\b")


def gives_reason(line, fact, source):
    """the article gives `line` as the reason for this fact: the passage that says it also speaks of the fact and joins the two. November's
    inflation was put down to December's oil prices because both stood in one article (E-316)"""
    import fact_pack
    want, own, sents = content(line), content(fact), fact_pack.sentences(source)
    if not sents or not own:
        return False
    i = max(range(len(sents)), key=lambda k: len(want & content(" ".join(sents[k:k + 2]))))
    return bool(REASON.search(" ".join(sents[i:i + 2]))) and len(own & content(" ".join(sents[max(0, i - 1):i + 2]))) >= 0.15 * len(own)


# "Sebi proposed a phased rollout", "The board approved the dividend": the news once more, not what brought it about. Asked to print such a "cause", the
# writer replaced a clear line with it, and the paid reader could follow neither (midday-2026-12-25-v2 slide 2)
ANNOUNCED = re.compile(r"^(?:(?:The|A|An|Its|Their) )?(?:[\w&.’'-]+ ){1,5}?(?:has |have |had )?(?:proposed|announced|approved|declared) (?!to\b)")
MOVES = re.compile(r"(?i)\b(?:rose|risen|rises?|rising|fell|fallen|falls?|falling|jump\w*|gain\w*|lost|loses?|surg\w*|slid|slides?|slump\w*|tumbl\w*|rall(?:y|ied|ies)|"
                   r"climb\w*|declin\w*|drop\w*|soar\w*|plung\w*|crash\w*|up|down|higher|lower)\b")      # an approval or a new duty does move a price: there it is the cause
PURPOSE = re.compile(r"(?i)\b(?:because|ahead of|due to|owing to|so that|in order to|citing|since|amid|to (?!the\b|be\b|\d)[a-z]+|could|would|may|aim\w*|concerns?|fears?)\b")


def own_reason(r, texts):
    """the row keeps its why only as the article gives it: a why that says the fact again goes, one the article does not give as the
    reason is background. Packs saved before E-316 pass here again when the slide words are written"""
    ids = [s for s in dict.fromkeys([*(r.get("verified_in") or []), *(r.get("cited") or r.get("sources") or [])]) if s in texts]
    why = r.get("why")
    if not why or not ids:
        return r
    if len(content(why) - content(r.get("text"))) < 0.35 * len(content(why)):
        r.pop("why")
    elif ANNOUNCED.search(why) and not PURPOSE.search(why) and not MOVES.search(str(r.get("text") or "")):
        r.pop("why")
        r["background"] = f"{r['background'].rstrip(' .')}; {why}" if r.get("background") else why
    elif not any(gives_reason(why, r["text"], texts[s]) for s in ids if said(why, texts[s])):
        r.pop("why")
        r["background"] = f"{r['background'].rstrip(' .')}; {why}" if r.get("background") else why
    return r


def carry(rows, texts):
    """keep each row's why / background / compare only when an article it cites says so, and never one that repeats the fact. A
    comparison that brings a new figure joins the fact's own text once an article backs the two together, so the plan and the slide
    may print it; a new figure anywhere else would be refused on the slide, so that line goes. A why the article does not give as the
    reason is kept as background, and one that only says the fact again goes"""
    import fact_pack
    import fig_meaning
    for r in rows:
        own = content(r.get("text"))
        ids = [s for s in dict.fromkeys([*(r.get("verified_in") or []), *(r.get("cited") or r.get("sources") or [])]) if s in texts]
        more = " ".join(str(r.get("compare") or "").replace("|", "/").split()).strip(" .")
        if r.get("status") == "OK" and figs(more) - figs(r["text"]) and len(more.split()) <= 20 and len(r["text"]) + len(more) <= 240:
            both = f"{r['text'].rstrip(' .')} (compare: {more})."
            if any(said(more, texts[s]) and fig_meaning.backs(both, texts[s], fact_pack.NOT_FIGURES) for s in ids):
                r["text"] = both
        for k in ("compare", "why", "background"):
            line = " ".join(str(r.get(k) or "").replace("|", "/").split())
            if figs(line) - figs(r.get("text")):
                line = ""
            new = content(line) - own or (k == "compare" and "(compare:" in r["text"])
            if line and new and len(line.split()) <= 26 and any(said(line, texts[s]) for s in ids):
                r[k] = line
            else:
                r.pop(k, None)
        own_reason(r, texts)
    return rows


def context(row):
    return {k: row[k] for k in CONTEXT if row.get(k)}


def pack_rows(slug):
    f = ROOT / "studio/carousels" / slug / "facts.json"
    try:
        return [r for r in json.loads(f.read_text()).get("facts") or [] if r.get("status") == "OK"]
    except (OSError, ValueError):
        return []


# ------------------------------------------------------------------ prompts
def explain(text):
    """the glossary terms a text uses, with the plain words to explain them by"""
    gloss = terms()
    return {t: p for t, p in gloss.items() if find(t, text) and not inside(t, text, gloss)}


def inside(term, text, gloss):
    """"margin" in "net interest margin", "Nifty" in "GIFT Nifty": the longer term is the one to explain"""
    return any(term != u and term.lower() in u.lower() and find(u, text) for u in gloss)


def find(term, text):
    flags = 0 if term.isupper() else re.I
    return re.search(rf"(?<![\w&]){re.escape(term)}s?(?![\w&])", str(text), flags)


def plan_text(slug):
    rows = pack_rows(slug)
    lines = [f"{r['id']}: " + " · ".join(f"{k}: {v}" for k, v in context(r).items()) for r in rows if context(r)]
    use = explain(" ".join(json.dumps([r.get("text"), context(r)], ensure_ascii=False) for r in rows))
    return (PLAN_RULES + ("CONTEXT (verified, by fact ID; print a figure from it only if the fact itself has it):\n" + "\n".join(lines) + "\n" if lines else "")
            + ("Terms to explain where first used: " + "; ".join(f"{t} = {p}" for t, p in use.items()) + "\n" if use else "")
            + rates_note([(r["id"], r["text"]) for r in rows]))


def words_text(spec, nums, pack):
    sl = spec["slides"]
    seen = json.dumps([[sl[n - 1].get("heading"), sl[n - 1].get("dek")] + [[pack[c].get("text"), context(pack[c])] for c in cited(sl[n - 1]) if c in pack]
                       for n in nums], ensure_ascii=False)
    use = explain(seen)
    free = [n for n in nums if sl[n - 1].get("whoTold")]
    alone = f"- Slide(s) {', '.join(map(str, free))}: another slide names the affected people. Never add shareholders or investors to a sentence " \
            "that isn't about them.\n" if free else ""
    return WORD_RULES + alone + ("Terms to explain: " + "; ".join(f"{t} = {p}" for t, p in use.items()) + "\n" if use else "")


# ------------------------------------------------------------------ checks
def cited(s):
    c = s.get("cite") or []
    return [c] if isinstance(c, str) else list(c)


def body(s):
    key = {"numbered": "items", "para": "copy"}.get(s.get("block"), s.get("block"))
    out = []
    for x in (s.get(key) if key else None) or []:
        out.append(" ".join(str(x[k]) for k in ("name", "value", "change", "note", "text") if x.get(k)) if isinstance(x, dict) else str(x))
    return [x for x in out if x not in (s.get("heading"), s.get("dek"))]


def lines(s):
    return [str(x) for x in (s.get("heading") or s.get("title"), s.get("dek") or s.get("sub"), *body(s)) if x]


def is_gift(line):
    return line.startswith("GIFT Nifty")          # engine/gift_nifty.py's own sentence: market data, not a draft line


def same(a, b, subject=frozenset()):
    """two lines that say the same thing: most of the shorter one's words are in the other, or a long identical line"""
    x, y = topic(a) - subject, topic(b) - subject
    return min(len(x), len(y)) >= 3 and len(x & y) >= 0.75 * min(len(x), len(y)) and not (figs(a) ^ figs(b) and figs(a) and figs(b))


def repeats(slides):
    """{n: [problem]}: a heading or line told again on a later slide, a body that says its own heading, dek or figure again"""
    out, seen = {}, []
    # the post's own subject stands on most slides ("gold", "loan"): sharing it makes no two lines the same (test 50, E-259)
    own = [topic(" ".join(lines(s))) for s in slides]
    subject = {w for w in set().union(*own) if sum(w in x for x in own) > len(slides) / 2} if len(slides) >= 5 else set()
    for n, s in enumerate(slides, 1):
        locked = {str(v) for v in (s.get("lockedCopy") or {}).values()}          # the plan's line: the words call may not change it
        ls = [x for x in lines(s) if not is_gift(x)]
        head = [str(x) for x in (s.get("heading"), s.get("dek")) if x]
        for x in ls:
            for m, y in seen:
                if x not in locked and same(x, y, subject):
                    out.setdefault(n, []).append(f"“{x[:60]}” says slide {m} again (“{y[:50]}”): say something new")
                    break
        rows = s.get("block") == "rows"
        for x in body(s):
            if is_gift(x):
                continue
            if any(same(x, h) for h in head):
                out.setdefault(n, []).append(f"“{x[:60]}” repeats this slide's own heading or dek: use the line for the why or the comparison")
            elif not rows and (again := sorted(figs(x) & figs(" ".join(head)))):
                out.setdefault(n, []).append(f"“{x[:60]}” prints {again[0]} a second time on this slide: say what it means instead")
        seen += [(n, x) for x in ls]
    return out


def explained(term, plain, text):
    """the slide explains the term: its plain words are there, or a bracket or an aside follows it"""
    key = content(plain) - content(term)
    rest = content(re.sub(re.escape(term), " ", text, flags=re.I))
    if key and len(key & rest) >= max(1, round(0.4 * len(key))):
        return True
    # "the price range, called the price band", "its cash conversion cycle, from buying stock to collecting cash", "lead managers handle …" (E-468)
    return bool(re.search(rf"(?i)(?<!\w){re.escape(term)}s?(?:\s*\(|,\s+(?:the|a|an|or|which|from|its|meaning)\b|\s+(?:means?|covers?|handles?|decides?)\b)"
                          rf"|(?:[\w-]+ ){{2}}[\w-]+, called (?:the |an? )?{re.escape(term)}", text))


def spelled(ab, text):
    """“Global Trade Research Initiative (GTRI)” or “GTRI (a trade research group)”"""
    return bool(re.search(rf"\(\s*{ab}\s*\)|\b{ab}s?\s*(?:\(|,\s+(?:the|a|an)\b)", text))


def unexplained(slides, names=()):
    """{n: [problem]}: a glossary term or an unknown abbreviation at its first use"""
    out, done, gloss = {}, set(), terms()
    skip = KNOWN | {w for t in gloss for w in t.split() if w.isupper()} | set(names)
    for n, s in enumerate(slides, 1):
        text = " ".join(lines(s))
        for t, plain in gloss.items():
            if t in done or not find(t, text):
                continue
            if inside(t, text, gloss):
                continue
            if n == 1:
                continue                          # the cover raises the question; slide 2 on explains it
            done.add(t)
            if not explained(t, plain, text):
                out.setdefault(n, []).append(f"“{t}” is never explained: add “{plain}” in the sentence that uses it")
        for ab in dict.fromkeys(re.findall(r"\b[A-Z]{3,6}\b", text)):
            if ab in skip or ab in done or n == 1:
                continue
            done.add(ab)
            if not spelled(ab, text) and not any(ab in m[0].split() for m in COMPANY.finditer(text)):      # "IIFL Finance" is a name: its letters need no words
                out.setdefault(n, []).append(f"“{ab}” is an abbreviation nobody explains: say what it is in a few words, or leave it out")
    for t, n, late, sentence in late_meanings(slides, names):
        out.setdefault(n, []).append(f"“{t}” is explained only on slide {late} (“{sentence}”): say what it means here, in the sentence that uses it")
    return out


# a drafting note or an announcement printed as copy (midday-2026-12-21-v2, first review: "Actual sales could be far smaller, as the slide notes.")
NOTE = re.compile(r"(?i)\bas (?:the|this) (?:slide|fact|note|pack|article)s? (?:notes?|says?|shows?|states?)\b|\b(?:the|this) slide (?:notes|says|shows)\b"
                  r"|\bhere(?: i|')s the (?:key|main|real) (?:point|thing|takeaway)\b")


# readers' own words, 21-24 December: "a figure of speech, and I had to guess whether it means ownership or only a possibility" (E-238)
DECODE = re.compile(r"(?i)\b(?:brings? .{3,40} into view|with the news in hand|keeps? in mind|yet to answer|feels? it first|already on paper|follows? below|the clock (?:runs|starts|is ticking)|widen\w* (?:the|its) net|wider net)\b")
COMPANY = re.compile(r"\b(?:[A-Z][\w&]+ )+(?:Group|Holdings?|Industries|Investments?|Bank|Finance|Motors?|Ltd|Limited|Aluminium|Steel|Power|Consumer|Foods)\b")
WHOSE = re.compile(r"^(?:The (?:group|company|firm)\b|Its\b)")


# "JPMorgan cites Manappuram's slower growth prospects" adds only "cites" to a fact that ends "citing slower growth prospects" (E-259)
TELLS = re.compile(r"(?i)\b(?:cit(?:es?|ed|ing)|says?|said|expect\w*|anticipat\w*|estimat\w*|points? to|pointed to|believes?|sees?)\b")


# "A subsector is a smaller branch …", "Back pay is money …", "A refund is tax handed back.": what a word means, never what happened
# ("The plan is …", "This means …", "Signing is targeted …", "Gold is most of the loans", "The toll is a ticket you can't skip")
MEANS = re.compile(r"(?P<a>An? )?(?P<t>[A-Za-z][\w’'-]*(?: [a-z][\w’'-]*){0,2}) (?:is|are|means?|refers? to) "
                   r"(?=(?:an?|the|one|any|what|how|when) |(?:money|cash|tax|shares?|loans?|goods|people|companies|firms|[a-z]{4,}er) )(?P<d>[^.;:?!]+)\.?")
NO_TERM = frozenset("the this that these those it its they their there he she we you your our what which who here some many most all each both no not now "
                    "more less another other such one two three first next last".split())
A_CLAIM = re.compile(r"(?:an?|the|one) (?:\w+ )?(?:steps?|signs?|risks?|tests?|chances?|ways?|wins?|blows?|boosts?|reminders?|matters?|questions?|starts?|bets?|"
                     r"records?|half|third|quarter|fifth|tenth|part|most|main|biggest|largest|first|last|next|only|key|reason|result|goal|aim|problem|"
                     r"days?|weeks?|months?|years?|good|bad|big|long|tickets?|story|bridge|race|game|door|key)\b")
root = lambda w: re.sub(r"(?:ies|y|es|s)$", "", w.lower())  # noqa: E731


def uses(term, text):
    """the text says the term, one or many of it, also inside a longer name ("subsector" in "service subsectors")"""
    want, have = [root(w) for w in term.split()], [root(w) for w in re.findall(r"[\w’'-]+", str(text))]
    return any(have[i:i + len(want)] == want for i in range(len(have)))


def meaning(sentence):
    """(term, plain words) when the sentence only says what a common word means; None otherwise. One with a figure or a name in it tells
    this story's facts too: it stays where its citation is"""
    m = MEANS.fullmatch(str(sentence).replace("*", "").strip())
    if not m or re.search(r"[\d₹$%]", m["d"]) or re.search(r" (?!I\b)[A-Z]", str(sentence)) or A_CLAIM.match(m["d"]):
        return None
    words = m["t"].split()
    if root(words[0]) in NO_TERM or words[0].lower() in NO_TERM or not m["a"] and not words[0][0].isupper():
        return None
    if not m["a"] and (words[0].lower().endswith("ing") or len(words) == 1 and not words[0].endswith("s")):      # "Gold is the …", "Buying is a …"
        return None
    return " ".join([words[0].lower(), *words[1:]]), m["d"].strip()


def told_here(term, plain, s):
    """the slide already says what the term means, in these words or its own ("Subsectors are narrower service areas, …")"""
    own = [m for line in lines(s) for x in re.split(r"(?<=[.!?])\s+", line) for m in [MEANS.match(x.replace("*", ""))] if m]
    return explained(term, re.sub(r"\b(?:same|other|own)\b", "", plain), " ".join(lines(s))) or any([root(w) for w in m["t"].split()] == [root(w) for w in term.split()] and not A_CLAIM.match(m["d"]) for m in own)


def late_meanings(slides, names=()):
    """[(term, slide that uses it first, slide that says what it means, that sentence)]. The reader of evening-2026-12-26-v3 met "144 service
    subsectors" on slide 2 and the meaning on slide 6, and the post was not certified for it (E-583). The cover may use the word: it raises
    the question and slide 2 on answers it, as for the glossary's terms"""
    out, gloss = [], terms()
    known = {str(x).lower() for x in names}
    for late in range(3, len(slides) + 1):
        for sentence in (x for line in lines(slides[late - 1])[1:] for x in re.split(r"(?<=[.!?])\s+", line)):
            found = meaning(sentence)
            if not found or found[0] in known or any(root(found[0]) == root(t) for t in gloss):      # the glossary's own terms have their own check
                continue
            term, plain = found
            first = next((n for n in range(2, late) if uses(term, " ".join(lines(slides[n - 1])))), None)
            if first and not any(told_here(term, plain, slides[n - 1]) for n in range(first, late)):
                out.append((term, first, late, sentence))
    return out


def told_elsewhere(slides, n):
    """the body sentences of slide n that give way to a meaning: each word of them stands on this slide or another one, and they carry no
    figure and no condition. The first of them goes, never two"""
    import slide_build
    copy = slides[n - 1]["copy"]
    for i, line in enumerate(copy):
        parts = re.split(r"(?<=[.!?])\s+", str(line))
        for x in parts:
            rest = [y for y in [" ".join(p for p in parts if p != x) if k == i else c for k, c in enumerate(copy)] if y]
            others = " ".join(y for k, s in enumerate(slides, 1) for y in (lines({**s, "copy": rest}) if k == n else lines(s)))
            if rest and not re.search(r"\d", x) and not slide_build.LIMITS.search(x) and content(x) <= content(others):
                yield rest


# ------------------------------------------------------------------ two growth rates for one thing (E-592)
RATE = r"\d+(?:\.\d+)?%"
GREW = re.compile(rf"(?i)\b(?:grew|grown|growing|expanded)\b|\b(?:rose|risen|up|increased|climbed|jumped|surged)\b(?=[^.;]*?{RATE}[^.;]*\b(?:year[- ]on[- ]year|YoY|(?:from|than|over) (?:a|the previous|last) year)\b)|\bgrowth\b")
AHEAD = re.compile(r"(?i)\b(?:could|may|might|would|will|likely|estimates?|sees|expects?|expected|forecasts?|projects?|projected|target\w*|aims?)\b")
SCOPE = re.compile(r"(?i)\b(?:retail|overall|all|total|entire|only|non-?bank|NBFCs?|banks?|corporate|home market|exports?|domestic|rural|urban|secured|unsecured)\b")
WHEN = re.compile(r"(?i)\b(?:(?:Jan|Febr)uary|March|April|May|June|July|August|(?:Sept|Nov|Dec)ember|October|(?:first|second|third|fourth) quarter|quarter|[QH][1-4]|FY ?\d\d|20\d\d)\b")
WHOLE = set("india indias indian portfolio book books market business figure around about slow slows slowed slowing ease eases eased easing fall falls falling fell the its their this that "
            "annual yearly strong faster slower according investment bank firm data says shows with while but and for from has have had was were is are been of in on to a an "
            "overall total entire retail all".split())


def growth_rates(text):
    """the growth a text prints as a fact → [(what grew, {its %}, the sentence)]; a forecast is no rival of what was measured"""
    out = []
    for x in re.split(r"(?<=[.!?])\s+", str(text or "").replace("*", "").replace("’", "'")):
        got, m = set(re.findall(RATE, x)), GREW.search(x)
        if not got or not m or AHEAD.search(x):
            continue
        head = re.split(r"[,;:]|\b(?:as|while|because|after|when)\b", x[:m.start()])[-1]
        what = {re.sub(r"(?:'s|s)$", "", w) for w in set(re.findall(r"[a-z][\w'-]+", head.lower().replace("lending", "loan"))) - WHOLE} - WHOLE
        rest = set(re.findall(RATE, x[m.start():]))
        if what and rest:
            out.append((frozenset(what), rest, x))
    return out


def differs(a, b):
    """what two growth lines do not share, in words: their dates and what they count"""
    said = [", ".join(dict.fromkeys(m.group(0) for rx in (WHEN, SCOPE) for m in rx.finditer(x))) or "no period, nothing on what is counted" for x in (a, b)]
    return f"the first says {said[0]}; the second {said[1]}" if said[0] != said[1] else "neither says how they differ"


def told_apart(a, b):
    """each line itself says for when and for whom, and they are not the same"""
    when, who = [{m.group(0).lower() for m in WHEN.finditer(x)} for x in (a, b)], [{m.group(0).lower() for m in SCOPE.finditer(x)} for x in (a, b)]
    return all(when) and all(who) and when[0] != when[1] and who[0] != who[1]


def two_rates(texts, apart=told_apart):
    """[(key, text)] → [(key, key, sentence, sentence)]: one thing grew by two different rates in two places. "Retail gold loan growth slows to
    about 67%" on the cover and "gold loan book grew 61%" on slide 2, another month and another count, stood in every paid look at
    evening-2026-12-26-v2; three readers asked (E-592)"""
    seen, out = [], []
    for key, text in texts:
        for what, rates, x in growth_rates(text):
            for k, w, r, y in seen:
                if k != key and w == what and not r & rates and not apart(y, x) and not any({k, key} == {o[0], o[1]} for o in out):
                    out.append((k, key, y, x))
            seen.append((key, what, rates, x))
    return out


def rival_rates(slides):
    """{n: [problem]} for the slides of a post; the cover's own line stands, so the later slide is told"""
    out = {}
    for m, n, y, x in two_rates([(n, " ".join(f"{str(t).rstrip('.')}." for t in lines(s) if not is_gift(t))) for n, s in enumerate(slides, 1)]):
        out.setdefault(n, []).append(f"“{x[:70].rstrip('.')}” and slide {m}'s “{y[:70].rstrip('.')}” give one thing two growth rates ({differs(y, x)}): print one of them, "
                                     "or say in both lines for when and what each counts")
    return out


def rates_note(facts):
    """for the planner, before it chooses: the confirmed facts that would put two growth rates for one thing on two slides"""
    return "".join(f"{a} and {b} give the growth of one thing in two ways ({differs(x, y)}). Tell the growth of one of them only; the other may give its size "
                   "or its share. If both must stand, each line says for when and what it counts.\n" for a, b, x, y in two_rates(facts, lambda *_: False))


def meaning_first(slides, faults, nums=None, writer_next=False):
    """the meaning goes where the reader meets the word, before anything is drawn or asked → what was done. It is printed after the body
    line that uses the word, else first in the body, and the later slide gives it up: told twice, the paid reader named the repeat
    (evening-2026-12-26-v3, third look). A later slide with no other line keeps it only while the writer is asked next, for a new line
    there (repeats says so). nums: the slides that may change. Where it does not fit, one sentence the post tells elsewhere makes room; no figure and no condition is cut for it.
    Where that is not enough either, the slide stays as it is and the writer is asked (unexplained)"""
    done = []
    for term, first, late, sentence in late_meanings(slides):
        a, b = slides[first - 1], slides[late - 1]
        if a.get("block") not in (None, "", "para") or not isinstance(a.get("copy"), list) or b.get("block") not in (None, "", "para"):
            continue
        if any("copy" in (s.get("lockedCopy") or {}) for s in (a, b)) or nums is not None and not {first, late} <= set(nums):
            continue
        old = {n: json.loads(json.dumps(slides[n - 1].get("copy"))) for n in (first, late)}
        before = {n: set(faults(n)) for n in old}

        def with_it(copy):
            at = next((i for i, x in enumerate(copy) if uses(term, x)), None)
            if at is not None:
                return [f"{x} {sentence}" if i == at else x for i, x in enumerate(copy)]
            return [sentence, *copy] if len(copy) < 2 else [f"{sentence} {copy[0]}", *copy[1:]]
        left = [x for x in (" ".join(y for y in re.split(r"(?<=[.!?])\s+", str(line)) if y != sentence) for line in b["copy"]) if x]
        full = len(" ".join(left).split()) >= 8
        if left == old[late] or not full and not writer_next:            # it stands in the dek there, or would leave a slide with no line
            continue
        for x in [old[first], *told_elsewhere(slides[:-1], first)]:
            a["copy"], b["copy"] = with_it(x), left if full else old[late]
            new = {n: set(faults(n)) - before[n] for n in old}
            if not new[first] and all(not full and f"says slide {first} again" in p for p in new[late]):
                done.append(f"slide {first}: says what “{term}” means, where it is first used; " + (f"it moved from slide {late}" if full else f"slide {late} gets a new line"))
                break
            a["copy"], b["copy"] = old[first], old[late]
    return done


def told_once(slides, pack):
    """two facts can carry one cause ("weak gold prices weigh on growth, NIM and asset quality"; "… on loan growth"): the first slide that
    tells it keeps it. Offered to both, the second was asked for a new line twice and turned it round (test 50, E-259) → the pack"""
    pack, seen = dict(pack), []
    told = {k: c for s in slides[1:-1] for c in cited(s) for k in spans((pack.get(c) or {}).get("text"))}
    for s in slides[1:-1]:
        for c in cited(s):
            if any(told.get(k, c) != c for k in spans((pack.get(c) or {}).get("compare"))):      # another slide's fact gives that length of time
                pack[c] = {k: v for k, v in pack[c].items() if k != "compare"}
            why = (pack.get(c) or {}).get("why")
            has = topic(TELLS.sub(" ", why or ""))
            if why and any(c != k and len(has & w) >= max(4, 0.5 * min(len(has), len(w))) for k, w in seen):
                pack[c] = {k: v for k, v in pack[c].items() if k != "why"}
            elif why:
                seen.append((c, has))
    return pack


COUNT = {w: str(i) for i, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split(), 1)}
SPAN = re.compile(rf"(?i)\b(\d+|{'|'.join(COUNT)})(?:(?:[- ]?(?:day|week|month|year)s?)?(?:-? (?:to|or|and) |[-–])(\d+|{'|'.join(COUNT)}))?[- ](day|week|month|year)s?\b(?![- ](?:high|low|old)\b)")


def spans(text):
    """the lengths of time a text gives → {(("14", "28"), "day"): "14 and 28 days"}. "10-year" names a bond, so a lone N-year is none"""
    out = {}
    for m in SPAN.finditer(str(text or "")):
        ns = tuple(COUNT.get(x.lower(), x) for x in m.groups()[:2] if x)
        if len(ns) > 1 or not re.search(r"(?i)-year$", m[0]):
            out[ns, m[3].lower()] = m[0]
    return out


def spans_elsewhere(slides, pack):
    """a length of time told on two story slides: the slide whose own fact does not give it, else the later one, leaves it out. The figure
    rules skip small counts, and the first reader of evening-2026-12-21-v5 raised "14 and 28 days" and "two- or three-month" on slides 4 and 5"""
    seen, out = {}, {}
    for n, s in enumerate(slides[1:], 2):
        for k, say in spans(" . ".join(lines(s))).items():
            seen.setdefault(k, []).append((n, say))
    for k, at in seen.items():
        if len(at) < 2:
            continue
        own = [n for n, _ in at if any(k in spans((pack.get(c) or {}).get("text")) for c in cited(slides[n - 1]))]
        home = (own or [at[0][0]])[0]
        for n, say in at:
            if n != home:
                out.setdefault(n, {})[k] = (say, home)
    return out


def spans_twice(slides, pack):
    return {n: [f"“{say}” is told on slide {home} too: leave it there and tell this slide's own fact" for say, home in x.values()]
            for n, x in spans_elsewhere(slides, pack).items()}


A_RANGE = re.compile(r"(?i)\d[\d,.]*\s?(?:%|crore|lakh)?\s?(?:[-–—]|to|and)\s?[₹$]?\s?\d|\b(?:range|band)\b")
WENT_DOWN = re.compile(r"(?i)\b(?:f[ae]ll\w*|drop\w*|declin\w*|slid\w*|slip\w*|lost|los[es]\w*|lower|down|shed|cut\w*|slump\w*|tumbl\w*|sank|sink\w*|plung\w*|weak\w*|"
                       r"crash\w*|decreas\w*|reduc\w*|eas\w*|slow\w*|cool\w*|smaller|less)\b|[-−–]\s?\d[\d.,]*\s?%")
WENT_UP = re.compile(r"(?i)\b(?:r[io]s\w*|gain\w*|up|higher|jump\w*|climb\w*|surg\w*|gr[eo]w\w*|increas\w*|rall\w*|more|add\w*|advanc\w*|record|highest|soar\w*|expand\w*|"
                     r"doubl\w*|improv\w*|sw[iu]ng\w*|rais\w*|above|hik\w*|widen\w*)\b|\+\s?\d")
POINTED = {**dict.fromkeys(("range", "band"), A_RANGE), **dict.fromkeys(("amount", "figure", "total", "sum", "number", "level"), re.compile(r"\d")),
           **dict.fromkeys(("fall", "drop", "decline", "slide", "slump"), WENT_DOWN), **dict.fromkeys(("rise", "gain", "increase", "jump", "growth"), WENT_UP)}
POINTER = re.compile(rf"\b(?:That|This)\s+(?:(?!is|was|means|does|will|can|has|may|would|could)[a-z-]+\s+)?({'|'.join(POINTED)})\b")
OLD_NEWS = re.compile(r"(The (?:share |stock )?(?:price|stock|shares)) (fell|rose|dropped|slipped|declined|climbed|jumped|gained) (?:while|as|even though|although|but)\b")
ABOUT_THE_POST = re.compile(r"(?i)\bshows? (?:this|it|that) next\b|\bnext slide\b")


def points_at_nothing(x, before):
    """what the sentence points at, when nothing before it on the slide is one: "That range is the amount each share received" where no range
    is told (evening-2026-12-27-v4, E-604) → "That range" or None"""
    if (m := OLD_NEWS.match(x)) and not re.search(r"\d", x):         # "The price fell while the payout held", and no fall was told
        return None if (WENT_DOWN if WENT_DOWN.search(m[2]) else WENT_UP).search(before) else m[0]
    m = POINTER.search(x)
    return m[0] if m and not POINTED[m[1]].search(f"{before} {x[:m.start()]}") else None


TRADE = r"(?:state-run |private |public sector )?(?:refiner|miner|lender|carmaker|airline|drugmaker|steelmaker|insurer|retailer|brokerage|jeweller|chipmaker|power producer|software firm)"
A_TRADE = re.compile(rf"\b[Aa]n? ({TRADE})\b(?!s| is)")


ANY_ONE = re.compile(r"(?i)\b(?:can|must|may|might|should|will|would|if|when|any|every)\b")


def named_next(slides, n):
    """a line that leads on to "a refiner" while the next slide is about Indian Oil, the refiner: the reader has not met it (E-604) →
    [(what stands there, the company)]"""
    # only in the plan's own lead-on line: "a lender can refuse a top-up" is any lender, not the one on the next slide
    s = slides[n - 1]
    here, then = " ".join(lines(s)), slides[n] if n < len(slides) - 1 else {}
    who = re.match(r"((?:[A-Z][\w&]+)(?: [A-Z][\w&]+)*)(?:['’]s)? [a-z]", str(then.get("heading") or ""))
    about = " ".join(lines(then))
    return [(m[0], who[1]) for m in A_TRADE.finditer(str(s.get("openLine") or "")) if who and m[0] in here and not ANY_ONE.search(s["openLine"]) and who[1] not in here and re.search(rf"\b{m[1].split()[-1]}\b", about)]


def one(n, s, pack):
    """one slide on its own: period of a % move, the cause and comparison its fact offers, its label"""
    out, text = [], " ".join(lines(s))
    ls = [x for x in lines(s) if not is_gift(x)]
    plain = " ".join(ls)
    for i, x in enumerate(ls):
        for y in re.split(r"(?<=[.!?])\s+", x):
            if at := points_at_nothing(y, " ".join([*ls[:i], x[:x.index(y)]])):
                out.append(f"“{y[:70]}” points at “{at}”, which this slide never gives: give it, or leave the line out")
    if m := ABOUT_THE_POST.search(plain):
        out.append(f"“{m[0]}” is about the post, not the story: say what is told")
    if m := NOTE.search(plain):
        out.append(f"“{m[0]}” is a drafting note, not copy: start with the point itself")
    moved = next((x for x in ls if "%" in x and MOVE.search(re.sub(r"(?i)\b(?:up|down) to\b", " ", x))), None)
    if moved and not PERIOD.search(plain):
        out.append(f"“{moved[:60]}”: % move with no period; say since when or against what (vs previous close, from last year)")
    rows = [pack[c] for c in cited(s) if c in pack]
    fact = " ".join(str(r.get("text") or "") for r in rows)
    here = content(text)
    for r in rows:
        why = content(TELLS.sub(" ", r.get("why") or "")) - content(r.get("text"))
        if why and len(why & here) < max(1, round(0.25 * len(why))):
            out.append(f"the slide does not say why: fact {r['id']} gives the cause (“{r['why'][:90]}”)")
        cmp_ = r.get("compare") or ""
        own = figs(re.sub(r"\s*\(compare: .*\)\.?$", "", str(r.get("text") or "")))      # carry() writes the comparison into the fact as well: a row with
        if cmp_ and own & figs(plain) and not (figs(cmp_) & figs(plain) - own or PERIOD.search(plain)                   # its 102 beside the 144 was sent back (E-577)
                                                                or len(content(cmp_) & here) >= 0.5 * len(content(cmp_))):
            out.append(f"the figure has nothing to size it: fact {r['id']} gives the comparison (“{cmp_[:80]}”)")
    k = str(s.get("kicker") or "")
    other = [w for w in re.findall(r"[A-Za-z][\w&]*", k)[1:] if w[0].isupper() and w.lower() not in GENERIC
             and w.lower().rstrip("s") not in f"{text} {fact}".lower()]
    if other and sum(w[0].isupper() for w in re.findall(r"[A-Za-z]\w*", k)) - 1 >= len(other):      # "Acko IPO" over a tariff story
        out.append(f"kicker “{k}” belongs to another story: name this slide's own")
    import clause_check
    told = [str(r.get(k) or "") for r in rows for k in ("text", *CONTEXT)]
    out += clause_check.unbacked(plain, told) + clause_check.baseless(ls, told) + clause_check.unnamed(plain, [str(r.get("text") or "") for r in rows])
    import settle_words
    for r in s.get("rows") or [] if s.get("block") == "rows" else []:
        if isinstance(r, dict) and settle_words.VAGUE.search(str(r.get("value") or "")):
            out.append(f"row “{r.get('name')}: {r['value']}” tells the reader nothing: print what the fact says of it, or another row")
    for x in body(s):
        if m := DECODE.search(x):
            out.append(f"“{m[0]}” is a figure of speech readers had to decode: say plainly what happens")
        if (m := WHOSE.search(x)) and len(set(COMPANY.findall(f"{s.get('heading')} {s.get('dek')} {x[:m.start()]}"))) > 1 and not COMPANY.search(x[:m.start()]):
            out.append(f"“{m[0].strip()}”: more than one company is named on this slide, so say which")
        if s.get("block") in ("bullets", "numbered") and len(x.split()) <= 3 and not re.search(r"\d", x):
            out.append(f"item “{x}” is a label, not information: name whose, and what to look for")
    return out


# the reason a confirmed fact gives for its own event, in the fact's words ("due to mature" is a date)
GIVEN = re.compile(r"(?i)\b(?:citing|because(?: of)?|owing to|on account of|blaming|prompted by|due to (?!(?:mature|open|close|be|list|start|end|begin|pay|report)\b)) ?([^.;]{8,140})")
PLAIN = set("that this with from their they them have been were will would could which into over more than company shares share stock price market after before".split())


def reason_lost(slides, pack):
    """evening-2026-12-19-v2 told the pause of a buyback on eight slides and never why, though the cover's own fact says "citing volatility
    and a decline in the share price"; it finished with PASS while its reader wrote "the slides give no reason" → {2: [problem]}"""
    stem = lambda t: {re.sub(r"(?:ity|ile|ing|ed|es|s|e)$", "", w.lower())[:7] for w in re.findall(r"[A-Za-z]{4,}", t) if w.lower() not in PLAIN}  # noqa: E731
    told = stem(" ".join(" ".join(lines(s)) for s in slides[:-1]))
    for f in cited(slides[0]):
        fact = str((pack.get(f) or {}).get("text") or "")
        m = GIVEN.search(fact)
        why = stem(m[1]) - stem(fact[:m.start()]) if m else set()
        if why and not why & told:
            return {2: [f"no slide says why: the cover's fact gives the reason, “{m[0].strip()}”"]}
    return {}


def read(slides, pack=None, nums=None, slug=""):
    """everything the checks find on the story slides → {n: [problem]}; the last slide is the follow slide"""
    pack, last = pack or {}, len(slides)
    out = {}
    for found in (repeats(slides[:-1]), unexplained(slides[:-1]), spans_twice(slides[:-1], pack), reason_lost(slides, pack) if last > 2 else {}):
        for n, p in found.items():
            out.setdefault(n, []).extend(p)
    import event_words                             # wording of a buyback date, a close, a cost …; code has put right what it can by now
    for n, p in event_words.read(slides[:-1], slug, pack).items() if slug else ():
        out.setdefault(n, []).extend(p)
    for n, p in rival_rates(slides[:-1]).items():      # only a line the words call may change: the plan is told about its own (plan_problems)
        lock = " ".join(str(v) for v in (slides[n - 1].get("lockedCopy") or {}).values()).replace("’", "'")
        out.setdefault(n, []).extend(x for x in p if x[1:].split("”")[0] not in lock)
    import clause_check                             # the cover's own move is told with its base on a later slide (E-523)
    for p in clause_check.cover_base([lines(s) for s in slides[:-1]], [str(pack[c].get(k) or "") for c in cited(slides[0]) if c in pack for k in ("text", *CONTEXT)]) if last > 2 else ():
        out.setdefault(2, []).append(p)
    import deal_words                              # figures, sums and points told twice (switch 38): the writer hears of it, nothing stops (E-662)
    for n, p in deal_words.unclear(slug, slides).items() if slug else ():
        out.setdefault(n, []).extend(p)
    labelled = any(s.get("kicker") for s in slides[1:-1])
    for n in range(2, last):
        if labelled and not slides[n - 1].get("kicker"):
            out.setdefault(n, []).append("no kicker: 2–4 words that name this slide's story")
        for at, who in named_next(slides, n):
            out.setdefault(n, []).append(f"“{at}” is {who}, whom the reader has not met: name it")
        if p := one(n, slides[n - 1], pack):
            out.setdefault(n, []).extend(p)
    return {n: list(dict.fromkeys(p)) for n, p in sorted(out.items()) if nums is None or n in nums}


def plan_problems(plan, slug):
    """what the plan's own headings and deks repeat. "clarity:" lines never cost a planner call of their own (editorial_coordinator)"""
    sl = [x for x in plan.get("slides") or [] if isinstance(x, dict)]
    heads = [{"heading": x.get("heading"), "dek": x.get("dek")} for x in sl]
    return [f"clarity: slide {n}: {p}" for found in (repeats(heads[:-1]), rival_rates(heads[:-1])) for n, ps in found.items() for p in ps]


def answers(reply, nums, spec):
    """the five answers per slide, and what is wrong with them"""
    kept, bad = {}, {}
    for n in nums:
        a = (reply.get(str(n)) or reply.get(n) or {})
        a = a.get("answers") if isinstance(a, dict) else None
        if not isinstance(a, dict):
            continue
        kept[str(n)] = a
        ids = re.findall(r"\b[A-Z]{1,3}\d{1,3}\b", str(a.get("fact") or ""))
        if ids and not set(ids) & set(cited(spec["slides"][n - 1])):
            bad.setdefault(n, []).append(f"your answers rest on fact {ids[0]}, but this slide tells {', '.join(cited(spec['slides'][n - 1]))}")
        if not str(a.get("care") or "").strip():
            bad.setdefault(n, []).append("say what it changes for an Indian investor")
    return kept, bad


def main(slugs):
    for slug in slugs:
        d = ROOT / "studio/carousels" / slug
        found = read(json.loads((d / "carousel.json").read_text())["slides"], {r["id"]: r for r in pack_rows(slug)}, slug=slug)
        print(f"{slug}: {sum(map(len, found.values()))} line(s)")
        for n, ps in found.items():
            for p in ps:
                print(f"  slide {n}: {p}")


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
