#!/usr/bin/env python3
"""engine/cover_quality.py — the creative answer's production checks, before any picture is bought (PR 5, plan of 2026-12-21:
"Validate typography, overlap, contrast and missing content before purchasing artwork").

premarket-2026-12-21 (codex brief R1): the cover's headline was set in four lines at 100 px, each line 12 px into the next, the
heading-to-body gap was 18 px where 32 is the minimum, 100 px is not on the type ladder, slide 3 printed a Python list, and the
subtitle sat on the doodle marks. USD 0.15 of Seedream was spent before the final audit caught what the spec already showed.
creative_director.problems() runs these on Opus's answer, so a failing answer goes back in its one repair, and cover_build only
buys pictures for a spec that passes. cover_build.problems / preflight (geometry and the browser-set lines) still run after.

  problems(spec, color) -> [lines]    every check below, per option

One shared implementation (Archit, 2026-12-21: Codex builds the deterministic validators, Claude wires them into the gates):
the ladder is carousel.ladder_problems, the geometry is cover_build.box, the contrast is cover_build.lum / contrast_l. Only the
cover's role rules (which block is which tier) and the spec-level wiring live here.
  python3 engine/cover_quality.py <cover-spec.json> <color.json>

Checks (per option):
  Printing text     claim.lines, dek.lines and label.text are plain strings, no Python list/dict repr (R1.1, R1.2)
  Missing content   a claim and a dek, no blank line
  Type ladder       the audit's own carousel.ladder_problems, plus the roles: label 28 · dek 44 · claim 96 or one hero ≥ 118
  Spacing           label → claim and claim → dek ≥ 32 px; claim line height ≥ 1.0 (lines never overlap)
  Contrast floor    each ink token against the ground (or the scrim plate the engine puts under text on busy art):
                    ≥ 3:1 at 96 px and above, ≥ 4.5:1 below (R1.4). The final render is still measured by the audit.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

HERO = 118                                          # carousel.ladder_problems: any ONE size ≥ 118 is the hero
GAP = 32                                           # house minimum between stacked blocks (spacing.py, R1.3)
REPR = re.compile(r"^\s*[\[\{]['\"]|['\"][\]\}]\s*$")
HEX = re.compile(r"^#?([0-9A-Fa-f]{6})$")
RGBA = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([\d.]+))?\s*\)")


def rgb(value, under=(255, 255, 255)):
    """#RRGGBB or rgba() (composited over `under`) → (r, g, b); None if unreadable"""
    if isinstance(value, list):
        value = value[0] if value else None
    if not isinstance(value, str):
        return None
    m = HEX.match(value.strip())
    if m:
        h = m.group(1)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = RGBA.match(value.strip())
    if m:
        a = float(m.group(4)) if m.group(4) else 1.0
        return tuple(round(int(m.group(i + 1)) * a + under[i] * (1 - a)) for i in range(3))
    return None


def contrast(a, b):
    import cover_build                            # one contrast implementation (cover_build.lum / contrast_l)
    return cover_build.contrast_l(cover_build.lum(a), cover_build.lum(b))


def _lines(block):
    if "lines" in block:
        return block.get("lines")
    return [block.get("text")] if "text" in block else []


def text_problems(oid, kind, block):
    out = []
    lines = _lines(block)
    if not isinstance(lines, list):
        return [f"{oid}: Printing text — {kind}.lines must be a list of strings (got {type(lines).__name__})"]
    for i, x in enumerate(lines, 1):
        if not isinstance(x, str):
            out.append(f"{oid}: Printing text — {kind} line {i} must be a string (got {type(x).__name__})")
        elif REPR.search(x):
            out.append(f"{oid}: Printing text — {kind} line {i} reads like code ({x[:40]!r}): plain words only")
        elif not x.strip():
            out.append(f"{oid}: Missing content — {kind} line {i} is blank")
    return out


def ladder(oid, blocks, least=None):
    """the audit's own ladder check (carousel.ladder_problems, gate "Type ladder") on the option's blocks, plus the cover's
    roles: the label is a tag (28), the dek is body (44), the claim is the heading (96) or the hero (≥ 118).
    least: the smallest headline this post's cover may carry (art_direction.least_headline), as at the preflight and the audit (E-673)"""
    import carousel
    tiers = carousel.TYPE_TIERS
    role = {"label": tiers["tag"], "dek": tiers["body"]}
    items = [{"px": b["size"], "text": " ".join(str(x) for x in _lines(b) or [])} for b in blocks.values()
             if isinstance(b.get("size"), (int, float))]
    out = [f"{oid}: Type ladder — {p}" for p in carousel.ladder_problems(items, least)]
    for k, want in role.items():
        size = (blocks.get(k) or {}).get("size")
        if isinstance(size, (int, float)) and abs(size - want) > 2:
            out.append(f"{oid}: Type ladder — {k} {size} px: the ladder says {want}")
    size = (blocks.get("claim") or {}).get("size")
    if isinstance(size, (int, float)) and size < HERO and abs(size - tiers["heading"]) > 3 and not (least and least <= size < tiers["heading"]):
        out.append(f"{oid}: Type ladder — claim {size} px: {tiers['heading']} (heading) or one hero size ≥ {HERO}")
    return list(dict.fromkeys(out))


def problems(spec, color, slug=None):
    import art_direction
    import cover_build
    least = art_direction.least_headline(slug)
    out = []
    ground = rgb((color or {}).get("ground")) or rgb((color or {}).get("base"))
    plate = rgb((color or {}).get("scrim"), ground or (255, 255, 255))
    for o in (spec or {}).get("options") or []:
        oid = o.get("id", "?")
        blocks = {k: o.get(k) for k in ("label", "claim", "dek") if isinstance(o.get(k), dict)}
        if o.get("leavesOut"):                               # set by art_direction.keeps_scope (switch 37)
            out.append(f"{oid}: Meaning — its words leave out {', '.join(o['leavesOut'])}")
        for k in ("claim", "dek"):
            if not blocks.get(k) or not _lines(blocks[k]):
                out.append(f"{oid}: Missing content — no {k}")
        for k, b in blocks.items():
            out += text_problems(oid, k, b)
            size = b.get("size")
            if not isinstance(size, (int, float)):
                if k != "label" or b.get("text"):
                    out.append(f"{oid}: Type ladder — {k} has no size")
                continue
            lh = b.get("lineHeight", b.get("line_height"))
            if k == "claim" and isinstance(lh, (int, float)) and lh < 1.0:
                out.append(f"{oid}: Spacing — claim line height {lh} < 1.0: its lines overlap")
            if ground and isinstance(size, (int, float)) and o.get("inkOn") != "picture":          # set by art_direction.open_order: its ground is the bought picture, measured there (cover_place.settled)
                need = 3.0 if size >= 96 else 4.5
                for name in {b.get("ink") or "type", b.get("emph")} - {None}:
                    ink = rgb(cover_build.ink(color, name)) if cover_build.ink(color, name) else None
                    if ink is None:
                        continue
                    best = max(contrast(ink, ground), contrast(ink, plate) if plate else 0)
                    if best < need:
                        out.append(f"{oid}: Contrast — {k} ink {name!r} is {best:.1f}:1 on the ground and the plate "
                                   f"(≥ {need}:1 at {size} px)")
        out += ladder(oid, blocks, least)
        boxes = {k: cover_build.box(b, k) for k, b in blocks.items() if isinstance(_lines(b), list) and _lines(b) and isinstance(b.get("size"), (int, float))}
        order = sorted(boxes.items(), key=lambda kv: kv[1][1])
        for i, (ka, a) in enumerate(order):
            for kb, b in order[i + 1:]:
                if not (a[0] < b[0] + b[2] and b[0] < a[0] + a[2]):
                    continue                 # side by side: no stacking gap between them
                gap = b[1] - (a[1] + a[3])
                if gap >= GAP:
                    continue
                out.append(f"{oid}: Spacing — {ka} → {kb} gap {gap} px (≥ {GAP}; {ka} ends at y {a[1] + a[3]}, "
                           f"{kb} starts at y {b[1]})")
                break
    return out


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    bad = problems(json.loads(Path(argv[0]).read_text()), json.loads(Path(argv[1]).read_text()))
    print("\n".join(f"✗ {b}" for b in bad) or "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
