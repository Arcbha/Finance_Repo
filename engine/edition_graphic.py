"""Compile an editorial row block into the only allowed graphic on slides 2–3."""

import html
import re
from decimal import Decimal

SERIES = {"compare", "before-after", "markets", "allocation", "revenue", "margin"}
STEPS = {"timeline", "rates", "business"}


def geometry(slide, n):
    rows = slide.get("rows")
    kind = slide.get("graphic", "compare")
    if (
        n not in (2, 3)
        or slide.get("block") != "rows"
        or not isinstance(rows, list)
        or not 2 <= len(rows) <= 4
    ):
        raise ValueError("use 2–4 rows on slide 2 or 3")
    if kind not in SERIES | STEPS or not slide.get("cite") or not str(slide.get("comparison") or "").strip():
        raise ValueError("choose a supported graphic, cite and comparison reason")
    if kind == "before-after" and len(rows) != 2:
        raise ValueError("before-after needs exactly two dated rows")
    names = set()
    values = []
    units = set()
    for row in rows:
        if not isinstance(row, dict) or row.get("change"):
            raise ValueError("use name and value only")
        name = row.get("name")
        label = row.get("value")
        if (
            not isinstance(name, str)
            or not name.strip()
            or name.casefold().strip() in names
            or len(name) > 32
        ):
            raise ValueError("use distinct short row names")
        names.add(name.casefold().strip())
        if not isinstance(label, str) or not label.strip() or len(label) > 44:
            raise ValueError("supply a short value string")
        if kind in STEPS:
            continue
        match = re.fullmatch(r"([+−-]?)(₹?)(\d{1,12}(?:\.\d{1,4})?)(%?)", label)
        if not match or match[2] and match[4]:
            raise ValueError("use plain, ₹ or % values without grouping")
        sign, currency, amount, pct = match.groups()
        unit = currency or pct
        if sign and kind not in ("markets", "margin"):
            raise ValueError("signed moves require markets or margin")
        if kind in ("markets", "margin") and unit != "%":
            raise ValueError("markets and margin use percentages")
        units.add(unit)
        values.append(Decimal(amount) * (-1 if sign in ("-", "−") else 1))
    if kind in STEPS:
        return [(None, None)] * len(rows)
    if len(units) != 1:
        raise ValueError("use matching units")
    if kind in ("allocation", "revenue"):
        if units != ({"₹"} if kind == "allocation" else {"%"}) or sum(values) != 100:
            raise ValueError("allocation must total ₹100 and revenue shares must total 100%")
        return [(0, float(v)) for v in values]
    if len(set(values)) == 1:
        raise ValueError("no difference to plot")
    signed = kind in ("markets", "margin")
    peak = max(map(abs, values))
    widths = [float(abs(v) / peak) * (50 if signed else 100) for v in values]
    return [((50 - w if v < 0 else 50) if signed else 0, w) for v, w in zip(values, widths)]


def bars(slide, n):
    kind = slide.get("graphic", "compare")
    lines = []
    plan = geometry(slide, n)
    for row, (left, width) in zip(slide["rows"], plan):
        mark = "" if width is None else f'<span><i style="left:{left:.6f}%;width:{width:.6f}%"></i></span>'
        lines.append(
            f"<div><b>{html.escape(row['name'])}</b><strong>{html.escape(row['value'])}</strong>{mark}</div>"
        )
    return f'<div class="g-body g-comparison viz-{kind}">' + "".join(lines) + "</div>"


def check_render(slide, n, actual):
    plan = geometry(slide, n)
    if len(actual) != len(plan):
        return False
    for row, expected, r in zip(slide["rows"], plan, actual):
        if r[:2] != [row["name"], row["value"]] or not r[4] or r[5] != slide.get("graphic", "compare"):
            return False
        for a, b in zip(r[2:4], expected):
            if a != b and (a is None or b is None or abs(a - b) > 0.03):
                return False
    return True
