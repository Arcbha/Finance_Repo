#!/usr/bin/env python3
"""Build build/slides.html (slides 2-8) from carousel.json: grammar.css classes, the colorist's tokens per slide,
one picture zone per slide (studio/SLIDE-GRAMMAR.md). The header band 0-124 px stays EMPTY: the engine's chrome
(wordmark, count, footer) is composited over each still by carousel.py."""
import json, html, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "engine"))
import carousel as C  # the editor's logo block (brand.json), drawn exactly as the engine draws it
POST = ROOT / "studio/carousels/premarket-2026-12-17"
spec = json.loads((POST / "carousel.json").read_text())
E = html.escape

# geometry per layout: text box style + picture zone style (px on the 1080x1350 page)
GEO = {
    "stack-top-left": {"text": "", "pic": "left:0;top:1040px;width:1080px;height:216px"},
    "split-vertical": {"text": "", "pic": "left:600px;top:124px;width:480px;height:1132px", "half": True},
    "stack-bottom": {"text": "top:580px", "pic": "left:0;top:124px;width:1080px;height:416px"},
    "frame-in-frame": {"text": "top:566px", "pic": "left:72px;top:130px;width:936px;height:400px"},
    "inset-zoom": {"text": "", "pic": "left:600px;top:124px;width:408px;height:440px", "narrow": True},
    "band-top-slim": {"text": "top:350px", "pic": "left:0;top:124px;width:1080px;height:200px"},
    "corner-stack": {"text": "top:392px", "pic": "left:0;top:124px;width:1080px;height:236px"},
}
TOK = {  # colorist tokens (color.json "approved" / roles)
    "sky": ("#E7EFF3", "#0D2433", "#46606F", "#B3242D", "rgba(13,36,51,.16)"),
    "sky2": ("#D5E4EC", "#0D2433", "#46606F", "#B3242D", "rgba(13,36,51,.16)"),
    "sea": ("#0F5285", "#F6F7F2", "#D5E4EC", "#F4B223", "rgba(246,247,242,.30)"),
    "amber": ("#F4B223", "#0D2433", "#0D2433", "#0D2433", "rgba(13,36,51,.30)"),
}
GROUND = {"#E7EFF3": "sky", "#D5E4EC": "sky2", "#0F5285": "sea", "#F4B223": "amber"}


def picture_src(path):
    return "../assets/" + path.split("/assets/", 1)[1] if "/assets/" in path else path


def body(s):
    blk = s.get("block")
    if blk == "rows":
        out = []
        rows = s["rows"]
        top = max([abs(r["pct"]) for r in rows if "pct" in r] or [1])
        for r in rows:
            if "pct" in r:   # bar of the % change: zero line in the middle, loss red, gain green (colorist tokens)
                v = r["pct"]; w = abs(v) / top * 46
                col = "var(--g-accent)" if v < 0 else "var(--g-gain)"
                left = 50 - w if v < 0 else 50
                bar = (f'<span class="bar"><i class="zero"></i><i class="fill" style="left:{left:.1f}%;width:{w:.1f}%;'
                       f'background:{col}"></i></span>')
                out.append(f'<span>{E(r["name"])}</span><span class="v" style="color:{col}">{E(r["value"])}</span>{bar}')
            else:
                note = f'<span class="c">{E(r.get("note", ""))}</span>' if r.get("note") else "<span></span>"
                out.append(f'<span>{E(r["name"])}</span><span class="v">{E(r["value"])}</span>{note}')
        return '<div class="g-rows">' + "".join(out) + "</div>"
    if blk == "numbered":
        items = []
        for it in s["items"]:
            items.append(f'<div><div><span class="f">{E(it["figure"])}</span><p>{E(it["text"])}</p></div></div>')
        return '<div class="g-num">' + "".join(items) + "</div>"
    if blk == "bullets":
        return '<div class="g-bul">' + "".join(f"<p>{E(b)}</p>" for b in s["bullets"]) + "</div>"
    return ""


def slide(i):
    s = spec["slides"][i - 1]
    ground, ink, soft, accent, rule = TOK[GROUND[s["palette"]["ground"]]]
    lay = s.get("layout", "stack-top-left")
    g = GEO["band-top-slim"] if i == 2 else GEO[lay]
    pic = picture_src(s.get("photo") or s["seedreamAssets"][0] if s.get("seedreamAssets") or s.get("photo") else "")
    if s.get("leaderFace") and s["leaderFace"] != "none":
        pic = "../assets/leaders/ramdev-x4.png"
    if i == 2:
        pic = "../assets/seedream/slide-2-signal-lenses.png"
    pos = {4: "center 18%", 6: "center 30%", 2: "center 50%"}.get(i, "center 40%")
    style = f"--g-ground:{ground};--g-ink:{ink};--g-soft:{soft};--g-accent:{accent};--g-rule:{rule};--g-gain:#1E7552"
    half = " half" if g.get("half") else ""
    narrow = g.get("narrow")
    tstyle = (g["text"] + ";width:500px") if narrow else g["text"]
    foot = f'<div class="g-foot">{E(s["foot"])}</div>' if s.get("foot") else ""
    head = (f'<p class="g-kicker">{E(s.get("kicker", ""))}</p>'
            f'<h1 class="g-title m"{' style="font-size:48px"' if narrow else ''}>{E(s["heading"])}</h1>'
            f'<p class="g-dek">{E(s["dek"])}</p>')
    return (f'<section class="page g" id="s{i}" style="{style}">'
            f'<img class="g-pic" style="{g["pic"]};object-position:{pos}" src="{pic}" alt="">'
            f'<div class="g-text{half}" style="{tstyle}">{head}<div class="g-body">{body(s)}</div></div>'
            f'{foot}</section>')


def end_slide(i):
    s = spec["slides"][i - 1]
    ground, ink, soft, accent, rule = TOK["sky"]
    style = f"--g-ground:{ground};--g-ink:{ink};--g-soft:{soft};--g-accent:{accent};--g-rule:{rule}"
    return (f'<section class="page g" id="s{i}" style="{style}">'
            f'<img class="g-pic" style="left:0;top:124px;width:1080px;height:376px;object-position:center 30%" src="../assets/seedream/slide-8-signal-back.png" alt="">'
            f'<div class="g-text" style="top:540px">'
            f'<p class="g-kicker">{E(s.get("kicker", ""))}</p>'
            f'<h1 class="g-title m">{E(s["line"])}</h1>'
            f'<p class="g-dek">{E(s["sub"])}</p>'
            f'<p class="g-cta">{E(s["cta"])}</p>'
            f'<div style="margin-top:30px">{C.brand_logo(40)}</div></div></section>')


CSS = """
.g-kicker{font-size:22px;line-height:1.2;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--g-soft);margin:0 0 30px}
.g-pic{position:absolute;object-fit:cover;object-position:center 40%}
.g-cta{font-size:30px;line-height:1.3;font-weight:700;color:var(--g-accent);margin-top:26px}
.g-dek{font-size:30px;margin-top:34px}
.g-foot{font-size:30px;font-weight:800;left:72px;right:auto;top:1212px;padding:0;border:0;background:none;color:var(--g-accent)}
.g-title.m{font-size:70px}
.g-text.half .g-title.m{font-size:54px}
.g-rows span{font-size:26px;padding-top:12px;padding-bottom:12px}
.g-num>div:first-child{padding-top:4px}
.g-rows .v{font-size:40px}
.g-num .f{font-size:40px}
.g-num p{font-size:23px;margin-top:34px}
.g-num>div{padding:14px 0}
.g-rows .bar{position:relative;display:block;width:260px;height:26px;align-self:center}
.g-rows .bar i{position:absolute;top:0;height:26px}
.g-rows .bar .zero{left:50%;width:2px;background:var(--g-ink)}
.g-rows .bar .fill{border-radius:2px}
.g-bul>p{font-size:26px}
.g-half-note{font-size:20px}
"""


def build():
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>premarket-2026-12-17 · slides 2-8</title>'
             '<link rel="stylesheet" href="/engine/runtime/grammar.css"><style>@font-face{font-family:"RM Logo";src:url(/engine/runtime/fonts/DMSerifDisplay.ttf)}body{margin:0;background:#12131A}' + CSS + '.g-tag{font-size:30px;font-weight:700}</style></head><body>']
    for i in range(2, 9):
        s = spec["slides"][i - 1]
        parts.append(end_slide(i) if s["type"] == "end" else slide(i))
    parts.append("</body></html>")
    out = POST / "build/slides.html"
    out.write_text("\n".join(parts))
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    build()
