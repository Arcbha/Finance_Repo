#!/usr/bin/env python3
"""Build studio/carousels/premarket-2026-12-16/build/slides.html (slides 2-8) from carousel.json.

Grammar: engine/runtime/grammar.css linked, colours as --g-* straight from color.json.
Zones: header band 0-124 px is the wordmark only; text zone starts at 136 px; the still occupies its own zone
(top for 2/3, bottom for 4-8) and every word sits on a solid --g-scrim plate, never on the picture.
"""
import json, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[4]
POST = ROOT / "studio/carousels/premarket-2026-12-16"
spec = json.loads((POST / "carousel.json").read_text())

E = html.escape

ART = {
    2: "../assets/seedream/slide-2-thermal-indices.png",
    3: "../assets/seedream/slide-3-thermal-open-hand.png",
    4: "../assets/seedream/slide-4-thermal-signed-page.png",
    5: "../assets/seedream/slide-5-thermal-containers.png",
    6: "../assets/seedream/slide-6-thermal-shrimp-textile.png",
    7: "../assets/seedream/slide-7-thermal-clock-calendar.png",
}

GROUPS = {"2": "The set-up", "3": "The Fed", "4": "The deal", "5": "Two doors", "6": "In focus", "7": "Watch list", "8": "Tomorrow"}


def rows_html(rows):
    out = []
    for r in rows:
        name = r.get("name") or r.get("label") or ""
        out.append('<div class="g-row"><span class="g-rowname">%s</span><b class="g-rowval">%s</b></div>'
                   % (E(name), E(r["value"])))
    return "\n".join(out)


def body_html(s):
    blk = s.get("block")
    if blk == "rows":
        return rows_html(s["figures"] if any(f.get("label") for f in s.get("figures", [])) else s["rows"])
    if blk == "bullets":
        return '<ul class="g-list">%s</ul>' % "\n".join('<li class="g-li">%s</li>' % E(b) for b in s["bullets"])
    if blk == "numbered":
        return '<ol class="g-list g-numlist">%s</ol>' % "\n".join(
            '<li class="g-li">%s</li>' % E(it if isinstance(it, str) else (it.get("text") or it.get("label") or ""))
            for k, it in enumerate(s["items"]))
    return ""


def slide_html(i):
    s = spec["slides"][i - 1]
    pal = s["palette"]
    head = s.get("heading") or s.get("title") or ""
    dek = s.get("dek") or ""
    extra = ""
    if i == 2:  # wordmark sits on the art here → dark ink band behind it
        pass
    if i == 3:
        extra = '\n<div class="g-foot">Follow The Rupee Magazine</div>'
    ground = "#E4F3F7" if pal.get("ground") == "#FDE8DE" else pal.get("ground", "#F4F5F7")
    return ('<section class="page" id="s%d" style="--g-ground:%s;--g-accent:%s">\n'
            '<img class="g-art" src="%s" alt="">\n'
            '<div class="g-header"><span class="g-wordmark">The Rupee Magazine</span></div>\n'
            '<div class="g-plate">\n'
            '<div class="g-kick">%s</div>\n'
            '<h1 class="g-head">%s</h1>\n'
            '<p class="g-dek">%s</p>\n'
            '<div class="g-body" data-body>%s</div>%s\n'
            '</div>\n'
            '</section>') % (i, pal["ground"], pal["accent"], ART[i], E(GROUPS[str(i)]), E(head), E(dek), body_html(s), extra)


CSS = """
:root{--g-ink:#12131A;--g-soft:#474A57;--g-hair:rgba(18,19,26,0.16);
      --g-accent:#B3260A;--g-accent-hi:#F2541B;--g-counter:#3546D6;--g-gain:#16734B;--g-loss:#B3260A;
      --g-scrim:rgba(244,245,247,0.92);--g-ground:#F4F5F7}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#12131A;font-family:Inter,system-ui,sans-serif;color:var(--g-ink)}
.page{width:1080px;height:1350px;position:relative;overflow:hidden;background:var(--g-ground);color:var(--g-ink)}
.g-art{position:absolute;left:0;top:124px;width:1080px;height:436px;object-fit:cover;display:block}
.g-header{position:absolute;left:0;right:0;top:0;height:124px;display:flex;align-items:center;padding-left:64px;background:var(--g-ground);z-index:3}
.g-wordmark{font-size:22px;font-weight:700;color:var(--g-ink)}
.g-plate{position:absolute;left:0;right:0;bottom:0;top:560px;background:var(--g-ground);z-index:2;
         padding:36px 64px 40px;display:flex;flex-direction:column}
.g-kick{font-size:20px;font-weight:700;color:var(--g-accent);line-height:1.2;margin-bottom:32px}
.g-head{font-family:Archivo,Inter,sans-serif;font-size:50px;line-height:1.06;font-weight:800;letter-spacing:-.012em;margin-top:0;text-wrap:balance}
.g-dek{font-size:25px;line-height:1.34;color:var(--g-soft);margin-top:35px;max-width:920px}
.g-body{margin-top:56px}
.g-list{list-style:none}
.g-li{font-size:20px;line-height:1.3;padding:0;margin-top:26px;border-top:0}
.g-li:first-child{border-top:0}
.g-numlist .g-li{font-size:22px;margin-top:30px}
.g-n{display:inline-block;width:40px;font-weight:800;color:var(--g-accent)}
.g-row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;border-top:1px solid var(--g-hair);padding-top:18px;padding-bottom:18px}
.g-row:first-of-type{border-top:0}
.g-rowname{font-size:22px;color:var(--g-soft);max-width:640px}
.g-rowval{font-size:30px;font-weight:800;color:var(--g-accent)}
.g-rownote{font-size:20px;color:var(--g-soft);flex-basis:100%%;margin:2px 0 12px}
.g-cta{margin-top:28px;font-size:28px;font-weight:700;color:var(--g-accent)}
.g-foot{margin-top:auto;padding-top:24px;font-size:22px;font-weight:700;color:var(--g-accent)}
"""


def build():
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>premarket-2026-12-16 · slides 2-8</title>'
             '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Archivo:wght@700;800&display=swap" rel="stylesheet">'
             '<link rel="stylesheet" href="../../../engine/runtime/grammar.css">'
             '<style>%s</style></head><body>' % CSS]
    for i in range(2, 8):
        parts.append(slide_html(i))
    parts.append("</body></html>")
    out = POST / "build/slides.html"
    out.write_text("\n".join(parts))
    print("wrote", out)


if __name__ == "__main__":
    build()
