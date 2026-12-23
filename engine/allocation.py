"""engine/allocation.py — which story each slide tells, settled before any copy or picture (Archit's audit of 22 and 23 December, E-175).

Both posts broke on slide 7: 23 December told slide 2's oil fact again, and 22 December put "Chip shares across Asia" on the oil slide.
The plan named one fact a slide and nothing said which facts belong together, so nobody could say that a slide had no story of its own.

  stories(notes)     the verified facts grouped into different stories: one company or index, or one article telling one subject. A market
                     wrap that covers oil and Korea is two stories
  slides(notes)      how many slides those stories fill: every slide between the cover and the follow slide has its own main fact, and at
                     most one of them a second development of a told story. Pre-market runs 6 to 8 slides; never a story told twice to fill one
  check(plan, …)     the plan's problems: one main fact on two slides, a story told again while another waits
  foreign(slide, …)  a printed line that belongs to another slide's story
  record(slides, …)  writes slide["allocation"] = {story, primary, support, purpose}; support = the same story's other facts, open to the
                     slide's words so a short story is filled with its own facts and not with somebody else's

No model call. On with phase "17_early_checks" (engine/early_checks.py), for pre-market and post-market roundups.
"""
import re

SHORTEST, FULL = 6, 8
# capitals that name a place, a date, a role or a document, never whose story it is
NOT_WHOSE = set("""india indian indians us usa america american asia asian china chinese japan japanese south north korea korean middle east europe
 european global world mon tue wed thu fri sat sun monday tuesday wednesday thursday friday saturday sunday jan feb mar apr may jun jul aug sep
 sept oct nov dec january february march april june july august september october november december fy ist crore lakh rs re section the a an
 about under nearly around ipo p/e pe ratio shares board ltd limited nse bse gift nifty50 trade markets market investors indias""".split())
GENERIC = set("""share shares stock stocks market markets investor investors company companies price prices percent crore lakh index points close
 closed closing fell falls fall down rose rises rise higher lower gain gains loss losses drop drops dropped slid slide slipped decline declined after
 before amid with from into over under about nearly around could would should might will tuesday monday wednesday thursday friday saturday sunday
 today yesterday tomorrow week month year session trading trade traded watch track read next opening open first early day days news india indian
 indians retail holders shareholders people money cost costs move moves moved change changes value total more less than their this that these those
 have been were still also only each per which what when where while some many most other others across global world terms full before deciding
 january february march april june july august september october november december previous against because offer offers
 earlier prior latest later early past split slide""".split())
PURPOSE = {2: "the opening set-up: the strongest overnight fact and what it changes before 9:15", 3: "the most important separate development",
           "closing": "what to watch next in a story no other slide has told"}


def _facts(notes):
    import editorial_coordinator as ec
    good = ec.fact_status(notes)
    return {k: ec.fact_text(notes, k) or "" for k in sorted(ec.keys_of(notes)) if k != "F90" and good.get(k, "confirmed") == "confirmed"}


def _said(row):
    """the fact's own sentence: "| F01 | <sentence> | who | S14 | …" """
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    return cells[1] if len(cells) > 1 and re.fullmatch(r"`?[A-Z]\w*`?", cells[0]) else cells[0]


def _whose(sentence):
    """the companies, indices and commodities a fact names: "Vedanta Aluminium approved …" → {vedanta, aluminium}"""
    return {w for w in (re.sub(r"['’]s$", "", x).lower() for x in re.findall(r"\b[A-Z][A-Za-z0-9&'’]+", sentence)) if w not in NOT_WHOSE and len(w) > 2}


MARKET = {"nasdaq": "us market", "s&p": "us market", "dow": "us market", "nifty": "indian market", "sensex": "indian market"}


def _market(sentence):
    """a row that opens on an index tells that market's day: three Wall Street closes are one story, not three (test 21, E-176)"""
    m = re.match(r"(?:The )?(Nasdaq|S&P|Dow|Nifty|Sensex)\b(?! (?:IT|Bank|Auto|Pharma|FMCG|Metal|Midcap|Smallcap))", sentence)
    return {MARKET[m[1].lower()]} if m else set()


def _stem(w):
    return re.sub(r"(?:ies|es|s)$", "", w) if len(w) > 4 else w


def topic(text):
    """the words that tell one story from another, without market small talk"""
    return {_stem(w) for w in re.findall(r"[a-z]{4,}", str(text).lower()) if w not in GENERIC and w not in NOT_WHOSE}


def stories(notes):
    """[[fact ids]] — the different stories, in the order of the notes"""
    rows = _facts(notes)
    src = {k: set(re.findall(r"\bS\d{1,3}\b", r)) for k, r in rows.items()}
    whose = {k: _whose(_said(r)) | _market(_said(r)) for k, r in rows.items()}
    about = {k: topic(_said(r)) for k, r in rows.items()}
    out = []
    for k in rows:
        mine = [s for s in out if any(whose[k] & whose[o] or (src[k] & src[o] and len(about[k] & about[o]) >= 1) for o in s)]
        out = [s for s in out if s not in mine] + [sorted({k, *(x for s in mine for x in s)})]
    return sorted(out)


def slides(notes):
    """→ (slides, stories): a slide for every story and one second development, between a cover and a follow slide"""
    got = stories(notes)
    body = len(got) + int(any(len(s) > 1 for s in got))
    return max(SHORTEST, min(FULL, body + 2)), len(got)


def check(plan, notes, slug=""):
    """the plan's problems, tagged like editorial_coordinator.validate's"""
    sl = plan.get("slides") or []
    if len(sl) < SHORTEST:
        return []
    of = {k: i for i, s in enumerate(stories(notes)) for k in s}
    every, out, fact, told = stories(notes), [], {}, {}
    body = [s for s in sl[1:-1] if s.get("cite") in of]
    used = {of[s["cite"]] for s in body}
    free = [s for i, s in enumerate(every) if i not in used]
    unused = [k for s in every for k in s if k not in {x["cite"] for x in body}]
    hint = lambda ks: ", ".join(ks[:6])  # noqa: E731
    for s in body:
        k, n = s["cite"], s["n"]
        if k in fact:
            if unused:
                out.append(f"slide {n}: main fact {k} is already slide {fact[k]}'s — give this slide its own: "
                           f"{hint([f[0] for f in free] or unused)}")
        elif of[k] in told and free:
            out.append(f"slide {n}: tells slide {told[of[k]]}'s story again while another waits — cite {hint([f[0] for f in free])}")
        fact.setdefault(k, n)
        told.setdefault(of[k], n)
    return out


def foreign(lines, own, others):
    """[line] that shares no topic word with its own story and does share one with another slide's"""
    mine = topic(" ".join(own))
    theirs = set().union(*[topic(x) for x in others] or [set()]) - mine
    figures = set(re.findall(r"\d[\d,.]*\d", " ".join(own)))                 # a line printing this slide's own figure is its own
    return [x for x in lines if topic(x) & theirs and not topic(x) & mine and not figures & set(re.findall(r"\d[\d,.]*\d", x))]


def strangers(slides_):
    """{n: [problem]}: body lines of a slide that belong to another slide's story, read off the slides' own records"""
    import clear_copy
    told = {n: _said(str(s.get("fact") or "").split(" · ")[0]) for n, s in enumerate(slides_, 1) if n < len(slides_)}
    out = {}
    for n, s in enumerate(slides_, 1):
        if not 1 < n < len(slides_) or not told.get(n):
            continue
        head = {str(s.get(k) or "") for k in ("heading", "title", "dek")}
        body = [x for x in clear_copy.lines(s) if x not in head and not clear_copy.is_gift(x)]
        # a slide that tells this one's own subject from another side is no stranger
        others = [t for m, t in told.items() if m > 1 and m != n and not _whose(t) & _whose(told[n])]
        for x in foreign(body, [str(s.get("fact") or ""), *head], others):
            out.setdefault(n, []).append(f"‘{x[:60]}’ belongs to another slide's story — say something about this slide's own fact")
    return out


def record(slides_, notes):
    """slide["allocation"] on every slide between the cover and the follow slide; its support facts join the slide's fact record, in the
    form repair_round.add_fact writes, so every check reads their figures as the slide's own"""
    import editorial_coordinator as ec
    rows = _facts(notes)
    every = stories(notes)
    of = {k: i for i, s in enumerate(every) for k in s}
    main = {s.get("cite") for s in slides_[1:-1]}
    given = set()                                        # two slides of one story get different support facts, or both print the same one
    for n, s in enumerate(slides_, 1):
        s.pop("allocation", None)
        if 1 < n < len(slides_) and s.get("cite") in of:
            left = [k for k in every[of[s["cite"]]] if k not in main | given]
            later = sum(of.get(x.get("cite")) == of[s["cite"]] for x in slides_[n:-1])          # that story's slides still to come
            mates = left[:max(1, len(left) - later)] if left else []
            given |= set(mates[:2])
            opened = {k: ec.fact_with_values(_said(rows[k])) for k in mates[:2]}
            s["fact"] = " · ".join([str(s.get("fact") or ""), *(f"`{k}` | {t}" for k, t in opened.items())])
            s["allocation"] = {"story": of[s["cite"]] + 1, "primary": s["cite"], "support": mates[:2],
                               "purpose": PURPOSE["closing"] if n == len(slides_) - 1 else PURPOSE.get(n, "a separate development, told once")}


def support(s):
    """the same story's other facts for the slide-words request"""
    ids = (s.get("allocation") or {}).get("support") or []
    return [m.group(2) for m in re.finditer(r"`(F\d+)` \| (.*?)(?= · |$)", str(s.get("fact") or "")) if m.group(1) in ids]


def settle(slug, notes):
    """the slide count, saved where the plan, the merge and the "Format slides" gate read it (engine/reserve_stories.py). Pre-market
    only: post-market keeps its eight (editor 2026-12-14)"""
    import reserve_stories
    if not slug.startswith("premarket-") or not _facts(notes):
        return
    n, count = slides(notes)
    n = min(n, reserve_stories.slides_of(slug) or n)
    reserve_stories.save_size(slug, n, count)
    if n < FULL:
        print(f"{count} different stories: {n} slides, none told twice to fill one")


def text(notes):
    """for the plan prompt"""
    got = stories(notes)
    if not got:
        return ""
    return ("\nSTORIES (facts in one bracket are one story). Every slide between the cover and the follow slide has its own main fact in `cite`; "
            "no fact is the main fact of two slides, and no story is told twice while another is untold. A slide's lines speak of its own story only:\n"
            + " ".join("[" + ", ".join(s) + "]" for s in got)
            + "\nJobs: slide 2 " + PURPOSE[2] + "; slide 3 " + PURPOSE[3] + "; the closing slide " + PURPOSE["closing"]
            + " and, when none is left, a second fact of a told story with no figure printed before.")
