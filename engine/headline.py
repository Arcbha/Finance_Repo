#!/usr/bin/env python3
"""engine/headline.py: of the plan's own cover headlines, which one tells the most (switch 38_deal_words; E-713).

OFF BY DEFAULT with its switch. No model is called here and no line is written here. "PhonePe and Google Pay get one more year" passed every check on 1 January 2027: names, an event, eight
words. It never says what the year is for, and the thing that makes somebody swipe, that each app is above the limit, waited on slide 2. The planner wrote one headline, so nothing could be
chosen. Now it gives three different ones in the answer it gives anyway, and code takes the one that is right first and tells most:

  right     every check the plan's own headline passes (validate), and nothing share_words or deal_words holds
  whole     time, money or a right is told with what it is for
  plain     a sentence with somebody doing something: no label, no teaser, no question without an answer, nothing louder than its facts

The plan's own pick stays unless it has one of these faults and another has fewer. Among those, the one that holds the plan's own surprise goes first. There is no score for taste: a first version
had one, and it agreed with two of the editor's ten saved choices between two headlines (studio/budget/bench/role-review), so it was thrown out.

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
- "headlines": three cover headlines you would be glad to run, different in what they tell, each at most 9 words and right by itself. Before writing them, ask what in these facts a reader would not
  expect, and what somebody would say first to a friend. Say what happened together with what it is about: never more time, more money or a new right without what it is for. If two confirmed
  facts pull apart, one of the three holds both. Plain sentences: no label, no colon, no teaser, nothing the second line has to rescue. Slide 1's heading is the one of them you would pick.
"""
GIVEN = re.compile(r"(?i)\b(?:get|gets|got|win|wins|won|receive[sd]?|seeks?|sought|secures?|secured|given|granted)\b(?: [\w’'-]+){0,4}? (?:time|years?|months?|days?|relief|reprieve|approval|nod|permission|chance|extension|money|funds|funding)\b")
FOR = re.compile(r"(?i)\b(?:to (?!\d)[a-z]{3,}|for (?!(?:now|a|an|the|one|two|three) (?:day|week|month|year))[a-zA-Z’'₹\d-]+|over|under|from|at|on)\b")
LABEL = re.compile(r"^[^.?!]{2,40}:|(?<!\d)[–—]|[–—](?!\d)")
EMPTY = re.compile(r"(?i)\b(?:in focus|what you need to know|explained|here'?s (?:what|why|how)|all you need|ahead|updates?|moves?|matters?|story|journey|landscape|sees? action|looks (?:at|beyond|to)|gets? fresh)\b")
STIR = re.compile(r"(?i)\b(?:shock\w*|stun\w*|slam\w*|crush\w*|explod\w*|insane|massive|huge|bloodbath|carnage|mayhem|panic|secret\w*|nobody tells|you won'?t believe|shocking)\b")


def on(slug):
    import deal_words
    return deal_words.on(slug)


def faults(head):
    """what a reader misses in it, whatever it is about → [line]"""
    x = " ".join(str(head).replace("*", "").split())
    out = []
    if (m := GIVEN.search(x)) and not FOR.search(x[m.end():]):
        out.append("says that something is given and not what for")
    if LABEL.search(x):
        out.append("a label, not a sentence")
    if x.endswith("?") and not re.search(r"\d", x):
        out.append("asks and holds nothing to go on")
    if EMPTY.search(x):
        out.append("an empty phrase where the news should be")
    if STIR.search(x):
        out.append("louder than its facts")
    return out


def pick(heads, right, surprise=""):
    """heads: the plan's own first → the one to run. Only one that `right` has nothing against, and only when the plan's own has a fault this one has not"""
    own, far = heads[0], claims.stems(surprise)
    if not faults(own):
        return own
    rest = sorted((h for h in heads[1:] if len(faults(h)) < len(faults(own))), key=lambda h: (len(faults(h)), -len(claims.stems(h) & far)))
    return next((h for h in rest if right(h)), own)


def choose(slug, plan, pack, wrong):
    """the plan with its strongest right headline → (plan, note). `wrong(plan)`: the plan's problems, as its own checks read it"""
    heads = [" ".join(str(h).split()) for h in plan.get("headlines") or [] if isinstance(h, str) and 3 <= len(h.split()) <= 9]
    first = next((s for s in plan.get("slides") or [] if isinstance(s, dict) and s.get("n") == 1), None)
    if not on(slug) or not heads or not first or not first.get("heading"):
        return plan, ""
    import deal_words
    before, tried = set(map(str, wrong(plan) or [])), {}

    def put(h):
        p = json.loads(json.dumps(plan))
        s = next(s for s in p["slides"] if s.get("n") == 1)
        old, s["heading"] = s["heading"], h
        hook = str((p.get("structure") or {}).get("HOOK") or "")
        if isinstance(p.get("structure"), dict) and (old.rstrip(".?!") in hook or hook.rstrip(".?!") in old):
            p["structure"]["HOOK"] = h
        return p

    def said(h):
        return deal_words.stops(slug, {"slides": [{"type": "cover", "title": h, "sub": first.get("dek"), "cite": first.get("cite")}]}, pack)
    was = set(said(first["heading"]))

    def right(h):
        p = put(h)
        if set(map(str, wrong(p) or [])) - before or set(said(h)) - was:
            return False
        tried[h] = p
        return True
    own = " ".join(str(first["heading"]).split())
    surprise = " ".join(str((plan.get(k) or {}).get("line") or "") for k in ("surprise", "insight") if isinstance(plan.get(k), dict))
    best = pick([own, *[h for h in heads if h != own]], right, surprise)
    return (tried[best], f"the cover's headline: “{best}” in place of “{own}”, which {'; '.join(faults(own))}") if best != own else (plan, "")


def cover(slug, opt):
    """a cover option whose own headline has such a fault takes the plan's, where that has none and fits the option's lines as they are measured → note"""
    at = ROOT / "studio/carousels" / slug / "carousel.json"
    claim = opt.get("claim")
    if not on(slug) or not at.is_file() or not isinstance(claim, dict) or not isinstance(claim.get("lines"), list):
        return ""
    first = (json.loads(at.read_text()).get("slides") or [{}])[0]
    old, new = " ".join(map(str, claim["lines"])), str(first.get("title") or first.get("heading") or "")
    if not new or not faults(old) or faults(new):
        return ""
    wide, rows = max(len(str(x).replace("*", "")) for x in claim["lines"]), [""]
    for w in new.split():
        rows = rows[:-1] + [f"{rows[-1]} {w}".strip()] if len(f"{rows[-1]} {w}".strip()) <= wide else rows + [w]
    if len(rows) > len(claim["lines"]) or max(map(len, rows)) > wide:
        return f"{opt.get('id')}: its headline {'; '.join(faults(old))}, and the plan's does not fit its lines"
    claim["lines"] = rows
    return f"{opt.get('id')}: its headline {'; '.join(faults(old))}: the plan's own stands there: {new}"


def main(slugs):
    import slide_build
    for slug in slugs:
        spec = slide_build.load(slug)
        head = spec["slides"][0].get("title") or spec["slides"][0].get("heading") or ""
        print(f"{slug}: {head}: {'; '.join(faults(head)) or 'PASS'}")


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
