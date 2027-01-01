"""Reader-facing checks shared by cover options, posters and carousel audits."""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import re


def figures(line):
    # Ignore calendar years, index names (Nifty 50) and short bare integers.
    for match in re.finditer(r"(?<![\w.])([+-]?\d(?:,?\d)*(?:\.\d+)?)(\s*(?:%|per cent|points?\b|crore\b|lakh\b|bps\b))?", line.replace("−", "-"), re.I):
        raw, unit = match.groups()
        unit = (unit or "").strip().lower().replace("per cent", "%")
        value = Decimal(raw.rstrip(",").replace(",", ""))
        if not unit and "." not in raw and (abs(value) < 100 or 1900 <= value <= 2100):
            continue
        if not unit and re.fullmatch(r"\d\.0", raw) and re.search(r"\b(?!(?:GDP|GVA|CPI|WPI|PMI|IIP|EPS|NPA|CASA|ROE)\b)[A-Z]{3,}\s$", line[:match.start()]):
            continue                                  # "UDAN 6.0" is a name, told as often as the name is (E-623)
        yield abs(value), "" if unit.startswith("point") else unit


FROM_TO = re.compile(r"(?i)\bfrom\s+(?:(?:US\$|\$|₹|Rs\.?\s?)?\d[\d,.]*[^.;]{0,60}?)\s+to\s+((?:US\$|\$|₹|Rs\.?\s?)?\d[\d,]*(?:\.\d+)?(?:\s*(?:%|per cent|points?\b|lakh crore\b|crore\b|lakh\b|bps\b))?)")


def reached(line):
    """the figures a "from X to Y" arrives at: Y needs its X beside it, so it may stand under a headline that gives Y alone. Cut to
    "rose from 27 crore in September 2026", the reader asked what it rose to (midday-2026-12-20-v3, E-405)"""
    return {k for m in FROM_TO.finditer(str(line)) for k in figures(m[1])}


def copy_issues(lines):
    lines = [" ".join(str(t).replace("*", "").split()) for t in lines if t]
    issues = []
    seen = {}
    def prose(line):
        return len(line.split()) >= 5 and not re.search(r"%\s+vs\s+(?:open|previous close)", line, re.I)

    for i, line in enumerate(lines):
        if re.search(r"%\s+vs open$", line, re.I):       # the post-market close's own row: its heading or dek must tell one of these moves (E-220)
            continue
        if re.search(r"\b(?:heat leaves (?:the )?chips?|(?:the )?chip is cooling|(?:AI|tech) trade let go|trigger got stuck)\b", line, re.I):
            issues.append(f"replace the metaphor with who did what: {line[:65]}")
        if re.search(r"\b(?:the )?(?:Fed|Federal Reserve) is (?:the )?(?:(?:US|U\.S\.|America)[’']?s? )?central bank\b", line, re.I):
            issues.append("remove the detached Fed definition or connect its rate decision to the market move")
        for key in figures(line):
            if key in seen and key in reached(line):
                continue
            previous = seen.get(key)
            if previous is not None and previous != i and (prose(line) or prose(lines[previous])):
                issues.append(f"{key[0]} {key[1]} appears in both ‘{lines[previous][:44]}’ and ‘{line[:44]}’")
            seen[key] = i
    return issues


def market_issues(slug, slide, lines):
    """Verify explicitly labelled comparisons. A futures indication is never a cash open."""
    if not slug.startswith(("premarket-", "postmarket-")):
        return []
    pre = slug.startswith("premarket-")
    names = ["GIFT Nifty"] if pre else ["Nifty 50", "Sensex", "Bank Nifty"]
    issues = []
    for name in names:
        moves = slide.get("marketMoves")
        row = moves.get(name) if isinstance(moves, dict) else None
        if not isinstance(row, dict) or not re.search(r"\bF\d+\b", str(row.get("cite", ""))):
            issues.append(f"{name}: supply a cited marketMoves row")
            continue
        if pre and row.get("levelOnly"):                 # no confirmed previous close: the level stands alone, no move (E-294)
            if not any(name in " ".join(x.split()) and Decimal(str(row.get("value"))) in [v for v, unit in figures(x) if not unit] for x in lines):
                issues.append(f"{name}: show {row.get('value')}")
            continue
        base = "previousClose" if pre else "open"
        try:
            start, end = (Decimal(str(row[k]).replace(",", "")) for k in (base, "value"))
            if not all(v.is_finite() and v > 0 for v in (start, end)):
                raise ValueError
            pct = ((end - start) * 100 / start).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
        except (KeyError, ValueError, InvalidOperation):
            issues.append(f"{name}: need positive {base} and value")
            continue
        label = "vs previous close" if pre else "vs open"
        sign = f"{pct:+.2f}%" if pct else "0.00%"
        # Require the number and its baseline beside the correct instrument.
        def matches(line):
            line = " ".join(line.replace(",", "").replace("−", "-").split()).lower()
            return (re.search(rf"\b{re.escape(name.lower())}\b", line)
                    and end in [v for v, unit in figures(line) if not unit]
                    and f"{sign} {label}" in line)
        if not any(matches(line) for line in lines):
            issues.append(f"{name}: show {end} and {sign} {label} together")
    return issues


async def inspect_cover(page, measured, final, scale):
    """Black/white renders locate glyphs even where white ink vanishes on white art."""
    from io import BytesIO
    from PIL import Image
    import numpy as np

    lines = [t for t in measured["texts"] if t["role"] not in ("object", "credit", "chrome")]
    issues = copy_issues([t["text"] for t in lines])
    if not lines:
        return issues + ["mark cover text with data-t for contrast measurement"]
    await page.evaluate("document.getAnimations().forEach(a => a.pause())")
    images = []
    for colour in ("black", "white", "transparent"):
        style = await page.add_style_tag(content=(
            "[data-t], [data-t] * { -webkit-text-fill-color: " + colour +
            " !important; text-shadow: none !important; transition: none !important; }"))
        images.append(Image.open(BytesIO(await page.screenshot())).convert("RGB"))
        await style.evaluate("e => e.remove()")
    images.append(Image.open(final).convert("RGB"))
    for t in lines:
        box = tuple(round(t[k] * scale) for k in ("l", "t", "r", "b"))
        if box[2] <= box[0] or box[3] <= box[1] or not t["text"]:
            continue
        black, white, bg, ink = [np.asarray(im.crop(box)) for im in images]
        mask = white[:,:,0].astype(int) - black[:,:,0] >= 210
        if not mask.any():
            issues.append(f"cannot verify visible ink for {t['text'][:35]}")
            continue

        def luminance(rgb):
            x = rgb[mask] / 255.
            return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055)**2.4) @ [.2126, .7152, .0722] + .05

        ratio = luminance(ink) / luminance(bg)
        minimum = 3 if t["px"] >= 72 else 4.5
        # Evaluate small neighbourhoods so a single obscured word fails a long paragraph.
        y, x = np.nonzero(mask)
        tile = max(32, round(t["px"] * 1.5)) * scale
        ids = (y // tile) * (mask.shape[1] // tile + 1) + x // tile
        counts = np.bincount(ids)
        bad = np.bincount(ids, weights=np.maximum(ratio, 1 / ratio) < minimum)
        if np.any((counts >= 24 * scale**2) & (bad > counts * .25)):
            issues.append(f"local contrast below {minimum}:1 on ‘{t['text'][:42]}’ — move the text off the artwork")
    return issues


# ---- Post-level copy rules (editor 2026-12-16: "Heat leaves the chip is so bad ai slop language", "what's the purpose of
# writing same no in paragraph and then below", "Rico paid this. What paid this?", "the Fed is the central bank … the previous
# sentence doesn't mention anything of Fed"). General rules, not phrase lists: they catch the next metaphor too (E-105).
ANCHOR_STOP = {"AI", "OK", "I", "TV", "IST"}
STARTERS = {"the", "a", "an", "this", "that", "these", "those", "it", "its", "what", "why", "how", "when", "where", "who", "one",
            "two", "three", "watch", "after", "before", "overnight", "today", "tomorrow", "now", "and", "but", "so", "if"}


def _sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+|\s+[—–]\s+", " ".join(str(text).split())) if s.strip()]


def proper_nouns(lines):
    """capitalised words that appear mid-sentence somewhere in the post: this post's names (Rico, Nifty, Sensex, Oracle…)"""
    names = set()
    for line in lines:
        for sent in _sentences(line):
            words = re.findall(r"[A-Za-z][\w&'’.-]*", sent)
            for w in words[1:]:
                if w[0].isupper() and w.lower() not in STARTERS:
                    names.add(re.sub(r"['’]s$", "", w.strip(".’'")))
    return names


STATE = re.compile(r"\b(?:Union|[Cc]entral|[Ss]tate|Indian) government\b|\b(?:[Ff]inance|[Cc]ommerce|[Pp]ower|[Cc]oal|[Ss]teel|[Rr]ailway|[Aa]viation|[Hh]ome|[Ll]abour|[Hh]ealth) ministry\b|\bSupreme Court\b|\bParliament\b|\bLok Sabha\b|\bRajya Sabha\b|\bthe Centre\b")


def has_anchor(headline, names, companies=()):
    """a headline holds a fact a reader can check: a figure, a named company/index/place, or an acronym (US, RBI, GDP)"""
    h = " ".join(str(headline).replace("*", "").split())
    if re.search(r"\d", h) or STATE.search(h):            # "Union government receives requests …" names who; three paid answers were refused for it (E-634)
        return True
    if any(c.split()[0].lower() in h.lower() for c in companies if c.strip()):
        return True
    # "India-US" is two names; read whole it was none (plan of premarket-2026-12-23-v9, a paid correction, E-171)
    for w in [p for t in re.findall(r"[A-Za-z][\w&'’.-]*", h) for p in (t, *t.split("-")[bool("-" not in t):])]:
        w = re.sub(r"['’]s$", "", w.strip(".’'"))         # "Sebi’s proposal …" names Sebi: read whole it stopped a post with its art bought (E-518)
        if (len(w) >= 2 and w.isupper() and w not in ANCHOR_STOP) or (w in names and w.lower() not in STARTERS):
            return True
        if re.search(r"[a-z][A-Z]", w):                   # a capital inside a word is a name wherever it stands: PhonePe, opening the line (E-544)
            return True
    return False


# names that often stand first in a headline, where a capital says nothing: "Brent" was read as no name at all when no line of the post
# used it mid-sentence (premarket-2026-12-23, E-164)
MARKET_NAMES = {"Brent", "Nifty", "Sensex", "Nasdaq", "Nikkei", "Sebi", "Rupee", "Dow", "Fed", "Opec", "OPEC"}


def headline_issues(headlines, all_lines, companies=()):
    """headlines: [(slide no., text)]. A headline with no figure and no name is a metaphor or a mood, not news."""
    names = MARKET_NAMES | proper_nouns(all_lines) | {w for c in companies for w in c.split() if w[:1].isupper()}
    return [f"slide {n}: the headline names nothing a reader can check — say who did what, with the name or the number "
            f"(‘{h[:60]}’)" for n, h in headlines if str(h).strip() and not has_anchor(h, names, companies)]


# "Pending orders totalled ₹45,000 crore. Its Mobility business accounted for ₹26,300 crore of that.": the one sum told above it is what "that"
# names (midday-2026-12-17-v3 slide 3). With two sums above, it could be either
SUM = r"([₹$€]\d[\d,.]*\d(?: (?:crore|lakh|million|billion|trillion))*)"
PART_OF_THAT = re.compile(SUM + r" of that[.!?…]?$")


def referent_issues(slide_lines):
    """slide_lines: [(slide no., [lines in reading order])]. 'This', 'that', 'it' must point back to a thing already named
    on the same slide; a slide's first sentence starting with one, or a verb ending in 'this/that', points at nothing."""
    out = []
    for n, lines in slide_lines:
        lines = [" ".join(str(t).replace("*", "").split()) for t in lines if str(t).strip()]
        if lines and re.match(r"(?i)(this|that|these|those|it)\b", lines[0]):
            out.append(f"slide {n}: the slide opens on ‘{lines[0].split()[0]}’ — name the thing first (‘{lines[0][:50]}’)")
        above = set()
        for t in lines:
            for sent in _sentences(t):
                whole = {x for x in above if x[0] == part[1][0]} if (part := PART_OF_THAT.search(sent)) else set()
                above |= set(re.findall(SUM, sent))
                if len(whole) == 1:
                    continue
                if (re.search(r"\b[a-z]+(?:ed|s)?\s+(?:this|that)\s*[.!?…]?$", sent)
                        or re.search(r"\b[a-z]+(?:ed|s)?\s+this\s+(?:in|as|for|on|with|to|into)\b", sent)) \
                        and not re.search(r"\b(?:like|as)\s+(?:this|that)\s*[.!?…]?$", sent):
                    out.append(f"slide {n}: ‘{sent[:50]}’ ends on ‘this/that’ — name what it is")
    return list(dict.fromkeys(out))


def definition_issues(slide_lines, terms):
    """a glossary term explained as its own '<term> is the …' sentence is a textbook gloss stuck to the story. Explain the term
    through what it did here ('fears that the US central bank will keep rates high'), or use the plain words instead."""
    out = []
    for n, lines in slide_lines:
        for t in lines:
            for sent in _sentences(str(t).replace("*", "")):
                for term in terms:
                    if re.match(rf"(?i)\W*(?:the\s+)?{re.escape(term)}s?\s+(?:is|are|means|refers to)\s+(?:the\s+|a\s+|an\s+)?", sent):
                        out.append(f"slide {n}: ‘{sent[:55]}’ is a standalone definition — explain {term} by what it did in this "
                                   "story, or write the plain words instead")
    return list(dict.fromkeys(out))


def asked_for(body, slides):
    """the slide's lines without the explanation the review itself wrote out because its reader did not know the term (E-433)"""
    return [(n, [" ".join(x for x in _sentences(str(t).replace("*", "")) if x not in (slides[n - 1].get("explains") or [])) for t in lines]) for n, lines in body]


# "The top 1,000 companies" and "the next 1,000 companies" are two groups, not one figure told twice. Refused for it, the writer called the second
# group "the next batch", and the paid reader asked who is in it (midday-2026-12-25-v2 slide 6)
NEXT_GROUP = re.compile(r"(?i)\b(?:next|another|other|remaining|further) (\d[\d,]*)(?![\d.]|,\d|\s*(?:%|per cent|points?|bps|lakh|crore|million|billion|trillion|days?|weeks?|months?|years?)\b|%)")


def post_repeat_issues(slide_lines, skip=()):
    """a figure has ONE home in the post. The same figure (with its unit) on two body slides is a repeat the reader pays for twice;
    the cover may preview one figure, the last two slides may not restate a body figure."""
    home, out = {}, []
    for n, lines in slide_lines:
        if n in skip:
            continue
        here = set()
        for t in lines:
            here |= {(int(x.replace(",", "")), "in the next group") for x in NEXT_GROUP.findall(str(t)) if int(x.replace(",", "")) >= 1000}
            for value, unit in figures(NEXT_GROUP.sub(" ", str(t))):
                if not unit and value < 1000 and value == value.to_integral():
                    continue                       # bare small integers (counts, ages) are not figures worth a rule
                here.add((value, unit))
        for key in sorted(here):
            if key in home and home[key] != n:
                out.append(f"slide {n}: {(str(key[0]) + ' ' + key[1]).strip()} already said on slide {home[key]} — give it one home and say something new")
            home.setdefault(key, n)
    return out


def slide_headline(s):
    """the slide's headline as the reader sees it; a cover's comes from its poster"""
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    if s.get("type") == "cover" and s.get("poster"):
        pj = root / "studio/posters" / s["poster"] / "poster.json"
        if pj.is_file():
            p = json.loads(pj.read_text())
            for k in ("headline", "title"):
                if isinstance(p.get(k), str) and p[k].strip():
                    return p[k]
    for k in ("heading", "title", "headline"):
        if isinstance(s.get(k), str) and s[k].strip():
            return s[k]
    return ""


def cover_lines(s):
    import json
    from pathlib import Path
    pj = Path(__file__).resolve().parents[1] / "studio/posters" / str(s.get("poster")) / "poster.json"
    if s.get("type") != "cover" or not pj.is_file():
        return []
    p = json.loads(pj.read_text())
    return [p[k] for k in ("title", "headline", "dek", "sub") if isinstance(p.get(k), str) and p[k].strip()]


def glossary_terms():
    import json
    from pathlib import Path
    return list(json.loads((Path(__file__).resolve().parents[1] / "studio/glossary.json").read_text())["terms"]) + ["Fed", "Federal Reserve"]


EXPLAINS = re.compile(r":|\bis\b|\bare\b|\bmeans\b|\(|\s—\s|\bso\b|, which\b", re.I)


# "Lock-ins temporarily prevent shareholders from selling" explains lock-ins; "Lock-ins end on Friday" does not (E-190)
DOES = r"(?:\w+ly )?(?:bar|stop|prevent|keep|block|ban|let|allow|make|mean|measure|show|track|count|compare|protect|limit|force|give|guarantee)s?\b"


THING = r"(?:prices?|yields?|rates?)"
CAUSE = re.compile(rf"(?i)^(?P<who>[^.;:?]*?\b{THING}(?: and [^.;:?]{{0,40}}?\b{THING})?) (?:have |has |had |also |may |could |can |will )*"
                   r"(?:made?|makes|weighed|weigh|hurts?|pushed|push|pulled|dragged|drag|hit|lifted|lift|helped|boosted|squeezed?|raised?)\b")
WAY = re.compile(r"(?i)\b(?:high(?:er)?|low(?:er)?|ris\w+|rose|fall\w*|fell|drop\w*|rebound\w*|costl\w+|cheap\w*|dear\w*|climb\w*|soar\w*|soft\w*|firm\w*|"
                 r"eas\w+|surg\w*|weak\w*|strong\w*|up|down|gain\w*|jump\w*|spik\w*|elevated|steady|volatile|mov\w+|chang\w+|swing\w*|declin\w*|"
                 r"sl[iu]\w+|increas\w*|decreas\w*|hik\w*|cut\w*|steep\w*|record|costs?|rally\w*|recover\w*)\b")


def cause_issues(lines):
    """[(slide, line)] → a price, yield or rate given as the cause without saying which way it went: "Oil prices and US yields made bonds
    less attractive" cost a post its second look (postmarket-2026-12-16-v2, E-379)"""
    out = []
    for n, line in lines:
        for x in re.split(r"(?<=[.!?;])\s+", str(line).replace("*", "")):
            m = CAUSE.match(x)
            if m and not WAY.search(m["who"]):
                out.append(f"slide {n}: ‘{x[:60]}’ gives a cause without its direction: say whether {m['who'].strip()[:40]} rose or fell")
    return out


def jargon_issues(copy_by):
    """copy_by: [(slide no., line)] in reading order. A trade word is explained in the sentence that first uses it, or by a later
    sentence of the same slide that says what it does ("Lock-ins on $103 billion of shares end" · "A lock-in bars early investors
    from selling"; E-175) (gate "Jargon explained"); the cover may use one bare"""
    import json
    from pathlib import Path
    terms = json.loads((Path(__file__).resolve().parents[1] / "studio/glossary.json").read_text())["terms"]
    seen, out, copy_by = set(), [], list(copy_by)
    last = max((n for n, _ in copy_by), default=0)
    told = " ".join(str(line).lower() for n, line in copy_by if n != last)
    sents = [(n, s.lower()) for n, line in copy_by for s in re.split(r"(?<=[.!?])\s+", str(line))]
    cells = [(n, str(line).lower().strip(" .:")) for n, line in copy_by]
    for n, line in copy_by:
        for sent in re.split(r"(?<=[.!?])\s+", str(line)):
            low = sent.lower()
            for term, about in terms.items():
                if term in seen or not re.search(rf"\b{re.escape(term)}s?\b", low):
                    continue
                seen.add(term)
                # the last slide only asks to follow and has no room to explain: "gold-loan lenders" stood on every slide before it, and
                # test 45's plan was refused because "gold loan" came first there (E-264)
                if n == last > 1 and term.replace(" ", "-") in told:
                    continue
                if n == 1 or any(ph in low for ph in about.get("plain", [])) or EXPLAINS.search(sent) \
                        or re.search(rf"\w+ \w+ \w+,? (?:called|known as) (?:the |an? )?{re.escape(term)}s?\b", low):       # "profit before interest, tax and depreciation, called EBITDA"
                    continue
                does = re.compile(rf"\W*(?:an? |the |these |such )?{re.escape(term)}s? {DOES}")
                # "EBITDA margin is the sales share left after running costs" says what a margin is; "the margin is 13.5%" does not (E-233)
                tells = re.compile(rf"(?:[\w-]+ ){{0,2}}{re.escape(term)}s? (?:is|are) (?:the|a|an|what|how)(?: [^\d]+)$")
                if any(m == n and (does.match(s) or tells.match(s) and len(s.split()) >= 7 or any(ph in s for ph in about.get("plain", []))) for m, s in sents):
                    continue
                # a table row explains it too: "Margin | what is left of each sale after running costs" (test 34, E-225)
                if any(m == n and re.fullmatch(rf"(?:[\w-]+ ){{0,2}}{re.escape(term)}s?", s) and cells[i + 1][0] == n and len(cells[i + 1][1].split()) >= 4
                       and not re.search(r"\d", cells[i + 1][1]) for i, (m, s) in enumerate(cells[:-1])):
                    continue
                # "A bond yield is the return on a government bond. Yields rise when prices fall." explains yields: the same word, its longer
                # name told first (postmarket-2026-12-16-v2, whose dek was locked, so no rewrite could clear it; E-348)
                word = re.sub(r"s$", "", term).split()[-1] if term in ("bond yield", "yields") else re.sub(r"s$", "", term)
                if any(m == n and re.match(rf"(?:.*[;:,] (?:and )?(?:its|their) |\W*(?:an? |the )?(?:[a-z-]+ ){{0,2}}){re.escape(word)}s? (?:is|are|means?) (?!\S*\d)(?:the|a|an|what|how) (?!(?:high|low|great|large|small|bigg?|weak|strong|steep|fast|slow)(?:est|er)\b|best |worst |same |most |least )[^\d]+$", s) and len(s.split()) >= 6
                       for m, s in sents):
                    continue
                # "The yield (the return at the current price) on government bonds rose": told in brackets beside the word, below a kicker that
                # had it first. Refused three times, and the post stopped at its slide words (postmarket-2026-12-17-v2, E-495)
                if any(m == n and re.search(rf"\b{re.escape(word)}s? (?:on [a-z ]{{3,24}} )?\((?:the|a|an|what|how|or) (?=[^)]{{8,}}\))[^)\d]+\)|\b{re.escape(word)}s?, or (?:the )?[a-z]{{4,}},", s)
                       for m, s in sents):
                    continue
                out.append(f"slide {n}: '{term}' unexplained ('{sent[:40]}') — say on this slide what it does, in plain words")
    return out


def compared(body, slides):
    """a drawn comparison prints the figure it compares with: the ₹1.81 lakh crore of slide 2 stands as the second bar beside the ₹18,561 crore of slide 3. That
    is what the bars are for, as long as one of their figures is new: such labels are left out of the count of homes (E-644). Slides are `drawn` only with switch 31"""
    out = []
    keys = lambda lines: {k for t in lines for k in figures(str(t))}  # noqa: E731
    for n, lines in body:
        s = slides[n - 1]
        labels = {" ".join(str(x).split()) for x in s.get("labels") or []} if s.get("drawn") == "SCALE" else set()
        own = keys(labels) - {k for m, ls in body if m != n for k in keys(ls)}
        out.append((n, [x for x in lines if " ".join(x.split()) not in labels] if own else lines))
    return out


def writing_issues(spec, slides=None, cover_texts=()):
    """every post-level writing rule on a carousel.json (E-105). Runs before any render (cheap: `editorial.py check <slug>`)
    and inside the carousel audit (gate "Writing: named, one home, no gloss")."""
    import grammar as G
    slides = slides if slides is not None else spec["slides"]
    per_slide = []
    for n, s in enumerate(slides, 1):
        words = G.words_of({k: s.get(k) for k in G.PUBLIC if s.get(k) is not None})
        if s.get("type") == "cover":
            words = list(cover_texts or cover_lines(s)) + words
        per_slide.append((n, [str(w) for w in words if str(w).strip()]))
    comps = (spec.get("practical") or {}).get("companies") or []
    heads = [(n, slide_headline(s)) for n, s in enumerate(slides, 1) if s.get("type") not in ("end", "meme") and n < len(slides)]
    # the cited facts name things too: "Nasdaq slides …" opens on its name, and no other slide said Nasdaq mid-sentence (E-171)
    all_lines = [w for _, ws in per_slide for w in ws] + [str(s["fact"]) for s in slides if s.get("fact")]
    terms = glossary_terms()
    # a limit drawn through the bars it is for is the line they are read against, not the figure told again (engine/told_pages.py, switch 41)
    body = [(n, [w for w in ws if w not in ((slides[n - 1].get("toldBy") or {}).get("line") or [])]) for n, ws in per_slide if slides[n - 1].get("type") not in ("end", "meme")]
    return list(dict.fromkeys(headline_issues(heads, all_lines, comps) + referent_issues(body) + definition_issues(asked_for(body, slides), terms)
                              + post_repeat_issues(compared(body, slides), skip={1})))


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path
    if len(sys.argv) != 3 or sys.argv[1] != "check":
        sys.exit("usage: python3 engine/editorial.py check <slug>   — the writing rules on carousel.json, before any render")
    spec = json.loads((Path(__file__).resolve().parents[1] / "studio/carousels" / sys.argv[2] / "carousel.json").read_text())
    out = writing_issues(spec)
    print("\n".join(out) or "OK — writing rules pass")
    sys.exit(bool(out))
