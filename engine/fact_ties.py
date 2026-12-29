#!/usr/bin/env python3
"""engine/fact_ties.py — a line may not tie together what no confirmed fact ties (E-616).

"Crisil Ratings ties the gain to buyers in West Asia paying more per tonne, a full year after volumes held flat" passed every word check of
evening-2026-12-29-v2: each word stands somewhere in the facts, the tie does not. No fact says who pays more, and flat volumes are this
year's forecast, not last year's record. Two things code can see:

  place      a line that gives a place the cause, the price or the move must have one fact that speaks of that place and of that matter
  turned     "a year after volumes held flat", "since demand fell": a clause that tells as done what the facts only forecast

check(slide lines, facts, articles) → what the writer is told, inside the correction it gets anyway. No model is asked. An article's own
sentence clears a line too: the facts are a summary of it. Switch 35_fact_ties (off)."""
from __future__ import annotations

import re

import claims

SWITCH = "35_fact_ties"
PLACE = re.compile(r"\b(?:West Asia|Middle East|the Gulf|Gulf|Europe(?:an Union)?|the EU|EU|the US|US|United States|America|China|Japan|Iran|Iraq|Saudi Arabia|UAE|Russia|Ukraine|Britain|the UK|UK|Germany|France|Brazil|"
                   r"Pakistan|Bangladesh|Sri Lanka|Nepal|Africa|Latin America|South-?East Asia|Singapore|Hong Kong|South Korea|Taiwan|Australia|Canada|Mexico|Israel|Egypt|Turkey|Vietnam|Indonesia|Malaysia|"
                   r"Maharashtra|Gujarat|Karnataka|Tamil Nadu|Kerala|Punjab|Haryana|Uttar Pradesh|Bihar|Rajasthan|Telangana|Andhra Pradesh|West Bengal|Odisha|Delhi|Mumbai|Bengaluru|Chennai|Hyderabad|Kolkata|Pune)\b")
ALIKE = {"middle east": "west asia", "gulf": "west asia", "european union": "europe", "eu": "europe", "united states": "us", "america": "us", "britain": "uk"}
MATTER = re.compile(r"(?i)\b(?:pa(?:y|ys|id|ying)|pric\w+|earn\w*|demand\w*|bu(?:y|ys|ying|yers?)|bought|s(?:ell|ells|elling|old|ales?)|revenue\w*|profit\w*|margin\w*|cost\w*|tax\w*|tariff\w*|dut(?:y|ies)|invest\w*|"
                    r"lend\w*|borrow\w*|orders?|supply|supplies|ship\w*|export\w*|import\w*|delay\w*|rout\w*|deal|growth)\b")
KIN = (("pay", "pays", "paying", "paid", "price", "pricing", "priced", "prices", "realisation", "realisations", "cost", "costs", "costlier", "dearer"), ("demand", "buy", "buyers", "buying", "bought", "purchase", "purchases"), ("sell", "sold", "sales", "revenue", "revenues", "selling"),
       ("ship", "shipping", "shipments", "vessel", "vessels", "route", "routes", "transit"), ("tax", "tariff", "tariffs", "duty", "duties"), ("profit", "profits", "margin", "margins", "earn", "earned", "earnings"), ("delay", "delays", "delayed", "longer"))
KIND = {w: i for i, k in enumerate(KIN) for w in k}
MORE = re.compile(r"(?i)\b(?:more|less|higher|lower|ris\w+|rose|fell|fall\w*|gain\w*|lift\w*|because|due to|thanks to|ties?|tied|helped by|driven by|led by|as)\b")
TURNED = re.compile(r"(?i)\b(?:after|since|once) ((?:[\w’'-]+ ){1,5}?(?:held|stayed|remained|fell|rose|dropped|grew|slowed|jumped|climbed|slipped|flattened|shrank)\b[^,.;]*)")
AHEAD = re.compile(r"(?i)\b(?:expected|projected|forecast\w*|seen|likely|estimated|expects?|projects?|may|could|will)\b")
FIRM = re.compile(r"(?i)\b(?:rose|fell|recorded|was|were|had|has|have|stood|grew|dropped|slipped|contributed?s?|reported)\b")
SENT = re.compile(r"(?<=[.!?])\s+|\n")


def places(x):
    return {ALIKE.get(p, p) for p in (re.sub(r"^the ", "", m[0].lower()) for m in PLACE.finditer(x))}


def matters(x):
    """the matters a line speaks of, price and pay being one matter"""
    return {KIND.get(m[0].lower(), m[0].lower()[:5]) for m in MATTER.finditer(x)} | {KIND[w] for w in re.findall(r"[a-z]+", x.lower()) if w in KIND}


def told(facts, articles):
    out = [" ".join(str(f.get(k) or "") for k in ("text", "why", "background")) for f in facts]        # one fact, whatever part of it names the place
    for a in articles:
        out += [s for s in SENT.split(a) if s]
    return out


def marks(x):
    return claims.stems(x) | ({"level"} if re.search(r"(?i)\b(?:flat|steady|unchanged|same level)\b", x) else set()) - {"held", "stay", "remain"}


def check(line, facts, articles=()):
    """what is wrong with one printed line, [] when nothing is"""
    out, source = [], told(facts, articles)
    for s in SENT.split(line):
        here = places(s)
        want = matters(s)
        if here and want and MORE.search(s):
            for p in sorted(here):
                near = PLACE.search(s) and matters(" ".join(re.findall(r"[^,;]+", next((c for c in re.split(r"[,;]| while | but ", s) if p in places(c)), s))))
                known = [matters(t) for t in source if p in places(t)]
                if near and not any(near <= k for k in known):
                    out.append(f"no fact ties {p.title() if len(p) > 2 else p.upper()} to what this line says of it (“{s.strip()}”): name the place only for what a fact says of it, or leave the place out")
                    break
        m = TURNED.search(s)
        if m:
            c = marks(m[1])
            best = sorted(((len(c & marks(t)), t) for t in source), key=lambda x: -x[0])[:3]
            top = [t for k, t in best if k and k == best[0][0]] if best else []
            if top and all(AHEAD.search(t) and not FIRM.search(t) for t in top):
                out.append(f"“{m[0].strip()}” tells as done what the facts only expect: say that it is expected, or leave it out")
    return out


def own_line(s, facts, articles=()):
    """the plan's own sentence for this slide takes the place of a body that ties too much, when it ties nothing itself → True when it did"""
    line = str(s.get("openLine") or "")
    if s.get("block") != "para" or not line or s.get("copy") == [line] or not slide(s, facts, articles) or check(line, facts, articles):
        return False
    s["copy"] = [line]
    return True


def slide(s, facts, articles=()):
    """the body lines of one slide: the plan's heading and dek are the plan's"""
    lines = []
    for k in ("copy", "items", "bullets"):
        lines += [x for x in s.get(k) or [] if isinstance(x, str)]
        lines += [str(x.get("text")) for x in s.get(k) or [] if isinstance(x, dict) and x.get("text")]
    return list(dict.fromkeys(p for x in lines for p in check(x, facts, articles)))
