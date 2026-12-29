#!/usr/bin/env python3
"""engine/totals_check.py — do the parts of a total add up, and was one of them dropped?

OFF BY DEFAULT: nothing in the engine calls this file, and it never blocks. It reports; a person or the planner decides.

    python3 engine/totals_check.py <slug>      from studio/carousels/<slug>/facts.json
    python3 engine/totals_check.py --all       every saved post

It reads facts of one form: something rose or fell BY an amount TO a level (evening-2026-12-27-v2: reserves fell by $1.17 billion to
$700.87 billion). Figures are compared only when the facts say they belong together, all four of these:
  owner     the total names a company or country and every part names the same one, and no part is another's
  measure   a part is said to be part of that measure ("the largest share of India's forex reserves"), or it is a named slice of a total,
            overall or consolidated measure of the same name ("retail revenue" of "total revenue"; never net of gross)
  currency  the same for every move and level
  period    the same, and written in every fact
What fails any of them is left alone, however well its numbers add up (Codex, 2026-12-28). Three answers:
  adds up             the parts give the total, for the levels and for the moves
  a part was dropped  they do so only with a fact the engine marked DROPPED or HOLD: a slide that lists the parts would not add up
  moves differ        the levels add up and the moves don't: one figure is wrong
Silence means "nothing to say", never "checked and right".
"""
import json, re, sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNIT = {"million": 1e6, "mn": 1e6, "billion": 1e9, "bn": 1e9, "trillion": 1e12, "crore": 1e7, "cr": 1e7, "lakh crore": 1e12, "lakh": 1e5}
MONEY = r"(₹|rs\.?|\$|usd|inr|€)\s?([\d,]+(?:\.\d+)?)\s?(lakh crore|million|billion|trillion|crore|lakh|mn|bn|cr)\b"
MOVE = re.compile(rf"\b(rose|risen|increased|gained|grew|climbed|jumped|up|fell|fallen|declined|decreased|dropped|slipped|down)\b[^.;$₹€]{{0,25}}?\bby {MONEY}"
                  rf"[^.;$₹€]{{0,12}}?\bto {MONEY}", re.I)
DOWN = {"fell", "fallen", "declined", "decreased", "dropped", "slipped", "down"}
MOST = 9                        # facts of one currency compared; more would take long and match by luck


def amount(num, unit):
    """value and how far rounding may have moved it"""
    num = num.replace(",", "")
    places = len(num.partition(".")[2])
    return float(num) * UNIT[unit.lower()], .5 * 10 ** -places * UNIT[unit.lower()]


MONTH = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
PERIOD = re.compile(rf"\b(?:(week|fortnight|month|quarter|half|year)\s+(?:to|ended|ending)\s+(?:on\s+)?)?((?:\d{{1,2}}\s+)?{MONTH}\b(?:\s+\d{{1,2}}(?!\d),?)?(?:\s+quarter)?(?:\s+(?:of\s+)?\d{{4}})?"
                    r"|q[1-4]\s*(?:fy)?\s*\d{2,4}|fy\s*\d{2,4}(?:-\d{2})?|(?:in|for)\s+\d{4})", re.I)
NAME = r"(?:[A-Z][\w&.-]*)(?:\s+(?:of\s+)?[A-Z][\w&.-]*)*"
OWNER = re.compile(rf"\b({NAME})(?:['’]s\b|s['’](?=\s))")
PART = r"part|share|component|segment|division|constituent|contribut\w*|adding to|one of|consists?|made up"
WHOLE = {"total", "overall", "consolidated", "group", "combined"}
BASIS = {"net", "gross", "operating", "pre-tax", "adjusted", "standalone", "core", "comprehensive"}      # another way to measure, never a slice
FILLER = {"the", "a", "an", "of", "in", "for", "its", "from", "and"}


def period(text):
    """the first period a fact names, as written but for order and case; None when it names none"""
    m = PERIOD.search(text)
    if not m:
        return None
    words = re.findall(r"[a-z]+|\d+", ((m[1] or "") + " " + m[2]).lower())
    return " ".join(sorted(w[:3] if re.fullmatch(MONTH, w) else w for w in words if w not in ("in", "for", "of")))


def owners(text):
    """companies and countries a text gives something to ("India's", "Tata Motors’"). Limited and Ltd are no part of a name"""
    return {re.sub(r"\s+(?:Limited|Ltd\.?)$", "", m[1]) for m in OWNER.finditer(text)}


def measure(subject):
    """what is counted, without whose it is and the clause after a comma: "India's gold reserves" → ["gold", "reserves"]"""
    words = re.findall(r"[a-z][a-z-]*", OWNER.sub(" ", subject.split(",")[0]).lower())
    return [w for w in words if w not in FILLER]


def moves(facts):
    out = []
    for f in facts:
        text = f.get("text", "")
        m = MOVE.search(text)
        if not m:
            continue
        cur = [("₹" if c.lower().rstrip(".") in ("₹", "rs", "inr") else "€" if c == "€" else "$") for c in (m[2], m[5])]
        if cur[0] != cur[1]:
            continue
        (by, e1), (to, e2) = amount(m[3], m[4]), amount(m[6], m[7])
        subject = text[:m.start()]
        out.append({"id": f.get("id"), "used": f.get("status") == "OK", "cur": cur[0], "by": -by if m[1].lower() in DOWN else by, "to": to, "e_by": e1, "e_to": e2,
                    "period": period(text), "owner": owners(subject), "measure": measure(subject), "says": " ".join(str(f.get(k) or "") for k in ("text", "background", "why"))})
    return out


def belongs(part, total):
    """is this figure a part of that one? Owner, period and measure, each read from the facts' own words"""
    if not total["owner"] or not total["measure"] or total["period"] is None or part["period"] != total["period"]:
        return False
    if not total["owner"] <= owners(part["says"]) or part["owner"] - total["owner"]:
        return False
    noun = total["measure"][-1]                                                           # "foreign exchange reserves" → reserves
    if (BASIS & set(part["measure"])) != (BASIS & set(total["measure"])):
        return False
    slice_of = WHOLE & set(total["measure"]) and part["measure"][-1:] == [noun] and len(part["measure"]) > 1 and not WHOLE & set(part["measure"])
    told = any(re.search(rf"\b(?:{PART})\b", s, re.I) and re.search(rf"\b{re.escape(noun)}\b", s, re.I) for s in re.split(r"(?<=[.;])\s", part["says"]))
    return bool(slice_of or told)


def close(total, parts, key, err):
    return abs(total[key] - sum(p[key] for p in parts)) <= total[err] + sum(p[err] for p in parts)


def check(facts):
    """one answer a total: {"total", "parts", "says", "dropped", "gap"}"""
    out = []
    for cur in "$₹€":
        rows = [r for r in moves(facts) if r["cur"] == cur][:MOST]
        for t in rows:
            rest = [r for r in rows if r is not t and r["to"] < t["to"] and belongs(r, t)]
            sets = [c for n in range(2, len(rest) + 1) for c in combinations(rest, n) if close(t, c, "to", "e_to")]
            if not sets:
                continue
            best = max(sets, key=lambda c: (close(t, c, "by", "e_by"), all(p["used"] for p in c), len(c)))
            lost = [p["id"] for p in best if not p["used"]]
            says = "moves differ" if not close(t, best, "by", "e_by") else "a part was dropped" if lost else "adds up"
            out.append({"total": t["id"], "parts": [p["id"] for p in best], "says": says, "dropped": lost, "gap": round(t["by"] - sum(p["by"] for p in best), 2)})
    return out


def main(argv):
    if not argv:
        print(__doc__.split("\n\n")[2]); return 2
    base = ROOT / "studio/carousels"
    files = sorted(base.glob("*/facts.json")) if argv[0] == "--all" else [base / argv[0] / "facts.json"]
    for p in files:
        if not p.exists():
            print(f"{p.parent.name}: no facts.json"); return 2
        for r in check(json.loads(p.read_text()).get("facts", [])):
            print(f"{p.parent.name}: {r['total']} = {' + '.join(r['parts'])}: {r['says']}" + (f" ({', '.join(r['dropped'])})" if r["dropped"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
