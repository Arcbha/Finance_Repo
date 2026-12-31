#!/usr/bin/env python3
"""engine/story_line.py: what a figure is about, when it was, and in which order a post tells it (switch 38_deal_words, asked by deal_words.py; E-683 to E-686).

OFF BY DEFAULT with its switch. No model is called here. Codex's review of the insurance trial (evening-2026-12-30-v3), 31 December 2026:

  scope     the article says "third-party claims" once and means it with every reserve after that; 110.3 % is all motor insurance. A slide keeps the narrow word, and never
            gives it to the wider figure
  dates     a month is printed bare when it is the last one of that name before the article, in the article's own year; any other month carries its year; "the last full
            count" needs an article that calls it the last
  fell      "resolved in November" is not "fewer are pending"
  named     slide 2 names the report every figure comes from
  order     the facts that split the cover's sum come before the facts about something else
  ending    the plan's own "watch …" line is still there when the slide words are written

  python3 engine/story_line.py <slug> [...]     what the rules say about a saved post, and the order they would tell it in; nothing is changed
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from deal_words import FIG, SENT, articles, flat, on, put, texts  # noqa: E402

MONTHS = "January February March April May June July August September October November December".split()


def sentences(sources):
    return [" ".join(x.split()) for t in sources for x in SENT.split(t)]


def told(s):
    return " ".join(t for *_, t in texts(s))


def body(spec):
    """(number, slide) of the slides that tell something: not the cover, not the follow slide"""
    return [(n, s) for n, s in enumerate(spec.get("slides") or [], 1) if n > 1 and s.get("type") != "end"]


# ------------------------------------------------------------------ scope (E-684)
NAMED = re.compile(r"\b(?:known as|called|termed) ([a-z]+(?:-[a-z]+)?) (claims|loans|deposits|bonds|shares|accounts|policies)\b")
POOL = re.compile(r"(?i)\b(?:pending|set aside|reserves?|outstanding|unsettled|overdue|unpaid)\b")
WIDER = re.compile(r"(?i)\b(?:all|whole|overall|entire|every kind|not only|not just|wider|as well as)\b")
SUM = re.compile(r"[₹$€£]|%|crore|lakh|illion")


def scope(sources):
    """→ (the narrow word, what it narrows, figures inside, figures outside) or None. Inside: figures of sentences about the same pool of money; outside: figures of
    sentences about the same things ("motor claims") that never speak of the pool"""
    said = sentences(sources)
    m = next((m for x in said if POOL.search(x) for m in [NAMED.search(x)] if m), None)
    if not m:
        return None
    inside, outside = set(), set()
    for x in said:
        figs = {flat(f[0]) for f in re.finditer(FIG, x) if SUM.search(f[0])}
        if POOL.search(x) and not re.search(r"(?i)\bgrievances?\b", x):
            inside |= figs
        elif re.search(rf"(?i)\b{m[2]}\b", x) and re.search(r"(?i)\bpremiums?\b|\bratio\b", x):
            outside |= figs
    return m[1], m[2], inside - outside, outside - inside


def scoped(spec, sources):
    """→ [(slide, "narrow" | "wide", what is wrong)]"""
    got, out = scope(sources), []
    if not got:
        return out
    word, things, inside, outside = got
    for n, s in body(spec):
        whole = told(s)
        figs = {flat(f[0]) for f in re.finditer(FIG, whole)}
        has = re.search(rf"(?i)\b{word.replace('-', '[- ]')}\b", whole)
        if figs & inside and not figs & outside and not has:
            out.append((n, "narrow", f"these figures are about {word} {things} only: say “{word} {things}” once on this slide"))
        if figs & outside and has and not WIDER.search(whole):
            out.append((n, "wide", f"{sorted(figs & outside)[0]} is not about {word} {things} alone: leave the word out here, or say that the figure is about all of them"))
    return out


def narrow(s, word, things):
    """the word is put where the slide first names the things: its second line, its body, a row's name, its headline last (a headline has the least room) → [(field, index, text)]"""
    order = {"dek": 0, "copy": 1, "bullets": 1, "items": 1, "rows": 2, "heading": 3}
    one = things[:-1] if things.endswith("s") else things
    hit = re.compile(rf"(?i)\b(?:(an?) )?(?:such |these |pending )*((?:motor |death |injury |accident |road )*(?:{things}|{one}))\b")
    out = []
    for k, i, t in sorted((x for x in texts(s) if x[0] in order), key=lambda x: order[x[0]]):
        if m := hit.search(t):
            at, new = m.start(2), word
            rest = t[at].lower() + t[at + 1:] if at == 0 else t[at:]
            head = t[:m.start(1)] + (("An" if word[0] in "aeiou" else "A") if m[1][0] == "A" else "an" if word[0] in "aeiou" else "a") + t[m.end(1):at] if m[1] and m.end(1) + 1 == at else t[:at]
            out.append((k, i, head + (new.capitalize() if at == 0 else new) + " " + rest))
    return out


def conditioned(s, sources):
    """rows that give a share and leave out what it is the share of, under a headline that says it: "Share of reserves at state-run companies: 25.8 %" → "These claims' share of
    reserves at …". The saved writer was told twice and left it, and the post would have stopped (E-684) → [(row, name)]"""
    from deal_words import COMMON, MAKE, PCT, home
    said, out, whole = sentences(sources), [], told(s)
    top = f"{s.get('heading') or ''} {s.get('dek') or ''}".lower()
    for i, r in enumerate(s.get("rows") or []):
        f = PCT.search(str(r.get("value") or "")) if isinstance(r, dict) else None
        m = MAKE.search(home(flat(f[0]), whole, said)) if f else None
        own = [w for w in re.findall(r"[a-z]{4,}", m["who"].lower()) if w not in COMMON | {"than", "more", "less", "that", "with", "from"}] if m else []
        name = str(r.get("name") or "") if isinstance(r, dict) else ""
        if not own or not all(w in top for w in own) or all(w in " ".join(map(str, r.values())).lower() for w in own) or re.match(r"(?i)these\b", name):
            continue
        noun = m["who"].split()[0].lower()
        rest = name[:1].lower() + name[1:] if re.match(r"(?:State|Private|Public|Share|Banks|Insurers|Lenders)\b", name) else name
        out.append((i, f"These {noun}’ {rest}" if rest.startswith("share ") else f"These {noun} at {rest}"))
    return out


def whole_of(spec, sources):
    """→ [(slide, why)] for the writer, nothing stops: a figure about all of them, on a slide between slides about the narrow ones"""
    got = scope(sources)
    if not got or not any(re.search(rf"(?i)\b{got[0]}\b", told(s)) for _, s in body(spec)):
        return []
    return [(n, f"this figure is about all {got[1]} of that kind, the other slides are about {got[0]} {got[1]}: say so in a few words") for n, s in body(spec)
            if {flat(f[0]) for f in re.finditer(FIG, told(s))} & got[3] and not WIDER.search(told(s))]


# ------------------------------------------------------------------ dates (E-685)
MONTH = re.compile(rf"\b({'|'.join(MONTHS)})(?:[- ]end)?\b(?: \d{{1,2}},)?(?: (20\d\d))?")
LATEST = re.compile(r"(?i)\b(?:last|latest|newest|most recent)\s+(?:full |complete |official |available )*(?:count|figures?|tally|numbers?|data|total)\b")


def written(text):
    """the article's own date, from the line under its headline"""
    m = re.search(r"\b(20\d\d)-(\d\d)-(\d\d)", text[:600])
    return date(*map(int, m.groups())) if m else None


def year_of(month, day, said):
    """the year a month has in an article written on `day`: printed beside it, or the last month of that name that was over by then. A month told as to come
    ("by March") has none here"""
    years = {m[2] for x in said for m in MONTH.finditer(x) if m[1] == month and m[2]}
    if len(years) == 1:
        return int(years.pop()), "printed"
    mine = [x for x in said if re.search(rf"\b{month}\b", x)]
    if years or not mine or not day or any(re.search(rf"(?i)\b(?:by|until|till|from|next) (?:the end of )?{month}\b", x) for x in mine):
        return None, ""
    k = MONTHS.index(month) + 1
    return (day.year if k <= day.month else day.year - 1), "counted back from the article's date"


def dated(spec, sources):
    """→ [(slide, what is wrong)]. A printed year that no fact holds is refused by the figures' own check already; here a year is held against the article's own words"""
    from deal_words import supports
    out, said = [], sentences(sources)
    day = next((d for t in sources for d in [written(t)] if d), None)
    for n, s in body(spec):
        whole = told(s)
        for x in (x for *_, t in texts(s) for x in SENT.split(t)):
            for m in MONTH.finditer(x):
                about = [y for y in said if re.search(rf"\b{m[1]}\b", y) and supports(x.replace(m[0], ""), y, 3)]
                year, _ = year_of(m[1], day, about)
                if m[2] and year and year != int(m[2]) and not any(f[1] == m[1] and f[2] == m[2] for y in said for f in MONTH.finditer(y)):
                    out.append((n, f"“{m[0]}”: the article speaks of {m[1]} {year}"))
                if not m[2] and year and day and year < day.year and not re.search(r"\b20\d\d\b|\bFY|\byear\b", whole):
                    out.append((n, f"“{m[0]}” is {m[1]} {year}, not this year's: print the year"))
            if (m := LATEST.search(x)) and not any(LATEST.search(y) for y in said):
                out.append((n, f"“{m[0]}”: no article says there is no newer one. Say what date the count is from"))
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ resolved is not fewer left (E-685)
LEFT = r"(?:pending|backlog|waiting|unsettled|unresolved|queue|open cases|cases left|claims left)"
FELL = re.compile(rf"(?i)\b{LEFT}\b[^.;]{{0,40}}\b(?:fell|falls?|fallen|dropped|drops?|down|shrank|shrunk|shrinks?|declin\w+|lower|cut|eased|reduced)\b|"
                  rf"\b(?:fewer|cut|cuts|reduc\w+|shrank|shrinks?|clear(?:ed|s) the|lower\w*|trimm\w+|down)\b[^.;]{{0,30}}\b{LEFT}\b")
OPEN = re.compile(r"(?i)\b(?:whether|if|would|could|may|might|watch|not|does|did|no)\b|\?")


def fell(spec, sources):
    """→ [(slide, sentence)]: fewer cases left, where no article says so of these cases. A fall the article gives for something else (grievances) is no support"""
    import claims
    said, out = [x for x in sentences(sources) if FELL.search(x) or re.search(r"(?i)\bpending\b", x) and re.search(r"(?i)\b(?:down|fell|declined|dropped)\b", x)], []
    small = claims.stems("pending fell down fewer number backlog waiting count cases claims november march september insurers")
    for n, s in body(spec):
        for x in (x for *_, t in texts(s) for x in SENT.split(t)):
            if FELL.search(x) and not OPEN.search(x):
                mine = claims.stems(x) - small
                if not any(mine and len(mine & claims.stems(y)) >= min(2, len(mine)) for y in said):
                    out.append((n, x))
    return out


# ------------------------------------------------------------------ whose report (E-685)
REPORT = re.compile(r"\b[Aa]ccording to (?:the |a )?(?P<who>[A-Z][\w .&]{3,60}?)(?:'s|’s)?(?: \([A-Z]{2,8}\)(?:'s|’s)?)? (?:latest |new |annual |half-yearly )?(?P<what>[A-Z][\w ]{3,50}? Report|report|study|survey|data)\b")


def reporter(sources):
    """(who, short names, what) of the report an article rests its opening figures on, when there is one"""
    for t in sources:
        if m := REPORT.search(" ".join(t.split())[:900]):
            short = re.search(rf"{re.escape(m['who'])} \(([A-Z]{{2,8}})\)", " ".join(t.split()))
            return m["who"].strip(), short[1] if short else "", m["what"]
    return None


def unnamed(spec, sources):
    """→ [(2, why)] when neither the cover nor slide 2 says whose report the figures come from"""
    got, slides = reporter(sources) if len(sources) == 1 else None, spec.get("slides") or []
    if not got or len(slides) < 3:
        return []
    who, short, _ = got
    early = " ".join(str(slides[0].get(k) or "") for k in ("title", "dek", "sub")) + " " + told(slides[1])
    core = re.sub(r" of India$", "", who)
    return [] if core in early or short and re.search(rf"\b{short}\b", early) else [(2, f"every figure of this post comes from one report: name it here ({who})")]


def owned(s, who):
    """"The report suggests …" on the slide that has to name the report: whose it is → [(field, index, text)]"""
    the = "" if who.lower().startswith("the ") else "The "
    return [(k, i, new) for k, i, t in texts(s) if k != "rows" for new in [re.sub(r"\bThe (?:latest )?report\b", f"{the}{who}’s report", t, count=1)] if new != t]


# ------------------------------------------------------------------ the order (E-686)
def amounts(text):
    from deal_words import money
    return [v for _, v in money(text)]


def linked(fact, total):
    """2 a fact that says "of the ₹91,927 crore, …"; 1 a fact whose two parts add up to it; 0 neither"""
    got = amounts(fact)
    if any(abs(v - total) < .001 * total for v in got) and any(v < .999 * total for v in got):
        return 2
    return int(any(abs(a + b - total) < .001 * total for i, a in enumerate(got) for b in got[i + 1:]))


def order(slides, pack):
    """the slides' numbers in the order that follows from the cover's sum, or None when it stands already or there is no such sum. slides: the plan's, each with `cite`.
    First the parts of the sum, then what else is about the same pool, then the rest; the closing slide stays last and nothing changes inside a group"""
    if len(slides) < 6 or not all(s.get("cite") in pack for s in slides[:-1]):
        return None
    text = {k: str(r.get("text") or "") for k, r in pack.items()}
    head = f"{slides[0].get('heading') or slides[0].get('title') or ''} {slides[0].get('dek') or ''}"
    total = max((v for v in amounts(head) if v in amounts(text[slides[0]["cite"]])), default=0)
    if not total:
        return None
    mine, pool = slides[1:-2], bool(POOL.search(text[slides[0]["cite"]]))
    if any(s["cite"] == slides[0]["cite"] for s in mine) or max(linked(text[s["cite"]], total) for s in mine) < 2:
        return None
    rank = {id(s): 3 - linked(text[s["cite"]], total) if linked(text[s["cite"]], total) else 3 if pool and POOL.search(text[s["cite"]]) else 4 for s in mine}
    now = [slides.index(s) + 1 for s in sorted(mine, key=lambda s: rank[id(s)])]
    return None if now == list(range(2, len(slides) - 1)) else [1, *now, len(slides) - 1, len(slides)]


def reorder(plan, seq):
    """the plan in that order. What belongs to the place stays with it (component, structure's slide numbers), what belongs to the fact goes with it. A printed line that led to
    the old next slide goes where another line is left"""
    p = json.loads(json.dumps(plan))
    old, at = p["slides"], {n: i for i, n in enumerate(seq, 1)}
    places = [s.get("component") for s in old]
    new = [old[n - 1] for n in seq]
    for i, s in enumerate(new, 1):
        was = seq[i - 1]
        if i < len(seq) and seq[i] != was + 1 and s.get("openLine"):
            line = str(s.pop("openLine")).strip()
            for k in ("dek", "copy", "items", "bullets"):
                v = s.get(k)
                if isinstance(v, str) and line in v and len(v.replace(line, "").split()) >= 4:
                    s[k] = " ".join(v.replace(line, "").split())
                elif isinstance(v, list):
                    s[k] = [y for y in (" ".join(x.replace(line, "").split()) if isinstance(x, str) else x for x in v) if y]
        if i > 1 and seq[i - 2] != was - 1:
            s.pop("pays", None)
        s["n"], s["component"] = i, places[i - 1]
    p["slides"] = new
    deep = p.get("deep") if isinstance(p.get("deep"), dict) else {}
    for part in deep.values():
        if isinstance(part, dict) and part.get("slide") in at:
            part["slide"] = at[part["slide"]]
    st = p.get("structure") if isinstance(p.get("structure"), dict) else {}
    lines = lambda s: [x for *_, t in texts(s) for x in SENT.split(t)]  # noqa: E731
    if isinstance(st.get("LOCK-IN"), dict) and str(st["LOCK-IN"].get("text") or "") not in " ".join(lines(new[1])):
        st["LOCK-IN"]["text"] = (SENT.split(str(new[1].get("dek") or "")) or [""])[0] or new[1].get("heading")
    half = [x for s in new[1:len(new) // 2] for x in lines(s)]
    if st.get("REHOOK 1") and st["REHOOK 1"] not in " ".join(half):
        st["REHOOK 1"] = new[2].get("heading")
    return p


def settle_order(slug, plan, pack, wrong):
    """the accepted plan told from its sum to its parts, where that opens no new fault → (plan, note)"""
    seq = order(plan.get("slides") or [], pack) if on(slug) else None
    if not seq:
        return plan, ""
    new = reorder(plan, seq)
    bare = lambda p: {re.sub(r"\bslide \d+", "slide", str(x)) for x in wrong(p) or [] if not str(x).startswith(("house style: ", "clarity: "))}  # noqa: E731      taste never stops a plan; the same fault under a slide's new number is no new fault
    if bare(new) - bare(plan):
        return plan, ""
    return new, f"told from the cover's sum to its parts: the plan's slides {', '.join(map(str, seq[1:-2]))} are now 2 to {len(seq) - 2}"


# ------------------------------------------------------------------ the ending (E-686)
TRACK = re.compile(r"(?i)\b(?:watch|track|look for|check|the next|due (?:in|on|by)|whether|still (?:to|has|have|undecided|open))\b")


def closing(plan):
    """the plan's sentence on what comes next, kept for the slide words to be held against"""
    line = " ".join(str((plan.get("structure") or {}).get("CLOSING") or "").split())
    return line if TRACK.search(line) and 4 <= len(line.split()) <= 16 else ""


def ending(slug, spec, wrong):
    """the last story slide says what to watch. The planner wrote "Watch pending claims in the next RBI report." and the slide words put "Tribunals handle road accident
    compensation cases." in its place. The plan's line comes back at the end of the body, or for its last point, where that is refused for nothing → note"""
    slides, line = spec.get("slides") or [], str(spec.get("closing") or "")
    if len(slides) < 4 or not line or not on(slug):
        return ""
    n = len(slides) - 1
    s = slides[n - 1]
    if TRACK.search(told(s)):
        return ""
    k = {"bullets": "bullets", "numbered": "items"}.get(s.get("block"), "copy")
    v = s.get(k) if isinstance(s.get(k), list) else []
    before = set(map(str, wrong(n) or []))
    for new in ([*v, line], [*v[:-1], line]):
        if k != "copy" and len(new) > max(3, len(v)):
            continue
        s[k] = new
        if not set(map(str, wrong(n) or [])) - before:
            return f"slide {n}: it said nothing of what comes next, the plan's own line is back: {line}"
    s[k] = v
    if not v:
        s.pop(k)
    return ""


# ------------------------------------------------------------------ where deal_words asks
def faults(spec, sources):
    """[(slide, what is wrong)]: lines no render may print"""
    return [(n, x) for n, _, x in scoped(spec, sources)] + dated(spec, sources) + [(n, f"“{x[:70]}”: the article says how many were resolved, not that fewer are left") for n, x in fell(spec, sources)]


def mend(spec, sources, nums, wrong):
    """the narrow word put in by code, taken back where it opens another fault → notes"""
    from deal_words import VAGUE
    got, out = scope(sources), []
    for n, s in body(spec):
        dek = str(s.get("dek") or "")
        keep = [x for x in SENT.split(dek) if not VAGUE.search(x) or re.search(r"\d", x)]
        if (nums is None or n in nums) and keep and " ".join(keep) != dek:                 # "The two insurer groups' totals differ too." says nothing and takes the room of what does
            before = set(map(str, wrong(n) or []))
            s["dek"] = " ".join(keep)
            if set(map(str, wrong(n) or [])) - before:
                s["dek"] = dek
            else:
                if "dek" in (s.get("lockedCopy") or {}):
                    s["lockedCopy"]["dek"] = s["dek"]
                out.append(f"slide {n}: a line that says something differs and not what is left out")
        if (nums is None or n in nums) and (names := conditioned(s, sources)):
            before, was = set(map(str, wrong(n) or [])), json.loads(json.dumps(s["rows"]))
            for i, name in names:
                s["rows"][i]["name"] = name
            if set(map(str, wrong(n) or [])) - before:
                s["rows"] = was
            else:
                out.append(f"slide {n}: its shares say what they are the share of: {names[0][1]}")
    if (nums is None or 2 in nums) and unnamed(spec, sources):
        s = spec["slides"][1]
        for k, i, new in owned(s, reporter(sources)[0])[:1]:
            before, was = set(map(str, wrong(2) or [])), json.loads(json.dumps(s))
            put(s, k, i, new)
            if k in (s.get("lockedCopy") or {}):
                s["lockedCopy"][k] = s[k]
            if set(map(str, wrong(2) or [])) - before:
                s.clear()
                s.update(was)
            else:
                out.append(f"slide 2: the report is named: {new[:80]}")
    for n, kind, _ in scoped(spec, sources) if got else ():
        if kind != "narrow" or nums is not None and n not in nums:
            continue
        s = spec["slides"][n - 1]
        before = set(map(str, wrong(n) or []))
        for k, i, new in narrow(s, got[0], got[1]):
            was = json.loads(json.dumps(s))
            put(s, k, i, new)
            if isinstance(s.get("lockedCopy"), dict) and k in s["lockedCopy"]:
                s["lockedCopy"][k] = s[k]
            if not set(map(str, wrong(n) or [])) - before:
                out.append(f"slide {n}: “{got[0]}” is said where the article means it: {new[:70]}")
                break
            s.clear()
            s.update(was)
    return out


def main(slugs):
    import slide_build
    for slug in slugs:
        spec, pack, src = slide_build.load(slug), slide_build.facts(slug), articles(slug)
        rows = [f"slide {n}: {x}" for n, x in faults(spec, src) + unnamed(spec, src)]
        rows += [f"order: {seq}"] if (seq := order(spec["slides"], pack)) else []
        print("\n".join(f"{slug}: {x}" for x in rows or ["PASS"]))


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
