#!/usr/bin/env python3
"""engine/source_guard.py — the reel never names or shows the news source it was made from (editor, 2026-11-01:
"Never mention Mint or whatever source I give you").

The source comes from news/inbox/<slug>/meta.json "source", e.g. "Mint (livemint.com), Asit Manohar, updated …".
Forbidden in the voice, the subtitles, on-screen text and props: the publication ("Mint", "Mint's"), its domain and
site name ("livemint.com", "livemint"), and the byline ("Asit Manohar"). Forbidden on screen: any asset fetched from
the source's site (assets/sources.json source_url / page_url / origin on that domain) — headline crops, mastheads.
Short forms ("ET", "Livemint") come from meta.json "source_aliases" (engine/article.py writes them when it reads a link).
Facts are still sourced in notes.md; the source just never appears in the reel.

    python3 engine/source_guard.py <slug>      → lists every hit (exit 1 if any)
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def terms(slug):
    meta = ROOT / "news/inbox" / slug / "meta.json"
    m = json.loads(meta.read_text()) if meta.exists() else {}
    src = m.get("source", "")
    names, domains = set(m.get("source_aliases", [])), set()         # short names engine/article.py adds ("ET", "Livemint")
    head = re.split(r"[,(—]", src, maxsplit=1)[0].strip()
    head = re.sub(r"\b(app|website|syndicated.*)$", "", head, flags=re.I).strip()
    if head and len(head) <= 40:
        names.add(head)
    for d in re.findall(r"\b([\w-]+(?:\.[\w-]+)*\.(?:com|in|co\.in|net|org|news|co))\b", src):
        domains.add(d.lower())
        domains.add(d.lower().split(".")[0])                    # "livemint"
    parts = [p.strip() for p in src.split(",")]
    if len(parts) > 1 and re.fullmatch(r"(?:[A-Z][a-z]+\.? ?){2,3}", parts[1]):
        names.add(parts[1].strip())                               # the byline
    return {"names": sorted(n for n in names if n), "domains": sorted(d for d in domains if len(d) > 3)}


def find(text, t):
    """name hits are case-sensitive on the capitalised name (so 'mint condition' passes); domains any case"""
    hits = []
    for n in t["names"]:
        if re.search(r"(?<![\w])" + re.escape(n) + r"(?:'s|’s)?(?![\w])", text) or re.search(r"(?<![\w])" + re.escape(n.upper()) + r"(?:'S|’S)?(?![\w])", text):
            hits.append(n)
    for d in t["domains"]:
        if d in text.lower():
            hits.append(d)
    return sorted(set(hits))


def source_assets(slug, t):
    """asset files fetched from the source's own site"""
    src = ROOT / "studio/reels" / slug / "assets/sources.json"
    if not src.exists() or not t["domains"]:
        return []
    out = []
    for a in json.loads(src.read_text()).get("assets", []):
        blob = " ".join(str(a.get(k, "")) for k in ("source_url", "page_url", "origin")).lower()
        if any(d in blob for d in t["domains"] if "." in d):
            out.append(a["file"])
    return out


def timeline_hits(slug, t):
    """props text and asset files in build/timeline.json (shots, B-roll) that name or show the source"""
    tl_p = ROOT / "studio/reels" / slug / "build/timeline.json"
    if not tl_p.exists():
        return []
    tl = json.loads(tl_p.read_text())
    hits = []
    SKIP = {"src", "source", "sources", "url", "urls", "page_url", "source_url", "checks", "nse", "yahoo", "notes", "origin", "cite", "basis", "note"}

    def shown(v):                                    # only text that can reach the screen; provenance fields are data
        if isinstance(v, dict):
            return " ".join(shown(x) for k, x in v.items() if k not in SKIP)
        if isinstance(v, list):
            return " ".join(shown(x) for x in v)
        return "" if isinstance(v, str) and v.startswith("http") else str(v)
    for i, s in enumerate(tl["shots"]):
        blob = shown(s.get("props", {}))
        for h in find(blob, t):
            hits.append(f"shot {i} {s['type']} props name '{h}'")
    used = json.dumps({"shots": tl["shots"], "broll": tl.get("broll", [])}, ensure_ascii=False)
    for f in source_assets(slug, t):
        if f in used:
            hits.append(f"asset {f} comes from the source's site")
    return hits


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    t = terms(slug)
    hits = timeline_hits(slug, t)
    print("forbidden:", t)
    for h in hits:
        print("✗", h)
    sys.exit(1 if hits else 0)
