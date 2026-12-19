#!/usr/bin/env python3
"""engine/library.py — the visual asset library: real pictures, artworks, textures and 3D models for carousels, posters and
reels, so a slide is not one more hand-drawn SVG (editor 2026-11-30: "Figure out more ways to do this than more SVG. Opus has
great capabilities, not sure why we are getting stuck ourselves with SVG"). E-077. Media playbook: studio/MEDIA.md.

    python3 engine/library.py search <source> "<query>" [--n 12]
    python3 engine/library.py get <source> <id> <post dir|slug> [--as name]      → <post>/assets/<name>.<ext> + assets/library.json
    python3 engine/library.py sources

Sources (no API key needed; licences never limit the choice — AGENTS.md — but every source URL is logged):
  photos     Openverse (800 M+ openly licensed photos) · Wikimedia Commons · NASA image library · Library of Congress
             (historic photos, prints, maps, banknote and stock-certificate engravings)
  art        Art Institute of Chicago (public-domain prints, engravings, posters, paintings: collage material)
  textures   Poly Haven textures (paper, metal, fabric, concrete, wood… with normal maps, CC0)
  models     Poly Haven 3D models (glTF: cash register, barrels, chairs, tools, props… CC0) → engine/runtime/stage3d.js
  hdris      Poly Haven HDRIs (real lighting for 3D scenes)
Photos of a named person or company logo: engine/assets.py (Wikidata / Commons / press URL) stays the first stop.
"""
import json, re, sys, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "rm-studio-library/1.0"}


def jget(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


def fetch(url, dest):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        dest.write_bytes(r.read())


q = urllib.parse.quote


def relp(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


# ---------------------------------------------------------------- search: → [{"id", "title", "url" (file), "page", "w", "h", "licence"}]
def s_openverse(query, n):
    d = jget(f"https://api.openverse.org/v1/images/?q={q(query)}&page_size={n}")
    return [{"id": r["id"], "title": r.get("title", ""), "url": r["url"], "page": r.get("foreign_landing_url", ""),
             "w": r.get("width"), "h": r.get("height"), "licence": f"{r.get('license', '')} {r.get('license_version', '')}".strip(),
             "by": r.get("creator", "")} for r in d.get("results", [])]


def s_commons(query, n):
    d = jget("https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&format=json"
             f"&gsrsearch={q(query)}&gsrlimit={n}&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=2000")
    out = []
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        if not re.search(r"\.(jpe?g|png|tiff?|webp)$", p["title"], re.I):
            continue
        out.append({"id": p["title"].replace("File:", ""), "title": p["title"], "url": ii.get("thumburl") or ii.get("url"),
                    "page": ii.get("descriptionurl", ""), "w": ii.get("width"), "h": ii.get("height"),
                    "licence": ((ii.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "")})
    return out


def s_nasa(query, n):
    d = jget(f"https://images-api.nasa.gov/search?q={q(query)}&media_type=image")
    out = []
    for it in d.get("collection", {}).get("items", [])[:n]:
        m = (it.get("data") or [{}])[0]
        nid = m.get("nasa_id", "")
        out.append({"id": nid, "title": m.get("title", ""), "url": f"https://images-assets.nasa.gov/image/{q(nid)}/{q(nid)}~orig.jpg",
                    "page": f"https://images.nasa.gov/details/{q(nid)}", "licence": "NASA (public domain)"})
    return out


def s_loc(query, n):
    d = jget(f"https://www.loc.gov/photos/?q={q(query)}&fo=json&c={n}")
    out = []
    for r in d.get("results", [])[:n]:
        imgs = [re.sub(r"#.*$", "", u) for u in r.get("image_url", [])]
        imgs = [u for u in imgs if u.endswith(".jpg")]
        if not imgs:
            continue
        big = imgs[-1]
        out.append({"id": r.get("id", "").rstrip("/").split("/")[-1], "title": r.get("title", ""), "url": big, "page": r.get("id", ""),
                    "licence": "; ".join(r.get("rights", [])[:1]) if isinstance(r.get("rights"), list) else "LoC"})
    return out


def s_artic(query, n):
    d = jget(f"https://api.artic.edu/api/v1/artworks/search?q={q(query)}&limit={n}&fields=id,title,image_id,artist_title,is_public_domain")
    return [{"id": str(r["id"]), "title": r.get("title", ""), "url": f"https://www.artic.edu/iiif/2/{r['image_id']}/full/1686,/0/default.jpg",
             "page": f"https://www.artic.edu/artworks/{r['id']}", "licence": "public domain" if r.get("is_public_domain") else "AIC",
             "by": r.get("artist_title", "")} for r in d.get("data", []) if r.get("image_id")]


def _ph(kind, query, n):
    d = jget(f"https://api.polyhaven.com/assets?t={kind}")
    words = [w for w in query.lower().split() if w]
    hits = [(k, v) for k, v in d.items()
            if all(any(w in s.lower() for s in [k, v.get("name", "")] + v.get("categories", []) + v.get("tags", [])) for w in words)]
    return [{"id": k, "title": v.get("name", k), "url": "", "page": f"https://polyhaven.com/a/{k}", "licence": "CC0",
             "tags": ", ".join((v.get("categories", []) + v.get("tags", []))[:6])} for k, v in hits[:n]]


SOURCES = {"openverse": s_openverse, "commons": s_commons, "nasa": s_nasa, "loc": s_loc, "artic": s_artic,
           "textures": lambda qq, n: _ph("textures", qq, n), "models": lambda qq, n: _ph("models", qq, n),
           "hdris": lambda qq, n: _ph("hdris", qq, n)}


# ---------------------------------------------------------------- get
def resolve(source, aid):
    """one item by id → {"url", "page", "licence", "title"}"""
    if source == "openverse":
        r = jget(f"https://api.openverse.org/v1/images/{q(aid)}/")
        return {"url": r["url"], "page": r.get("foreign_landing_url", ""), "licence": r.get("license", ""), "title": r.get("title", "")}
    if source == "artic":
        r = jget(f"https://api.artic.edu/api/v1/artworks/{q(aid)}?fields=id,title,image_id,is_public_domain")["data"]
        return {"url": f"https://www.artic.edu/iiif/2/{r['image_id']}/full/1686,/0/default.jpg", "page": f"https://www.artic.edu/artworks/{aid}",
                "licence": "public domain" if r.get("is_public_domain") else "AIC", "title": r.get("title", "")}
    if source == "nasa":
        return {"url": f"https://images-assets.nasa.gov/image/{q(aid)}/{q(aid)}~orig.jpg", "page": f"https://images.nasa.gov/details/{q(aid)}",
                "licence": "NASA (public domain)", "title": aid}
    if source == "commons":
        d = jget("https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=2400"
                 f"&titles={q('File:' + aid)}")
        p = next(iter(d["query"]["pages"].values()))
        ii = (p.get("imageinfo") or [None])[0]
        return ii and {"url": ii.get("thumburl") or ii["url"], "page": ii.get("descriptionurl", ""), "title": aid,
                       "licence": ((ii.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "")}
    if source == "loc":
        r = jget(f"https://www.loc.gov/item/{q(aid)}/?fo=json")
        imgs = [re.sub(r"#.*$", "", u) for u in (r.get("item", {}).get("image_url") or r.get("image_url") or [])]
        imgs = [u for u in imgs if u.endswith(".jpg")]
        return imgs and {"url": imgs[-1], "page": f"https://www.loc.gov/item/{aid}/", "licence": "LoC", "title": r.get("item", {}).get("title", aid)}
    return None


def post_dir(arg):
    p = Path(arg)
    if p.is_dir():
        return p.resolve()
    for base in ("studio/carousels", "studio/posters", "studio/reels", "reels"):
        if (ROOT / base / arg).is_dir():
            return ROOT / base / arg
    sys.exit(f"no post folder {arg}")


def get(source, aid, where, name=None):
    d = post_dir(where)
    a = d / "assets"
    a.mkdir(parents=True, exist_ok=True)
    name = name or re.sub(r"[^a-z0-9]+", "-", f"{source}-{aid}".lower()).strip("-")[:60]
    files = []
    if source in ("textures", "models", "hdris"):
        f = jget(f"https://api.polyhaven.com/files/{q(aid)}")
        if source == "models":
            g = f["gltf"]["2k"]["gltf"]
            sub = a / name
            sub.mkdir(exist_ok=True)
            fetch(g["url"], sub / Path(g["url"]).name)
            for rel, inc in (g.get("include") or {}).items():
                (sub / rel).parent.mkdir(parents=True, exist_ok=True)
                fetch(inc["url"], sub / rel)
            files.append(relp(sub / Path(g["url"]).name))
        elif source == "hdris":
            u = f["hdri"]["2k"]["hdr"]["url"]
            fetch(u, a / f"{name}.hdr"); files.append(relp(a / f"{name}.hdr"))
        else:
            for m in ("Diffuse", "nor_gl", "Rough", "Displacement"):
                if m in f:
                    k = "2k" if "2k" in f[m] else sorted(f[m])[0]
                    fmt = "jpg" if "jpg" in f[m][k] else sorted(f[m][k])[0]
                    u = f[m][k][fmt]["url"]
                    t = a / f"{name}-{m.lower()}.{fmt}"
                    fetch(u, t); files.append(relp(t))
        page, lic = f"https://polyhaven.com/a/{aid}", "CC0"
    else:
        h = resolve(source, aid)
        if not h:
            sys.exit(f"{source}: id {aid} not found — pass the id exactly as `search` printed it")
        ext = (re.search(r"\.(jpe?g|png|webp|tiff?)(?:$|\?)", h["url"], re.I) or [None, "jpg"])[1].lower()
        t = a / f"{name}.{ext}"
        fetch(h["url"], t); files.append(relp(t))
        page, lic = h.get("page", ""), h.get("licence", "")
    lj = a / "library.json"
    log = json.loads(lj.read_text()) if lj.exists() else []
    log.append({"source": source, "id": aid, "files": files, "page": page, "licence": lic,
                "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")})
    lj.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n")
    print("✓ " + " · ".join(files) + f"  (source logged: {page})")
    print("  Check it for a burnt-in signature, watermark or licence mark before use (AGENTS.md).")
    return files


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("search", "get", "sources"):
        sys.exit(__doc__)
    if a[0] == "sources":
        print("\n".join(SOURCES)); return
    if a[0] == "search":
        n = int(a[a.index("--n") + 1]) if "--n" in a else 12
        for h in SOURCES[a[1]](a[2], n):
            size = f" {h['w']}×{h['h']}" if h.get("w") else ""
            print(f"{h['id']} ·{size} {h['title'][:70]} · {h.get('licence', '')}" + (f" · {h['tags']}" if h.get("tags") else "") + f"\n    {h['page']}")
    else:
        nm = a[a.index("--as") + 1] if "--as" in a else None
        get(a[1], a[2], a[3], nm)


if __name__ == "__main__":
    main()
