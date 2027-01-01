"""What an article says about the reader, kept as a fact (E-735, switch 38). Two fresh readers read two whole carousels on 1 January 2027 and asked the same: what does it mean for me? Both articles
had the answer. It never reached a slide, because a sentence without a figure is no fact here, or because nobody had asked for it. No model and no call: two rows more for a planner that is asked anyway.
  for_you  what shareholders, customers, borrowers ... may, can, must or no longer can
  hinges   what a figure the post already uses rests on: "62% … assuming no shares are tendered", "could rise to 71.42% if the entire 26% … are tendered"
  held      the rule in force that limits what an ownership headline seems to give: 62% of a bank, and votes capped at 26%. In this article it stood four paragraphs under the last fact (E-736)
  python3 engine/your_side.py <article.md> ...     what would be kept"""
import re
import sys
from pathlib import Path

WHO = r"(?:(?:small|retail|public|minority|existing|eligible|new|individual|ordinary|older|salaried) )*(?:shareholders|investors|depositors|customers|users|borrowers|consumers|policyholders|passengers|taxpayers|savers|homebuyers|home buyers|buyers|account holders|cardholders|unitholders|bondholders|employees|pensioners|farmers|merchants|subscribers|households|travellers|students|patients)"
DOES = (r"(?:can(?:not|['’]t)?|could|may|might|will|won['’]t|would|must|(?:do not|don['’]t|does not|doesn['’]t|no longer|still)? ?(?:need|have|has|get|gets) to|(?:are|is|be) (?:now |also |still |not |no longer )?(?:allowed|free|able|entitled|eligible|required|exempt|covered|protected|affected|charged)|"
        r"(?:get|gets|receive|receives|pay|pays|save|saves|lose|loses|keep|keeps|continue|continues)\b)(?! (?:\w+ly |now |also )?(?:undertake|and\b|look|examine|face|prefer|watch|expect|want|seek|react|focus|be (?:looking|keen|watching)|rest|see|offer|need to (?:watch|see|look)|remain|depend))")
ACTS = re.compile(rf"(?i)\b(?P<who>{WHO})\b(?P<mid>(?: (?!and\b|but\b|who\b|whose\b)[\w’'-]+){{0,4}}?) (?P<does>{DOES})\b")
DONE_TO = re.compile(rf"(?i)\b(?:will|would|can|could|may|must|to|allow\w*|requires?|lets?|plans? to|has to|have to) (?:also |now |not )?(?:make an? open offer to|offer(?! (?:\w+ )?(?:clues|greater|our))|refund|compensate|pay|repay|charge|allow|let|return\b[^.;]{{0,30}} to|reimburse|credit)\b[^.;]{{0,40}}?\b(?P<who>{WHO})\b")
TALK = re.compile(r"(?i)\b(?:analysts?|brokerage|target price|upside|rally|sentiment|nifty|sensex|technical|support level|resistance|stop[- ]?loss|(?:buy|sell|hold) (?:rating|call)|also read|disclaimer|should (?:consider|avoid|invest|buy|sell|hold|stay)|advis\w+|recommend\w*|expected to (?:react|watch)|will be (?:watch\w+|looking|keen\w*|eyeing|focus\w*)|"
                  r"(?:watch|track|eye|await|assess|gauge|digest|monitor)(?:ing)? |\b(?:we|our|us)\b(?! )|remains to be seen|unanswered questions?|these updates|shield|\b(?:he|she|they) (?:also |further )?(?:said|added|believes?|noted)|(?:warned|believes|argued|argues|hopes) that|promises? to|overseas|foreign (?:portfolio )?investors?|institutional)\b|\?")
RESTS = re.compile(r"(?i)\b(?:assum(?:es?|ing)|provided(?: that)?|unless|only if|if|in case|depending on|excluding|excludes|before counting)\b")
MIGHT = re.compile(r"(?i)\b(?:could|would|may|might|will|can|assum\w+|excluding|excludes)\b")
SHARE = re.compile(r"(\d+(?:\.\d+)?)\s?(?:%|per cent\b|percent\b)")
NAMES = re.compile(r"\b[A-Z][A-Za-z&]{2,}\b")
LONG = 42
OWNS = re.compile(r"(?i)\b(?:stakes?|acqui\w+|takeover|majority|ownership|sharehold\w+|promoter|control)\b")
VOTES = re.compile(r"(?i)\bvot(?:ing|es?)\b")
HELD = re.compile(r"(?i)(?<!small-)(?<!mid-)(?<!large-)(?<!m-)(?<!small )(?<!mid )(?<!large )(?<!market )\b(?:cap(?:s|ped|ping)?|ceilings?|limit(?:s|ed)?|restrict(?:s|ed)?|not (?:allowed|permitted)|cannot|can['’]t|maximum)\b")
TO_WHOM = re.compile(r"(?i)\bvoting rights?\b|\b(?:stake|holding|ownership|own)\b")


def said(text):
    from share_words import split
    body = re.sub(r"(?m)^#.*$", "", str(text))
    got = [x.strip(" “”\"") for x in split(re.sub(r"([.!?])(?=[“\"][A-Z])", r"\1 ", body))]
    return [re.sub(r",? (?:(?:(?:which is |that is )?being (?:\w+ )?)?\w+ed )?(?:by|with|from|at) [A-Z]\.$", ".", x) for x in got]          # "… managed by J." is cut at an initial


def for_you(text, title=""):
    """the sentences that say what ordinary people may, can, must or get, the most telling first"""
    out = []
    for x in said(text):
        n = len(x.split())
        if not 6 <= n <= LONG or TALK.search(x):
            continue
        m = ACTS.search(x) or DONE_TO.search(x)
        if m:
            hard = bool(re.search(r"(?i)\b(?:can(?:not|['’]t)|must|no longer|not |need to|have to|refund|open offer|free to|allowed|eligible|entitled)\b", x))
            own = bool(re.search(r"(?i)\b(?:shareholders?|customers?|users?|depositors?|borrowers?|policyholders?|passengers?|taxpayers?)\b", m["who"]))
            out.append((-(2 * hard + own), n, x))
    return [x for *_, x in sorted(out)]


def hinges(text, rows):
    """what a percentage of a confirmed fact depends on, told elsewhere in the article: the same company, the same measure, and another figure or nothing but the condition → [(sentence, fact id)]"""
    import claims
    out = []
    for x in said(text):
        if not 6 <= len(x.split()) <= LONG or not RESTS.search(x) or not MIGHT.search(x) or TALK.search(x):
            continue
        for r in rows:
            t = str(r.get("text") or "")
            if r.get("status") != "OK" or not SHARE.search(t) or x[:60] in t or t[:60] in x:
                continue
            measure = lambda y: {w for w in ("stake", "holding", "share", "margin", "limit", "rate", "tax", "duty", "premium") if re.search(rf"(?i)\b{w}s?\b", y)}  # noqa: E731
            told = {m for m in SHARE.findall(x)} - {m for m in SHARE.findall(t)}
            if told and measure(x) & measure(t) and set(NAMES.findall(x)) & set(NAMES.findall(t)) and len(claims.stems(x) & claims.stems(t)) >= 2:
                out.append((x, r["id"]))
                break
    return out


def held(text, rows):
    """the standing rule that limits what an owner gets, where the news is a stake and no fact tells the rule: votes before holdings. A sentence that leans on the one before it ("The regulator …")
    brings that one along → [text]"""
    have = [str(r.get("text") or "") for r in rows if r.get("status") == "OK"]
    if not any(OWNS.search(t) and SHARE.search(t) for t in have[:2]):
        return []
    lines, out = said(text), []
    for i, x in enumerate(lines):
        m = HELD.search(x)
        if not m or not SHARE.search(x) or not TO_WHOM.search(x) or not 6 <= len(x.split()) <= LONG or TALK.search(x) or any(x[:60] in t for t in have):
            continue
        if not re.search(r"(?i)\b(?:rules?|regulat\w+|norms?|laws?|act|rbi|sebi|irdai|reserve bank|government|ceiling|voting rights)\b", x) or re.search(r"(?i)\b(?:propos\w+|plans?|may|could|seeks?|sought|draft)\b|[“”\"]", x):
            continue          # a rule in force, not one asked for
        if re.match(r"(?:The|This|That|It|They|These|Those)\b", x) and i and len(f"{lines[i - 1]} {x}".split()) <= 60:
            x = f"{lines[i - 1]} {x}"
        out.append((not VOTES.search(x), i, x))
    return [x for *_, x in sorted(out)]


def keep(rows, texts):
    """facts.json's rows with at most one more, the article's own sentence on the reader; and what a figure in use rests on, told at the end of that figure's own fact: a slide cites one fact, so
    a row of its own could never be printed beside the figure → rows"""
    ids = [int(re.sub(r"\D", "", str(r.get("id"))) or 0) for r in rows]
    have = [r for r in rows if r.get("status") == "OK"]

    def add(line, sid, **more):
        import fact_pack
        old = next((r for r in rows if r.get("text") and (r["text"][:60] in line or line[:60] in r["text"])), None)
        if old is None:
            ids.append(max(ids or [0]) + 1)
            old = {"id": f"F{ids[-1]:02d}", "who": ""}
            rows.append(old)
        if old.get("status") != "OK":
            old.update(text=line, figures=sorted("".join(x) for x in fact_pack.norm_figs(line)), verified_in=[sid], cited=[sid], sources=[sid], status="OK", reason="reader")
        old.update(more)
    for sid, t in texts.items():
        if got := hinges(t, have):
            import fact_pack
            line, r = got[0][0], next(r for r in rows if r["id"] == got[0][1])
            r.update(text=f"{r['text'].rstrip()} {line}", rests=line)
            r["figures"] = sorted({*(r.get("figures") or []), *("".join(x) for x in fact_pack.norm_figs(line))})
            break
    for sid, t in texts.items():
        if got := held(t, have):
            add(got[0], sid, held=True)
            break
    if not any(ACTS.search(str(r.get("text"))) or DONE_TO.search(str(r.get("text"))) for r in have):
        for sid, t in texts.items():
            if got := for_you(t):
                add(got[0], sid, you=True)
                break
    else:
        next(r for r in have if ACTS.search(str(r.get("text"))) or DONE_TO.search(str(r.get("text"))))["you"] = True
    return rows


def note(rows):
    """for the plan, three lines at most, and none where the article is silent"""
    you, rests = next((r for r in rows if r.get("you") and r.get("status") == "OK"), None), next((r for r in rows if r.get("rests") and r.get("status") == "OK"), None)
    out = ""
    if you:
        out += f"\n- What changes for the reader stands in {you['id']}. One slide, not the last, says it first and in everyday words: what they may do, get, pay or lose, or that nothing changes for them yet. Add nothing {you['id']} does not say."
    if rule := next((r for r in rows if r.get("held") and r.get("status") == "OK"), None):
        out += f"\n- {rule['id']} is the rule that limits what the new owner gets. Most readers don't know it: give it a slide of its own before any detail on seats or procedure, and say it as a rule for such companies, not as a term of this deal."
    if rests:
        out += f"\n- {rests['id']} ends with what its figure rests on (“{rests['rests'][:160]}”). The slide that cites it says so in one short sentence."
    return out


def missing(slides, pack):
    """{slide: line}, 0 for the whole post: what the article says of the reader and no slide tells, or a slide that prints a figure without what it rests on. Told to the writer and the review, never a stop"""
    import editorial_coordinator as E
    rows, out = list(pack.values() if isinstance(pack, dict) else pack), {}
    of = lambda s: s.get("cite") if isinstance(s.get("cite"), list) else [s.get("cite")]  # noqa: E731
    for r in rows:
        if r.get("status", "OK") != "OK":
            continue
        mine = [n for n, s in enumerate(slides, 1) if n > 1 and r["id"] in of(s)]
        if r.get("you") and not mine:
            out[0] = f"no slide says what changes for the reader: {r['id']} does (“{r['text'][:150]}”)"
        if r.get("held") and not mine:
            out.setdefault(0, f"no slide tells the rule that limits what the owner gets: {r['id']} does (“{r['text'][-150:]}”)")
        if r.get("rests") and mine:
            own = {m for m in SHARE.findall(r["rests"])} - {m for m in SHARE.findall(r["text"].replace(r["rests"], ""))}
            if not any(own & set(SHARE.findall(E.printed(slides[n - 1]))) or RESTS.search(E.printed(slides[n - 1])) for n in mine):
                out[mine[-1]] = f"its figure stands without what it rests on: “{r['rests'][:170]}”"
    return out


def main(paths):
    for p in paths:
        t = Path(p).read_text()
        print(p, *[f"\n  you: {x}" for x in for_you(t)[:2]], "")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
