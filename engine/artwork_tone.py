#!/usr/bin/env python3
"""engine/artwork_tone.py — how a story should feel, and which saved pictures have the personality for it.

OFF BY DEFAULT: artwork_shortlist.pick() reads this only when it is given a mood, which happens behind switch 30_creative_approaches.
No model is called. The pictures are never opened: studio/artwork/tone.json holds one line for each, written once.

    python3 engine/artwork_tone.py story <slug>      the mood read from the post's confirmed facts, with the words that decided it
    python3 engine/artwork_tone.py fits <mood>       the saved pictures whose personality suits it, best first

A mood says what happened TO SOMEBODY, not which nouns the story holds: "fell" in "losses fell" is good news.
  tone.json, per picture: tone (one or two of TONES) · energy, playful, abstract, polish 1 to 5 · world (its culture) · lesson (what makes it
  distinctive) · avoid (where it would be wrong) · only (words a story must hold before it may be used) · weak (a sample or screenshot
  with little to teach) · liked (this editor's verdicts, engine/artwork_taste.py)
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TONE = ROOT / "studio/artwork/tone.json"
TONES = ("calm", "warm", "confident", "celebratory", "playful", "curious", "nostalgic", "authoritative", "investigative", "tense", "sombre", "confrontational", "satirical")
# mood: what it is · tones that carry it, best first · tones that would be wrong · most playfulness allowed
MOODS = {
    "triumph": ("a record, a milestone, a turnaround", ("confident", "celebratory", "warm"), ("sombre", "tense", "confrontational"), 5),
    "gain": ("steady good news", ("confident", "calm", "warm"), ("sombre", "tense", "confrontational"), 4),
    "strain": ("a loss, a fall or a squeeze", ("sombre", "tense", "calm"), ("celebratory", "playful", "confrontational"), 3),
    "alarm": ("people's money, jobs or access hurt or at risk", ("sombre", "tense", "investigative"), ("celebratory", "playful", "satirical"), 2),
    "inquiry": ("something hidden or not proven", ("investigative", "curious", "tense", "authoritative"), ("celebratory", "playful", "warm"), 3),
    "ruling": ("a rule, an order or a proposal from an authority", ("authoritative", "calm", "curious", "investigative"), ("celebratory", "playful", "confrontational"), 3),
    "contest": ("two sides against each other", ("confrontational", "tense", "satirical", "confident"), ("sombre", "warm"), 4),
    "accord": ("an agreement, a sale, a deal", ("confident", "calm", "warm", "curious"), ("sombre", "confrontational"), 4),
    "wait": ("on hold, pending or about to open", ("calm", "curious", "tense"), ("celebratory", "confrontational"), 4),
    "explain": ("how something works, or how figures compare", ("curious", "calm", "authoritative", "nostalgic"), ("confrontational", "sombre"), 4),
}
# what a picture for this feeling must never suggest: a treatment, not an object, and no more than a line
NEVER = {
    "triumph": "nothing that promises the record will be repeated, and no guaranteed return",
    "gain": "no jackpot, rocket or money rain: a good quarter is not a promise of the next one",
    "strain": "no glamorous wealth, no party colours, and no ruin or collapse the facts do not state",
    "alarm": "no joke at the expense of the people hurt, no celebration, and no villain nobody has named",
    "inquiry": "no celebration, and no guilt: nothing proven, no handcuffs, no verdict",
    "ruling": "a proposal is not yet a rule: nothing already sealed, enforced or punished unless the facts say so",
    "contest": "no winner before there is one, and no violence",
    "accord": "no finished deal while approvals are open, and no handshake cliché",
    "wait": "not the outcome: nothing already open, arrived or paid",
    "explain": "no alarm and no verdict: a comparison is not a warning",
}
# what somebody lost or gained. Each is (pattern, mood, weight)
SIGNS = [
    (r"record high|all-time high|post-debut high|crossed [\d.]+ (?:crore|lakh|trillion)|milestone|first(?:-| )ever|turn(?:ed|s|ing)? (?:a )?profit\w*|net profit of .{0,60}loss|net profit .{0,70}a loss|never skipped", "triumph", 3),
    (r"(?:shares|stock|index|sensex|nifty|nasdaq|dow|s&p|rupee|revenue|profit|sales|margin|ebitda|average|composite|exports?)\b(?:[^.;(]|\.\d){0,60}\b(?:rose|rises|risen|gained|gains|jumped|surged|climbed|rallied|rallying|grew|grown|added|expanded|up \d|\d[\d.%]* higher|increased|closed at (?:[^.;(]|\.\d){0,40}\bup \d)", "gain", 1),
    (r"(?:shares|stock|index|sensex|nifty|nasdaq|dow|rupee|revenue|profit|prices?|reserves|gold)\b(?:[^.;(]|\.\d){0,70}\b(?:fell|fallen|declin\w+|dropped|slipped|slump\w*|tumbl\w+|lost|sank|down|\d[\d.%]* lower|lower|losing)|weekly decline|losing session|deficit widen\w*|losses? (?:rose|widened)|credit costs? to rise|\bsold indian equities", "strain", 1),
    (r"\b(?:jumps?|soars?|surges?|rall(?:y|ies)|rebounds?|bounces?|tops?|climbs?) (?:by )?(?:[\d.]+%|on|to)|closes higher|back in (?:the )?black", "gain", 1),
    (r"\b(?:slips?|slid|slides?|sinks?|plunges?|tumbles?|crash\w*|slumps?|falls?) (?:by )?(?:[\d.]+%|on|to|as|again|for)|squeezes?\b|under pressure|back above \$\d+ a barrel", "strain", 1),
    (r"intraday low|52-week low|sharpest|deepest|worst|sell-?off|plung\w+", "strain", 2),
    (r"defaults?|non-performing|npas?\b|(?:borrowers?|customers?) [^.;]{0,40}repay|auctions?\b[^.;]{0,30}(?:gold|jewel)|lay-?offs?|job (?:cuts|losses)|frozen accounts|customers? (?:unable|locked)|services? (?:were|was)? ?(?:briefly )?paus\w+|suspicious|cyber\w*|hack(?:ers?|ed|ing)?\b|attacks?|war\b|killed|shortfall", "alarm", 2),
    (r"investigat\w+|prob(?:e|es|ing)\b|auditors?\b|insufficient|sufficient audit evidence|fraud|broke \w+ rules|broke listing rules|violat\w+|show-?cause|insider", "inquiry", 3),
    (r"\b(?:sebi|rbi|government|centre|regulator|parliament|ministry|federal reserve|fed|commission)\b(?:[^.;(]|\.\d){0,70}\b(?:propos(?:es|ed|al|als|ing)(?! (?:₹|rs|ipo|main|issue|public|\d))|order\w*|raised|cut|kept|rejected|paused|told|barred|mandat\w+|tighten\w*|extend\w*)|circular|tolerance band|pay commission", "ruling", 2),
    (r"price war|\brivals?|dispute|\bsues?\b|lawsuit|tribunal|tariffs?|retaliat\w+|undercut\w*", "contest", 2),
    (r"free trade agreement|agreed to (?:buy|sell|acquire)|acqui(?:re[ds]?|sition)|bets [^.;]{0,30}(?:million|crore|billion)|block deals?|stake|\bmerger|signed|pact|truce|buyback (?:at|of)|approved a [^.]{0,30}buyback|dividend of", "accord", 2),
    (r"on hold|will revisit|postpon\w+|defer\w*|will open|to open|record date|filed (?:a |its )?(?:draft|pre-filed|confidential)|draft (?:red herring|ipo) \w+|received final observations|confidentially filed|files? (?:for|drhp)|ipo papers|ipo plans|queue up|lock-ins?|scheduled to|due to mature|halt remains", "wait", 2),
    (r"\bcompar(?:e|ed|es)\b|represent\w+|share of|ratio\b|per share for each|estimates?|projects\b|expects?", "explain", 1),
]
PEOPLE = r"borrowers?|pledged|jewell?ery|pension\w*|employees|salar\w+|depositors?|customers|households?|farmers?|workers|passengers|investors? (?:lost|lose)"
# a lost thing that got smaller is good news, and the reverse
GOOD_FALL = r"(?:losses?|debt|npas?|bad loans|inflation|costs?|charges?)\b(?:[^.;(]|\.\d){0,40}\b(?:fell|declin\w+|narrow\w*|dropped|cut|reduc\w+|eased)"
BAD_RISE = r"(?:losses?|debt|bad loans|inflation|credit costs?|deficit|yields?|pension bill|fiscal cost|rate)\b(?:[^.;(]|\.\d){0,50}\b(?:rose|rise|jump\w*|climb\w*|widen\w*|increas\w+|accelerat\w+|exceed\w+)"


def rj(p):
    return json.loads(Path(p).read_text()) if Path(p).exists() else {}


def confirmed(facts):
    return [f.get("text", "") for f in facts if f.get("status") == "OK" and f.get("text")]


def mood(facts):
    """facts.json's list → {mood, second, people, why}. The first fact counts three times: it is the news, the rest is background"""
    texts = confirmed(facts)
    score, why = dict.fromkeys(MOODS, 0.0), {}

    def add(m, w, word):
        score[m] += w
        if w > 0:
            why.setdefault(m, []).append(" ".join(word.split())[:70])
    for i, t in enumerate(texts):
        t = re.sub(r"\(compare:[^)]*\)?", "", t) if i else t                 # the desk's own comparison is not news, except when it is the headline's
        low, weight = t.lower(), 3 if i == 0 else 1 / (1 + .35 * i)
        bad, good = list(re.finditer(BAD_RISE, low)), list(re.finditer(GOOD_FALL, low))
        for m in bad:
            add("strain", 1.5 * weight, m.group())
        for m in good:
            add("gain", 1 * weight, m.group())
        done = [m.span() for m in bad + good]
        for pat, name, w in SIGNS:
            for m in list(re.finditer(rf"\b(?:{pat})", low))[:2]:
                if name in ("gain", "strain") and any(a < m.end() and m.start() < b for a, b in done):
                    continue
                add(name, w * weight, m.group())
    people = bool(re.search(rf"\b(?:{PEOPLE})\b", " ".join(texts[:3]).lower()))
    if people and score["strain"] + score["alarm"] > 0:
        score["alarm"] += 1.5
    order = sorted((m for m in MOODS if score[m] > 0), key=lambda m: -score[m])
    if not order or score[order[0]] < 2:                                      # weak evidence: say so, and the mood steers nothing
        return {"mood": "", "second": "", "people": people, "why": [], "scores": {m: round(score[m], 1) for m in order[:4]}}
    second = next((m for m in order[1:] if score[m] >= .45 * score[order[0]]), "")
    return {"mood": order[0], "second": second, "people": people, "why": why.get(order[0], [])[:3], "scores": {m: round(score[m], 1) for m in order[:4]}}


def known(slug):
    """the post's mood: the plan's own word when it gave one (art_direction.keep_feeling), else what the words show when they show it clearly"""
    post = ROOT / "studio/carousels" / slug
    m, said = mood(rj(post / "facts.json").get("facts", [])), sound(rj(post / "carousel.json").get("feeling"))
    return {**m, **said, "from": "plan"} if said else {**m, "from": "words"}


def sound(said):
    """the plan's {"mood", "second", "because"} when its mood is one of ours, else {}"""
    said = said if isinstance(said, dict) else {}
    word = lambda k: re.sub(r"[^a-z]", "", str(said.get(k) or "").lower())  # noqa: E731
    if word("mood") not in MOODS:
        return {}
    return {"mood": word("mood"), "second": word("second") if word("second") in MOODS and word("second") != word("mood") else "",
            "because": " ".join(str(said.get("because") or "").split())[:120]}


def cards(path=None):
    return rj(path or TONE).get("pictures", {})


def fit(card, m, text=""):
    """0 = wrong for this story, 1 = neither helps nor hurts, up to about 3 = its personality carries the mood"""
    if not card or card.get("weak"):
        return 0.0
    if not m.get("mood"):
        return 0.0 if card.get("only") and not re.search(rf"\b(?:{card['only']})\b", text.lower()) else 1.0
    if card.get("only") and not re.search(rf"\b(?:{card['only']})\b", text.lower()):
        return 0.0
    got, tones = 0.0, card.get("tone", [])
    for name, share in ((m["mood"], 1.0), (m.get("second"), .5)):
        if not name:
            continue
        _, wanted, wrong, most = MOODS[name]
        if share == 1 and (set(tones) & set(wrong) or card.get("playful", 1) > (min(most, 2) if m.get("people") and name in ("alarm", "strain", "ruling") else most)):
            return 0.0
        got += share * sum((1 - .2 * wanted.index(t)) * (1 if k == 0 else .6) for k, t in enumerate(tones) if t in wanted)
    if any(a in (m["mood"], m.get("second")) for a in card.get("avoid", [])):
        return 0.0
    liked = max(-.3, min(.3, card.get("liked", {}).get(m["mood"], 0)))            # the editor's verdicts move a picture a little, never in or out
    return round((.4 + got) * (.7 + .1 * card.get("polish", 3)) * (1 + liked), 3)


# ---------------------------------------------------------------- the editor's verdicts
STEP, MOST, ASPECTS = .1, .3, ("art", "tone", "story")


def learn(pictures, pid, m, word, about=None, by=1.0):
    """one verdict of the editor on a post → how much a saved picture is liked FOR THAT MOOD. It never leaves the mood, never moves more than a
    step, and never passes 30%. pictures = tone.json's pictures, changed in place → what changed, or why nothing did
      word   loved | fine | wrong. Fine, and silence, teach nothing
      about  art (it looks good or bad: also counts), tone (it felt right or wrong) or story (the idea told the news badly: the reference is not to blame).
             A wrong with no reason is kept as a question: two of them on the same picture and mood count as one"""
    card = pictures.get(pid)
    if card is None or m not in MOODS:
        return "no saved picture led this post: nothing to learn about one"
    if word not in ("loved", "wrong"):
        return "fine teaches nothing"
    if about == "story":
        return "the idea was wrong, not the reference"
    if word == "wrong" and about not in ASPECTS:
        open_ = card.setdefault("unsure", {})
        open_[m] = open_.get(m, 0) + 1
        if open_[m] < 2:
            return "wrong with no reason: kept, counts when it happens again"
        del open_[m]
        if not open_:
            del card["unsure"]
    liked = card.setdefault("liked", {})
    liked[m] = round(max(-MOST, min(MOST, liked.get(m, 0) + (STEP if word == "loved" else -STEP) * by)), 3)
    return f"{pid}: {m} {liked[m]:+.2f}"


def main(argv=None):
    a = argv or sys.argv[1:]
    if len(a) == 2 and a[0] == "story":
        m = mood(rj(ROOT / "studio/carousels" / a[1] / "facts.json").get("facts", []))
        print(f"{a[1]}: {m['mood']}" + (f", then {m['second']}" if m["second"] else "") + (" · people's money" if m["people"] else "") + f" · {'; '.join(m['why'])}")
        return 0
    if len(a) == 2 and a[0] == "fits" and a[1] in MOODS:
        for i, c in sorted(cards().items(), key=lambda kv: -fit(kv[1], {"mood": a[1]}))[:15]:
            print(f"{fit(c, {'mood': a[1]}):.2f}  {i}  {' '.join(c['tone'])} · {c['lesson']}")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
