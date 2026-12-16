#!/usr/bin/env python3
"""Build studio/carousels/premarket-2026-12-16/build/slides.html (slides 2-8) from carousel.json.

Grammar: engine/runtime/grammar.css linked, colours as --g-* straight from color.json.
Zones: header band 0-124 px is the wordmark only; text zone starts at 136 px; art lives in its own
zone, never under words (slide 3's plate is a paper plate over the still's upper area).
"""
import json, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[5]
POST = ROOT / "studio/carousels/premarket-2026-12-16"
spec = json.loads((POST / "carousel.json").read_text())
col = json.loads((POST / "color.json").read_text())

E = html.escape

ART = {
    2: "../assets/seedream/slide-2-thermal-indices.png",
    3: "../assets/seedream/slide-3-thermal-open-hand.png",
    4: "../assets/seedream/slide-4-thermal-signed-page.png",
    5: "../assets/seedream/slide-5-thermal-containers.png",
    6: "../assets/seedream/slide-6-thermal-shrimp-textile.png",
    7: "../assets/seedream/slide-7-thermal-clock-calendar.png",
    8: "../assets/seedream/slide-8-thermal-phone-face-down.png",
}

GROUPS = {
    "2": "The set-up",
    "3": "The Fed",
    "4": "The deal",
    "5": "Two doors",
    "6": "In focus",
    "7": "Watch list",
    "8": "Tomorrow",
}


def rows_html(rows):
    out = []
    for r in rows:
        out.append(
            '<div class="g-row"><span class="g-rowname">%s</span>'
            '<b class="g-rowval">%s</b></div>'
            '<div class="g-rownote">%s</div>' % (E(r["name"]), E(r["value"]), E(r["note"]))
        )
    return "\n".join(out)


def bullets_html(bullets):
    return "\n".join('<li class="g-li">%s</li>' % E(b) for b in bullets)


def numbered_html(items):
    return "\n".join(
        '<li class="g-li"><span class="g-n">%d</span>%s</li>' % (it["n"], E(it["text"])) for it in items
    )


def slide_html(i):
    s = spec["slides"][i - 1]
    pal = s["palette"]
    head = s.get("heading") or s.get("title") or ""
    dek = s.get("dek") or ""
    art = ART[i]
    body = ""
    if s.get("block") == "rows":
        body = rows_html(s["rows"])
    elif s.get("block") == "bullets":
        body = '<ul class="g-list">%s</ul>' % bullets_html(s["bullets"])
    elif s.get("block") == "numbered":
        body = '<ol class="g-list g-numlist">%s</ol>' % numbered_html(s["items"])
    return (
        '<section class="page" id="s%d" style="--g-ground:%s;--g-accent:%s">\n'
        '<img class="g-art" src="%s" alt="">\n'
        '<div class="g-header"><span class="g-wordmark">The Rupee Magazine</span></div>\n'
        '<div class="g-text">\n'
        '<div class="g-kick">%s</div>\n'
        '<h1 class="g-head">%s</h1>\n'
        '<p class="g-dek">%s</p>\n'
        '%s\n'
        '</div>\n'
        "</section>" % (i, pal["ground"], pal["accent"], art, E(GROUPS[str(i)]), E(head), E(dek), body)
    )


CSS = """
:root{--g-ink:#12131A;--g-soft:#474A57;--g-hair:rgba(18,19,26,0.16);
      --g-accent:#B3260A;--g-accent-hi:#F2541B;--g-counter:#3546D6;--g-gain:#16734B;--g-loss:#B3260A;
      --g-scrim:rgba(244,245,247,0.92);--g-ground:#F4F5F7}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#12131A;font-family:Inter,system-ui,sans-serif;color:var(--g-ink)}
.page{width:1080px;height:1350px;position:relative;overflow:hidden;background:var(--g-ground);color:var(--g-ink)}
.g-art{position:absolute;left:0;top:0;width:1080px;height:1350px;object-fit:cover;opacity:.96}
.g-header{position:absolute;left:64px;right:64px;top:0;height:124px;display:flex;align-items:center;z-index:3}
.g-wordmark{font-size:22px;font-weight:700;letter-spacing:.01em;color:var(--g-ink)}
.g-text{position:absolute;left:64px;right:64px;top:136px;z-index:3}
.g-kick{font-size:20px;font-weight:700;letter-spacing:.10em;text-transform:uppercase;color:var(--g-soft)}
.g-head{font-family:Archivo,Inter,sans-serif;font-size:56px;line-height:1.04;font-weight:800;letter-spacing:-.012em;margin-top:18px;text-wrap:balance}
.g-dek{font-size:25px;line-height:1.36;color:var(--g-soft);margin-top:18px;max-width:880px}
.g-list{list-style:none;margin-top:22px}
.g-li{font-size:24px;line-height:1.34;padding:12px 0;border-top:1px solid var(--g-hair)}
.g-li:first-child{border-top:0}
.g-n{display:inline-block;width:38px;font-weight:800;color:var(--g-accent)}
.g-row{display:flex;justify-content:space-between;align-items:baseline;border-top:1px solid var(--g-hair);padding-top:12px}
.g-row:first-of-type{border-top:0;padding-top:0}
.g-rowname{font-size:22px;color:var(--g-soft);max-width:640px}
.g-rowval{font-size:30px;font-weight:800;color:var(--g-accent)}
.g-rownote{font-size:20px;color:var(--g-soft);margin:2px 0 12px}
/* --- slide 2: data rows, art top, text plate bottom ------------------------- */
#s2 .g-art{object-position:center 32%}
#s2 .g-text{top:136px;left:64px;right:64px}
#s2 .g-head{font-size:50px}
#s2 .g-plate{position:absolute;left:0;right:0;bottom:0;height:600px;background:var(--g-scrim);z-index:2}
#s2 .g-body{position:absolute;left:64px;right:64px;top:742px;z-index:3}
/* --- slide 3: signature-follow, paper plate over the still upper area ------- */
#s3 .g-art{object-position:center 78%}
#s3 .g-plate{position:absolute;left:64px;right:64px;top:136px;height:690px;background:var(--g-scrim);border-radius:4px;z-index:2}
#s3 .g-text{top:172px;left:100px;right:100px}
#s3 .g-head{font-size:52px}
#s3 .g-lower{position:absolute;left:64px;right:64px;bottom:150px;z-index:3}
#s3 .g-foot{position:absolute;left:64px;right:64px;bottom:64px;z-index:3;font-size:24px;font-weight:700;color:var(--g-counter)}
/* --- slide 4: deal, art right ---------------------------------------------- */
#s4 .g-art{object-position:center 46%}
#s4 .g-plate{position:absolute;left:0;right:0;bottom:0;height:640px;background:var(--g-scrim);z-index:2}
#s4 .g-body{position:absolute;left:64px;right:64px;bottom:84px;z-index:3}
/* --- slide 5: wild, numbered over ice -------------------------------------- */
#s5 .g-art{object-position:center 24%}
#s5 .g-plate{position:absolute;left:0;right:0;bottom:0;height:760px;background:var(--g-scrim);z-index:2}
#s5 .g-body{position:absolute;left:64px;right:64px;bottom:64px;z-index:3}
/* --- slide 6: explainer, numbered ------------------------------------------ */
#s6 .g-art{object-position:center 20%}
#s6 .g-plate{position:absolute;left:0;right:0;bottom:0;height:800px;background:var(--g-scrim);z-index:2}
#s6 .g-body{position:absolute;left:64px;right:64px;bottom:64px;z-index:3}
/* --- slide 7: proof bullets ------------------------------------------------- */
#s7 .g-art{object-position:center 26%}
#s7 .g-plate{position:absolute;left:0;right:0;bottom:0;height:700px;background:var(--g-scrim);z-index:2}
#s7 .g-body{position:absolute;left:64px;right:64px;bottom:84px;z-index:3}
/* --- slide 8: end / follow -------------------------------------------------- */
#s8 .g-art{object-position:center 70%}
#s8 .g-plate{position:absolute;left:0;right:0;bottom:0;height:820px;background:var(--g-scrim);z-index:2}
#s8 .g-body{position:absolute;left:64px;right:64px;bottom:64px;z-index:3}
#s8 .g-cta{font-size:30px;font-weight:800;color:var(--g-counter);margin-top:18px}
#s8 .g-editor{position:absolute;right:64px;bottom:64px;width:150px;height:150px;z-index:4}
"""


def build():
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8">'
             '<title>premarket-2026-12-16 · slides 2-8</title>'
             '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Archivo:wght@700;800&display=swap" rel="stylesheet">'
             '<link rel="stylesheet" href="../../../engine/runtime/grammar.css">'
             '<style>%s</style></head><body>' % CSS]
    for i in range(2, 9):
        sec = slide_html(i)
        # move body block out of .g-text into its own zone for the plate layouts
        s = spec["slides"][i - 1]
        body_inner = ""
        if s.get("block") == "rows":
            body_inner = rows_html(s["rows"])
        elif s.get("block") == "bullets":
            body_inner = '<ul class="g-list">%s</ul>' % bullets_html(s["bullets"])
        elif s.get("block") == "numbered":
            body_inner = '<ol class="g-list g-numlist">%s</ol>' % numbered_html(s["items"])
        sec = sec.replace(body_inner, "", 1)
        sec = sec.replace('<div class="g-text">', '<div class="g-plate"></div>\n<div class="g-text">', 1)
        if i == 3:
            sec = sec.replace('<p class="g-dek">', '<p class="g-dek">', 1)
            sec = sec.replace("</div>\n</section>",
                              '</div>\n<div class="g-lower" data-body><p class="g-dek2">%s</p>\n'
                              '<ul class="g-list">%s</ul></div>\n'
                              '<div class="g-foot">%s</div>\n</section>' % (
                                  "", bullets_html(s["bullets"]), E(s["foot"])))
        elif i == 8:
            extra = ('<div class="g-body" data-body><ul class="g-list">%s</ul>'
                     '<div class="g-cta">%s</div></div>' % (bullets_html(s["bullets"]), E(s.get("cta") or s.get("sub") or "")))
            sec = sec.replace("</div>\n</section>", "</div>\n" + extra + "\n</section>")
        else:
            sec = sec.replace("</div>\n</section>",
                              '</div>\n<div class="g-body" data-body>%s</div>\n</section>' % body_inner)
        parts.append(sec)
    parts.append("</body></html>")
    out = POST / "build/slides.html"
    out.write_text("\n".join(parts))
    print("wrote", out)


if __name__ == "__main__":
    build()
