"""Shared offline checks. No model calls, new orders or publishing."""
import re


def tender_issues(slides, pack):
    """When the source gives two tender scenarios, keep each condition beside its figure."""
    from deal_words import texts
    rows = list(pack.values() if isinstance(pack, dict) else pack or [])
    pct = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)\s*(?:%|per cent\b|percent\b)", re.I)
    cases = {}
    for row in rows:
        if row.get("status", "OK") != "OK" or not row.get("rests"):
            continue
        body = row["text"].replace(row["rests"], "")
        before = pct.findall(body)
        after = [x for x in pct.findall(row["rests"]) if x not in before]
        if len(before) != 2 or not after or not full(row["rests"]) or not re.search(r"stake|holding|ownership", body, re.I):
            continue
        if float(after[0]) > float(before[-1]) > float(before[0]) and re.search(r"(?i)tender|open offer",row["rests"]):
            cases[row["id"]] = (before[-1], after[0])
    for n, slide in enumerate(slides, 1):
        cites = slide.get("cite")
        cites = cites if isinstance(cites, list) else [cites]
        text = " ".join(x for _, _, x in texts(slide))
        for key, values in cases.items():
            if key not in cites and (len(cases) != 1 or not re.search(r"(?i)stake|ownership|hold|own|share|tender", text)):
                continue
            for k, val in enumerate(values):
                if val not in pct.findall(text):
                    continue
                # Never let another slide or generic approval satisfy the condition.
                parts = re.split(r"(?<=[.!?])\s+|[;]|,?\s+(?:whereas|but|versus)\s+", text)
                for part in parts:
                    figures = pct.findall(part)
                    if val not in figures:
                        continue
                    if values[1-k] in figures or not (full(part) if k else none(part)) or (none(part) if k else full(part)):
                        yield n, f"{val}% needs its own {'full' if k else 'zero'} open-offer take-up condition here. Omit the figure if space is short."
                        break


def full(text):
    return re.search(r"(?i)\b(?:all|entire|every(?:one|body)?|full)\b[^.;]{0,55}\b(?:sell\w*|tender\w*|taken up|take.up|accept\w*|subscribed|sold)\b", text)


def none(text):
    return re.search(r"(?i)\b(?:no(?:body|ne)?|zero|without any|no.one)\b[^.;]{0,36}\b(?:sell\w*|tender\w*|accept\w*|take.up|sold)\b", text)


def stronger(own, options, surprise):
    """Prefer a concrete consequence over an isolated extension, within the validated shortlist."""
    from claims import stems
    time = re.compile(r"(?i)\b(?:another year|one more year|extra year|extension|deadline extended|gets? more time)\b")
    if not time.search(own["heading"]) or not surprise:
        return options
    def payoff(o):
        h = o["heading"]
        return bool(o.get("dek") and not time.search(h)
                    and len(stems(h) & stems(surprise)) >= 2
                    and re.search(r"(?i)\b(?:majority|fewer|more than|above|below|over|half|\w+ in \w+|\d+(?:\.\d+)?%)", h)
                    and re.search(r"(?i)\b(?:until|deadline|extension|extended|another year|extra year|one more year)\b", o["dek"]))
    # Keep the original shortlist boundary and the planner's order within each group.
    return sorted(options, key=lambda o: not (o["rank"] <= 2 and payoff(o)))


def art_value(option):
    """Preserve the stronger existing illustration when choosing which slot to convert to a factual control."""
    art = option.get("art") or {}
    order = art.get("order") or {}
    borrow = order.get("borrow") or {}
    if not order.get("shows"):
        return 0
    translated = art.get("ref") and all(borrow.get(k) for k in ("from", "technique", "seen"))
    return 1 + int(bool(translated)) + int(bool(order.get("relations") and order.get("visible")))


def repeated(order, earlier):
    """Palette and rationale do not change the physical scene."""
    def signature(o):
        return tuple(" ".join(str(o.get(k) or "").lower().split()) for k in ("shows", "setting", "crop", "surface", "light"))
    sig = signature(order)
    return bool(sig[0] and sum(bool(x) for x in sig) >= 3 and any(signature(old) == sig for old in earlier))


def scene_conflict(slides, n, order, by):
    earlier = [by.get(i) or s.get("pictureOrder") or {} for i, s in enumerate(slides[:n-1], 1) if i > 1]
    return repeated(order, earlier)
