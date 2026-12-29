#!/usr/bin/env python3
"""engine/short_sentences.py — a sentence a few words too long, made short by code, with nothing it says lost (E-616).

Why: evening-2026-12-29-v2 stopped on one second line of 18 words where 16 fit. Three paid rewrites came back longer. Cutting its last two
words, "this fiscal", would have passed every check and left a forecast with no period. So only wording goes here, never a meaning:

  cuts    people who own X shares → X shareholders · the Ltd after a name · a long name's own initials, once the post has
          printed the long name · a middle word of a noun the slide's headline already names without it ("basmati rice exporters" under
          "Basmati exporters") · "expects X to keep" as "sees X keeping", the way the house headlines a forecast
  keep    same() compares before and after: every figure, period, hedge, direction, negation, basis and name. One of them gone, or
          one more than there was, and the cut is thrown away

fit(sentence, limit, headline=, printed=) → the sentence, short enough, or None. It buys nothing and asks no model.
Switch 34_spare_words (off) decides whether the plan step and the slide words use it; the length limit itself never moves."""
from __future__ import annotations

import re
from collections import Counter

SWITCH = "34_spare_words"

NAME = r"(?-i:[A-Z][\w&.'’-]*(?: (?:and |of )?[A-Z][\w&.'’-]*)*)"
WORDING = [(re.compile(a, re.I), b) for a, b in (
    (rf"\b(?:people who own|people holding|owners of|holders of) ({NAME}) shares\b", r"\1 shareholders"),
    (r"\bpeople who own ([a-z]+) shares\b", r"\1 shareholders"),
    (r"^shareholders should note (?:that )?", ""),
    (r"\bneed to know\b", "must know"), (r"\bhas yet to approve\b", "hasn’t approved"), (r"\bcould not\b", "couldn’t"), (r"\bcannot\b", "can’t"),
    (r"\bin the (first|second) half of (FY ?\d\d)\b", r"in \2’s \1 half"), (r"\bin the (first|second|third|fourth) quarter of (FY ?\d\d)\b", r"in \2’s \1 quarter"),
    (r"\bstart on the first day of\b", "start on day one of"), (r"\bseparately from any\b", "apart from any"),
    (r"\bin order to\b", "to"), (r"\bdue to the fact that\b", "because"), (r"\ba total of (?=[₹$€£\d])", ""), (r"\bas well as\b", "and"),
    (r"\bin the (?:previous|last) fiscal year\b", "last fiscal"), (r"\bthis fiscal year\b", "this fiscal"))]

FIRM = re.compile(r"(?<=[a-z&A-Z]) (?:Limited|Ltd\.?|Private Limited|Pvt\.? Ltd\.?|Inc\.?|Corp\.?)(?=['’\s,.;]|$)")
LONG_NAME = re.compile(r"\b[A-Z][a-z]+(?: (?:and |of |the )?[A-Z][a-z]+){2,}\b")

FIGURE = re.compile(r"[₹$€£]?\d[\d,.]*\d|[₹$€£]?\d")
PERIOD = re.compile(r"(?i)\b(?:this|next|last|previous|earlier|current|coming|first|second|third|fourth|calendar|fiscal|financial|FY ?\d+|quarter|half|year|month|week|day|today|yesterday|tomorrow|"
                    r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may(?= \d)|june|july|august|september|october|november|december)s?\b")
HEDGE = re.compile(r"(?i)\b(?:could|may(?! \d)|might|can|should|would|expects?|expected|forecasts?|estimated?|estimates|estimating|projected|likely|about|around|nearly|almost|over|at least|up to|roughly|proposed|proposes?|"
                   r"plans?|planned|draft|provisional|largely|mostly|usually|not necessarily|if|unless|only|just)\b")
AGAINST = re.compile(r"(?i)\b(?:no|not|never|without|n[o']t|neither|nor|yet)\b|n[’']t\b")
WAY = re.compile(r"(?i)\b(?:more|less|fewer|higher|lower|bigger|smaller|larger|above|below|up|down|ris(?:e|es|ing|en)|rose|fell|falls?|falling|gain(?:s|ed)?|lost|los(?:s|es)|wider|widest|narrower|dearer|cheaper|costlier|faster|slower|stronger|weaker|longer|shorter|than|against|versus|vs)\b")
BASIS = re.compile(r"(?i)\b(?:net|gross|operating|adjusted|reported|consolidated|standalone|total|average|per|share of|before|after|yearly|annual|quarterly|monthly|weekly|daily|unpaid|rated|listed|unlisted|private|public|state|"
                   r"foreign|domestic|retail|institutional|promoters?|eligible|fully|partly|real|nominal|core|headline|crude|export|import|overseas|government|central)\b")


def words(x):
    return len(x.split())


def ing(verb):
    if verb in ("cut", "get", "run", "hit", "slip", "drop", "set", "put", "win", "let", "stop", "trim", "plan"):
        return verb + verb[-1] + "ing"
    return (verb[:-1] if verb.endswith("e") and not verb.endswith(("ee", "oe", "ye")) and verb != "be" else verb) + "ing"


FORESEES = re.compile(r"\bexpects ((?:(?!to\b)[\w’'&.-]+ ){1,6})to (?!not\b)([a-z]+)\b")


def said(x):
    """what a sentence says that a cut may not touch"""
    x = re.sub(r"\b[Ss]ees (?=[\w’'&. -]{2,60}ing\b)", "expects ", x.replace("’", "'"))          # "sees exports rising" is a forecast too
    out = {k: Counter(m[0].lower() for m in p.finditer(x)) for k, p in (("figure", FIGURE), ("period", PERIOD), ("hedge", HEDGE), ("way", WAY), ("basis", BASIS))}
    out["against"] = len(AGAINST.findall(x))
    return out


def same(a, b):
    """does b say everything a says: every figure, period, hedge, direction, basis and denial, no more and no fewer"""
    return said(a) == said(b)


SMALL = {"of", "and", "or", "to", "in", "for", "by", "the", "a", "an", "is", "are", "was", "were", "with", "from", "on", "at", "as", "but", "that", "which", "who", "its", "their"}


def initials(name):
    return "".join(w[0] for w in name.split() if w[0].isupper())


def cuts(x, headline="", printed=""):
    """the sentences one cut shorter than x, the most harmless first"""
    for pat, new in WORDING:
        if (t := pat.sub(new, x)) != x:
            yield t
    for m in FIRM.finditer(x):
        name = re.search(r"((?:[A-Z][\w&.-]*(?: and| of)? ?)+)$", x[:m.start()])
        if name and (x[:m.end()][name.start():] in printed):                 # the whole name stands elsewhere in the post
            yield x[:m.start()] + x[m.end():]
    for m in LONG_NAME.finditer(x):
        short = initials(m[0])
        if len(short) >= 3 and re.search(rf"\b{short}\b", printed) and m[0] in printed:
            yield x[:m.start()] + short + x[m.end():]
    if m := FORESEES.search(x):
        yield f"{x[:m.start()]}sees {m[1]}{ing(m[2])}{x[m.end():]}"
    head = [w.lower() for w in re.findall(r"[\w-]+", headline)]
    pairs = set(zip(head, head[1:]))
    toks = list(re.finditer(r"[\w-]+", x))
    for a, mid, b in zip(toks, toks[1:], toks[2:]):
        if x[a.end():b.start()] != f" {mid[0]} " or not mid[0].isalpha() or not mid[0].islower() or BASIS.search(mid[0]):
            continue
        if (a[0].lower(), b[0].lower()) in pairs and not {a[0].lower(), mid[0], b[0].lower()} & SMALL \
                and mid[0] not in head and not re.search(r"(?:er|ed|ing|est|ly)$", mid[0]):
            yield x[:mid.start()] + x[b.start():]


def fit(x, limit, headline="", printed=""):
    """x in at most `limit` words with nothing it says lost, or None. printed = the post's other lines"""
    now = x
    for _ in range(8):
        if words(now) <= limit:
            return now[:1].upper() + now[1:]
        now = next((t for t in cuts(now, headline, printed) if words(t) < words(now) and same(x, t)), None)
        if now is None:
            return None
    return None


JOINT = re.compile(r"(?:, (?P<w>but|and|while|so) |; )(?=(?:the|a|an|their|its|his|her|they|it|people|investors|shareholders|traders|buyers|[A-Z])\b)")


def halves(x, limit):
    """x as two sentences where it joins two, the joining word kept when it carries meaning (but, so), or None"""
    for m in JOINT.finditer(x):
        lead = {"but": "But ", "so": "So "}.get(m["w"] or "", "")
        rest = x[m.end():]
        two = [x[:m.start()] + ".", lead + (rest if lead else rest[:1].upper() + rest[1:])]
        if all(4 <= words(t) <= limit for t in two):
            return two
    return None


def fit_dek(dek, limit, headline="", printed="", sentences=2):
    """a second line: each sentence over the limit made to fit, or split where it joins two while the line has room for another. None when
    one can't be"""
    out = []
    sents = re.split(r"(?<=[.!?])(?!\s+[a-z])\s+", dek)
    for i, s in enumerate(sents):
        if words(s) > limit:
            t = fit(s, limit, headline, printed)
            two = halves(s, limit) if t is None and len(sents) + len(out) - i < sentences else None
            if t is None and two is None:
                return None
            out += two or [t]
        else:
            out.append(s)
    return " ".join(out)


def printed(slides, but=None):
    """every line of the post except the one being cut"""
    out = []
    for n, s in enumerate(slides, 1):
        for k in ("heading", "title", "dek", "copy", "rows", "items", "openLine"):
            v = s.get(k)
            if v and (n, k) != but:
                out.append(v if isinstance(v, str) else " ".join(x if isinstance(x, str) else " ".join(map(str, x.values())) for x in v))
    return "\n".join(out)
