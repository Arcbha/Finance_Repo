"""One line of a slide against the one clause of its fact that it stands on (E-522). The word checks ask whether a fact holds a word anywhere,
so a fact that says "fell" of the price and "rally" of its reason let both "rose" and "fell" pass.

    opposite(text, refs)   the line goes up where its fact, at the same figure, goes down: refused
    promised(text, refs)   "will" beside a figure its fact only expects: refused
    unbacked(text, refs)   "will" no fact says of the same thing: advice
    unnamed(text, refs)    the word of people nobody names, told as settled: advice
    baseless(lines, refs)  a move whose base the fact gives and the slide leaves out: advice, asked once, stops nothing
    cover_base(slides, refs)  the same for the cover's own move, which a later slide has to answer

A figure is what ties a line to its clause. A line without one is left to the reader: tying it by its words refused true lines."""
import re

from meaning_words import MINUS, PLUS, UNSURE, VALUES, money

NUM = r"\d[\d,]*(?:\.\d+)?"
UP = r"rose|risen|rises?|rising|gain(?:s|ed|ing)?|jump(?:s|ed|ing)?|climb(?:s|ed|ing)?|surg(?:es?|ed|ing)|advanc(?:es?|ed|ing)|rall(?:ies|ied)|increas(?:es?|ed|ing)|grew|grows?|grown|soar(?:s|ed)?|up|higher|above"
DOWN = r"fell|falls?|fallen|falling|los(?:t|es?|ing)|drop(?:s|ped|ping)?|declin(?:es?|ed|ing)|slid(?:es?)?|slip(?:s|ped)?|slump(?:s|ed)?|plung(?:es?|ed)|decreas(?:es?|ed|ing)|tumbl(?:es?|ed)|sank|sinks?|shed|dip(?:s|ped)?|down|lower|below|(?:downside gap|gap[- ]down)|loss(?:es)?(?= of)"
STEADY = r"(?!(?<=up) to\b|(?<=down) to\b|(?<=higher) to\b|(?<=lower) to\b)"          # "up to 1%" is a limit; "rises to 92.41" goes up (E-528)
WAY = {k: re.compile(rf"(?i)(?<![\w-])(?:{x})(?![\w-]){STEADY}") for k, x in (("up", UP), ("down", DOWN))}
SENTENCE = re.compile(r"(?<=[.!?;])\s+|\n")
CLAUSE = re.compile(r",\s(?!\d{3})|\s(?:and|but|while|whereas|after|before|as|when|because|though|although|despite|versus|vs\.?|amid|against|compared with)\s", re.I)
NOT_SAID = re.compile(r"(?i)\b(?:not|no|never|without|whether|if|unless|cannot|usually)\b|n't\b|\?")
SURE = re.compile(r"(?i)\b(?:will|must|shall|agreed to|due (?:on|to)|scheduled|approved|effective|revised|is to|are to|from \d{1,2} [A-Z][a-z]+ 20\d\d)\b")
WILL = re.compile(r"(?i)\bwill (?!not\b|have to\b)(?:\w+ )?[a-z]{3,}")
READ = re.compile(r"(?i)will (?:\w+ )?(?:show|tell|say|reveal|decide|watch|matter|depend|meet|consider|learn|want|know|weigh)")          # where a thing can be read, no event
ASKED = re.compile(r"(?i)\b(?:whether|if|how|what|when|where|who|which|why|until|unless|once|cannot assume)\b[^.!?;]*$")


FROM_TO = re.compile(rf"(?i)\bfrom (?:about |nearly )?[₹$]?(?P<a>{NUM})(?P<u>%| lakh crore| crore| lakh| million| billion|)(?![\w%])[^.;₹$\d]{{0,30}}(?:\b20\d\d )?to (?:about |nearly |over )?[₹$]?(?P<b>{NUM})(?P<v>%| lakh crore| crore| lakh| million| billion|)(?![\w%,.]*\d)")
CURRENCY = re.compile(r"(?i)\b(?:rupee|dollar|yen|euro|currency|paise)\b")          # "gained from 92.79 to 92.71": fewer rupees to the dollar


def plain(text):
    return VALUES.sub("", str(text or "")).replace("*", "").replace("’", "'")


def figures(text):
    """the figures that can name a clause: an amount, a share or a level. A small count, a year and the 50 of "Nifty 50" stand in many clauses"""
    return {(n, unit) for n, unit, coin, _ in money(text) if unit or coin or n != int(n) or n >= 1000 and not 1990 <= n < 2100}


OR_SHARE = re.compile(rf", or ({NUM}\s?%),?")          # "jumped ₹1,997, or 1.61%, to ₹1,26,400" is one clause


def ways(text):
    """[(figures, way, word, clause)] of each clause with a figure that goes one way only"""
    out = []
    for sent in SENTENCE.split(MINUS.sub("down ", PLUS.sub("up ", OR_SHARE.sub(r" or \1", plain(text))))):
        for clause in CLAUSE.split(sent):
            hit = {w: rx.search(clause) for w, rx in WAY.items()}
            figs = figures(clause)
            if figs and bool(hit["up"]) != bool(hit["down"]) and not NOT_SAID.search(clause):
                way = "up" if hit["up"] else "down"
                out.append((figs, way, hit[way][0], clause.strip()))
    return out


def crossed(text):
    """a line whose own two figures say the other way: "They fell from 27 crore in September to 28 crore by December"."""
    out = []
    for sent in SENTENCE.split(plain(text)):
        for m in () if CURRENCY.search(sent) else FROM_TO.finditer(sent):
            a, b = (float(m[k].replace(",", "")) for k in ("a", "b"))
            hit = {w: rx.search(sent[:m.start()].split(",")[-1]) for w, rx in WAY.items()}
            if m["u"].lower() == m["v"].lower() and a != b and bool(hit["up"]) != bool(hit["down"]) and bool(hit["up"]) != (b > a):
                out.append(f"“{(hit['up'] or hit['down'])[0]}” can't be “{m[0]}”")
    return out


def opposite(text, refs):
    theirs, out = [x for r in refs for x in ways(r)], crossed(text)
    for figs, way, word, clause in ways(text):
        # every clause of the facts that shares the most figures with the line; one that agrees clears it
        near = [(len(figs & f), w, c) for f, w, _, c in theirs if figs & f]
        best = [x for x in near if x[0] == max(n for n, *_ in near)]
        if best and all(w != way for _, w, _ in best):
            out.append(f"“{clause[:70]}” says “{word}” where its source says “{best[0][2][:90]}”")
    return out


def promised(text, refs):
    told, out = [s for r in refs for s in SENTENCE.split(plain(r))], []
    for sent in SENTENCE.split(plain(text)):
        m, figs = WILL.search(sent), figures(sent)
        if not m or "?" in sent or ASKED.search(sent[:m.start()]):
            continue
        same = [s for s in told if figs & figures(s)]
        maybe = next((h for rx in (UNSURE, r"(?:estimat\w+|forecast\w*|predict\w*)") for s in same if (h := re.search(rf"(?i)\b{rx}", s))), None)
        if maybe and not any(SURE.search(s) for s in same):
            out.append(f"“{m[0]}” where its source says “{maybe[0]}”")
    return out


def subject(text):
    return {w.lower()[:6] for w in re.findall(r"[A-Za-z][A-Za-z&-]{3,}", text)} - {x[:6] for x in COMMON}


COMMON = "will could would might must shall have been this that with from they their them these those than more less after before company companies share shares stock investors indian india".split()


def unbacked(text, refs):
    """a "will" that no fact of the slide says as sure of the same thing: advice, since a true line may word it freely"""
    told = [s for r in refs for s in SENTENCE.split(plain(r)) if SURE.search(s)]
    for sent in SENTENCE.split(plain(text)):
        m = WILL.search(sent)
        if m and "?" not in sent and not ASKED.search(sent[:m.start()]) and not READ.match(m[0]) and not any(len(subject(sent) & subject(s)) >= 2 for s in told):
            return [f"“{m[0]}” is told as certain and its fact does not say so: say could, may or is expected to"]
    return []


UNNAMED = re.compile(r"(?i)\b(?:(?:an?|one|two|three|four|several|some|many) )?(?:[a-z]+ )?(?:(?:person|people|sources?|officials?|bankers?|executives?) (?:familiar with|aware of|close to|with (?:direct )?knowledge of)"
                     r"|(?:people|sources|officials|bankers|executives) (?:said|told|who (?:asked|declined))|(?:an?|one) (?:person|source|official|banker|executive) (?:said|told|who (?:asked|declined)))\b")
ATTRIBUTED = re.compile(r"(?i)\b(?:reported(?:ly)?|reports?|according to|said to|(?:person|people|sources?|officials?|bankers?|executives?)\b[^.;]{0,60}?\b(?:says?|said|told))\b")


def unnamed(text, refs):
    """what people nobody names have said, told as settled (E-529): advice"""
    m = next((m for r in refs if (m := UNNAMED.search(plain(r)))), None)
    return [f"told as settled, while its fact rests on “{m[0].strip()}”: say that it is reported, or who said it"] if m and not ATTRIBUTED.search(plain(text)) else []


# the base in a fact's own words, and which span it measures: a weekly comparison is no base for a daily move
SPAN = {"open": r"\bopen(?:ing)?\b", "week": r"\bweek", "month": r"\bmonth", "quarter": r"\bquarter|\bhalf\b", "year": r"\byear|\byoy\b|\bannual|\bFY ?\d\d",
        "day": r"\b(?:previous|prior|last|preceding) (?:day|session|clos)|\b(?:mon|tues|wednes|thurs|fri)day'?s?\b[^.;]{0,20}\bclos|\bday(?:'s)? (?:before|earlier)|\bday-on-day"}
SPAN = {k: re.compile("(?i)" + v) for k, v in SPAN.items()}
BASE = re.compile(rf"(?i)\b(?:from|below|above|over|than|versus|vs\.?|against|compared with) (?!(?:₹|\$)?\d)((?:(?!\b(?:and|but|after)\b)[^.,;()]){{3,60}}?(?:\b(?:of|at) (?:₹|\$)?{NUM}|(?=[.,;()]|\s(?:and|but|after)\b|$)))|\b((?:week|month|quarter|year)-on-(?:week|month|quarter|year))\b")


def spans(text):
    return {k for k, rx in SPAN.items() if rx.search(text)}


def moves(text):
    """[(figure as printed, its number)] told as going up or down in a line"""
    out = []
    for sent in SENTENCE.split(MINUS.sub("down ", PLUS.sub("up ", plain(text)))):
        for clause in CLAUSE.split(sent):
            if any(rx.search(clause) for rx in WAY.values()):
                out += [(m[0].strip(), m[0].replace(",", "").replace(" ", "")) for m in re.finditer(rf"[₹$]\s?{NUM}(?!\s?%| ?(?:lakh|crore|million|billion|trillion))|(?<!\bto )(?<!\bat )(?<![\d.,]){NUM}\s?%", clause)]          # "ended at 7.2115%" is a level
    return out


def base(value, refs):
    """the first base behind this very figure in its own sentence of the facts"""
    for r in refs:
        for sent in SENTENCE.split(plain(r)):
            at = re.search(rf"(?<![\d.]){re.escape(value)}(?![\d.]*\d)", sent.replace(",", "").replace(" %", "%"))
            for m in BASE.finditer(sent.replace(",", "").replace(" %", "%"), at.end() if at else 0) if at else ():
                got = (m[1] or m[2]).strip()
                if spans(got):
                    return got
    return ""


def baseless(lines, refs):
    whole = " ".join(plain(x) for x in lines)
    told = {re.sub(r"[^\d.]", "", x[0]).rstrip(".") for x in re.finditer(rf"[₹$]\s?{NUM}", whole)}
    for line in lines:
        for said, value in moves(line):
            b = base(value, refs)
            price = re.search(rf"(?:₹|\$)({NUM})", b)
            if b and (value.endswith("%") or price) and not (price and price[1] in told) and not spans(b) & spans(whole):
                return [f"{said} is told as a move and the slide never says from where: its fact gives “{b}”"]
    return []


def cover_base(slides, refs):
    """slides: the printed lines of each slide, the cover first"""
    if len(slides) > 1:
        for said, value in moves(" ".join(slides[0])):
            b = base(value, refs) if value.endswith("%") else ""
            if b and not any(value in plain(" ".join(s)).replace(" %", "%") and spans(b) & spans(plain(" ".join(s))) for s in slides[1:]):
                return [f"the cover tells {said} and no slide says from where: its fact gives “{b}”"]
    return []
