#!/usr/bin/env python3
"""engine/deal_words.py: what a post on an unfinished deal may say as certain, and what it tells twice (switch 38_deal_words, needs 36).

OFF BY DEFAULT. No model is called here. The Yes Bank trial (evening-2026-12-30-v2) said "SMBC will buy", "Yes Bank is set to receive" and "will have a nominee
majority" of a deal that regulators and shareholders had still to clear, and one added sentence would have passed the older check. Codex's review, 31 December 2026:

  sure      every sentence about the deal is read by itself: "will", "is set to", "gets" → "would", "could get". One disclaimer excuses no other line
  ceilings  a figure the article calls "up to" keeps that word wherever it is printed
  twice     a slide whose figures the cover printed already, one sum told in two currencies, one point told in two lines of a slide
  counted   a picture nobody can count a split in, unless a fact gives the split (three of five chairs for "a majority")

  python3 engine/deal_words.py <slug> [...]     what the rules say about a saved post, nothing is changed
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
SWITCH = "38_deal_words"
FIELDS = ("title", "sub", "heading", "dek", "rows", "items", "bullets", "copy", "cta", "line")
SENT = re.compile(r"(?<!\bCorp\.)(?<!\bLtd\.)(?<!\bInc\.)(?<!\bCo\.)(?<!\bvs\.)(?<=[.!?])\s+")
MAYBE = re.compile(r"(?i)\b(?:would|could|may|might|if|plans?|planned|propos\w+|subject to|seeks?|aims?|wants?|once|unless|whether|expect\w*)\b|\?")
SURE = re.compile(r"(?i)\b(?:will|shall|(?:is|are) (?:set|due|poised|going) to|gets?|wins?|gains? control|takes? (?:over|control)|becomes?)\b")
# told as over, without a "will": the deal is no fact yet, whoever wrote the line (E-724)
OVER = re.compile(r"\b(?:(?:now|already) (?:controls?|owns?|runs?|belongs? to)|controls (?=[A-Z])|(?:has|have|gets?) (?:a |its |their )?new (?:[\w-]+ ){0,2}(?:owner|parent|promoter|boss)s?|(?:is|are) now (?:owned|controlled|run|part)|"
                  r"(?:completes?|completed|closes|closed|seals?|sealed|wraps? up|finishes|finished) (?:its |the |their |a |an )?(?:(?!below|above|at |under|near|over|higher|lower|up |down )[\w₹$.,%-]+ ){0,4}(?:deal|purchase|acquisition|takeover|merger|transaction|investment|buyout|stake)(?! (?:price|value)))\b")
APPROVED = re.compile(r"(?i)\b(?:board|directors)\b[^.;]{0,40}?\bapprov\w+|\bapprov\w+ (?:a|the) (?:proposal|plan)\b")

PLAN = """
- A deal that still needs an approval: the first slide after the cover says who has said yes and who still must. After that EVERY sentence about what the deal does
  says would, could or plans to, headlines and the cover too; one sentence about approvals excuses no other line. A board's yes is not the regulator's.
- A figure the article calls "up to" is a ceiling: print "up to" with it each time.
- Each slide adds one thing no earlier slide said. The cover's figures are not told again by themselves: say how far apart they are, what they were before or what
  they lead to. One sum appears in one currency. A heading, dek and body are three different points, never one point in three wordings.
- Keep prices apart: the price of a deal's new shares is not the price an open offer pays, unless a fact says it is. A gap with no stated reason is told without one.
- A figure keeps the word it stands on (pro forma, provisional), with what that means in a few words. Net worth is assets minus liabilities, not minus debts. An offer for "up to 26%"
  limits the whole offer, never what one holder may sell.
- Keep the source's own doubt: what a report only suggests is told as "suggests". A row's value is its figure, never a phrase; a share says of what it is a share. Never announce that
  two things differ without saying how.
- Claims against premium are a ratio, never what an insurer "paid". Money set aside says nothing of who has been paid. A share keeps its condition in its own line
  ("a third of the loans are overdue by a year", never "share of loans: a third"). Cases resolved in a month are not a fall in the cases that are left.
- When every figure comes from one report, the first slide after the cover says whose report it is. A month from another year than the article's is printed with its year.
  Never "the last count" or "the latest figure" unless an article calls it that: say the date it is from.
- A word that narrows a figure ("third-party claims", "retail loans") stands on every slide whose figure it narrows, and never beside a figure about all of them.
- When the cover is one sum, the body goes from the sum to its parts: how much of it is oldest or most at risk, who holds it, what one case is worth, then what is measured
  another way. The closing slide says what to watch next and where it will be seen.
- A right or a rule is told by what it lets somebody do ("choose most of the board"), not by its legal name. The last story slide says what is still undecided.
"""


def on(slug):
    import art_direction
    return art_direction.on(SWITCH, slug) and art_direction.on(art_direction.ANGLE, slug)


def ask(slug):
    if not on(slug):
        return ""
    import headline
    import share_words
    import worth
    said = articles(slug)
    import your_side
    return PLAN + worth.ASK + your_side.note(facts_of(slug)) + headline.ASK + share_words.note(said) + (worth.side_note(said) if len(said) <= 3 else "")          # a roundup's articles each have another news


def facts_of(slug):
    import fact_pack
    try:
        return json.loads((fact_pack.folder(slug) / "facts.json").read_text()).get("facts") or []
    except (OSError, ValueError, AttributeError):
        return []


def texts(s):
    """[(field, index or None, text)] of what a slide prints as words"""
    out = []
    for k in FIELDS:
        v = s.get(k)
        if isinstance(v, str):
            out.append((k, None, v))
        elif isinstance(v, list):
            for i, x in enumerate(v):
                if isinstance(x, str):
                    out.append((k, i, x))
                elif isinstance(x, dict):
                    out += [(k, (i, c), str(x[c])) for c in ("name", "value", "change", "text") if x.get(c)]
    return out


def put(s, k, i, text):
    if i is None:
        s[k] = text
    elif isinstance(i, tuple):
        s[k][i[0]][i[1]] = text
    else:
        s[k][i] = text


def pending(pack):
    """the fact that says what the deal still needs, or None"""
    return next((r for r in pack.values() if r.get("status", "OK") == "OK" and r.get("needs")), None)


def terms(pack):
    """the facts that are terms of that deal: from its article, and told there as to come"""
    need = pending(pack)
    if not need:
        return []
    src = set(need.get("sources") or need.get("cited") or [])
    return [r for r in pack.values() if r is not need and (not src or src & set(r.get("sources") or r.get("cited") or src))
            and re.search(r"(?i)\b(?:will|to raise|to increase|to own|to acquire|proposal|as long as|can have)\b", str(r.get("text") or ""))]


def about(line, facts):
    """a sentence is about the deal when it shares two words of substance with one of its terms"""
    import claims
    mine = claims.stems(line)
    return any(len(mine & claims.stems(r["text"])) >= 2 for r in facts)


def over(line, facts):
    """is the pending deal told as done? What a confirmed fact says in the same words is no such line"""
    m = OVER.search(line)
    return bool(m) and not any(m[0].lower() in str(f["text"]).lower() for f in facts)


def soften(sentence):
    """"SMBC will offer" → "SMBC would offer". A verb that has no safe other form is left for the writer"""
    t = re.sub(r"\b([Ww])ill\b", lambda m: ("W" if m[1] == "W" else "w") + "ould", sentence)
    t = re.sub(r"\b(?:is|are) (?:set|due|poised|going) to\b", "would", t)
    if not MAYBE.search(t):
        t = re.sub(r"\bget a chance to\b", "could get a chance to", t)
        t = re.sub(r"\b((?:it|they|[A-Z]\w+)) gets?\b(?= (?:all|an?|the|most|more|control)\b)", r"\1 would get", t)
    if t != sentence:                                         # "While SMBC owns over 50%, it would get …" says that it owns them
        t = re.sub(r"\b(W|w)hile ((?:[A-Z][\w&.]*|it|the \w+)(?: [A-Z][\w&.]*)*) (?:owns|holds)\b", lambda m: f"{'I' if m[1] == 'W' else 'i'}f {m[2]} owned", t)
    return t


def sure(spec, pack, change=False):
    """the sentences that tell the pending deal as settled → [(slide, sentence)]; change: those a safe word mends are mended first"""
    facts, out = terms(pack), []
    if not facts:
        return out
    for n, s in enumerate(spec.get("slides") or [], 1):
        for k, i, text in texts(s):
            if s.get("type") == "end" and k == "line":
                continue
            done = []
            for x in SENT.split(text):
                if (SURE.search(x) or over(x, facts)) and not MAYBE.search(x) and not re.match(r"(?i)\W*you\b", x) and about(x, facts):
                    new = soften(x) if change else x
                    if new == x or (SURE.search(new) or over(new, facts)) and not MAYBE.search(new):
                        out.append((n, x))
                    x = new
                done.append(x)
            if change and " ".join(done) != text:
                put(s, k, i, " ".join(done))
                if isinstance(s.get("lockedCopy"), dict) and k in s["lockedCopy"]:
                    s["lockedCopy"][k] = s[k]
    return out


# ------------------------------------------------------------------ ceilings
CAP = r"(?:up to|as much as|at most|a maximum of|not more than|no more than)"
FIG = r"[₹$€£]?\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:%|lakh crore|crore|lakh|trillion|billion|million)|\b)"


def flat(x):
    return re.sub(r"[\s,]", "", x).lower()


def capped(sources):
    """the figures with a unit that an article calls a ceiling"""
    got = {flat(m[1]) for t in sources for m in re.finditer(rf"(?i)\b{CAP} ({FIG})", t)}
    # a bare share ("4%") that the articles print without the words as well belongs to more than one thing
    free = {x for x in got if x.endswith("%") and any(re.search(rf"(?<![\d.]){re.escape(x)}", re.sub(rf"(?i)\b{CAP} {FIG}", "", t)) for t in sources)}
    return {x for x in got if re.search(r"[₹$€£%]|crore|lakh|illion", x)} - free


def ceilings(spec, sources, change=False):
    """→ [(slide, figure)] printed without "up to"; change: the words are put in"""
    caps, out = capped(sources), []
    for n, s in enumerate(spec.get("slides") or [], 1):
        for k, i, text in texts(s):
            def cap(m):
                if flat(m[0]) not in caps or re.search(rf"(?i)\b{CAP}\s*$", text[:m.start()]):
                    return m[0]
                if not change:
                    out.append((n, m[0]))
                    return m[0]
                lead = "Up to " if not text[:m.start()].strip() else "up to "
                return lead + m[0].lstrip()
            new = re.sub(FIG, cap, text)
            if new != text:
                put(s, k, i, new)
                if isinstance(s.get("lockedCopy"), dict) and k in s["lockedCopy"]:
                    s["lockedCopy"][k] = s[k]
    return out


# ------------------------------------------------------------------ what a figure stands on (E-667)
BASIS = re.compile(r"(?i)\b(pro[- ]forma|provisional|annualised|annualized|unaudited)\b")
DEBTS = re.compile(r"(?i)(\bnet worth\b[^.;]{0,30}\b(?:minus|less|after)\s+(?:its |all |their )?)debts?\b")
EACH = re.compile(r"(?i)\b((?:share)?holders|investors)\b(?P<mid>[^.;]{0,25}?)\b(could|can|may|might|would)\s+(sell|tender|offer)\s+(up to \d[\d.]*\s?%)")
ALL = re.compile(r"(?i)\b(?:together|in total|in all|combined|between them|altogether|as a group)\b")


def based(sources):
    """{a figure: the word that says what it stands on}: "pro forma net worth from ₹53,268 crore" → {"₹53,268crore": "pro forma"}"""
    out = {}
    for t in sources:
        for s in SENT.split(t):
            if m := BASIS.search(s):
                out.update({flat(f[0]): m[1].lower().replace("-", " ") for f in re.finditer(FIG, s[m.end():]) if re.search(r"[₹$€£]|crore|lakh|illion", f[0])})      # "1%" belongs to too many things
    return out


def footing(spec, sources, change=False):
    """→ [(slide, what is wrong)]: a figure printed without the word it stands on; net worth as assets minus debts (a debt is one kind of liability); a ceiling on
    a whole offer told as what each holder may sell. change: the last two are put right"""
    base, out = based(sources), []
    for n, s in enumerate(spec.get("slides") or [], 1):
        whole = " ".join(t for *_, t in texts(s))
        for f in dict.fromkeys(flat(m[0]) for m in re.finditer(FIG, whole)):
            if f in base and not BASIS.search(whole):
                out.append((n, f"{f} is a {base[f]} figure in the article: say {base[f]}, and in a few words what that means"))
        for k, i, text in texts(s):
            new = DEBTS.sub(r"\1liabilities", text)
            new = " ".join(EACH.sub(lambda m: f"{m[1]}{m['mid']}{m[3]} together {m[4]} {m[5]}", x) if not ALL.search(x) else x for x in SENT.split(new)) if EACH.search(new) else new
            if new == text:
                continue
            if change:
                put(s, k, i, new)
                if isinstance(s.get("lockedCopy"), dict) and k in s["lockedCopy"]:
                    s["lockedCopy"][k] = s[k]
            else:
                out.append((n, "net worth is assets minus liabilities, and debts are only part of them" if DEBTS.search(text) else "the share is the limit of the whole offer, not of what each holder may sell"))
    return out


# ------------------------------------------------------------------ facts a deal's article gives and the pack left out (E-668)
PRICES = re.compile(r"₹\s?(\d[\d,]*(?:\.\d+)?)(?!\s?(?:crore|lakh|trillion|billion|million|\d))")
AFTER = re.compile(r"(?i)\bstake\b[^.]{0,40}?\b(?:rise|go|increase)\w* to (\d[\d.]*)\s?% if [^.]{0,40}?(\d[\d.]*)\s?%")


def supported(rows, texts, most=3):
    """adds the article's own sentences on the pending deal whose figures no fact holds, word for word (`quote`), each a row of its own; and the distance between two prices of
    one fact, worked out here. No fact is widened, no line is written by hand. A stake that its own parts do not explain (62 % and 26 % are not 71.42 %) is HELD"""
    ok = {r["id"]: r for r in rows if r.get("status") == "OK"}
    need = pending(ok)
    if not need:
        return rows
    import fact_pack
    figs = lambda x: {"".join(f) for f in fact_pack.norm_figs(x)}  # noqa: E731
    known, top, added = set().union(*(figs(r["text"]) for r in ok.values())), max(int(re.sub(r"\D", "", str(r["id"])) or 0) for r in rows), 0

    def row(text, sid, **k):
        nonlocal top
        top += 1
        rows.append({"id": f"F{top:02d}", "who": need.get("who") or "", "text": text, "figures": sorted(figs(text)), "verified_in": [sid], "cited": [sid], "sources": [sid], "status": "OK", **k})
    for sid in need.get("sources") or []:
        for s in re.split(r"(?<=[.!?”])\s*(?=[A-Z“])", texts.get(sid) or ""):
            s = " ".join(s.split())
            new = {f for f in figs(s) - known if re.search(r"%|cr|lakh|illion", f)}
            if not new or not 8 <= len(s.split()) <= 45 or not re.search(r"(?i)\b(?:transaction|deal|open offer|stake)\b", s) or not re.search(r"(?i)\b(?:will|would|could|expected to)\b", s):
                continue
            if m := AFTER.search(s):
                base = [float(x) for r in ok.values() for x in re.findall(r"to (\d[\d.]*)\s?%", r["text"])]
                if not any(abs(b + float(m[2]) - float(m[1])) < .1 for b in base):
                    row(s, sid, status="HELD", reason="unexplained_stake")
                    continue
            if added < most:
                # a rupee trillion is a lakh crore exactly: both are kept, so a slide can stay in the unit of the figure beside it
                row(re.sub(r"(₹\s?)(\d[\d.]*) trillion", r"\1\2 trillion (\1\2 lakh crore)", s), sid, reason="deal_term", quote=s)
                known |= new
                added += 1
    for r in list(ok.values()):
        two = [float(x.replace(",", "")) for x in PRICES.findall(r["text"])]
        if len(two) == 2 and re.search(r"(?i)\b(?:lower|below|under|less|higher|above) (?:than )?", r["text"]) and 0 < abs(two[0] - two[1]) < two[1]:
            gap = round(abs(two[0] - two[1]), 2)
            row(f"The difference between ₹{two[0]:g} and ₹{two[1]:g} is ₹{gap:g}" + (f" ({round(gap * 100)} paise)" if gap < 1 else "") + f", or {100 * gap / two[1]:.1f}% of ₹{two[1]:g}.", (r.get("sources") or [""])[0],
                reason="worked_out", worked_from=r["id"])
            break
    return rows


# ------------------------------------------------------------------ told twice
SAME = (("most", "majority"), ("nominees", "nominated", "nominee", "appointees", "appointed"), ("seats", "directors", "board"), ("roles", "positions", "posts"), ("hold", "have", "get", "set"))
LITTLE = set("the a an of to and or in on for its it is are be was were will would that this with by from as at up".split())


def point(x):
    """the words of substance, one word for each family of the same meaning"""
    fam = {w: g[0] for g in SAME for w in g}
    return {fam.get(w, w[:6]) for w in re.findall(r"[a-z]{3,}", x.lower()) if w not in LITTLE and w not in SAME[4]}


def money(text):
    """[(currency, amount in units)] of the sums in rupees and dollars"""
    size = {"lakh crore": 1e12, "crore": 1e7, "lakh": 1e5, "trillion": 1e12, "billion": 1e9, "million": 1e6}
    return [(c, float(v.replace(",", "")) * size[u.lower()]) for c, v, u in re.findall(r"([₹$])\s?(\d[\d,]*(?:\.\d+)?)\s?(lakh crore|crore|lakh|trillion|billion|million)", text)]


def twice(spec):
    """→ [(slide, why)]"""
    slides, out = spec.get("slides") or [], []
    figs = lambda s: {flat(m[0]) for _, _, t in texts(s) for m in re.finditer(FIG, t) if re.search(r"[₹$%]|crore|illion|\.", m[0])}  # noqa: E731
    cover, sums = figs(slides[0]) if slides else set(), []
    for n, s in enumerate(slides[1:-1], 2):
        mine = figs(s)
        if len(mine) >= 2 and mine <= cover:
            out.append((n, "prints only figures the cover has printed: say how far apart they are, what they were before or what they lead to"))
        for c, v in money(" ".join(t for *_, t in texts(s))):
            for m, c2, v2 in sums:
                if m != n and c != c2 and 75 <= (v / v2 if c == "₹" else v2 / v) <= 110:
                    out.append((n, f"tells slide {m}'s sum again in another currency"))
            sums.append((n, c, v))
        said = []
        for k, _, t in texts(s) if s.get("type") != "end" else ():
            body = {"para": "copy", "bullets": "bullets", "numbered": "items"}.get(s.get("block"))         # what the slide prints; a saved post may hold an unused field as well
            if k in ("heading" if s.get("heading") else "title", "dek") or k == body or not s.get("block") and k in ("copy", "bullets", "items"):
                for x in SENT.split(t):
                    p, nums = point(x), set(re.findall(r"\d[\d.,]*\d|\d", x))
                    # two lines of one build with other figures ("food rose 9.04 %", "rural rose 6.74 %") are two points
                    if len(p) >= 4 and any(p != q and len(q) >= 4 and len(p & q) >= .7 * min(len(p), len(q)) and nums <= was for q, was in said):
                        out.append((n, f"says one point in two lines (“{x[:60]}”)"))
                    said.append((p, nums))
    return list(dict.fromkeys(out))


def told_above(s):
    """the sentence of the second line that a paragraph of one line only says again, "" for none; twice() asks for more, because it stops a slide"""
    copy = s.get("copy")
    if s.get("block") != "para" or not isinstance(s.get("dek"), str) or not isinstance(copy, list) or len(copy) != 1 or not isinstance(copy[0], str):
        return ""
    line, nums = copy[0], lambda x: set(re.findall(r"\d[\d.,]*\d|\d", x))  # noqa: E731
    if nums(line) - nums(s["dek"]):
        return ""
    mine, first = point(line), " ".join(line.lower().split()[:3])
    for x in SENT.split(s["dek"]):
        both = len(mine & point(x))
        if len(mine) >= 3 and (both >= .6 * len(mine) or both >= 2 and x.lower().startswith(first + " ")):
            return x
    return ""


def once(slug, spec, pack, bad):
    """a paragraph whose last line only repeats the line above it. The writer had its two tries and the repeat was printed on three slides
    (midday-2027-01-01-v2, E-708). In its place, free, the first of these that every word rule lets stand: the part of the slide's own fact no slide tells
    yet; the sentence that says what its picture shows; either of them with the repeated sentence gone from the second line; the second line's own last
    sentence. bad(n) → what is wrong with slide n as it is. → what changed"""
    if not on(slug):
        return []
    slides, done = spec.get("slides") or [], []
    at = ROOT / "studio/carousels" / slug / "picture-orders.json"
    try:
        teaches = {o.get("slide"): str(o.get("teaches") or "").strip() for o in json.loads(at.read_text()).get("orders") or []}
    except (OSError, ValueError, AttributeError):
        teaches = {}
    nums = lambda x: set(re.findall(r"\d[\d.,]*\d|\d", x))  # noqa: E731
    big = lambda x: x[:1].upper() + x[1:].rstrip(". ") + "."  # noqa: E731
    for n, s in enumerate(slides[1:-1], 2):
        if not (x := told_above(s)):
            continue
        shown = " ".join(t for y in slides for *_, t in texts(y))
        fact = str((pack.get(str(s.get("cite") or "").split(",")[0].strip()) or {}).get("text") or "")
        parts = [big(y) for y in re.split(r";\s+|,\s+(?:and|but|while)\s+(?=(?:the|its?|their|they|this|both)\s)|(?<=[.!?])\s+", fact)]
        new = [y for y in parts if len(parts) > 1 and nums(y) - nums(shown)] + [y for y in [teaches.get(n, "")] if y and ":" not in y and not nums(y) and len(SENT.split(y)) == 1]
        whole = SENT.split(s["dek"]) if len(SENT.split(s["dek"])) > 1 else [big(y) for y in s["dek"].split("; ")]
        less = " ".join(y for y in SENT.split(s["dek"]) if y != x)
        ways = [(s["dek"], y) for y in new] + [(less, y) for y in new if less] + ([(" ".join(whole[:-1]), whole[-1])] if len(whole) > 1 else [])
        dek, copy, was = s["dek"], s["copy"], set(bad(n) or [])
        for a, b in ways:
            s["dek"], s["copy"] = a, [b]
            if not told_above(s) and not any(k == n and "one point in two lines" in why for k, why in twice(spec)) and not set(bad(n) or []) - was:
                done.append(f"slide {n}: “{copy[0][:50]}” only repeated the line above it: now “{b}”")
                break
        else:
            s["dek"], s["copy"] = dek, copy
    return done


# ------------------------------------------------------------------ a split nobody gave
NUM = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
N = "(?:" + "|".join([*list(NUM)[1:], r"\d{1,2}"]) + ")"
SPLIT = re.compile(rf"(?i)\b({N}) of (?:the |its )?({N})\b(?: (?:visible|small|empty|equal))*(?: ([a-z]+))?")
val = lambda x: NUM.get(x.lower(), None) if not x.isdigit() else int(x)  # noqa: E731


def counted(o, fact):
    """an order whose picture shows a split that can be counted, and whose fact gives no such numbers, shows "most" that cannot be counted: the row runs out of the
    frame. Five chairs, three of them violet, said 60 % of a board whose fact says "the majority" → what was changed"""
    said = {int(x) for x in re.findall(r"\b\d{1,3}\b", fact)} | {v for w, v in NUM.items() if re.search(rf"(?i)\b{w}\b", fact)}
    pairs = [(val(m[1]), val(m[2]), m[3]) for r in o.get("relations") or [] for m in SPLIT.finditer(r)]
    pairs = [(k, m, w) for k, m, w in pairs if m and k and not (m in said and {k, m - k} & said)]
    if not pairs:
        return ""
    total, noun = pairs[0][1], next((w for *_, w in pairs if w), "")
    word = {v: w for w, v in NUM.items()}

    def loose(t):
        first = t
        t = SPLIT.sub(lambda m: ("most of the " if val(m[1]) * 2 > val(m[2]) else "a few of the ") + (m[3] or "row"), t)
        t = re.sub(rf"(?i)\b(?:all )?(?:{word.get(total, total)}|{total})\b(?= (?:[a-z-]+ ){{0,4}}{re.escape(noun[:-1] or noun)})" if noun else r"(?!x)x", "a long row of", t)
        for k, *_ in pairs:
            t = re.sub(rf"(?i)\b(?:{word.get(k, k)}|{k})\b(?= (?:[a-z-]+ ){{0,3}}{re.escape(noun[:-1] or noun)})", "most" if k * 2 > total else "a few", t) if noun else t
        for k, *_ in pairs:
            t = re.sub(rf"(?i)\b(?:{word.get(k, k)}|{k})\b(?= (?:are|is|stand|lie|sit)\b)", "most" if k * 2 > total else "a few", t)
        if t == first:
            return t
        return re.sub(r"(?i)(?<=[.!?] )(most|a few|a long)", lambda m: m[0][0].upper() + m[0][1:], t[:1].upper() + t[1:] if t else t)
    for k in ("shows", "crop", "setting", "colour"):
        if isinstance(o.get(k), str):
            o[k] = loose(o[k])
    for k in ("relations", "visible"):
        o[k] = list(dict.fromkeys(loose(x) for x in o.get(k) or []))
    o["relations"] = [*o["relations"], f"The {noun or 'row'} run{'' if noun.endswith('s') else 's'} out of the frame on one side, so nobody can count {'them' if noun.endswith('s') else 'it'}"][-4:]
    return f"a split of {pairs[0][0]} in {total} is in no fact: shown as most, not to be counted"


# ------------------------------------------------------------------ how sure the source is, and what a table's rows say (E-675)
SAID = re.compile(r"(?i)\b((?:the )?(?:report|study|survey|data|figures?|bank|regulator|RBI)[^.;,]{0,30}?) (says|shows|finds|said|showed|found)(?: that)? ")
SOFT = re.compile(r"(?i)\b(?:suggest\w*|indicat\w+|appears?|points? to)\b")
VAGUE = re.compile(r"(?i)\b(?:lead|differ|stand out|do better|do worse|fare \w+) (?:on|in) (?:another|other|a different) (?:measures?|counts?|ways?)\b|\b(?:totals?|numbers?|figures?|groups?|shares?) (?:also )?differs? (?:too|as well)\b|\b(?:totals?|numbers?|figures?|shares?) also differs?\b")


def surer(spec, sources, change=False):
    """→ [(slide, sentence)]: "the report says X" where the article has it only suggesting X. change: the article's own word"""
    import claims
    soft, out = [claims.stems(x) for t in sources for x in SENT.split(t) if SOFT.search(x)], []
    for n, s in enumerate(spec.get("slides") or [], 1):
        for k, i, text in texts(s):
            done = []
            for x in SENT.split(text):
                m = SAID.search(x)
                if m and not SOFT.search(x) and not MAYBE.search(x) and any(len((mine := claims.stems(x[m.end():])) & q) >= max(3, .5 * len(mine)) for q in soft):
                    out.append((n, x))
                    x = f"{x[:m.start(2)]}{'suggested' if m[2].endswith('d') else 'suggests'} {x[m.end():]}"
                done.append(x)
            if change and " ".join(done) != text:
                put(s, k, i, " ".join(done))
                if isinstance(s.get("lockedCopy"), dict) and k in s["lockedCopy"]:
                    s["lockedCopy"][k] = s[k]
    return out


def one_measure(s):
    """rows that all end on the same measure after a colon, which the heading has said already, are told by whom they are about: "Four state-run insurers: share of pending
    motor claims" wrapped to four lines, and the insurance trial stopped after its pictures were bought → True when the names were cut"""
    rows = s.get("rows") if isinstance(s.get("rows"), list) else []
    parts = [str(r.get("name") or "").partition(": ") for r in rows if isinstance(r, dict)]
    if len(parts) < 2 or len(parts) != len(rows) or len({p[2].strip().lower() for p in parts}) != 1 or not parts[0][2] or len({p[0] for p in parts}) != len(parts):
        return False
    words = {w for w in re.findall(r"[a-z]{4,}", parts[0][2].lower())} - {"share", "part", "number", "total"}
    if not words or not words <= set(re.findall(r"[a-z]{4,}", f"{s.get('heading') or s.get('title') or ''}".lower())):
        return False
    for r, p in zip(rows, parts):
        r["name"] = p[0]
    return True


def empty(slides):
    """→ [(slide, why)]: a line that announces a difference and does not name it; a table row with words where its slide's own figure belongs"""
    out = []
    for n, s in enumerate(slides, 1):
        for _, _, t in texts(s) if s.get("type") != "end" else ():
            out += [(n, f"says that something differs and not what (“{x[:70]}”): give the figure, or say it another way") for x in SENT.split(t) if VAGUE.search(x) and not re.search(r"\d", x)]
        rows = [r for r in s.get("rows") or [] if isinstance(r, dict)]
        bare = [r for r in rows if not re.search(r"\d|\bhalf\b", str(r.get("value") or ""))]
        if bare and len(bare) < len(rows) and re.search(r"\d", str(s.get("heading") or "")):
            out.append((n, f"the row “{str(bare[0].get('name'))[:40]}” has words where the other rows have a figure: put its figure there, and what it means into the dek"))
    return out


# ------------------------------------------------------------------ a ratio is no payment, a share keeps its condition, a reserve says nothing of who was paid (E-680)
RATIO = re.compile(r"(?i)\bclaims?\b[^.;]{0,60}?\b(\d[\d.]*\s?%) of (?:the |their |its )?(?:[a-z]+ )?premiums?\b")
PAID = re.compile(r"(?i)\b(?:paid|pays?|paying|spent)\b[^.;]{0,40}?\b(?:premiums?|earn(?:ed|t)?|(?:claims?))\b|\bclaims? paid\b")
MAKE = re.compile(r"(?i)^(?P<who>[A-Z][^,.;]{8,90}?) (?:make|makes|made|account|accounts|accounted) (?:up|for) (?P<n>\d[\d.]*\s?%) of ")
UNPAID = re.compile(r"(?i)\b(?:have|has|had) (?:not|never|yet to) (?:yet )?(?:received?|been paid|got|get)\b|\b(?:have|has)n[’']t (?:received|been paid|got)\b|\bnot (?:yet )?(?:been )?paid\b|\bnobody (?:has been|was) paid\b")
BACK = re.compile(r"(?i)\b(?:these|those|such|that old|the oldest|of them)\b")
COMMON = set("claims claim pending reserves reserve money".split())
PCT = re.compile(r"\d[\d.]*\s?%")


def own_articles(s, sources, pack=None, by=None):
    """the articles this slide's own fact comes from; every article where the slide cites none. Another story's article supports nothing here"""
    import story_line
    ids = {x for c in story_line.fact_ids(s, pack) for x in (((pack or {}).get(c) or {}).get("sources") or ((pack or {}).get(c) or {}).get("cited") or [])}
    return [by[i] for i in ids if i in by] or sources if by else sources


def supports(line, y, least=2, drop="money paid received amount rupees crore lakh"):
    """the article's sentence y speaks of what the line speaks of: two words of substance in common, or the line's only one"""
    import claims
    mine = claims.stems(line) - claims.stems(drop)
    return bool(mine) and len(mine & claims.stems(y)) >= min(least, len(mine))


def home(fig, near, said):
    """of the article's sentences that print this figure, the one that shares most with the slide: 20 % can be a share here and a growth rate there → sentence or \"\""""
    import claims
    mine = claims.stems(near)
    rows = [x for x in said if fig in {flat(f[0]) for f in PCT.finditer(x)}]
    return max(rows, key=lambda x: len(mine & claims.stems(x)), default="")


def stretched(spec, sources, change=False, pack=None, by=None):
    """→ [(slide, what is wrong)]: "paid more than premium" where the article compares claims with the premium earned; a share printed without the condition it
    is the share of; people said to be unpaid where the article only gives a reserve. Each line is held against its own slide's article and, there, against the sentence it is
    about: one "has not been paid" about somebody else used to excuse every reserve of the post (E-683)"""
    out = []
    for n, s in enumerate(spec.get("slides") or [], 1):
        if s.get("type") == "end":
            continue
        said = [" ".join(x.split()) for t in own_articles(s, sources, pack, by) for x in SENT.split(t)]
        rows, whole = texts(s), " ".join(t for *_, t in texts(s))
        homes = {f: home(f, whole, said) for f in {flat(m[0]) for m in PCT.finditer(whole)}}
        if any((m := RATIO.search(x)) and not re.search(r"(?i)\bpaid\b", x) for x in homes.values()):
            out += [(n, f"“{t[:60]}”: the article compares claims with the premium earned and says nothing of what was paid out") for *_, t in rows for x in SENT.split(t)
                    if PAID.search(x) and not any(PAID.search(y) and supports(x, y) and {flat(f[0]) for f in re.finditer(FIG, x)} <= {flat(f[0]) for f in re.finditer(FIG, y)} for y in said if y not in homes.values())]
        before = ""
        for k, i, t in rows:
            line = " ".join(str(s[k][i[0]].get(c) or "") for c in ("name", "value", "change")) if k == "rows" else t
            for f in PCT.finditer(line) if k != "rows" or i[1] == "value" else ():
                m = MAKE.search(homes.get(flat(f[0]), ""))
                own = [w for w in re.findall(r"[a-z]{4,}", m["who"].lower()) if w not in COMMON | {"than", "more", "less", "that", "with", "from"}] if m else []
                has = lambda x: sum(w in x.lower() for w in own) >= (len(own) if len(own) < 3 else .6 * len(own))  # noqa: E731
                if own and not has(line) and not (BACK.search(line) and has(before)):
                    out.append((n, f"{f[0]} is the share held by “{m['who']}”: this line leaves that condition out" + (", and nothing above it on the slide says which ones it means" if BACK.search(line) else "")))
            before += " " + t
        out += [(n, f"“{x[:60]}”: the article gives what is set aside, not who has been paid") for *_, t in rows for x in SENT.split(t)
                if UNPAID.search(x) and not any(UNPAID.search(y) and supports(x, y) for y in said)]
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ where the engine asks
def articles(slug):
    import fact_pack
    return list(fact_pack.source_texts(slug).values())


def by_source(slug):
    import fact_pack
    return fact_pack.source_texts(slug)


def mend(slug, spec, pack, nums=None, wrong=None):
    """what code can put right without a writer, taken back where it opens another fault → notes. The cover is mended where its lines are set (cover)"""
    if not on(slug):
        return []
    out, was, checked = [], json.loads(json.dumps(spec["slides"])), wrong is not None
    wrong = wrong or (lambda n: [])
    before = {n: set(map(str, wrong(n) or [])) for n in range(1, len(was) + 1)}
    sure(spec, pack, change=True)
    ceilings(spec, articles(slug), change=True)
    footing(spec, articles(slug), change=True)
    surer(spec, articles(slug), change=True)
    for s in spec["slides"][1:]:
        one_measure(s)
    for n, (a, b) in enumerate(zip(was, spec["slides"]), 1):
        if a == b:
            continue
        if n == 1 or nums is not None and n not in nums or set(map(str, wrong(n) or [])) - before[n]:
            spec["slides"][n - 1] = a
            continue
        out.append(f"slide {n}: told as the article tells it: what is not settled, a ceiling, what a figure stands on")
    if checked:                                    # a word more needs somebody to count the words
        import share_words
        import story_line
        out += share_words.settle(slug, spec, wrong, nums)
        out += story_line.mend(spec, articles(slug), nums, wrong, pack, by_source(slug))
    return out


def cover(slug, opt, pack):
    """a cover option's own lines, mended where they stand → notes"""
    out = []
    if not on(slug):
        return out
    for k in ("claim", "dek"):
        box = opt.get(k)
        lines = box.get("lines") if isinstance(box, dict) else None
        if not isinstance(lines, list) or not all(isinstance(x, str) for x in lines):
            continue
        if sure({"slides": [{"dek": " ".join(lines).replace("*", "")}]}, pack):
            box["lines"] = [x if MAYBE.search(x) else soften(x) for x in lines]
        one = {"slides": [{"bullets": list(box["lines"])}]}
        ceilings(one, articles(slug), change=True)
        box["lines"] = one["slides"][0]["bullets"]
        if box["lines"] != lines:
            out.append(f"{opt.get('id')}: its {k} told as the article tells it: {' '.join(box['lines'])}")
    return out


def problems(slug, spec, pack, nums=None):
    """{slide: [line]} for the writer"""
    out = {}
    if not on(slug):
        return out
    from reader_art import tender_issues
    for n, x in tender_issues(spec.get("slides", []), pack):
        out.setdefault(n, []).append(x)
    for n, x in sure(spec, pack):
        out.setdefault(n, []).append(f"“{x[:80]}” tells the deal as settled, and it still needs approval: say would, could or plans to")
    for n, x in ceilings(spec, articles(slug)):
        out.setdefault(n, []).append(f"{x.strip()} is a ceiling in the article: print “up to” with it")
    for n, x in footing(spec, articles(slug)):
        out.setdefault(n, []).append(x)
    import share_words
    import story_line
    for n, x in share_words.faults(spec, articles(slug)) + stretched(spec, articles(slug), pack=pack, by=by_source(slug)) + story_line.faults(spec, articles(slug), pack, by_source(slug)):
        out.setdefault(n, []).append(x)
    for n, x in surer(spec, articles(slug)):
        out.setdefault(n, []).append(f"“{x[:80]}”: in the article this is only suggested: say suggests")
    return {n: p for n, p in out.items() if nums is None or n in nums}


def unclear(slug, slides):
    """{slide: [line]} the writer is told together with what else could be clearer; it stops nothing"""
    out = {}
    if not on(slug):
        return out
    import worth
    for n, x in twice({"slides": slides}) + empty(slides) + [(n, x) for n, p in worth.review(slides, slug).items() for x in p]:
        out.setdefault(n, []).append(x)
    import your_side
    if len(slides) > 3 and worth.one_story(slides, slug):          # told at the last story slide, where there is most often room for it
        for n, x in your_side.missing(slides, facts_of(slug)).items():
            out.setdefault(n or len(slides) - 1, []).append(x)
    return out


def stops(slug, spec, pack):
    """the lines no render may print, a cover's too; what is only told twice stops nothing"""
    if not on(slug):
        return []
    import share_words
    import story_line
    from reader_art import tender_issues
    return [f"slide {n}: {x}" for n, x in tender_issues(spec.get("slides", []), pack)] + [f"slide {n}: says more than its fact: “{x[:80]}” tells the deal as settled, and it still needs approval" for n, x in sure(spec, pack)] \
        + [f"slide {n}: says more than its fact: {x.strip()} is “up to” in the article" for n, x in ceilings(spec, articles(slug))] \
        + [f"slide {n}: says more than its fact: {x}" for n, x in footing(spec, articles(slug))] \
        + [f"slide {n}: says more than its fact: {x}" for n, x in share_words.faults(spec, articles(slug)) + stretched(spec, articles(slug), pack=pack, by=by_source(slug)) + story_line.faults(spec, articles(slug), pack, by_source(slug))] \
        + [f"slide {n}: says more than its fact: “{x[:80]}” is only suggested in the article" for n, x in surer(spec, articles(slug)) if n > 1]


def unproven(slug, spec, pack, nums=None):
    """stops() for the slides just written, read as they will be printed"""
    return [x for x in stops(slug, spec, pack) if not nums or int(re.match(r"slide (\d+)", x)[1]) in nums]


def plan_faults(slug, spec, pack, nums):
    """who got the money and what is long done, in the headline and the second line alone (E-703)"""
    if not on(slug):
        return []
    import status_words
    tops = {"slides": [{k: v for k, v in s.items() if k in ("title", "sub", "heading", "dek", "fact", "cite", "who")} if n in nums else {} for n, s in enumerate(spec["slides"], 1)]}
    return [f"slide {n}: {x}" for n, x in status_words.of_events(tops, articles(slug), pack, by_source(slug))]


def main(slugs):
    import slide_build
    for slug in slugs:
        spec, pack = slide_build.load(slug), slide_build.facts(slug)
        rows = [f"slide {n}: as settled: {x}" for n, x in sure(spec, pack)] + [f"slide {n}: a ceiling: {x}" for n, x in ceilings(spec, articles(slug))] + [f"slide {n}: {x}" for n, x in twice(spec) + empty(spec["slides"]) + surer(spec, articles(slug)) + stretched(spec, articles(slug), pack=pack, by=by_source(slug))]
        print("\n".join(f"{slug}: {x}" for x in rows or ["PASS"]))


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
