#!/usr/bin/env python3
"""engine/cover_assess.py: is the cover's IDEA worth buying? Asked inside the one creative call, settled by code before a picture is paid for.

OFF BY DEFAULT (E-666). Two switches in studio/model-routing.json, one post at a time through phase_slugs:
  39_cover_assessment   observe: the creative call scores its own two ideas with evidence, code checks and records them. Nothing is stopped. Needs 30
  40_cover_enforce      an idea that is not eligible is not bought, and no clip without a review of the rendered still. Needs 39. NOT CALIBRATED: the
                        limits below refuse most covers the editor loved (studio/benchmarks/creative-trial/evidence/cover-assessment), so it stays off

No model call, retry or picture is added. The model's own total is never used: code adds the scores up, and lowers a score its evidence does not carry.

    python3 engine/cover_assess.py <slug> [...]     the saved decision record
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
OBSERVE, ENFORCE = "39_cover_assessment", "40_cover_enforce"
WEIGHTS = {"angle": 20, "relevance": 20, "metaphor": 15, "link": 15, "originality": 10, "reference": 10, "thumbnail": 5, "motion": 5}
MAY_SKIP = ("metaphor", "reference")          # a documentary picture has no metaphor, an own idea borrows no technique: the axis leaves the sum
FIRST, BUY, REVISE, CAP, RISE = ("angle", "relevance"), 85, 75, 6, 2
KEPT = "no clip is bought, the still cover is kept"
LIKE = .5                                     # share of the picture's words an earlier cover already used

ASK = """
JUDGE BOTH IDEAS BEFORE ANYTHING IS BOUGHT. Last key of each option, written after its order and in the same answer:
"assessment": {"fact": "F..", "unsettled": true|false, "says": "<that fact, at most 20 words>", "adds": "<what the picture tells that the headline does not, at most 25 words>",
 "alone": "<what a stranger reads in the picture with every word removed>", "only_here": ["<things in the picture that belong to this story alone>"],
 "also_fits": ["<another news story this same picture would serve unchanged>"], "changed": "<what your criticism made you change in the order, or empty>",
 "axes": {"angle": [before, after, "evidence"], "relevance": [...], "metaphor": [...], "link": [...], "originality": [...], "reference": [...], "thumbnail": [...], "motion": [...]}}
- 0 to 10. 5 is a usable cover, 7 is good, 9 is rare. before: your first idea; after: what stands in the order now. Evidence is one thing that can be pointed at in the order.
- angle: is this the fact an editor would lead with, unsettled things unsettled? relevance: would the picture be wrong on another story? metaphor: does the comparison
  work the way the fact works? link: headline and picture each say half. A plain documentary picture is as good as a metaphor: write "metaphor": ["n/a", "n/a", "documentary"].
  Nothing borrowed: "reference": ["n/a", "n/a", "own idea"]. Neither costs anything.
- A reaching hand, a climb, a chase or a balance fits any story of wanting: name the other story in also_fits. Then improve the weakest axis of each option once, in the order itself.
"""


def on(slug, name=OBSERVE):
    import art_direction as a
    return a.on(name, slug) and a.on(OBSERVE, slug) and a.on(a.APPROACHES, slug)


def ask(slug):
    return ASK if on(slug) else ""


def take(reply):
    """the assessments leave the options, so the cover's own file stays what it is today"""
    held = reply.setdefault("assessed", {})
    for o in (reply.get("cover_spec") or {}).get("options") or []:
        if isinstance(o, dict) and "assessment" in o:
            held[o.get("id")] = o.pop("assessment")


def number(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x <= 10 else None


def stems(x):
    import claims
    return claims.stems(" ".join(map(str, x)) if isinstance(x, (list, tuple)) else str(x or ""))


def seen(o):
    """what the order puts in the picture, in words"""
    order = (o.get("art") or {}).get("order") or {}
    return " ".join(str(order.get(k) or "") if not isinstance(order.get(k), list) else " ".join(map(str, order[k])) for k in ("shows", "relations", "visible")).strip() or str(o.get("idea") or "")


def lines(o, k):
    v = o.get(k)
    return " ".join(map(str, v.get("lines") or [])).replace("*", "") if isinstance(v, dict) else str(v or "")


def caps(o, a, pack, lead=(), earlier=()):
    """{axis: why it cannot stand above CAP}: only what code can read for itself"""
    out, shown, fact = {}, stems(seen(o)), pack.get(a.get("fact")) or {}
    head = lines(o, "claim") + " " + lines(o, "dek")
    if fact.get("status", "OK") != "OK" or not fact:
        out["angle"] = "names no confirmed fact"
    elif lead and a["fact"] not in lead:
        out["angle"] = f"{a['fact']} is not a fact the cover or the plan leads with"
    elif not (figures(head) & figures(fact.get("text")) or len(stems(head) & stems(fact.get("text"))) >= 2):
        out["angle"] = "the headline is about another fact"
    elif fact.get("needs") or any(r.get("needs") for r in pack.values()) and unsure(fact.get("text")):
        if a.get("unsettled") is not True or not ((o.get("art") or {}).get("order") or {}).get("never"):
            out["angle"] = "the fact is not settled and the order does not rule out the finished thing"
    own = [x for x in a.get("only_here") or [] if stems(x) & shown]
    if [x for x in a.get("also_fits") or [] if str(x).strip()]:
        out["relevance"] = "serves another story unchanged: " + str(a["also_fits"][0])[:60]
    elif not own:
        out["relevance"] = "nothing in the order belongs to this story alone"
    elif not {w for x in own for w in stems(x)} & stems([fact.get("text"), a.get("says")]):
        out["relevance"] = "what is said to be this story's own is in no fact"
    adds = stems(a.get("adds"))
    if not adds or len(adds & stems(head)) >= .7 * len(adds):
        out["metaphor"] = "the picture says the headline again" if adds else "nothing is said to be added"
    if not stems(a.get("alone")) & (stems(fact.get("text")) | stems(head) | stems(a.get("says"))):
        out["link"] = "without its words the picture leads elsewhere"
    if earlier and shown:
        name, share = max(((n, len(shown & w) / len(shown)) for n, w in earlier), key=lambda x: x[1])
        if share >= LIKE:
            out["originality"] = f"{share:.0%} of its things stood on {name}"
    return out


def figures(x):
    return set(re.findall(r"\d[\d,]*(?:\.\d+)?", str(x or "").replace(",", "")))


def unsure(x):
    return bool(re.search(r"(?i)\b(?:will|would|could|may|might|plans?|propos\w+|seeks?|expects?|likely|forecast)\b", str(x or "")))


def judge(o, a, pack, lead=(), earlier=()):
    """one idea → its decision: eligible · revise · rethink · reject · unscored. Every step from the model's number to the used one is kept"""
    row = {"id": o.get("id"), "headline": lines(o, "claim"), "decision": "unscored", "fact": None, "adds": "", "axes": {}, "notes": []}
    if not isinstance(a, dict) or not isinstance(a.get("axes"), dict):
        row["notes"].append("no assessment in the answer")
        return row
    row.update(fact=a.get("fact"), fact_text=str((pack.get(a.get("fact")) or {}).get("text") or "")[:300], adds=str(a.get("adds") or "")[:300], alone=str(a.get("alone") or "")[:300],
               also_fits=a.get("also_fits") or [], changed=str(a.get("changed") or "")[:300])
    limit, sums = caps(o, a, pack, lead, earlier), {"before": 0.0, "after": 0.0, "used": 0.0}
    weight, missing, shown = 0, [], stems(seen(o)) | stems([(pack.get(a.get("fact")) or {}).get("text"), a.get("says"), lines(o, "claim")])
    for k, w in WEIGHTS.items():
        v = a["axes"].get(k)
        v = v if isinstance(v, list) and len(v) == 3 else [None, None, ""]
        if k in MAY_SKIP and v[0] == v[1] == "n/a" and str(v[2]).strip():
            row["axes"][k] = {"skipped": str(v[2])[:120]}
            continue
        was, now, why = number(v[0]), number(v[1]), str(v[2] or "")
        if was is None or now is None:
            missing.append(k)
            continue
        used, said = now, []
        if now > was and not row["changed"].strip():
            used, _ = was, said.append("raised with nothing changed")
        elif now > was + RISE:
            used, _ = was + RISE, said.append(f"one revision raises a score by {RISE} at most")
        if used > CAP and (len(why.split()) < 4 or not stems(why) & shown):
            used, _ = CAP, said.append("no evidence that can be pointed at")
        if used > CAP and k in limit:
            used, _ = CAP, said.append(limit[k])
        row["axes"][k] = {"before": was, "after": now, "used": used, "evidence": why[:200], **({"lowered": "; ".join(said)} if said else {})}
        weight += w
        for name, x in (("before", was), ("after", now), ("used", used)):
            sums[name] += w * x / 10
    if missing:
        row["notes"].append("no valid score for " + ", ".join(missing))
        return row
    row["totals"] = {k: round(100 * v / weight, 1) for k, v in sums.items()}
    if (said := number_of(a.get("total"))) is not None and abs(said - row["totals"]["after"]) > 1:
        row["notes"].append(f"its own total {said:g} is not the sum of its scores ({row['totals']['after']:g}): not used")
    if row["totals"]["after"] - row["totals"]["used"] >= 10:
        row["notes"].append(f"scored itself {row['totals']['after'] - row['totals']['used']:.0f} points above what its evidence carries")
    row["decision"] = decide({k: v["used"] for k, v in row["axes"].items() if "used" in v}, row["totals"]["used"])
    return row


def number_of(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def decide(axes, total):
    if any(axes.get(k, 0) < 7 for k in FIRST):
        return "reject"
    return "eligible" if total >= BUY else "revise" if total >= REVISE else "rethink"


def total(axes):
    """hand scores {axis: number or None} → out of 100; None leaves the sum (MAY_SKIP only)"""
    got = {k: v for k, v in axes.items() if v is not None}
    if set(WEIGHTS) - set(got) - set(MAY_SKIP):
        raise ValueError("no score for " + ", ".join(sorted(set(WEIGHTS) - set(got) - set(MAY_SKIP))))
    return round(100 * sum(WEIGHTS[k] * v / 10 for k, v in got.items()) / sum(WEIGHTS[k] for k in got), 1)


# ------------------------------------------------------------------ a post
def file(slug):
    return ROOT / "studio/carousels" / slug / "cover-assessment.json"


def earlier_covers(slug, last=30):
    out = []
    for f in sorted((ROOT / "studio/posters").glob("*-cover/cover-spec.json"), key=lambda f: re.sub(r"\D", "", f.parent.name)[:8])[-last:]:
        name = f.parent.name.removesuffix("-cover")
        if name.split("-v")[0] == slug.split("-v")[0]:
            continue
        try:
            spec = json.loads(f.read_text())
        except ValueError:
            continue
        o = next((x for x in spec.get("options") or [] if x.get("id") == spec.get("chosen")), None)
        if o and stems(seen(o)):
            out.append((name, stems(seen(o))))
    return out


def keep(slug, reply):
    """the decision record beside the post, written before anything is bought → the record"""
    if not on(slug):
        return None
    d = ROOT / "studio/carousels" / slug
    if not (d / "carousel.json").is_file():
        return None
    read = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    pack = {r["id"]: r for r in read(d / "facts.json").get("facts") or [] if r.get("status") == "OK"}
    spec = read(d / "carousel.json")
    first = (spec.get("slides") or [{}])[0]
    lead = {x for x in re.findall(r"F\d+", " ".join(map(str, [first.get("cite"), first.get("fact")])))} | set((spec.get("surprise") or {}).get("facts") or [])
    seen_before = earlier_covers(slug)
    held = reply.get("assessed") or {}
    rows = [judge(o, held.get(o.get("id")), pack, lead, seen_before) for o in (reply.get("cover_spec") or {}).get("options") or [] if isinstance(o, dict)]
    rec = {"slug": slug, "mode": "enforce" if on(slug, ENFORCE) else "observe", "calibrated": False, "limits": {"first axes": 7, "eligible": BUY, "revise": REVISE}, "options": rows,
           "would_buy": [r["id"] for r in rows if r["decision"] == "eligible"]}
    file(slug).write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    for r in rows:
        print(f"cover idea {r['id']}: {r['decision']}" + (f", {r['totals']['used']:g} of 100 (it said {r['totals']['after']:g})" if r.get("totals") else "") + (": " + "; ".join(r["notes"]) if r["notes"] else ""))
    return rec


def refused(slug, option):
    """why this picture may not be bought, or "". Always "" unless 40_cover_enforce is on"""
    if not on(slug, ENFORCE):
        return ""
    rec = json.loads(file(slug).read_text()) if file(slug).is_file() else {}
    row = next((r for r in rec.get("options") or [] if r.get("id") == option), None)
    if row and row["decision"] == "eligible":
        return ""
    return f"cover idea {option} is {row['decision'] if row else 'not assessed'}: its picture is not bought"


def plain(d, option, color):
    """the ground of the post as the picture of an idea that was not bought, so the other one can still be shown beside it"""
    from PIL import Image
    p = Path(d) / "concepts" / f"not-bought-{option}.png"
    ground = next((str(v.get("hex") if isinstance(v, dict) else v) for k, v in (color.get("tokens") or color).items() if k == "ground"), "#dddddd")
    Image.new("RGB", (1080, 1350), ground if re.fullmatch(r"#[0-9a-fA-F]{6}", ground) else "#dddddd").save(p)
    return p.relative_to(ROOT).as_posix()


def clip_refused(slug, still):
    """why no clip may be bought for this still, or "". The still is judged by itself, then what moving would add and whether it is safe"""
    if not on(slug):                              # a safety check of its own: it does not wait for the scores to be enforced (E-670)
        return ""
    if not Path(still).is_file():
        return f"there is no finished still to approve: {KEPT}"
    rec = json.loads(file(slug).read_text()) if file(slug).is_file() else {}
    got, want = rec.get("still") or {}, digest(still)
    if got.get("sha256") != want:
        return f"the rendered still has not been reviewed: {KEPT}"
    if got.get("verdict") != "pass":
        return f"the rendered still did not pass: {KEPT}"
    m = got.get("motion") or {}
    return "" if m.get("safe") is True and len(str(m.get("adds") or "").split()) >= 4 else f"moving adds nothing named, or is not safe: {KEPT}"


def review_still(slug, still, verdict, adds, safe):
    """the review of the finished still, kept apart from the scores of the idea"""
    rec = json.loads(file(slug).read_text()) if file(slug).is_file() else {"slug": slug}
    rec["still"] = {"sha256": digest(still), "verdict": verdict, "motion": {"adds": adds, "safe": safe}}
    file(slug).write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")


def digest(p):
    import hashlib
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(slugs):
    for s in slugs:
        print(file(s).read_text() if file(s).is_file() else f"{s}: no decision record")


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
