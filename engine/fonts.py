#!/usr/bin/env python3
"""engine/fonts.py — the house font library: fetch every roster face into the repo, write its @font-face CSS, render specimens.

    python3 engine/fonts.py fetch [slug …]   → engine/runtime/fonts/lib/<slug>/ (variable files preferred) for every non-local
                                               roster font (studio/type/roster.json), then `css`
    python3 engine/fonts.py css              → engine/runtime/fonts/library.css (@font-face for every file in lib/, weights and
                                               italics read from the font files) — the engine page and carousel.py load it
    python3 engine/fonts.py specimen         → studio/type/specimen.jpg: every headline face in our real layout (a stock name, a
                                               hero number, a body line in the fixed body face), dark and light, so the editor
                                               approves faces from one sheet
    python3 engine/fonts.py list             → slug · family · roles · files

Sources: Fontshare (api.fontshare.com/v2/fonts/download/<slug>), Google Fonts (raw.githubusercontent.com/google/fonts, file
names from each family's METADATA.pb), Apple (SF Pro .dmg, unpacked with 7z). Editor 2026-11-17: "I don't want you to worry about
licenses of any font. You can download all fonts from internet in our repo." (Only real sources: never a pirated copy of a
paid font; a font the editor owns goes into engine/runtime/fonts/lib/<slug>/ by hand and `css` picks it up.)
"""
import io, json, re, shutil, subprocess, sys, tempfile, urllib.parse, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROSTER = ROOT / "studio/type/roster.json"
FONTS = ROOT / "engine/runtime/fonts"
LIB = FONTS / "lib"
CSS = FONTS / "library.css"
UA = {"User-Agent": "Mozilla/5.0 (rm-studio fonts)"}
WEIGHTS = [("hairline", 100), ("thin", 100), ("extralight", 200), ("ultralight", 200), ("light", 300), ("regular", 400), ("book", 400),
           ("medium", 500), ("semibold", 600), ("demibold", 600), ("extrabold", 800), ("ultrabold", 800), ("bold", 700),
           ("heavy", 800), ("black", 900), ("extrablack", 950)]


def get(url, timeout=120):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def roster():
    return json.loads(ROSTER.read_text())


def fontshare(slug, out):
    z = zipfile.ZipFile(io.BytesIO(get(f"https://api.fontshare.com/v2/fonts/download/{slug}")))
    names = [n for n in z.namelist() if "/WEB/fonts/" in n and n.endswith(".woff2")]
    var = [n for n in names if "Variable" in n]
    pick = var or names
    for n in pick:
        (out / Path(n).name).write_bytes(z.read(n))
    return len(pick)


def google(gdir, out):
    meta = get(f"https://raw.githubusercontent.com/google/fonts/main/{gdir}/METADATA.pb").decode()
    files = sorted(set(re.findall(r'filename:\s*"([^"]+)"', meta)))
    for f in files:
        (out / f).write_bytes(get(f"https://raw.githubusercontent.com/google/fonts/main/{gdir}/{urllib.parse.quote(f)}"))
    return len(files)


def apple(url, out):
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); dmg = td / "f.dmg"; dmg.write_bytes(get(url, timeout=600))
        x = lambda src, dst: subprocess.run(["7z", "x", "-y", f"-o{dst}", str(src)], capture_output=True, text=True)
        x(dmg, td / "dmg")
        pkg = next((td / "dmg").rglob("*.pkg"), None)
        if not pkg:
            raise SystemExit("✗ no .pkg inside the dmg")
        x(pkg, td / "pkg")
        payload = next((p for p in (td / "pkg").rglob("Payload*") if p.is_file()), None)
        x(payload, td / "p1")
        inner = [p for p in (td / "p1").rglob("*") if p.is_file()]
        if inner and not any(p.suffix.lower() in (".otf", ".ttf") for p in inner):
            for p in inner:
                x(p, td / "p2")
        fonts = [p for p in td.rglob("*") if p.suffix.lower() in (".otf", ".ttf") and "SF-Pro" in p.name]
        keep = [p for p in fonts if re.search(r"SF-Pro-(Display|Text)-(Regular|Medium|Semibold|Bold|Heavy|Black)\.otf$", p.name)]
        for p in keep or fonts:                    # Apple's files carry every symbol (≈ 6 MB each): subset to what we set
            subset(p, out / (p.stem + ".woff2"))
        return len(keep or fonts)


SUBSET = "U+0000-00FF,U+0100-017F,U+0180-024F,U+2000-206F,U+20B9,U+20AC,U+2122,U+2190-21FF,U+2212,U+2248,U+2260,U+2264,U+2265,U+25B4-25BF,U+2713,U+2715"


def subset(src, dst):
    from fontTools import subset as fs
    fs.main([str(src), f"--unicodes={SUBSET}", "--layout-features=*", "--flavor=woff2", f"--output-file={dst}"])


def fetch(only=None):
    R = roster()["fonts"]
    LIB.mkdir(parents=True, exist_ok=True)
    for slug, f in R.items():
        if f["source"] == "local" or (only and slug not in only):
            continue
        out = LIB / slug
        if out.exists() and any(out.iterdir()) and not only:
            print(f"· {slug}: present"); continue
        out.mkdir(parents=True, exist_ok=True)
        try:
            n = fontshare(slug, out) if f["source"] == "fontshare" else google(f["gdir"], out) if f["source"] == "google" else apple(f["url"], out)
            print(f"✓ {slug}: {n} file(s)")
        except Exception as e:  # noqa: BLE001
            print(f"✗ {slug}: {e}")
    css()


def face_rules(path, family):
    from fontTools.ttLib import TTFont
    t = TTFont(path, lazy=True)
    axes = {a.axisTag: (a.minValue, a.maxValue) for a in t["fvar"].axes} if "fvar" in t else {}
    italic = bool(t["OS/2"].fsSelection & 1) or "italic" in path.name.lower()
    if "wght" in axes:
        w = f"{int(axes['wght'][0])} {int(axes['wght'][1])}"
    else:
        low = path.stem.lower().replace("-", "").replace("_", "")
        w = str(next((v for k, v in sorted(WEIGHTS, key=lambda kv: -len(kv[0])) if k in low.split("italic")[0][-14:]), t["OS/2"].usWeightClass))
    extra = f";font-stretch:{int(axes['wdth'][0])}% {int(axes['wdth'][1])}%" if "wdth" in axes else ""
    fmt = {".woff2": "woff2", ".woff": "woff", ".ttf": "truetype", ".otf": "opentype"}[path.suffix.lower()]
    return f"@font-face{{font-family:'{family}';src:url(lib/{path.parent.name}/{urllib.parse.quote(path.name)}) format('{fmt}');font-weight:{w};font-style:{'italic' if italic else 'normal'}{extra};font-display:block}}"


def css():
    R = roster()["fonts"]
    rules = []
    for slug, f in R.items():                  # the local faces (engine/runtime/fonts/*.ttf) too, so every renderer sees every face
        if f["source"] == "local" and f.get("file") and (FONTS / f["file"]).exists():
            p = FONTS / f["file"]
            rules.append(face_rules(p, f["family"]).replace(f"url(lib/{p.parent.name}/", "url("))
    for slug, f in R.items():
        d = LIB / slug
        if not d.exists():
            continue
        files = sorted(p for p in d.iterdir() if p.suffix.lower() in (".woff2", ".woff", ".ttf", ".otf"))
        for p in files:
            fam = f["family"]
            if f["source"] == "apple":          # SF Pro ships Display + Text optical cuts: two families
                fam = "SF Pro Text" if "-Text-" in p.name else "SF Pro Display"
            rules.append(face_rules(p, fam))
    CSS.write_text("/* generated by engine/fonts.py css: the house font library (studio/type/roster.json) */\n" + "\n".join(rules) + "\n")
    print(f"✓ {CSS.relative_to(ROOT)} · {len(rules)} faces")


def specimen():
    import asyncio
    R = roster()
    heads = [(s, f) for s, f in R["fonts"].items() if "headline" in f["roles"] and (f["source"] == "local" or (LIB / s).exists())]
    body = R["fonts"][R["fixed"]["body"]]["family"]
    cards = []
    for i, (s, f) in enumerate(heads):
        dark = i % 2 == 0
        bg, ink, sub, acc = ("#120A07", "#F7EFE3", "rgba(247,239,227,.66)", "#F2A93B") if dark else ("#F3ECDF", "#2A1810", "#6B5644", "#B8650C")
        fam = "SF Pro Display" if f["source"] == "apple" else f["family"]
        cards.append(f'''<div class="c" style="background:{bg};color:{ink}">
  <div class="k" style="color:{sub}">{s} · {", ".join(f["feel"][:3])}</div>
  <div class="h" style="font-family:'{fam}',serif">Balrampur Chini</div>
  <div class="n" style="font-family:'{fam}',serif;color:{acc}">+39% ₹3,080</div>
  <div class="b" style="font-family:'{body}';color:{ink}">But the plant hasn't sold one kilo of plastic yet.</div></div>''')
    html = f'''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="{(FONTS / "library.css").as_uri()}">
<style>@font-face{{font-family:Inter;src:url({(FONTS / "Inter-Variable.woff2").as_uri()});font-weight:100 900}}
@font-face{{font-family:Archivo;src:url({(FONTS / "Archivo.ttf").as_uri()});font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:Unbounded;src:url({(FONTS / "Unbounded.ttf").as_uri()});font-weight:200 900}}
@font-face{{font-family:Fraunces;src:url({(FONTS / "Fraunces.ttf").as_uri()});font-weight:100 900}}
@font-face{{font-family:'Instrument Serif';src:url({(FONTS / "InstrumentSerif-Italic.ttf").as_uri()});font-style:normal}}
@font-face{{font-family:Anton;src:url({(FONTS / "Anton-Regular.ttf").as_uri()})}}
@font-face{{font-family:'Space Grotesk';src:url({(FONTS / "SpaceGrotesk.ttf").as_uri()});font-weight:300 700}}
@font-face{{font-family:'DM Serif Display';src:url({(FONTS / "DMSerifDisplay.ttf").as_uri()})}}
*{{margin:0;box-sizing:border-box}} body{{width:2160px;background:#222;display:grid;grid-template-columns:repeat(3,720px)}}
.c{{height:520px;padding:44px 48px;display:flex;flex-direction:column;gap:14px;overflow:hidden}}
.k{{font:600 20px Inter;letter-spacing:.06em;text-transform:uppercase}} .h{{font-size:86px;font-weight:800;line-height:1;letter-spacing:-.01em}}
.n{{font-size:96px;font-weight:800;line-height:1;font-feature-settings:'tnum' 1}} .b{{font-size:30px;font-weight:600;line-height:1.2;margin-top:auto}}</style></head>
<body>{"".join(cards)}</body></html>'''
    page = ROOT / "studio/type/specimen.html"; page.write_text(html)

    async def run():
        from playwright.async_api import async_playwright
        sys.path.insert(0, str(ROOT / "engine")); import render as rd
        async with async_playwright() as p:
            b = await rd.launch(p); pg = await b.new_page(viewport={"width": 2160, "height": 520})
            await pg.goto(page.as_uri()); await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(400)
            await pg.screenshot(path=str(ROOT / "studio/type/specimen.png"), full_page=True); await b.close()
    asyncio.run(run())
    from PIL import Image
    im = Image.open(ROOT / "studio/type/specimen.png").convert("RGB")
    im.save(ROOT / "studio/type/specimen.jpg", quality=86); (ROOT / "studio/type/specimen.png").unlink()
    print(f"✓ studio/type/specimen.jpg · {len(heads)} headline faces")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fetch":
        fetch(set(sys.argv[2:]) or None)
    elif cmd == "css":
        css()
    elif cmd == "specimen":
        specimen()
    elif cmd == "list":
        for s, f in roster()["fonts"].items():
            d = LIB / s
            print(f"{s:22} {f['family']:24} {','.join(f['roles']):24} {len(list(d.iterdir())) if d.exists() else ('local' if f['source'] == 'local' else '—')}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
