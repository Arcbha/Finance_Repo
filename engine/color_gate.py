#!/usr/bin/env python3
"""engine/color_gate.py — IRON GATE: colour belongs to the colorist (editor, 2026-11-24).

    python3 engine/color_gate.py <reel or carousel folder | studio slug>      exit 0 = pass, 1 = blocked

Unless the editor gave the palette, every colour on screen is the colorist's. Claude Code, the directors, the builders and the
OpenCode agents never pick a hex, gradient, tint or grade themselves — not for a reel, a carousel, a slide, an end screen or a fix.
Wired into: engine/render.py final · engine/carousel.py · engine/poster.py render · scripts/audit.mjs (Remotion reels) · standalone reels' encode scripts ·
engine/color_check.py. A block names every colour that has no approval, so it goes back to the colorist ("approve <dir>").

Passes only when:
  1. <dir>/color.json exists,
  2. its "chosen_by" is "colorist" — or "editor" together with "editor_palette" (the editor's own words / hexes, verbatim),
  3. no palette seed copied whole and no palette the editor rated "wrong" (engine/palette_seeds.py check — editor 2026-11-29),
  4. every non-neutral colour in the build sources (#hex, 0xhex, rgb(), rgba()) appears in a TOKEN field of color.json (prose fields —
     signals, why, notes — approve nothing). Neutrals (black, white, greys within 12 levels of chroma) are free. Sources: index.html, *.js, *.css, shotlist.json, carousel.json, reel.json, Reel.tsx, poster.html, poster.json, shots/*, recipes/* — not backups (v<n>.html).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEX = re.compile(r"(?:#|\b0x)([0-9a-fA-F]{6}|(?<=#)[0-9a-fA-F]{3})\b")
PROSE = {"signals", "why", "notes", "rejected", "replaced", "history", "previous", "reads", "seeds"}   # words, not approvals (seeds: Coolors raw material, engine/palette_seeds.py)
RGB = re.compile(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})")
SRC_NAMES = {"index.html", "shotlist.json", "carousel.json", "reel.json", "Reel.tsx", "poster.html", "poster.json", "flow.json"}
SKIP = re.compile(r"^v\d+[a-z]?\.html$")


def colours(text):
    out = set()
    for h in HEX.findall(text):
        h = h.lower()
        if len(h) == 3: h = "".join(c * 2 for c in h)
        out.add(h)
    for r, g, b in RGB.findall(text):
        r, g, b = (min(255, int(v)) for v in (r, g, b))
        out.add(f"{r:02x}{g:02x}{b:02x}")
    return out


def neutral(h):
    r, g, b = int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16)
    return max(r, g, b) - min(r, g, b) <= 12


def resolve(arg):
    p = Path(arg)
    if p.is_dir(): return p.resolve()
    for base in ("studio/reels", "studio/carousels", "studio/posters", "studio/flowviz", "reels"):
        q = ROOT / base / arg
        if q.is_dir(): return q
    sys.exit(f"✗ color gate: no folder {arg}")


def sources(d):
    files = [d / n for n in SRC_NAMES if (d / n).exists()]
    files += [f for f in d.glob("*.js") if f.name not in ("render.cjs",)] + list(d.glob("*.css"))
    files += [f for f in (d / "shots").glob("*") if f.suffix in (".js", ".html", ".json", ".css")] if (d / "shots").is_dir() else []
    files += list((d / "recipes").glob("*.py")) if (d / "recipes").is_dir() else []          # a poster's own layer recipes
    return [f for f in files if not SKIP.match(f.name)]


def gate(d):
    """→ (ok, lines)"""
    cj = d / "color.json"
    if not cj.exists():
        return False, [f"✗ COLOR GATE · {d.name}: no color.json — the colorist has not chosen this palette. Run the colorist "
                       f"(\"choose {d.name}\") before building; Claude Code may not pick colours itself."]
    raw = cj.read_text()
    try: spec = json.loads(raw)
    except json.JSONDecodeError as e: return False, [f"✗ COLOR GATE · color.json is not valid JSON: {e}"]
    by = spec.get("chosen_by")
    if by not in ("colorist", "editor"):
        return False, [f"✗ COLOR GATE · color.json \"chosen_by\" is {by!r} — must be \"colorist\" (or \"editor\" with \"editor_palette\")."]
    if by == "editor" and not str(spec.get("editor_palette") or "").strip():
        return False, ["✗ COLOR GATE · chosen_by \"editor\" needs \"editor_palette\": the editor's palette, verbatim."]
    try:                                                          # seeds are raw material: a copied seed / a "wrong" palette blocks
        sys.path.insert(0, str(ROOT / "engine")); import palette_seeds
        seed_bad = [r for ok, r in palette_seeds.check_rows(d) if not ok]
    except Exception:
        seed_bad = []
    if seed_bad:
        return False, [f"✗ COLOR GATE · {d.name}: back to the colorist —"] + [f"    {r}" for r in seed_bad]
    approved = colours(json.dumps({k: v for k, v in spec.items() if k not in PROSE}))
    bad = {}
    for f in sources(d):
        for h in colours(f.read_text(errors="ignore")):
            if h not in approved and not neutral(h): bad.setdefault(h, set()).add(f.name)
    if bad:
        rows = [f"✗ COLOR GATE · {len(bad)} colour(s) in the build that the {by} never approved — send them to the colorist "
                f"(\"approve {d.name}\": keep → add to color.json \"approved\", or replace with a token):"]
        rows += [f"    #{h}  ({', '.join(sorted(fs))})" for h, fs in sorted(bad.items())]
        return False, rows
    return True, [f"✓ COLOR GATE · {d.name}: palette by the {by}; every colour in the build is approved ({len(approved)} tokens)."]


def require(d):
    """for callers: print and exit 1 on a block"""
    ok, rows = gate(Path(d))
    print("\n".join(rows))
    if not ok: sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    require(resolve(sys.argv[1]))
