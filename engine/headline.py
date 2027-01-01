#!/usr/bin/env python3
"""engine/headline.py: of the plan's own cover headlines, which one tells the most (switch 38_deal_words; E-713).

OFF BY DEFAULT with its switch. No model is called here and no line is written here. "PhonePe and Google Pay get one more year" passed every check on 1 January 2027: names, an event, eight
words. It never says what the year is for, and the thing that makes somebody swipe, that each app is above the limit, waited on slide 2. The planner wrote one headline, so nothing could be
chosen. Now it gives three different ones in the answer it gives anyway, and code takes the one that is right first and tells most:

  right     every check the plan's own headline passes (validate), and nothing share_words or deal_words holds
  whole     time, money or a right is told with what it is for
  plain     a sentence with somebody doing something: no label, no teaser, no question without an answer, nothing louder than its facts

The choice between right ones is editorial, so the planner makes it, in the same answer: each option comes with the line that stands under it and a rank (the most particular consequence, the clearest,
the one that matters to this reader). A safe first headline no longer wins because it came first (Codex, 1 January). Code only refuses: it takes the best-ranked pair that has no fault and passes every
check as a pair, and keeps the plan's own headline where none does. There is no score for taste in code: a first version had one, and it agreed with two of the editor's ten saved choices between two
headlines (studio/budget/bench/role-review), so it was thrown out.

  python3 engine/headline.py <slug> [...]     the saved cover headline and its faults
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import claims  # noqa: E402

ASK = """
Give the reader a reason to care before naming the administrative action. Contrast a measured surprise with its consequence. Write one alternative that explains who can do what now. Keep the qualifier and period with the number. For a conditional stake prefer a plain majority headline when the assumption cannot fit. The last line should name one unresolved decision and who makes it. Do not repeat a deadline or promise an answer the source lacks.

- "headlines": three covers you would be glad to run, different in what they tell: [{"rank": 1, "heading": "at most 9 words", "dek": "the line under it, at most 20 words", "why": "what this reader learns
  first, in at most 15 words"}]. Before writing them, ask what in these facts a reader would not expect, and what somebody would say first to a friend. Say what happened together with what it is
  about: never more time, more money or a new right without what it is for, in the headline or the line under it. If two confirmed facts pull apart, one of the three holds both. Plain sentences:
  no label, no colon, no teaser. The line under it adds something and never says the headline again.
  Rank them yourself, read as a pair on a phone: 1 is the one with the most particular consequence for this reader, told most clearly. Safe and general is never rank 1 when a right one says more; neither
  is a line that is sharper than its facts. No trade term and no name a reader has to look up, and never two figures of different days set against each other. Slide 1 carries your rank 1.
"""
GIVEN = re.compile(r"(?i)\b(?:get|gets|got|win|wins|won|receive[sd]?|seeks?|sought|secures?|secured|given|granted)\b(?: [\w’'-]+){0,4}? (?:time|years?|months?|days?|relief|reprieve|approval|nod|permission|chance|extension|money|funds|funding)\b")
FOR = re.compile(r"(?i)\b(?:to (?!\d)[a-z]{3,}|for (?!(?:now|a|an|the|one|two|three) (?:day|week|month|year))[a-zA-Z’'₹\d-]+|over|under|from|at|on)\b")
LABEL = re.compile(r"^[^.?!]{2,40}:|(?<!\d)[–—]|[–—](?!\d)")
EMPTY = re.compile(r"(?i)\b(?:in focus|what you need to know|explained|here'?s (?:what|why|how)|all you need|ahead(?! of)|updates?|moves?(?! (?:to|towards?|into|its|his|her|their)\b)|matters?|story|journey|landscape|sees? action|looks (?:at|beyond|to)|gets? fresh)\b")
STIR = re.compile(r"(?i)\b(?:shock\w*|stun\w*|slam\w*|crush\w*|explod\w*|insane|massive|huge|bloodbath|carnage|mayhem|panic|secret\w*|nobody tells|you won'?t believe|shocking)\b")


def on(slug):
    import deal_words
    return deal_words.on(slug)


DEAL_PRICE = re.compile(r"(?i)\b(?:below|under|above|over|near|close to|short of)\b(?: [\w’'₹.,-]+){0,4}? (?:deal|transaction|takeover|acquisition|purchase|open offer|stake sale) price\b")
EACH = re.compile(r"₹\s?(\d+(?:,\d{2,3})*(?:\.\d+)?)(?!\d| ?(?:crore|lakh|cr\b|billion|million|trillion|thousand))")
SMALL = 5                    # per cent of the price offered
BID = re.compile(r"(?i)\b(?:deal|offer\w*|transaction|takeover|acquisition|buyer|acquirer|(?:would|will|to|plans to|agreed to) (?:buy|pay|sell|purchase)|buys?|pays?|proposed|proposal)\b")
TRADE = re.compile(r"(?i)\b(?:stock|closed?|closes|closing|ended|ends|traded?|trades|rose|fell|gained|lost|slipped|settled|market price|last price|share price)\b")


def slight(head, under):
    """"closes below deal price" where the two prices are 1.8% apart: three fresh readers of the Yes Bank cover gave it 4, 4 and 5 of 10, "39 paise doesn't feel like news", and asked
    who buys the bank. A price of an issue, a record or a round mark is left alone: that it is crossed is the news, however narrowly → the gap in per cent, or 0 (E-727)"""
    if not DEAL_PRICE.search(head):
        return 0
    offer, market = set(), set()
    for x in re.split(r"[.;]\s+|, |\b(?:and|but|while|against|versus|than|under|below|above|over)\b", f"{head}. {under}"):
        figs = {float(m[1].replace(",", "")) for m in EACH.finditer(x)}
        if figs:                                           # whose price it is, from its own clause; one that belongs to both or to neither is no price of this gap
            bids, trades = BID.search(x), TRADE.search(x)
            (offer if bids and not trades else market if trades and not bids else set()).update(figs)
    if len(offer) != 1 or len(market) != 1:
        return 0
    bid, last = offer.pop(), market.pop()
    gap = 100 * abs(last - bid) / bid if bid else 0         # of the price offered: 105 against 100 is 5%, whichever stands first
    return gap if 0 < gap < SMALL else 0


def faults(head, dek=""):
    """what a reader misses in it, whatever it is about; dek: the line that stands under it, read with it → [line]"""
    x, under = (" ".join(str(t or "").replace("*", "").split()) for t in (head, dek))
    out = []
    if (m := GIVEN.search(x)) and not FOR.search(x[m.end():]) and not re.search(r"(?i)\bto (?!\d)(?:meet|comply|pay|repay|cut|bring|sell|raise|file|finish|complete|build|buy|reach|get|keep|settle|answer|shrink|fund)\b", under):
        out.append("says that something is given and not what for")
    if LABEL.search(x):
        out.append("a label, not a sentence")
    if x.endswith("?") and not re.search(r"\d", x):
        out.append("asks and holds nothing to go on")
    if EMPTY.search(x):
        out.append("an empty phrase where the news should be")
    if STIR.search(x):
        out.append("louder than its facts")
    if gap := slight(x, under):
        out.append(f"rests on a gap of {gap:.1f}%: lead with what the deal changes, and keep the two prices inside")
    told, more = claims.stems(x), claims.stems(under)
    if more and len(more - told) < 2:
        out.append("the line under it says the headline again")
    return out


def options(plan):
    """the plan's own covers, best first → [{"heading", "dek", "rank"}]. Plain lines (an older answer) have no rank and no line of their own"""
    out = []
    for i, h in enumerate(plan.get("headlines") or []):
        h = {"heading": h} if isinstance(h, str) else h
        if not isinstance(h, dict):
            continue
        line = lambda k, h=h: " ".join(str(h.get(k) or "").split())  # noqa: E731
        if 3 <= len(line("heading").split()) <= 9:
            r = h.get("rank")
            out.append({"heading": line("heading"), "dek": line("dek"), "rank": r if isinstance(r, int) and not isinstance(r, bool) else None, "at": i})
    return sorted(out, key=lambda o: (o["rank"] is None, o["rank"] or 0, o["at"]))


def pick(own, opts, right, surprise=""):
    """own and opts: {"heading", "dek"}. The best-ranked pair without a fault that `right` has nothing against; without a rank only a faulty own gives way, first to the one that holds the plan's surprise"""
    bad, far = faults(own["heading"], own["dek"]), claims.stems(surprise)
    ranked = [o for o in opts if o.get("rank") is not None]
    if ranked:
        from reader_art import stronger
        ranked = stronger(own, ranked, surprise)
        mine = next((o["rank"] for o in ranked if o["heading"] == own["heading"]), None)
        for o in ranked:
            if not bad and mine is None and o["rank"] > 2:          # a sound headline the plan did not rank gives way to its first two only: the third of Siemens' left the day's news out
                break
            if o["heading"] == own["heading"] and (not o["dek"] or o["dek"] == own["dek"]):
                if not bad:
                    return own
            elif not faults(o["heading"], o["dek"] or own["dek"]) and right(o):
                return o
        return own
    if not bad:
        return own
    rest = sorted((o for o in opts if len(faults(o["heading"], own["dek"])) < len(bad)), key=lambda o: (len(faults(o["heading"], own["dek"])), -len(claims.stems(o["heading"]) & far)))
    return next((o for o in rest if right(o)), own)


def choose(slug, plan, pack, wrong):
    """the plan with its strongest right cover, headline and line together → (plan, note). `wrong(plan)`: the plan's problems, as its own checks read it"""
    opts = options(plan)
    first = next((s for s in plan.get("slides") or [] if isinstance(s, dict) and s.get("n") == 1), None)
    if not on(slug) or not opts or not first or not first.get("heading"):
        return plan, ""
    import deal_words
    before, tried = set(map(str, wrong(plan) or [])), {}

    def put(o):
        p = json.loads(json.dumps(plan))
        s = next(s for s in p["slides"] if s.get("n") == 1)
        old, s["heading"] = s["heading"], o["heading"]
        if o["dek"]:
            s["dek"] = o["dek"]
        hook = str((p.get("structure") or {}).get("HOOK") or "")
        if isinstance(p.get("structure"), dict) and (old.rstrip(".?!") in hook or hook.rstrip(".?!") in old):
            p["structure"]["HOOK"] = o["heading"]
        return p

    def said(h, dek):
        return deal_words.stops(slug, {"slides": [{"type": "cover", "title": h, "sub": dek, "cite": first.get("cite")}]}, pack)
    own = {"heading": " ".join(str(first["heading"]).split()), "dek": " ".join(str(first.get("dek") or "").split())}
    was = set(said(first["heading"], first.get("dek")))
    import clear_copy
    gloss = clear_copy.terms()
    hard = lambda h, dek: {t for t, plain in gloss.items() if (re.search(rf"\b{re.escape(t)}\b", f"{h}. {dek}") if t.isupper() else clear_copy.uses(t, f"{h}. {dek}")) and not clear_copy.explained(t, plain, f"{h}. {dek}")}  # noqa: E731
    known = hard(own["heading"], own["dek"])

    def right(o):
        p = put(o)
        if hard(o["heading"], o["dek"] or own["dek"]) - known or set(map(str, wrong(p) or [])) - before or set(said(o["heading"], o["dek"] or first.get("dek"))) - was:
            return False
        tried[o["heading"], o["dek"]] = p
        return True
    surprise = " ".join(str((plan.get(k) or {}).get("line") or "") for k in ("surprise", "insight") if isinstance(plan.get(k), dict))
    best = pick(own, opts, right, surprise)
    if best is own:
        return plan, ""
    why = "; ".join(faults(own["heading"], own["dek"])) or "it ranks below it in the plan's own order"
    return tried[best["heading"], best["dek"]], f"the cover's headline: “{best['heading']}” in place of “{own['heading']}”: {why}"


def cover(slug, opt):
    """a cover option whose own headline has such a fault takes the plan's, where that has none and fits the option's lines as they are measured → note"""
    at = ROOT / "studio/carousels" / slug / "carousel.json"
    claim = opt.get("claim")
    if not on(slug) or not at.is_file() or not isinstance(claim, dict) or not isinstance(claim.get("lines"), list):
        return ""
    first = (json.loads(at.read_text()).get("slides") or [{}])[0]
    old, new = " ".join(map(str, claim["lines"])), str(first.get("title") or first.get("heading") or "")
    line = " ".join(map(str, (opt.get("dek") or {}).get("lines") or [])) if isinstance(opt.get("dek"), dict) else ""
    if not new or not faults(old, line) or faults(new, line):          # read with the line that will stand under it on this cover, not with the plan's
        return ""
    wide, rows = max(len(str(x).replace("*", "")) for x in claim["lines"]), [""]
    for w in new.split():
        rows = rows[:-1] + [f"{rows[-1]} {w}".strip()] if len(f"{rows[-1]} {w}".strip()) <= wide else rows + [w]
    if len(rows) > len(claim["lines"]) or max(map(len, rows)) > wide:
        return f"{opt.get('id')}: its headline {'; '.join(faults(old, line))}, and the plan's does not fit its lines"
    claim["lines"] = rows
    return f"{opt.get('id')}: its headline {'; '.join(faults(old, line))}: the plan's own stands there: {new}"


def main(slugs):
    import slide_build
    for slug in slugs:
        spec = slide_build.load(slug)
        head = spec["slides"][0].get("title") or spec["slides"][0].get("heading") or ""
        print(f"{slug}: {head}: {'; '.join(faults(head)) or 'PASS'}")


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
