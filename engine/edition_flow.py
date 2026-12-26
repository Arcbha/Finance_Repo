#!/usr/bin/env python3
"""engine/edition_flow.py — the midday, evening and post-market editions on the code controller (engine/produce.py), 2026-12-23.

Why: midday-2026-12-21 cost 835 DeepSeek requests (14.5M tokens; its facts, plan and copy stages alone 386) and
evening-2026-12-21's step after the cover pick 22.4M Sol tokens, because both still ran as agent loops. The controller's stages
(plan, creative, slides, layout, options, pick, art, render, loop, review, certify, done) do not care which edition they build.
Only the start differs, so only the start is here:

  market      post-market: today's open and close of Nifty 50, Sensex and Bank Nifty. A deep dive waits for nothing: the row only
              says which session its prices belong to.
  selection   a deep dive's subject is the menu's pick (news/deepdive/<date>/<edition>.json) or the editor's story link
  facts       post-market: the session's stories. A deep dive: the subject's own sources and the feed stories about it, ONE
              DeepSeek call; too thin → the menu's next candidate, once, and never in place of the editor's own pick
  slides, art, done   the shared commands, plus the few fields only these editions have

Off by default. studio/model-routing.json controller.editions lists the editions that run this way (add one at a time: "midday",
"evening", "postmarket"); controller.trial_slugs does it for one post. Pre-market never comes through here.

  python3 engine/edition_flow.py on <slug>          exit 0 when this post runs on the controller through this file
  python3 engine/edition_flow.py market|subject|facts|closes|tidy|shelf|built <slug>    the stages' own commands
"""
import json
import os
import re
import shutil
import sys
from dataclasses import replace
from datetime import date, datetime, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

DEEP = ("midday", "evening")
EDITIONS = DEEP + ("postmarket",)
PHASES = ("2_slide_build", "3_fact_pack", "4_cover_build", "7_blind_review", "article_figures")
MIN_FACTS = 5                 # a deep dive fills six slides from its own facts; a fact may carry two of them
RELATED = 5                   # feed stories about the subject read beside its own sources
KEY = "F91"                   # the post-market's index row in notes.md (F90 is the pre-market's GIFT Nifty)
INDICES = {"Nifty 50": "^NSEI", "Sensex": "^BSESN", "Bank Nifty": "^NSEBANK"}


def read(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


def write(p, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def folder(slug):
    return ROOT / "studio/carousels" / slug


def parse(slug):
    """(edition, day) of a midday, evening or post-market slug; "-2" is a second deep dive that day, "-v2" a redo"""
    m = re.fullmatch(r"(midday|evening|postmarket)-(\d{4}-\d{2}-\d{2})(?:-v?\d+)?", slug or "")
    return (m[1], date.fromisoformat(m[2])) if m else (None, None)


def deep(slug):
    return parse(slug)[0] in DEEP


def on(slug):
    edition = parse(slug)[0]
    if not edition:
        return False
    c = read(ROOT / "studio/model-routing.json").get("controller") or {}
    return edition in (c.get("editions") or []) or slug in (c.get("trial_slugs") or [])


# ---------------------------------------------------------------- the stages that differ

def stages(slug, base):
    """the controller's stages for this slug: `base` itself unless the edition needs another command"""
    edition, _ = parse(slug)
    if not edition:
        return base
    me = "engine/edition_flow.py"

    def then(st, *steps):
        first = " ".join(st.cmd) if st.cmd[0] != "sh" else st.cmd[2]
        return ("sh", "-c", " && ".join([first, *(f"python3 {me} {x} {{slug}}" for x in steps)]))
    out = []
    for st in base:
        if st.name == "market":
            st = replace(st, cmd=("python3", me, "market", "{slug}"))
        elif edition == "postmarket" and st.name == "facts":
            st = replace(st, cmd=("sh", "-c", f"python3 engine/trial_facts.py {{slug}} /dev/null --fresh && python3 {me} closes {{slug}}"))
        elif edition in DEEP and st.name == "selection":
            # no declared input: the menu file changes with every step of the post's life (chosen, building, built)
            st = replace(st, inputs=(), outputs=("subject.json",), cmd=("python3", me, "subject", "{slug}"))
        elif edition in DEEP and st.name == "facts":
            # an output too: this stage writes the ticker or the next candidate into it, which must not read as a changed input
            st = replace(st, inputs=("subject.json",), outputs=(*st.outputs, "subject.json"), cmd=("python3", me, "facts", "{slug}"))
        elif edition in DEEP and st.name == "slides":
            st = replace(st, cmd=then(st, "tidy"))
        elif edition in DEEP and st.name == "art":
            st = replace(st, cmd=then(st, "shelf"))
        elif edition in DEEP and st.name == "done":
            st = replace(st, cmd=("sh", "-c", f"python3 engine/jobs.py done {{slug}} --note controller && python3 {me} built {{slug}}"))
        out.append(st)
    return tuple(out)


# ---------------------------------------------------------------- market

def session(name, day, fetch=None):
    """one index's open and close of a finished session (Yahoo's daily chart), or ValueError saying what was missing"""
    import urllib.parse
    import market_gate
    import morning
    sym = INDICES[name]
    t0, t1 = (int(datetime.combine(d, time(0), market_gate.IST).timestamp()) for d in (day, day + timedelta(days=1)))
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym, safe='')}"
           f"?interval=1d&period1={t0}&period2={t1}")
    res = ((json.loads((fetch or morning.fetch)(url)).get("chart") or {}).get("result") or [None])[0] or {}
    if (res.get("meta") or {}).get("symbol") != sym:
        raise ValueError(f"{name}: no chart for {sym}")
    quote = ((res.get("indicators") or {}).get("quote") or [{}])[0]
    meta = res["meta"]
    at = datetime.fromtimestamp(meta.get("regularMarketTime") or 0, market_gate.IST)
    final = meta.get("regularMarketPrice") if at.date() == day and at.time() >= time(15, 30) else None    # the newest row's close can
    for t, o, c in zip(res.get("timestamp") or [], quote.get("open") or [], quote.get("close") or []):    # be null (market_gate.py)
        c = c or final
        if datetime.fromtimestamp(t, market_gate.IST).date() == day and o and c:
            return {"open": f"{o:.2f}", "value": f"{c:.2f}", "url": url}
    raise ValueError(f"{name}: no finished {day:%d %b} session yet")


def market(slug, now=None, fetch=None):
    """post-market: the gate as before, judged on the POST's day (a cover pick made after midnight continued a post whose session
    was long over, and the gate asked for the new day's close), then the three indices' open and close"""
    import market_gate
    edition, day = parse(slug)
    now = now or datetime.now(market_gate.IST)
    if edition in DEEP:
        import edition_clock
        folder(slug).mkdir(parents=True, exist_ok=True)
        c = edition_clock.context(slug, now)              # the edition's own hour, whenever the build runs (E-170)
        last = c["last_session"]
        market_gate.record(slug, {"kind": edition, "ok": True, "mode": "none", "model_calls": 0, "session": last,
                                  "market_open": c["market_state"] == "open", "closed_day": c["market_state"] == "holiday"})
        print(f"market data: a deep dive waits for none; last finished session {last}")
        return 0
    saved = read(folder(slug) / "session.json")
    gate = read(folder(slug) / "market-gate.json")
    if gate.get("ok") and gate.get("session") == day.isoformat() and set(saved) == set(INDICES):
        print(f"market data: {day} already read")
        return 0
    import edition_clock
    folder(slug).mkdir(parents=True, exist_ok=True)
    now = edition_clock.moment(slug, now)
    rc = market_gate.gate(edition, slug, now)
    if rc:
        return rc
    try:
        write(folder(slug) / "session.json", {n: session(n, day, fetch) for n in INDICES})
    except (OSError, ValueError, KeyError) as exc:
        print(f"market data: {exc}")
        return 1
    return 0


def moves(slug):
    """{index: {open, value, pct}} of the post's session"""
    from decimal import ROUND_HALF_UP, Decimal
    out = {}
    for name, r in read(folder(slug) / "session.json").items():
        o, v = Decimal(r["open"]), Decimal(r["value"])
        pct = ((v - o) * 100 / o).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
        out[name] = {"open": r["open"], "value": r["value"], "pct": f"{pct:+.2f}%" if pct else "0.00%"}
    return out


def level(x):
    return f"{float(x):,.2f}"


def closes_text(slug):
    day = parse(slug)[1]
    return "; ".join(f"{n} closed at {level(m['value'])}, {m['pct']} vs open of {level(m['open'])}"
                     for n, m in moves(slug).items()) + f" (on {day.day} {day:%b %Y})"


def closes(slug):
    """the three closes as one fact, in notes.md and facts.json: index levels come from market data, never from an article"""
    d = folder(slug)
    if not moves(slug):
        print("no session.json: the market stage has not read the indices")
        return 1
    text = closes_text(slug)
    pack = read(d / "facts.json")
    pack["facts"] = [f for f in pack.get("facts") or [] if f.get("id") != KEY] + [
        {"id": KEY, "text": text, "who": "Indian retail investors", "status": "OK", "reason": "market_data", "verified_in": ["session.json"]}]
    write(d / "facts.json", pack)
    notes = re.sub(rf"^\| {KEY} \|.*\n", "", (d / "notes.md").read_text(), flags=re.M)
    row = f"| {KEY} | {text} | Indian retail investors | exchange session data (Yahoo Finance) | — | OK |\n"
    rows = list(re.finditer(r"^\| F\d+ \|.*\n", notes, re.M))
    at = rows[-1].end() if rows else len(notes)
    (d / "notes.md").write_text(notes[:at] + row + notes[at:])
    print(f"{KEY}: {text}")
    return 0


def close_rows(slug, slides):
    """slide 2 of a post-market post: the three closes as rows, by code. `copy` is the row transcript the audit reads
    ("Reader clarity"); compose.py prints only `rows` on a rows slide"""
    got = moves(slug)
    if len(slides) < 3 or len(got) != len(INDICES):
        return False
    s = slides[1]
    for k in ("items", "bullets"):
        s.pop(k, None)
    s["block"], s["cite"] = "rows", KEY
    s["rows"] = [{"name": n, "value": level(m["value"]), "change": f"{m['pct']} vs open"} for n, m in got.items()]
    s["copy"] = [f"{r['name']} {r['value']} {r['change']}" for r in s["rows"]]
    s["labels"] = list(s["copy"])         # table rows, not sentences: "Plain English" failed all three on the first offline build
    s["lockedFields"] = ["block", "rows", "copy", "labels"]             # the slide words call leaves them alone (slide_build.merge)
    s["marketMoves"] = {n: {"cite": KEY, "open": m["open"], "value": m["value"]} for n, m in got.items()}
    import editorial_coordinator as ec
    s["fact"] = ec.fact_with_values(f"{KEY} | {closes_text(slug)}")
    return True


# ---------------------------------------------------------------- the deep dive's subject

def menu_path(slug):
    edition, day = parse(slug)
    return ROOT / "news/deepdive" / day.isoformat() / f"{edition}.json"


def repeats(cand, excluded):
    """the exclusion this candidate repeats (DEEPDIVE §3), or None. The menu was made before the post-market post."""
    import morning
    mine = morning.tokens(cand.get("subject", ""))
    for x in excluded:
        same = mine & morning.tokens(x["subject"])
        if len(same) >= 2 and len(same) >= 0.6 * len(mine):
            return x
    return None


def candidates(slug, note=""):
    """(the subjects to try, best first; True when the first one is the editor's own choice)"""
    import menu_one
    edition, day = parse(slug)
    link = re.search(r"Editor's story link:\s*(https?://\S+)", note or "")
    if link:
        return [{"id": "editor-link", "sources": [{"url": link[1].rstrip(".,)")}]}], True
    menu = read(menu_path(slug))
    if menu.get("status") == "skipped":
        raise ValueError("the editor skipped this edition")
    cands = menu.get("candidates") or []
    if not cands:
        raise ValueError(f"no menu at {menu_path(slug).relative_to(ROOT)}: run the menu first")
    by_id = {c.get("id"): c for c in cands}
    if menu.get("chosen") in by_id and menu.get("by") != "scheduler":
        first = by_id[menu["chosen"]]
        return [first], True
    first = by_id.get(menu.get("chosen")) or by_id.get(menu.get("top")) or cands[0]
    order = [first] + [c for c in cands if c is not first]
    excluded = menu_one.exclusions(day, edition)
    big = re.compile(r"\b(?:big enough|big story|covered as|beyond the roundup)\b", re.I)      # DEEPDIVE §3's exception, in the menu's words
    fresh = [c for c in order if not repeats(c, excluded) or big.search(str(c.get("not_a_repeat", "")))]
    if not fresh:
        raise ValueError("every menu candidate repeats a story already posted")
    return fresh, False


def mark(slug, state):
    """the menu's state in RM Inbox; a test build never touches it"""
    menu = read(menu_path(slug))
    if menu and os.environ.get("RM_CONTROLLER_TEST") != "1":
        write(menu_path(slug), {**menu, **state})


def adopt(slug, cand, reserve, editor, note=""):
    """this candidate is the post's subject: subject.json, the inbox story and the menu's status"""
    edition, day = parse(slug)
    gate = read(folder(slug) / "market-gate.json")
    urls = [s.get("url") for s in cand.get("sources") or [] if s.get("url")] or [u for u in [cand.get("source_url")] if u]
    lens = str(cand.get("lens") or "").lower()
    sub = {"slug": slug, "id": cand.get("id"), "editor": editor, "lens": lens if lens in ("stock", "sector", "macro") else "",
           "subject": cand.get("subject", ""), "title": cand.get("title", ""), "angle": cand.get("angle", ""),
           "why_today": cand.get("why_today", ""), "figures": cand.get("figures") or [], "urls": urls, "note": note,
           "ticker": cand.get("ticker") or "", "reserve": reserve,
           "session": {k: gate.get(k) for k in ("session", "market_open", "closed_day")}}
    write(folder(slug) / "subject.json", sub)
    inbox = ROOT / "news/inbox" / slug / "meta.json"
    write(inbox, {**read(inbox), "kind": "carousel", "url": urls[0] if urls else "",
                  "story": f"{edition.capitalize()} deep dive, {day}: {sub['subject']} — {sub['angle']}".rstrip(" —"), "notes": note})
    mark(slug, {"status": "building", "chosen": cand.get("id")})
    return sub


def subject(slug):
    import menu_one
    note = str(menu_one.request().get("note") or "")
    if re.match(r"Cover option \w\b", note):          # the cover pick's own request carries no brief
        note = ""
    try:
        cands, editor = candidates(slug, note)
    except ValueError as exc:
        print(f"no subject: {exc}")
        return 1
    menu_note = read(menu_path(slug)).get("note") if editor else ""
    sub = adopt(slug, cands[0], [] if editor else cands[1:], editor, "\n".join(x for x in (menu_note, note) if x))
    print(f"subject: {sub['subject'] or sub['urls'][0]} ({'the editor' if editor else 'the menu'})")
    return 0


# ---------------------------------------------------------------- the deep dive's facts

# words any market story shares: "IPO" and "March" brought a lab-grown-diamond maker into the lock-in post (paid test of 2026-12-23, E-175)
EVERY = set("""ipo ipos sebi share shares stock stocks market markets investor investors crore lakh billion million open opens india indian
company companies price prices today week month year january february march april june july august september october november
december file files filed filing papers draft drhp prospectus manufacturer maker issue offer approval receives launch launches""".split())

# words that tie a sentence together say nothing of its subject: "while" and "loss" brought a US biotech's fall and two stock tips into the
# facts call of a car-parts maker (free rehearsal of 2026-12-24, E-220)
FILLER = set("""while when after before about over under than then that this these those there their where which what with without from into
until since still just more most much many some every other another again also amid only first last next today day days time times one two
three four five six seven eight nine ten hundred thousand says said sees seen here why how""".split())


def related(sub, day, have):
    """feed stories about the same subject, by the rule second_source.related uses: two shared words, one of them long"""
    import morning
    # the subject's name and its title, not the sentence a menu writes after them: "shares" and "IPO" from that sentence matched
    # five unrelated IPO stories for the lock-in post of 2026-12-21
    mine = morning.tokens(re.split(r"\s*(?::|—|–|\()", sub["subject"])[0] + " " + sub["title"])
    scored = []
    for name in ("post-candidates.json", "candidates.json"):
        for c in read(morning.OUT / day.isoformat() / name).get("candidates") or []:
            same = (mine & morning.tokens(c.get("headline", "") + " " + c.get("summary", ""))) - FILLER
            if len(same) >= 2 and any(len(t) >= 5 for t in same - EVERY):
                scored.append((len(same), c.get("links") or []))
    urls = [u for _, links in sorted(scored, key=lambda x: -x[0]) for u in links if u not in have]
    return list(dict.fromkeys(urls))[:RELATED]


def ticker_in(texts):
    """the NSE symbol as a source prints it ("NSE: BELRISE"); a symbol is never guessed"""
    for t in texts:
        m = re.search(r"\bNSE\s*:\s*([A-Z][A-Z0-9&-]{1,19})\b", t or "")
        if m:
            return m[1]
    return ""


def ticker_for(name, fetch=None):
    """Yahoo's symbol search: the NSE listing whose name starts like ours, else nothing"""
    import urllib.parse
    import morning
    words = re.findall(r"[a-z0-9&]+", re.sub(r"\(.*?\)", " ", name).lower())[:2]
    if not words:
        return ""
    url = "https://query1.finance.yahoo.com/v1/finance/search?quotesCount=8&newsCount=0&q=" + urllib.parse.quote(" ".join(words))
    try:
        quotes = json.loads((fetch or morning.fetch)(url)).get("quotes") or []
    except (OSError, ValueError):
        return ""
    for q in quotes:
        listed = re.findall(r"[a-z0-9&]+", str(q.get("longname") or q.get("shortname") or "").lower())
        if str(q.get("symbol", "")).endswith(".NS") and listed[:len(words)] == words:
            return q["symbol"][:-3]
    return ""


def brief(sub):
    s = sub["session"]
    when = ("The market is open now: a price from today is an intraday price, never a close." if s.get("market_open") else
            f"The last finished session is {s.get('session')}." + (" Today is a closed day: never call it today's move." if s.get("closed_day") else ""))
    return (f"This post explains ONE subject: {sub['subject'] or 'the story of the first source'}. {sub['angle']} Every fact is about that "
            "subject or explains it: what happened, how it works, its history, its peers, what it does to profits, what comes next with "
            f"its date. {when}" + (f" Look first for: {'; '.join(map(str, sub['figures'][:3]))}." if sub["figures"] else "") +
            (f" The editor's note: {sub['note']}" if sub["note"] else ""))


def thin(slug, sub):
    """what keeps this subject off the page, found before the planner or the cover is paid for; "" when it can be built"""
    import fact_pack
    import trial_facts
    day = parse(slug)[1]
    d = folder(slug)
    if not sub["subject"]:                             # the editor's link: the article names the subject
        import edition_clock
        try:
            late = edition_clock.editors_link(slug, sub["urls"][0], fact_pack.read_once(d, sub["urls"][0])[0].get("published"))
        except Exception as exc:                       # noqa: BLE001 — a page that cannot be read: sources() says so below
            late = str(exc)[:200]
        fact_pack.sources(slug, sub["urls"], fresh=True)
        first = next((r for r in read(d / "sources.json") or [] if r.get("ok")), {})
        sub["subject"] = first.get("headline") or ""
        if not sub["subject"]:
            return "the editor's link could not be used" + (f": {late}" if late else "")
    urls = sub["urls"] + related(sub, day, sub["urls"])
    note = trial_facts.run(slug, fresh=True, urls=urls, brief=brief(sub), need=MIN_FACTS)
    if not note.startswith("FACTS DONE"):
        return note
    if sub["lens"] == "stock" and not sub["ticker"]:
        texts = [sub["subject"], *(p.read_text() for p in sorted((d / "sources").glob("S*.md")))]
        sub["ticker"] = ticker_in(texts[:1]) or ticker_for(sub["subject"]) or ticker_in(texts[1:])
        if not sub["ticker"]:
            return "a stock post shows its NSE symbol on the cover, and no source prints it"
    write(d / "subject.json", sub)
    return ""


def facts(slug):
    sub = read(folder(slug) / "subject.json")
    why = thin(slug, sub)
    if why and sub["reserve"]:
        nxt = sub["reserve"][0]
        print(f"{sub['subject']}: {why}\nnext on the menu: {nxt.get('subject')}")
        shutil.rmtree(folder(slug) / "sources", ignore_errors=True)       # the next subject is never told with this one's articles
        (folder(slug) / "sources.json").unlink(missing_ok=True)
        (folder(slug) / "notes.md").unlink(missing_ok=True)
        sub = adopt(slug, nxt, [], False, sub["note"])
        why = thin(slug, sub)
    print(why or f"facts ready: {sub['subject']}")
    return 3 if why else 0


# ---------------------------------------------------------------- after the shared stages

def tidy(slug):
    """after the slide words: an outline label ("The twist") never reaches a deep dive (gate "No scaffold labels")"""
    import edition_plan
    cj = folder(slug) / "carousel.json"
    spec = read(cj)
    for s in spec["slides"]:
        if edition_plan.scaffold(s.get("kicker")):
            s.pop("kicker")
    write(cj, spec)
    return 0


def shelf(slug):
    """what the chosen cover did with the editor's artwork, on the carousel where the audit reads it ("Artwork shelf")"""
    cj = folder(slug) / "carousel.json"
    spec = read(cj)
    cover = read(ROOT / "studio/posters" / (spec["slides"][0].get("poster") or f"{slug}-cover") / "poster.json")
    art = (cover.get("coverTest") or {}).get("artwork") or {}
    names = sorted((p.name for p in (ROOT / "bookmarks").glob("*") if p.name in str(art.get("chose") or "")), key=len)
    if art.get("why"):
        spec["artShelf"] = {"bookmark": names[-1] if names else "none", "why": art["why"]}
        write(cj, spec)
    return 0


def built(slug):
    mark(slug, {"status": "built", "slug": slug})
    return 0


def main(argv):
    cmds = {"market": market, "subject": subject, "facts": facts, "closes": closes, "tidy": tidy, "shelf": shelf, "built": built,
            "on": lambda s: 0 if on(s) else 1}
    if len(argv) != 3 or argv[1] not in cmds or not (parse(argv[2])[0] or argv[1] == "on"):
        print(__doc__)
        return 2
    return cmds[argv[1]](argv[2])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
