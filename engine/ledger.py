#!/usr/bin/env python3
"""engine/ledger.py — every agent's creative audit trail, and cooldowns so nothing comes back too soon ("AI robotism").

    python3 engine/ledger.py check <slug>     → audit/ledger.txt; exit 1 if a choice is back before its cooldown
    python3 engine/ledger.py record <slug>    → appends what the reel used to studio/ledger/<agent>.json (once the editor
                                                accepts a section / the reel; re-recording a slug replaces its entry)
    python3 engine/ledger.py backfill [skip…] → records every existing studio reel, oldest first (skip = reels in progress)
    python3 engine/ledger.py show <agent>     → the agent's trail, newest first

Editor 2026-11-10: "each agent should have their own audit trail and logs of what type of creative material, assets,
colours, transitions they used earlier, and a check how frequently they can use it again, to avoid repeat AI robotism."

What each agent's trail holds (read off the reel's own files — nothing is self-reported):
  director      hook moves by FAMILY (leader/impact/ground/exit; studio/hook-motifs.json), theme, background, caption
                style, signature device, novelty devices, B-roll kinds, reel-local shot names
  colorist      accent hue family, accent hex, ground family (dark/light/tinted), grade character (split-tone direction,
                grain, vignette)
  transitioner  the named curves that carried most hand-offs, the hook exit family
  pacer         rhythm signature (hits per 10 s bucket · gap variation bucket)
  storyteller   angle, hook-line opening pattern (first 3 words), CTA form, last-line pattern
  explainer-director  S2 language, turn device, carrier (shotlist.explainer)
  setpiece-director   S3 industry device, set-piece shot (shotlist.setpiece)
  film-style    the Lemo-Opuscar style a section was built in + its category (film-style.json; rule in engine/film_style.py)
Cooldowns (in reels; studio/ledger/cooldowns.json overrides): a value used within the last N reels fails the check.
"""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LED = ROOT / "studio/ledger"
COOLDOWNS = {
    "director": {"hook_leader": 8, "hook_impact": 8, "hook_ground": 6, "hook_exit": 5, "theme": 2, "background": 4, "caption_style": 3,
                 "signature": 6, "novelty": 6, "broll_kinds": 0, "local_shots": 6},
    "colorist": {"accent_family": 3, "accent": 10, "ground_family": 2, "grade": 2},
    "transitioner": {"handoff_curve": 2, "hook_exit": 5},
    "pacer": {"rhythm": 2},
    "storyteller": {"angle": 2, "hook_open": 5, "cta": 4, "last_line": 4},
    "explainer-director": {"language": 2, "turn_device": 4, "carrier": 3},       # S2 (studio/SECTIONS.md, T47)
    "setpiece-director": {"industry_device": 8, "set_piece": 8},                # S3 (studio/SETPIECES.md)
    "film-style": {"style": 0, "category": 0},   # trail only: engine/film_style.py check owns the rule (12 / 3 reels, editor --force)
}
AGENTS = list(COOLDOWNS)


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w%₹$ ]", " ", str(s).lower())).strip()


def j(p, default=None):
    try:
        return json.loads(Path(p).read_text())
    except Exception:  # noqa: BLE001
        return default


def families(txt):
    fam = {k: v for k, v in (j(ROOT / "studio/hook-motifs.json", {}).get("_families", {})).items() if not k.startswith("_")}
    t = norm(txt)
    return sorted({f for f, ws in fam.items() for w in ws if norm(w) in t}) or ([t[:40]] if t else [])


def hue_family(hexv):
    if not hexv or not str(hexv).startswith("#"):
        return None
    sys.path.insert(0, str(ROOT / "engine"))
    import color_check as cc
    L = cc.hex_lab(hexv)
    import math
    if (L[1] ** 2 + L[2] ** 2) ** 0.5 < 12:
        return "neutral"
    return cc.hue_name((math.degrees(math.atan2(L[2], L[1])) + 360) % 360)


def extract(slug):
    reel = ROOT / "studio/reels" / slug
    sl = j(reel / "shotlist.json", {}) or {}
    moves = (sl.get("opener") or {}).get("moves") or {}
    cap = sl.get("captions") or {}
    nov = [n.get("id") for n in sl.get("novelty", []) if isinstance(n, dict) and n.get("id")]
    local = sorted({s.get("type") for s in sl.get("shots", []) if (reel / "shots" / f"{s.get('type')}.js").exists()})
    d = {"hook_leader": families(moves.get("leader", "")), "hook_impact": families(moves.get("impact", "")),
         "hook_ground": families(moves.get("ground", "")), "hook_exit": families(moves.get("exit", "")),
         "theme": [sl.get("theme")] if sl.get("theme") else [], "background": [sl.get("background")] if isinstance(sl.get("background"), str) else [],
         "caption_style": [x for x in [cap.get("signature") or cap.get("capStyle")] if x] or ([n for n in nov if n.startswith("caption")][:1]),
         "signature": [sl.get("signature")] if isinstance(sl.get("signature"), str) else [], "novelty": nov,
         "broll_kinds": sorted({b.get("kind") for b in sl.get("broll", []) if isinstance(b, dict)}), "local_shots": local}
    col = j(reel / "color.json", {}) or {}
    g = col.get("grade_vf", "")
    m = re.search(r"colorbalance=([^,]+)", g)
    cb = dict(kv.split("=") for kv in m.group(1).split(":")) if m else {}
    sh = "warm" if float(cb.get("rs", 0)) > float(cb.get("bs", 0)) else "cool" if cb else "flat"
    hi = "warm" if float(cb.get("rh", 0)) > float(cb.get("bh", 0)) else "cool" if cb else "flat"
    ground = (col.get("ground") or [None])[0]
    gfam = None
    if ground:
        sys.path.insert(0, str(ROOT / "engine")); import color_check as cc
        Lg = cc.hex_lab(ground)[0]
        gfam = "dark" if Lg < 20 else "light" if Lg > 75 else "mid"
        gfam += "-" + (hue_family(ground) or "neutral")
    c = {"accent_family": [x for x in [hue_family(col.get("accent"))] if x], "accent": [col["accent"].lower()] if col.get("accent") else [],
         "ground_family": [gfam] if gfam else [], "grade": [f"shadows {sh} · highlights {hi}" + (" · grain" if "noise" in g else "") + (" · vignette" if "vignette" in g else "")] if g else []}
    tr = j(reel / "audit/transitions.json", {}) or {}
    ho = [mv.get("named") for mv in tr.get("moves", []) if mv.get("kind") == "hand-off" and mv.get("named")]
    top = max(set(ho), key=ho.count) if ho else None
    t = {"handoff_curve": [top] if top else [], "hook_exit": d["hook_exit"]}
    pc = j(reel / "audit/pacing.json", {}) or {}
    p = {"rhythm": [f"{int((pc.get('hits_per_10s') or 0) // 4 * 4)}-{int((pc.get('hits_per_10s') or 0) // 4 * 4 + 4)} hits/10s · gaps {'varied' if (pc.get('gap_cv') or 0) >= 0.45 else 'even'}"] if pc else []}
    sc = (reel / "script.md").read_text() if (reel / "script.md").exists() else ""
    field = lambda k: (re.search(rf"^{k}:\s*(.+)$", sc, re.M) or [None, ""])[1].strip()
    narr = sc.split("## Narration", 1)[-1] if "## Narration" in sc else ""
    first = re.sub(r"<[^>]+>|\[[^\]]+\]|\{[^|}]*\||\}|\*", "", narr).strip().split(".")[0] if narr else ""
    s = {"angle": [norm(field("ANGLE")).split(" ")[0]] if field("ANGLE") else [], "hook_open": [" ".join(norm(first).split()[:3])] if first else [],
         "cta": [norm(field("CTA"))[:60]] if field("CTA") else [], "last_line": [" ".join(norm(field("LAST LINE")).split()[:3])] if field("LAST LINE") else []}
    ex, sp = sl.get("explainer") or {}, sl.get("setpiece") or {}
    e = {"language": [ex["design_language"]] if ex.get("design_language") else [],
         "turn_device": [" ".join(norm(ex["turn_device"]).split()[:4])] if ex.get("turn_device") else [],
         "carrier": [(j(ROOT / "studio/design-languages.json", {}) or {}).get("languages", {}).get(ex.get("design_language"), {}).get("carrier", "")[:40]] if ex.get("design_language") else []}
    q = {"industry_device": [" ".join(norm(sp["device"]).split()[:4])] if sp.get("device") else [], "set_piece": [sp["shot"]] if sp.get("shot") else []}
    import film_style
    return {"director": d, "colorist": c, "transitioner": t, "pacer": p, "storyteller": s, "explainer-director": e, "setpiece-director": q,
            "film-style": film_style.extract(slug)}


def trail(agent):
    return j(LED / f"{agent}.json", {"agent": agent, "reels": []}) or {"agent": agent, "reels": []}


def cooldowns():
    over = j(LED / "cooldowns.json", {}) or {}
    return {a: {**COOLDOWNS[a], **over.get(a, {})} for a in AGENTS}


def check(slug, write=True):
    cur = extract(slug)
    cd = cooldowns()
    rows, fails = [], 0
    for a in AGENTS:
        hist = [r for r in trail(a)["reels"] if r["slug"] != slug and not r["slug"].startswith(slug + "__")]
        for key, n in cd[a].items():
            if not n:
                continue
            mine = [v for v in cur[a].get(key, []) if v]
            for v in mine:
                for back, r in enumerate(reversed(hist[-n:]), 1):
                    if v in (r["used"].get(key) or []):
                        fails += 1
                        rows.append(f"✗ {a} · {key} '{v}' — used {back} reel(s) ago in {r['slug']} (cooldown {n})")
                        break
    txt = (f"{'PASS' if not fails else 'FAIL'} · creative ledger · {slug} · {fails} repeat(s) inside cooldown\n" + "\n".join(rows)
           + ("\n" if rows else "") + "· cooldowns (reels): " + "; ".join(f"{a} " + ", ".join(f"{k} {v}" for k, v in cd[a].items() if v) for a in AGENTS) + "\n")
    if write:
        reel = ROOT / "studio/reels" / slug
        (reel / "audit").mkdir(exist_ok=True)
        (reel / "audit/ledger.txt").write_text(txt)
        (reel / "audit/ledger.json").write_text(json.dumps({"pass": not fails, "used": cur, "repeats": rows}, indent=1, ensure_ascii=False) + "\n")
    return not fails, txt


def record(slug, when=None):
    cur = extract(slug)
    LED.mkdir(parents=True, exist_ok=True)
    for a in AGENTS:
        t = trail(a)
        t["reels"] = [r for r in t["reels"] if r["slug"] != slug] + [{"slug": slug, "date": when or datetime.now(timezone.utc).strftime("%Y-%m-%d"), "used": cur[a]}]
        (LED / f"{a}.json").write_text(json.dumps(t, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ recorded {slug} in studio/ledger/{{{','.join(AGENTS)}}}.json")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("check", "record", "backfill", "show"):
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "backfill":
        skip = set(sys.argv[2:])            # reels still in progress: they get checked, not recorded
        reels = sorted((p.parent for p in ROOT.glob("studio/reels/*/shotlist.json")), key=lambda p: p.joinpath("shotlist.json").stat().st_mtime)
        for r in [r for r in reels if r.name not in skip]:
            record(r.name, datetime.fromtimestamp(r.joinpath("shotlist.json").stat().st_mtime, timezone.utc).strftime("%Y-%m-%d"))
        return
    if cmd == "show":
        for r in reversed(trail(sys.argv[2])["reels"]):
            print(r["date"], r["slug"], json.dumps({k: v for k, v in r["used"].items() if v}, ensure_ascii=False))
        return
    slug = sys.argv[2]
    if cmd == "record":
        return record(slug)
    ok, txt = check(slug)
    print(txt.rstrip())
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
