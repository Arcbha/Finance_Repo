#!/usr/bin/env python3
"""engine/film_style.py — choose a film style (Lemo-Opuscar library) for one section of a reel, and keep styles rotating.

    python3 engine/film_style.py suggest <slug> [--brief "text"] [--story a,b] [--sector x] [--section S2|S3] [--top 5]
        → ranks the 99 styles for this story; resting styles are listed apart with the reel count until they come back.
          Story/sector tags are read off the reel's own text (script.md, notes.md, news/inbox/<slug>/meta.json) unless given.
          Writes <reel>/film-style.suggest.json when the reel folder exists.
    python3 engine/film_style.py pick <slug> <style|none> --section S2|S3 --why "one line" [--force "editor's reason"]
        → writes <reel>/film-style.json (the decision). Refuses a style that is resting, reserved by another reel in
          progress, or already used by a sibling version, unless --force carries the editor's reason.
    python3 engine/film_style.py check <slug>     → audit line; exit 1 if no decision, or the pick breaks a rotation rule
    python3 engine/film_style.py record <slug>    → adds the pick to studio/ledger/film-style.json (when the editor accepts
                                                    the section; `ledger.py record` does the same for studio reels)
    python3 engine/film_style.py status           → recent picks, resting styles, most/never used, category balance
    python3 engine/film_style.py index            → refreshes the auto fields of studio/film-styles/fit.json from the library
    --carousel on suggest/pick/check/record → the piece is studio/carousels/<slug> (trail key "carousel:<slug>"). A piece may
    hold up to 2 picks (one per section, different styles AND categories); picking a section again replaces its pick.

Editor 2026-11-17: "choose and suggest the right animation for the required reel or story suitably … so that same style
is not repeated frequently." Skill: .claude/skills/film-style/SKILL.md. Library: studio/film-styles/STYLES.md.

Rotation (in reels, newest first; studio/ledger/cooldowns.json → "film-style" overrides):
  style     a style rests for 12 reels after it is used          (hard)
  category  a category rests for 3 reels                          (hard)
  reserved  a style picked by another reel still in progress      (hard — two reels in production can't share it; ≤ 21 days)
  siblings  versions <slug>-a/-b… never share a style or category (hard)
  frequency each use in the last 30 reels costs -1.5 in the ranking; a category used in the last 8 reels costs -0.5 per use
  explore   a style never used gets +0.75, so the library's breadth gets used (the library expands the horizon)
"""
import argparse, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "studio/film-styles/lemo-opuscar/styles"
FIT = ROOT / "studio/film-styles/fit.json"
LED = ROOT / "studio/ledger"
AGENT = "film-style"
COOLDOWN = {"style": 12, "category": 3}
FREQ_WINDOW, FREQ_COST, CAT_WINDOW, CAT_COST, EXPLORE = 30, 1.5, 8, 0.5, 0.75

# Vocabularies. A tag is inferred when any of its words occurs in the story text (word-boundary match, case-insensitive).
STORY = {
    "results": ["quarter", "q1", "q2", "q3", "q4", "results", "earnings", "net profit", "profit", "revenue", "ebitda", "margin", "pat", "guidance"],
    "price-move": ["shares", "stock", "rally", "rallied", "surge", "surged", "plunge", "plunged", "crash", "jumped", "fell", "slumped", "52-week", "upper circuit", "lower circuit", "record high"],
    "ipo": ["ipo", "listing", "listed", "subscription", "subscribed", "grey market", "gmp", "drhp", "anchor"],
    "deal": ["acquire", "acquires", "acquisition", "merger", "stake", "buyout", "deal", "takeover", "open offer", "funding", "invests"],
    "macro": ["rbi", "fed", "fomc", "repo", "inflation", "gdp", "interest rate", "rate cut", "rate hike", "bond yield", "yields", "rupee", "credit spreads", "fii", "fpi", "risk-off"],
    "commodity": ["crude", "oil", "brent", "gold", "silver", "copper", "sugar", "ethanol", "steel prices", "commodity", "lng"],
    "trade-geo": ["tariff", "tariffs", "sanction", "sanctions", "export", "exports", "import", "imports", "war", "strait", "shipping", "geopolitical", "trade deal"],
    "how-it-works": ["how", "business model", "makes money", "plant", "manufacturing", "capacity", "supply chain", "factory", "process", "capex"],
    "rivalry": ["rival", "rivals", "market share", "competitor", "competition", "versus", "vs", "duopoly"],
    "growth": ["expand", "expansion", "growth", "stores", "order book", "new plant", "scale up", "doubling", "fastest-growing"],
    "origin": ["founded", "history", "since", "legacy", "decades", "first ever", "anniversary"],
    "launch": ["launch", "launches", "unveil", "unveils", "new product", "rollout"],
    "policy": ["sebi", "budget", "regulation", "regulator", "policy", "government", "ban", "rule", "rules", "tax", "gst", "schedule"],
    "investigation": ["fraud", "probe", "allegation", "short seller", "default", "scam", "raid", "ed", "investigation", "bubble", "warns"],
    "concept": ["what is", "explained", "why", "compounding", "sip", "basis points", "spread", "alternatives", "aif"],
    "comparison": ["compared", "than", "versus", "highest since", "widest since", "vs"],
    "scale": ["billion", "trillion", "lakh crore", "largest", "biggest", "record"],
    "festive": ["diwali", "muhurat", "samvat", "akshaya tritiya", "dhanteras"],
}
SECTOR = {
    "banking": ["bank", "banks", "nbfc", "loan", "loans", "credit", "lender", "deposits", "bond", "bonds", "insurance"],
    "tech": ["ai", "software", "it services", "cloud", "google", "alphabet", "meta", "microsoft", "tech", "data centre", "data center"],
    "semis": ["chip", "chips", "semiconductor", "memory", "dram", "nand", "nvidia", "amd", "epyc", "tsmc", "cxmt"],
    "energy": ["power", "solar", "renewable", "ireda", "electricity", "oil", "crude", "refinery", "energy"],
    "auto": ["car", "cars", "ev", "vehicle", "vehicles", "two-wheeler", "auto"],
    "pharma": ["pharma", "drug", "drugs", "fda", "usfda", "api", "biotech", "hospital"],
    "consumer": ["fmcg", "retail", "food", "delivery", "zomato", "eternal", "blinkit", "consumer", "brand", "tiles"],
    "realestate": ["real estate", "housing", "cement", "tiles", "property", "realty"],
    "infra": ["infra", "infrastructure", "road", "port", "ports", "railway", "construction", "airport"],
    "telecom": ["telecom", "jio", "vodafone", "airtel", "5g", "tariff hike", "arpu"],
    "metals": ["steel", "aluminium", "copper", "gold", "metal", "metals", "mining", "zinc"],
    "agri": ["sugar", "ethanol", "crop", "fertiliser", "agri", "monsoon", "pla", "bioplastic"],
    "aviation-shipping": ["airline", "aviation", "shipping", "freight", "spacex", "launch vehicle"],
    "media": ["media", "broadcast", "ott", "streaming", "news channel"],
    "crypto": ["crypto", "bitcoin", "polymarket", "prediction market"],
    "markets": ["sensex", "nifty", "index", "nasdaq", "market", "markets", "investors"],
}


# Tags nearly every markets story carries: they count half, so the specific ones (commodity, pharma…) decide the ranking.
GENERIC = {"price-move", "comparison", "scale", "markets"}
MAX_PICKS = 2          # one piece (reel or carousel) may build at most two sections in film styles, different categories
RESERVE_DAYS = 21      # an unrecorded pick reserves its style this long (abandoned reels stop blocking)
TOP_PER_CATEGORY = 2   # the shortlist shows a range of looks, not four takes on one category


def j(p, default=None):
    try:
        return json.loads(Path(p).read_text())
    except Exception:  # noqa: BLE001
        return default


def fit():
    d = j(FIT)
    if not d:
        sys.exit(f"✗ {FIT.relative_to(ROOT)} missing — run: python3 engine/film_style.py index")
    return d["styles"]


def name_of(key):
    return key.split(":", 1)[1] if key.startswith("carousel:") else key


def reel_dir(slug, must=False):
    """A piece's folder. Reels: studio/reels/<slug> or reels/<slug>. Carousels: key 'carousel:<slug>' → studio/carousels/<slug>."""
    bases = ("studio/carousels",) if slug.startswith("carousel:") else ("studio/reels", "reels")
    for base in bases:
        p = ROOT / base / name_of(slug)
        if p.is_dir():
            return p
    if must:
        sys.exit(f"✗ no folder for '{slug}' (looked in {', '.join(b + '/' for b in bases)})")
    return None


def picks_of(d):
    """film-style.json → list of picks. A piece holds one pick per section (a carousel or reel may have S2 and S3);
    the old single-pick shape {style, …} still reads."""
    if not d:
        return []
    if isinstance(d.get("picks"), list):
        return [p for p in d["picks"] if p.get("style") and p["style"] != "none"]
    return [d] if d.get("style") and d["style"] != "none" else []


def story_text(slug, brief=""):
    parts = [brief]
    r = reel_dir(slug)
    for p in ([r / "script.md", r / "notes.md", r / "storyboard.md"] if r else []) + [ROOT / "news/inbox" / name_of(slug) / "meta.json"]:
        if p.exists():
            t = p.read_text(errors="ignore")
            if p.suffix == ".json":
                m = j(p, {}) or {}
                t = " ".join(str(m.get(k, "")) for k in ("story", "headline", "notes"))
            parts.append(t[:20000])
    return "\n".join(parts)


def tags_from(text, vocab):
    t = text.lower()
    hits = {}
    for tag, words in vocab.items():
        n = sum(len(re.findall(rf"(?<![\w-]){re.escape(w)}(?![\w-])", t)) for w in words)
        if n:
            hits[tag] = n
    # keep tags that are more than incidental: the top ones, and anything with ≥ 2 hits
    ranked = sorted(hits, key=lambda k: -hits[k])
    return [k for k in ranked if hits[k] >= 2][:6] or ranked[:3], hits


# ---------- the trail (same file and shape as engine/ledger.py trails) ----------
def trail():
    return j(LED / f"{AGENT}.json", {"agent": AGENT, "reels": []}) or {"agent": AGENT, "reels": []}


def cooldowns():
    over = (j(LED / "cooldowns.json", {}) or {}).get(AGENT, {})
    return {**COOLDOWN, **over}


def base_slug(slug):
    return re.sub(r"-[a-z]$", "", slug.split("__")[0])


def history(exclude=None):
    """Recorded picks oldest → newest, skipping this reel, its variants and its siblings."""
    out = []
    for r in trail()["reels"]:
        s = r["slug"]
        if exclude and (s == exclude or s.startswith(exclude + "__") or base_slug(s) == base_slug(exclude)):
            continue
        if (r.get("used") or {}).get("style"):
            out.append(r)
    return out


def decisions():
    """Every piece folder (reels and carousels) that holds a film-style.json → {key: [picks]} (each pick carries _age_days)."""
    out = {}
    for base, pre in (("studio/reels", ""), ("reels", ""), ("studio/carousels", "carousel:")):
        for p in (ROOT / base).glob("*/film-style.json"):
            ps = picks_of(j(p, {}) or {})
            for d in ps:
                d["_age_days"] = (datetime.now(timezone.utc).date() - datetime.strptime(d.get("date", "2000-01-01"), "%Y-%m-%d").date()).days
            if ps:
                out[pre + p.parent.name] = ps
    return out


def blocks(slug, styles):
    """style → reason it can't be used now (hard rules)."""
    cd, hist = cooldowns(), history(exclude=slug)
    recorded = {r["slug"] for r in trail()["reels"]}
    newest = list(reversed(hist))
    out = {}
    for back, r in enumerate(newest[: cd["style"]], 1):
        for s in r["used"]["style"]:
            out.setdefault(s, f"rests — used {back} reel(s) ago in {r['slug']}, back in {cd['style'] - back + 1}")
    cats = {}
    for back, r in enumerate(newest[: cd["category"]], 1):
        for c in r["used"].get("category", []):
            cats.setdefault(c, (back, r["slug"]))
    for s, f in styles.items():
        if f.get("category") in cats and s not in out:
            back, where = cats[f["category"]]
            out[s] = f"category '{f['category']}' rests — used {back} reel(s) ago in {where}, back in {cd['category'] - back + 1}"
    for other, ps in decisions().items():
        if other == slug:
            continue
        for d in ps:
            if base_slug(other) == base_slug(slug):
                out.setdefault(d["style"], f"sibling version {other} already uses it")
                for s, f in styles.items():
                    if f.get("category") == d.get("category") and s != d["style"]:
                        out.setdefault(s, f"sibling version {other} already uses category '{d.get('category')}'")
            elif other not in recorded and d["_age_days"] <= RESERVE_DAYS:
                out.setdefault(d["style"], f"reserved — picked by {other} (in progress, not yet recorded)")
    return out


def score(slug, story, sector, section, styles):
    hist = history(exclude=slug)
    recent = [s for r in hist[-FREQ_WINDOW:] for s in r["used"]["style"]]
    recent_cat = [c for r in hist[-CAT_WINDOW:] for c in r["used"].get("category", [])]
    ever = {s for r in hist for s in r["used"]["style"]}
    rows = []
    for s, f in styles.items():
        st, se = set(f.get("story", [])) & set(story), set(f.get("sector", [])) & set(sector)
        sc = sum(3 * (0.5 if t in GENERIC else 1) for t in st) + sum(2 * (0.5 if t in GENERIC else 1) for t in se) + 1.5 * f.get("prior", 1)
        why = []
        if st: why.append("story " + "/".join(sorted(st)))
        if se: why.append("sector " + "/".join(sorted(se)))
        if section:
            if section in f.get("sections", []):
                sc += 1
            else:
                sc -= 2; why.append(f"not built for {section}")
        n = recent.count(s)
        if n:
            sc -= FREQ_COST * n; why.append(f"used {n}× in last {FREQ_WINDOW}")
        m = recent_cat.count(f.get("category"))
        if m:
            sc -= CAT_COST * m
        if s not in ever:
            sc += EXPLORE
        rows.append({"style": s, "score": round(sc, 2), "name": f.get("name", s), "category": f.get("category"),
                     "sections": f.get("sections", []), "prior": f.get("prior"), "why": why, "idea": f.get("idea", ""),
                     "needs": f.get("needs", []), "tone": f.get("tone"), "story_hits": len(st)})
    return sorted(rows, key=lambda r: (-r["score"], r["style"]))


def cmd_suggest(a):
    styles = fit()
    text = story_text(a.slug, a.brief or "")
    story = a.story.split(",") if a.story else tags_from(text, STORY)[0]
    sector = a.sector.split(",") if a.sector else tags_from(text, SECTOR)[0]
    if not text.strip() and not (a.story or a.sector):
        sys.exit(f"✗ no story text for '{a.slug}' — pass --brief \"…\" or --story/--sector")
    rows, bl = score(a.slug, story, sector, a.section, styles), blocks(a.slug, styles)
    ok = [r for r in rows if r["style"] not in bl]
    top, per = [], {}
    for r in ok:
        if len(top) == a.top:
            break
        if per.get(r["category"], 0) < TOP_PER_CATEGORY:
            top.append(r); per[r["category"]] = per.get(r["category"], 0) + 1
    # one wildcard: fits the story, from a category none of the top picks share, never used before — to widen the range
    used_ever = {s for r in history() for s in r["used"]["style"]}
    wild = next((r for r in ok if r not in top and r["story_hits"] and r["prior"] >= 1 and r["style"] not in used_ever
                 and r["category"] not in {t["category"] for t in top}), None)
    print(f"Film style · {a.slug} · story {', '.join(story) or '—'} · sector {', '.join(sector) or '—'}" + (f" · section {a.section}" if a.section else ""))
    for i, r in enumerate(top, 1):
        print(f"{i}. {r['name']} [{r['style']}] · {r['category']} · {'/'.join(r['sections'])} · score {r['score']}"
              f"{' · needs ' + ', '.join(r['needs']) if r['needs'] else ''}\n   {r['idea']}" + (f"\n   ({'; '.join(r['why'])})" if r['why'] else ""))
    if wild:
        print(f"★ wildcard: {wild['name']} [{wild['style']}] · {wild['category']} · score {wild['score']}\n   {wild['idea']}")
    resting = [(s, bl[s]) for s in [r["style"] for r in rows[: a.top * 3]] if s in bl]
    if resting:
        print("Resting (would rank high, blocked by rotation):")
        for s, why in resting:
            print(f"  · {s} — {why}")
    r = reel_dir(a.slug)
    if r:
        (r / "film-style.suggest.json").write_text(json.dumps(
            {"slug": a.slug, "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "story": story, "sector": sector,
             "section": a.section, "top": top, "wildcard": wild, "resting": dict(resting)}, indent=1, ensure_ascii=False) + "\n")


def cmd_pick(a):
    styles, r = fit(), reel_dir(a.slug, must=True)
    if a.style == "none":
        d = {"slug": a.slug, "picks": [], "why": a.why or "house look only", "date": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
        (r / "film-style.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
        return print(f"✓ {a.slug}: no film style (house look) — {d['why']}")
    if a.style not in styles:
        close = [s for s in styles if a.style.lower() in s or a.style.lower() in styles[s].get("name", "").lower()]
        sys.exit(f"✗ unknown style '{a.style}'" + (f" — did you mean: {', '.join(close[:5])}" if close else " — see studio/film-styles/STYLES.md"))
    if not a.section:
        sys.exit("✗ --section S2|S3 is required (which section is built in this style)")
    f = styles[a.style]
    if a.section not in f.get("sections", []):
        print(f"! {a.style} is tagged for {'/'.join(f.get('sections', []))}, not {a.section} — allowed, but say why in --why")
    bl = blocks(a.slug, styles)
    if a.style in bl and not a.force:
        sys.exit(f"✗ {a.style}: {bl[a.style]}\n  pick another (python3 engine/film_style.py suggest {a.slug}) or pass --force \"<editor's reason>\"")
    cur = j(r / "film-style.json", {}) or {}
    others = [x for x in picks_of(cur) if x.get("section") != a.section]
    clash = [x for x in others if x.get("category") == f.get("category") or x["style"] == a.style]
    if clash and not a.force:
        sys.exit(f"✗ {a.style}: this piece's {clash[0].get('section')} already uses {clash[0]['style']} ({clash[0].get('category')}) — "
                 "two sections of one piece take different styles AND categories")
    if len(others) >= MAX_PICKS:
        sys.exit(f"✗ this piece already has {len(others)} film-style picks ({', '.join(x['style'] for x in others)}) — max {MAX_PICKS}")
    d = {"style": a.style, "name": f.get("name"), "category": f.get("category"), "section": a.section,
         "why": a.why or "", "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
         "style_md": f"studio/film-styles/lemo-opuscar/styles/{a.style}/STYLE.md",
         "demo": f"studio/film-styles/lemo-opuscar/styles/{a.style}/DEMO.md"}
    if a.force:
        d["forced"] = {"reason": a.force, "rule": bl.get(a.style, "")}
    out = {"slug": a.slug, "picks": sorted(others + [d], key=lambda x: x.get("section", ""))}
    (r / "film-style.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {a.slug}: {f.get('name')} [{a.style}] for {a.section} → {(r / 'film-style.json').relative_to(ROOT)}"
          + (f"  (FORCED: {a.force})" if a.force else "") + (f"  · also: {', '.join(x['style'] + ' ' + x.get('section', '') for x in others)}" if others else ""))


def check(slug, write=True):
    styles, r = fit(), reel_dir(slug, must=True)
    d = j(r / "film-style.json")
    rows, ok = [], True
    ps = picks_of(d)
    if not d:
        ok = False
        rows.append(f"✗ no decision — run: python3 engine/film_style.py suggest {slug}, then pick <style|none>")
    elif not ps:
        rows.append(f"✓ no film style (house look) — {d.get('why', '')}")
    bl_all = blocks(slug, styles) if ps else {}
    cats = [x.get("category") for x in ps]
    if len(set(cats)) < len(cats):
        ok = False; rows.append(f"✗ two picks share a category ({', '.join(cats)})")
    for x in ps:
        s = x["style"]
        if s not in styles:
            ok = False; rows.append(f"✗ '{s}' is not in the library"); continue
        bl = bl_all.get(s)
        if bl and not x.get("forced"):
            ok = False; rows.append(f"✗ {s}: {bl}")
        elif bl:
            rows.append(f"! {s}: {bl} — forced by the editor: {x['forced'].get('reason')}")
        else:
            rows.append(f"✓ {x.get('name', s)} [{s}] · {x.get('category')} · section {x.get('section')} — rotation clear")
        if not x.get("why"):
            rows.append(f"! {s}: no --why recorded (one line: why this style serves this story)")
    cd = cooldowns()
    txt = (f"{'PASS' if ok else 'FAIL'} · film style · {slug}\n" + "\n".join(rows) + "\n"
           + f"· rotation: style rests {cd['style']} reels · category rests {cd['category']} · reserved/sibling picks blocked\n")
    if write:
        (r / "audit").mkdir(exist_ok=True)
        (r / "audit/film-style.txt").write_text(txt)
    return ok, txt


def extract(slug):
    """What the ledger records for this piece (engine/ledger.py calls this too): every pick's style and category."""
    r = reel_dir(slug)
    ps = picks_of(j(r / "film-style.json", {}) if r else {})
    return {"style": [x["style"] for x in ps], "category": [x["category"] for x in ps if x.get("category")]}


def cmd_record(a):
    reel_dir(a.slug, must=True)
    LED.mkdir(parents=True, exist_ok=True)
    t = trail()
    t["reels"] = [r for r in t["reels"] if r["slug"] != a.slug] + [
        {"slug": a.slug, "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "used": extract(a.slug)}]
    (LED / f"{AGENT}.json").write_text(json.dumps(t, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ recorded {a.slug} in studio/ledger/{AGENT}.json → {extract(a.slug)['style'] or 'no film style'}")


def cmd_status(a):
    styles, hist = fit(), history()
    cd = cooldowns()
    print(f"Film styles · {len(styles)} in the library · {len(hist)} recorded pick(s) · style rests {cd['style']} reels, category {cd['category']}")
    for back, r in enumerate(reversed(hist[-10:]), 1):
        print(f"  {back:>2} reel(s) ago  {r['date']}  {r['slug']}: {', '.join(r['used']['style'])} ({', '.join(r['used'].get('category', []))})")
    bl = blocks("__status__", styles)
    if bl:
        print("Resting / reserved now:")
        for s, why in sorted(bl.items()):
            print(f"  · {s} — {why}")
    used = {}
    for r in hist:
        for s in r["used"]["style"]:
            used[s] = used.get(s, 0) + 1
    if used:
        print("Most used: " + ", ".join(f"{s} ×{n}" for s, n in sorted(used.items(), key=lambda x: -x[1])[:8]))
    fresh = [s for s, f in styles.items() if s not in used and f.get("prior", 0) >= 2]
    print(f"Never used, strong fit for markets ({len(fresh)}): " + ", ".join(sorted(fresh)))


def cmd_index(a):
    d = j(FIT, {"styles": {}}) or {"styles": {}}
    try:
        from PIL import Image, ImageStat
    except Exception:  # noqa: BLE001
        Image = None
    new = []
    for sj in sorted(LIB.glob("*/style.json")):
        m = j(sj, {}) or {}
        s = m.get("slug") or sj.parent.name
        if s == "my-style" or sj.parent.name.startswith("_"):
            continue
        f = d["styles"].setdefault(s, {"prior": 1, "sections": ["S3"], "story": [], "sector": [], "idea": m.get("line", "")})
        if not f.get("story") and f.get("prior", 1) != 0:     # prior 0 = deliberately untagged (rarely fits markets)
            new.append(s)
        demo = sj.parent / "demo"
        code = " ".join(p.read_text(errors="ignore")[:200000] for p in demo.rglob("*") if p.suffix in (".js", ".mjs", ".html") and p.is_file()) if demo.exists() else ""
        needs = []
        if re.search(r"from ['\"]three|three\.module|THREE\.", code): needs.append("three.js 3D")
        if (demo / "prompts").exists(): needs.append("generated images")
        if list(demo.glob("SOURCES*")) or (demo / "tools/fetch_sources.sh").exists(): needs.append("archive footage")
        if "gsap" in code: needs.append("gsap")
        tone = None
        if Image and (sj.parent / "poster.jpg").exists():
            L = ImageStat.Stat(Image.open(sj.parent / "poster.jpg").convert("L").resize((64, 64))).mean[0]
            tone = "dark" if L < 90 else "light" if L > 160 else "mid"
        f.update({"name": m.get("en", s), "category": m.get("category_en"), "demo_film": m.get("film"), "uses": m.get("uses", []),
                  "needs": needs, "tone": tone})
    d["styles"] = dict(sorted(d["styles"].items()))
    FIT.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    bad = sorted({t for f in d["styles"].values() for t in f.get("story", []) if t not in STORY}
                 | {t for f in d["styles"].values() for t in f.get("sector", []) if t not in SECTOR})
    print(f"✓ {FIT.relative_to(ROOT)} · {len(d['styles'])} styles" + (f" · untagged (hand-tag story/sector/prior): {', '.join(new)}" if new else "")
          + (f" · unknown tags: {', '.join(bad)}" if bad else ""))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("suggest"); s.add_argument("slug"); s.add_argument("--brief"); s.add_argument("--story"); s.add_argument("--sector")
    s.add_argument("--section", choices=["S2", "S3"]); s.add_argument("--top", type=int, default=5)
    s = sp.add_parser("pick"); s.add_argument("slug"); s.add_argument("style"); s.add_argument("--section", choices=["S2", "S3"])
    s.add_argument("--why"); s.add_argument("--force")
    for c in ("check", "record"):
        sp.add_parser(c).add_argument("slug")
    sp.add_parser("status"); sp.add_parser("index")
    for c in ("suggest", "pick", "check", "record"):
        sp.choices[c].add_argument("--carousel", action="store_true", help="the piece is studio/carousels/<slug> (trail key carousel:<slug>)")
    a = p.parse_args()
    if getattr(a, "carousel", False):
        a.slug = "carousel:" + a.slug
    if a.cmd == "check":
        ok, txt = check(a.slug)
        print(txt.rstrip()); sys.exit(0 if ok else 1)
    {"suggest": cmd_suggest, "pick": cmd_pick, "record": cmd_record, "status": cmd_status, "index": cmd_index}[a.cmd](a)


if __name__ == "__main__":
    main()
