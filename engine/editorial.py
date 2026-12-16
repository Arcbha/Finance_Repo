"""Reader-facing checks shared by cover options, posters and carousel audits."""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import re


def figures(line):
    # Ignore calendar years, index names (Nifty 50) and short bare integers.
    for match in re.finditer(r"(?<![\w.])([+-]?\d(?:,?\d)*(?:\.\d+)?)(\s*(?:%|per cent|points?\b|crore\b|lakh\b|bps\b))?", line.replace("−", "-"), re.I):
        raw, unit = match.groups()
        unit = (unit or "").strip().lower().replace("per cent", "%")
        value = Decimal(raw.rstrip(",").replace(",", ""))
        if not unit and "." not in raw and (abs(value) < 100 or 1900 <= value <= 2100):
            continue
        yield abs(value), "" if unit.startswith("point") else unit


def copy_issues(lines):
    lines = [" ".join(str(t).replace("*", "").split()) for t in lines if t]
    issues = []
    seen = {}
    def prose(line):
        return len(line.split()) >= 5 and not re.search(r"%\s+vs\s+(?:open|previous close)", line, re.I)

    for i, line in enumerate(lines):
        if re.search(r"\b(?:heat leaves (?:the )?chips?|(?:the )?chip is cooling|(?:AI|tech) trade let go|trigger got stuck)\b", line, re.I):
            issues.append(f"replace the metaphor with who did what: {line[:65]}")
        if re.search(r"\b(?:the )?(?:Fed|Federal Reserve) is (?:the )?(?:(?:US|U\.S\.|America)[’']?s? )?central bank\b", line, re.I):
            issues.append("remove the detached Fed definition or connect its rate decision to the market move")
        for key in figures(line):
            previous = seen.get(key)
            if previous is not None and previous != i and (prose(line) or prose(lines[previous])):
                issues.append(f"{key[0]} {key[1]} appears in both ‘{lines[previous][:44]}’ and ‘{line[:44]}’")
            seen[key] = i
    return issues


def market_issues(slug, slide, lines):
    """Verify explicitly labelled comparisons. A futures indication is never a cash open."""
    if not slug.startswith(("premarket-", "postmarket-")):
        return []
    pre = slug.startswith("premarket-")
    names = ["GIFT Nifty"] if pre else ["Nifty 50", "Sensex", "Bank Nifty"]
    issues = []
    for name in names:
        moves = slide.get("marketMoves")
        row = moves.get(name) if isinstance(moves, dict) else None
        if not isinstance(row, dict) or not re.search(r"\bF\d+\b", str(row.get("cite", ""))):
            issues.append(f"{name}: supply a cited marketMoves row")
            continue
        base = "previousClose" if pre else "open"
        try:
            start, end = (Decimal(str(row[k]).replace(",", "")) for k in (base, "value"))
            if not all(v.is_finite() and v > 0 for v in (start, end)):
                raise ValueError
            pct = ((end - start) * 100 / start).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
        except (KeyError, ValueError, InvalidOperation):
            issues.append(f"{name}: need positive {base} and value")
            continue
        label = "vs previous close" if pre else "vs open"
        sign = f"{pct:+.2f}%" if pct else "0.00%"
        # Require the number and its baseline beside the correct instrument.
        def matches(line):
            line = " ".join(line.replace(",", "").replace("−", "-").split()).lower()
            return (re.search(rf"\b{re.escape(name.lower())}\b", line)
                    and end in [v for v, unit in figures(line) if not unit]
                    and f"{sign} {label}" in line)
        if not any(matches(line) for line in lines):
            issues.append(f"{name}: show {end} and {sign} {label} together")
    return issues


async def inspect_cover(page, measured, final, scale):
    """Black/white renders locate glyphs even where white ink vanishes on white art."""
    from io import BytesIO
    from PIL import Image
    import numpy as np

    lines = [t for t in measured["texts"] if t["role"] not in ("object", "credit", "chrome")]
    issues = copy_issues([t["text"] for t in lines])
    if not lines:
        return issues + ["mark cover text with data-t for contrast measurement"]
    await page.evaluate("document.getAnimations().forEach(a => a.pause())")
    images = []
    for colour in ("black", "white", "transparent"):
        style = await page.add_style_tag(content=(
            "[data-t], [data-t] * { -webkit-text-fill-color: " + colour +
            " !important; text-shadow: none !important; transition: none !important; }"))
        images.append(Image.open(BytesIO(await page.screenshot())).convert("RGB"))
        await style.evaluate("e => e.remove()")
    images.append(Image.open(final).convert("RGB"))
    for t in lines:
        box = tuple(round(t[k] * scale) for k in ("l", "t", "r", "b"))
        if box[2] <= box[0] or box[3] <= box[1] or not t["text"]:
            continue
        black, white, bg, ink = [np.asarray(im.crop(box)) for im in images]
        mask = white[:,:,0].astype(int) - black[:,:,0] >= 210
        if not mask.any():
            issues.append(f"cannot verify visible ink for {t['text'][:35]}")
            continue

        def luminance(rgb):
            x = rgb[mask] / 255.
            return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055)**2.4) @ [.2126, .7152, .0722] + .05

        ratio = luminance(ink) / luminance(bg)
        minimum = 3 if t["px"] >= 72 else 4.5
        # Evaluate small neighbourhoods so a single obscured word fails a long paragraph.
        y, x = np.nonzero(mask)
        tile = max(32, round(t["px"] * 1.5)) * scale
        ids = (y // tile) * (mask.shape[1] // tile + 1) + x // tile
        counts = np.bincount(ids)
        bad = np.bincount(ids, weights=np.maximum(ratio, 1 / ratio) < minimum)
        if np.any((counts >= 24 * scale**2) & (bad > counts * .25)):
            issues.append(f"local contrast below {minimum}:1 on ‘{t['text'][:42]}’ — move the text off the artwork")
    return issues
