#!/usr/bin/env python3
"""Typeset slides 2-4 of postmarket-2026-12-10 as HTML pages, render them to PNG.

Everything on screen is a string from carousel.json copy[]; every colour is a
color.json token; the top 110 px and the bottom 92 px belong to the chrome.
Run: python3 studio/carousels/postmarket-2026-12-10/tools/render_slides.py
"""
import asyncio
import json
import re
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[4]        # <root>/studio/carousels/<slug>/tools/render_slides.py
sys.path.insert(0, str(ROOT / "engine"))
from carousel import render_html  # noqa: E402

SLUG = "postmarket-2026-12-10"
POST = ROOT / "studio" / "carousels" / SLUG
BUILD = POST / "build"
BUILD.mkdir(parents=True, exist_ok=True)
FONT = "/engine/runtime/fonts/library.css"

spec = json.loads((POST / "carousel.json").read_text())
C = json.loads((POST / "color.json").read_text())
# flat colour table: the roles' hex values (celadon, celadon2, paper, ink, soft, loss_text …)
# plus the top-level string tokens (base, type, type_soft, accent, accent_text, gain, loss, counter,
# hairline, scrim). `ground` is a list, so it is skipped. Nothing else may be used as a colour.
T = {k: v["hex"] for k, v in C["roles"].items()}
T.update({k: v for k, v in C.items() if isinstance(v, str)})
S = spec["slides"]

HEAD = "Archivo"   # the post's headline face: sturdy, wide, has ₹ (studio/type/roster.json)
BODY = "Inter"


def tok(name):
    return T[name]


CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px}}
body{{font-family:'{BODY}',sans-serif;color:{tok('ink')};-webkit-font-smoothing:antialiased;
  font-kerning:normal;font-variant-numeric:tabular-nums lining-nums}}
.page{{position:relative;width:1080px;height:1350px;overflow:hidden}}
.g{{position:absolute}}
.band{{position:absolute}}
.hair{{position:absolute;background:{tok('hairline')}}}
.bar{{position:absolute;border-radius:0}}
.ink{{color:{tok('ink')}}}
.soft{{color:{tok('soft')}}}
.loss{{color:{tok('loss_text')}}}
.gain{{color:{tok('gain')}}}
.leaf{{color:{tok('leaf_text')}}}
.kick{{font-size:30px;font-weight:600;line-height:1.2;letter-spacing:.01em}}
.lead{{font-weight:500;line-height:1.2}}
.head{{font-weight:600;line-height:1.2}}
.lab{{font-weight:600;line-height:1.2}}
.num{{font-family:'{HEAD}',sans-serif;font-weight:600;line-height:1;
  font-variant-numeric:tabular-nums;font-feature-settings:'tnum' 1;letter-spacing:-.02em}}
.note{{font-weight:500;line-height:1.3}}
"""


def div(cls, txt, style, role=""):
    r = f' data-role="{role}"' if role else ""
    return f'<div class="g {cls}" data-t{r} style="{style}">{escape(str(txt))}</div>'


def rule(top, left=72, width=936, h=2):
    return f'<div class="hair" style="left:{left}px;top:{top}px;width:{width}px;height:{h}px"></div>'


def band(top, height, color, left=0, width=1080):
    return (f'<div class="band" style="left:{left}px;top:{top}px;'
            f'width:{width}px;height:{height}px;background:{color}"></div>')


def bar(left, top, w, h, color, op=1):
    return (f'<div class="bar" style="left:{left}px;top:{top}px;width:{max(w, 6)}px;'
            f'height:{h}px;background:{color};opacity:{op}"></div>')


def pctnum(s):
    return abs(float(s.replace("\u2212", "-").replace("+", "").replace("%", "").strip()))


def page(inner, bg):
    return f'<div class="page" style="background:{bg}">{inner}</div>'


HEAD_DOC = (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<link rel="stylesheet" href="{FONT}"><style>{CSS}</style>')

# ── slide 2 · data / stack-bottom — the folk market board, register below ──
c2 = S[1]["copy"]
rows = [(c2[2], c2[3], c2[4]), (c2[5], c2[6], c2[7]),
        (c2[8], c2[9], c2[10]), (c2[11], c2[12], c2[13])]
ART2 = (POST / "assets/seedream/slide-2-board.png").as_uri()

p2 = [
    f'<div class="g" style="left:0;top:0;width:1080px;height:1350px;'
    f'background:url(\'{ART2}\') center/cover no-repeat"></div>',
    div("kick soft", c2[0], "left:72px;top:640px", "kicker"),
    div("lead ink", c2[1], "left:72px;top:700px;width:936px;font-size:44px;line-height:1.25",
        "lead"),
    # row 1 — the hero figure: the Nifty % at 118 px, the one hero size on this slide
    div("lab soft", rows[0][0], "left:72px;top:850px;font-size:28px", "data"),
    div("num ink", rows[0][1], "left:72px;top:908px;font-size:44px", "data"),
    div("num loss", rows[0][2], "right:72px;top:836px;font-size:118px", "figure"),
    rule(966),
]
for top, (lab, val, pct) in zip((985, 1045, 1105), rows[1:]):
    p2 += [
        div("lab soft", lab, f"left:72px;top:{top}px;font-size:44px;line-height:1", "data"),
        div("num ink", val, f"left:410px;top:{top}px;font-size:44px", "data"),
        div("num " + ("loss" if pct.startswith("\u2212") else "gain"),
            pct, f"right:72px;top:{top}px;font-size:44px", "data"),
    ]
p2 += [
    # the two notes are ONE block (one caption set on two lines): no gap to police inside it
    f'<div class="g note soft" data-t data-role="caption" style="left:72px;top:1181px;width:936px;'
    f'font-size:28px;line-height:1.3">{escape(c2[-2])}<br>{escape(c2[-1])}</div>',
]

# ── slide 4 · data / split-horizontal — bare tree above, full tree below ───
c4 = S[3]["copy"]
losses = [(c4[2], c4[3], c4[4]), (c4[5], c4[6], c4[7])]
quiet = [(c4[8], c4[9], c4[10]), (c4[11], c4[12], c4[13])]
MAXW = 380
FULL = pctnum(losses[0][2])                            # 1.85 % is the full bar length
ART4 = (POST / "assets/seedream/slide-4-two-trees.png").as_uri()
SCRIM = T["celadon"] + "EB"                            # celadon at 92 %: a light plate on the art


def plate(top, h, tint=SCRIM, left=60, width=960):
    return (f'<div class="g" style="left:{left}px;top:{top}px;width:{width}px;height:{h}px;'
            f'background:{tint}"></div>')


p4 = [
    f'<div class="g" style="left:0;top:0;width:1080px;height:1350px;'
    f'background:url(\'{ART4}\') center/cover no-repeat"></div>',
    plate(106, 64, left=60, width=430),                 # a small plate under the kicker
    div("kick soft", c4[0], "left:96px;top:122px", "kicker"),
    plate(180, 452),                                   # the loss pair sits on the bare tree
]
for i, (lab, val, pct) in enumerate(losses):
    y = 200 + i * 214
    p4 += [
        div("lab soft", lab, f"left:96px;top:{y}px;font-size:28px", "data"),
        div("num ink", val, f"left:96px;top:{y + 58}px;font-size:44px", "data"),
        div("num loss", pct, f"right:96px;top:{y + (0 if i == 0 else 26)}px;"
                 f"font-size:{118 if i == 0 else 96}px",
            "figure" if i == 0 else "data"),
        bar(96, y + 132, round(MAXW * pctnum(pct) / FULL), 12 if i == 0 else 9, T["loss"]),
    ]
p4 += [
    plate(700, 384),                                   # the quiet pair on the full tree
    div("lab soft", quiet[0][0], "left:96px;top:724px;font-size:28px", "data"),
    div("num ink", quiet[0][1], "left:96px;top:782px;font-size:44px", "data"),
    div("num leaf", quiet[0][2], "right:96px;top:782px;font-size:44px", "data"),
    bar(96, 848, round(MAXW * pctnum(quiet[0][2]) / FULL), 10, T["leaf"]),
    rule(902, 96, 888),
    div("lab soft", quiet[1][0], "left:96px;top:928px;font-size:28px", "data"),
    div("num ink", quiet[1][1], "left:96px;top:986px;font-size:44px", "data"),
    div("num leaf", quiet[1][2], "right:96px;top:986px;font-size:44px", "data"),
    bar(96, 1052, round(MAXW * pctnum(quiet[1][2]) / FULL), 10, T["leaf"]),
    plate(1140, 108),                                  # the caption plate on the lower tree
    div("lead ink", c4[-1], "left:96px;top:1168px;width:888px;font-size:44px", "caption"),
]

# ── slide 3 · signature-follow / full-bleed-caption ────────────────────────
c3 = S[2]["copy"]


def with_pct(txt, style):
    """Escape txt, wrapping each number% run in a coloured span; the string stays verbatim."""
    out = []
    for part in re.split(r"(\d[\d,]*(?:\.\d+)?%)", txt):
        if part and re.fullmatch(r"\d[\d,]*(?:\.\d+)?%", part):
            out.append(f'<span style="{style}">{escape(part)}</span>')
        else:
            out.append(escape(part or ""))
    return "".join(out)


R4 = with_pct(c3[4], "color:" + tok("loss_text"))
p3 = [
    f'<div class="g" style="left:0;top:0;width:1080px;height:1350px;'
    f'background:url(\'{(POST / "assets/seedream/slide-3-watcher-b.png").as_uri()}\') '
    f'center/cover no-repeat"></div>',
    band(150, 1104, T["scrim"], 0, 600),
    div("kick soft", c3[0], "left:72px;top:186px", "kicker"),
    div("head ink", c3[1], "left:72px;top:250px;width:460px;font-size:64px", "head"),
    div("lead ink", c3[2], "left:72px;top:584px;width:460px;font-size:34px;line-height:1.35", "body"),
    div("lead ink", c3[3], "left:72px;top:694px;width:460px;font-size:34px;line-height:1.35", "body"),
    f'<div class="g lead ink" data-t data-role="figure" style="left:72px;top:804px;width:460px;'
    f'font-size:36px;line-height:1.3">{R4}</div>',
    div("note", c3[5], f"left:72px;top:1118px;width:460px;font-size:34px;font-weight:600;"
                       f"color:{tok('accent_text')}", "follow"),
]

# ── slide 5 · wild / dark — the coil engraving carries the frame ───────────
c5 = S[4]["copy"]
DSCRIM = C["dark"]["scrim"]                     # petrol at 84 %: the dark plate on the coil


def sp(txt, pairs):
    """Escape txt and style each run in place; the sentence itself stays verbatim."""
    out = escape(txt)
    for s, css in pairs:
        out = out.replace(escape(s), f'<span style="{css}">{escape(s)}</span>')
    return out


C1 = sp(c5[1], [("7%", f"color:{tok('celadon')}"),
                ("\u20b9148", f"font-size:124px;line-height:.92;color:{tok('loss_hi')}")])
C3 = sp(c5[3], [("2.16%", f"color:{tok('loss_hi')}")])
C4 = sp(c5[4], [("\u20b94,279 crore", f"font-weight:700;color:{tok('celadon')}")])
p5 = [
    f'<div class="g" style="left:0;top:0;width:1080px;height:1350px;'
    f'background:url(\'{(POST / "assets/seedream/slide-5-coil-d.png").as_uri()}\') '
    f'center/cover no-repeat"></div>',
    plate(104, 66, tint=DSCRIM, left=60, width=470),        # the kicker gets its own plate
    div("kick", c5[0], f"left:72px;top:122px;font-size:28px;color:{tok('celadon')}", "kicker"),
    plate(758, 500, tint=DSCRIM, left=0, width=1080),       # the reading plate on the coil floor
    rule(758, 72, 936),
    f'<div class="g lead" data-t data-role="body" style="left:72px;top:776px;width:936px;'
    f'font-size:44px;line-height:1.15;color:{tok("celadon")}">{C1}</div>',
    div("lead", c5[2], f"left:72px;top:968px;width:936px;font-size:44px;line-height:1.2;"
                       f"color:{tok('celadon')}", "body"),
    f'<div class="g lead" data-t data-role="figure" style="left:72px;top:1090px;width:936px;'
    f'font-size:44px;line-height:1.15;color:{tok("celadon")}">{C3}</div>',
    f'<div class="g note" data-t data-role="caption" style="left:72px;top:1173px;width:936px;'
    f'font-size:28px;line-height:1.3;color:{tok("soft_dark")}">{C4}</div>',
]

# ── slide 6 · explainer / magazine-columns — four filing notices ───────────
c6 = S[5]["copy"]
NOTES = [   # (sentence, number, colour) — the sentence stays whole, the number an inline span
    (c6[1], "\u20b9945", "leaf_text"),
    (c6[2], "\u20b9288.40", "leaf_text"),
    (c6[3], "92.76", "slate"),
    (c6[4], "$90.35", "ink"),
]
p6 = [
    f'<div class="g" style="left:0;top:0;width:1080px;height:1350px;'
    f'background:url(\'{(POST / "assets/seedream/slide-6-notices.png").as_uri()}\') '
    f'center/cover no-repeat"></div>',
    div("kick", c6[0], f"left:72px;top:122px;font-size:28px;color:{tok('leaf_text')}", "kicker"),
]
X6, G6, CW6, CH6, Y6 = 72, 24, 456, 220, 640
for i, (sent, num, ck) in enumerate(NOTES):
    x = X6 + (i % 2) * (CW6 + G6)              # 2 × 2 grid of equal cards, 24px gutter
    y = Y6 + (i // 2) * (CH6 + G6)
    big = ("font-size:118px;line-height:.9;font-weight:600;"
           if i == 0 else "font-size:44px;line-height:1.05;font-weight:600;")
    pre, post = sent.split(num, 1)             # the numeral stays inline: no comma at a line start
    p6 += [
        f'<div class="g" style="left:{x}px;top:{y}px;width:{CW6}px;height:{CH6}px;'
        f'background:{C["scrim"]}"></div>',
        bar(x, y, 6, CH6, T["leaf_text"], 1),
        f'<div class="g lead ink" data-t data-role="body" style="left:{x + 24}px;top:{y + 16}px;'
        f'width:{CW6 - 44}px;font-size:28px;line-height:1.3">'
        f'{escape(pre)}<span style="{big}color:{tok(ck)}">{escape(num)}</span>{escape(post)}</div>',
    ]
p6 += [
    plate(1110, 136, tint=C["scrim"], left=60, width=960),
    div("lead ink", c6[5], "left:96px;top:1128px;width:888px;font-size:44px;line-height:1.2",
        "caption"),
]



# ── slide 7 · proof / corner-stack — a departure board on petrol ───────────
c7 = S[6]["copy"]
SCR = T["scrim"]
HERO7 = "font-size:124px;line-height:.95;color:" + tok("leaf_text")


def emph(txt, spans, size, color):
    """Escape txt, enlarging each given span in place; the string stays verbatim."""
    out = escape(txt)
    for s in spans:
        out = out.replace(escape(s), f'<span style="font-size:{size}px;line-height:.95;'
                                     f'color:{color}">{escape(s)}</span>')
    return out


p7 = [
    f'<div class="g" style="left:0;top:0;width:1080px;height:1350px;'
    f'background:url(\'{(POST / "assets/seedream/slide-7-platform.png").as_uri()}\') '
    f'center/cover no-repeat"></div>',
    div("kick", c7[0], f"left:72px;top:122px;font-size:28px;color:{tok('slate')}", "kicker"),
    # board 1 — the money that came back: the number standing up inside its own sentence
    f'<div class="g lead ink" data-t data-role="body" style="left:72px;top:196px;width:936px;'
    f'font-size:44px;line-height:1.25">'
    f'{sp(c7[1], [("\u20b93,412.23", HERO7), ("Wednesday 9 December", "font-weight:700")])}</div>',
    # board 2 — the futures: ONE plate on the clear sky band, the sentence on two lines
    plate(556, 180, tint=SCR, left=60, width=960),
    f'<div class="g lead ink" data-t data-role="body" style="left:96px;top:584px;width:760px;'
    f'font-size:44px;line-height:1.3">'
    f'{sp(c7[2], [("0.8", "color:" + tok("slate")), ("1.2", "color:" + tok("slate"))])}</div>',
    # board 3 — the closing line on its own plate at the foot
    plate(1000, 214, tint=SCR, left=60, width=960),
    f'<div class="g lead ink" data-t data-role="caption" style="left:96px;top:1024px;width:888px;'
    f'font-size:44px;line-height:1.25">'
    f'{sp(c7[3], [("25,700", "font-weight:700;color:" + tok("slate"))])}</div>',
]

# ── render ─────────────────────────────────────────────────────────────────
jobs = []
SECTIONS = []
for n, parts, bg in ((2, p2, T["base"]), (3, p3, T["base"]), (4, p4, T["base"]),
                     (5, p5, T["petrol"]), (6, p6, T["base"]), (7, p7, T["celadon2"])):
    doc = HEAD_DOC + page("".join(parts), bg)
    doc = doc.replace(f'href="{FONT}"', f'href="{(ROOT / FONT[1:]).as_uri()}"')
    jobs.append((doc, BUILD / f"slide-{n}.png", False))
    SECTIONS.append(f'<section class="page" id="s{n}" style="background:{bg}">{"".join(parts)}</section>')
meas = asyncio.run(render_html(jobs))

(BUILD / "slides.html").write_text((HEAD_DOC + "<style>.page[hidden]{display:none}</style>" + "".join(SECTIONS)).replace(f'href="{FONT}"', f'href="{(ROOT / FONT[1:]).as_uri()}"'))
SAFE_TOP, SAFE_BOT, SAFE_L, SAFE_R = 110, 1258, 72, 1008
for n, m in zip((2, 3, 4, 5, 6, 7), meas):
    png = BUILD / f"slide-{n}.png"
    bad = []
    for x in m:
        if x["x"] < SAFE_L - 0.5 or x["x"] + x["w"] > SAFE_R + 0.5:
            bad.append(f"margin '{x['text'][:20]}' {x['x']:.0f}..{x['x'] + x['w']:.0f}")
        if x["y"] < SAFE_TOP - 0.5:
            bad.append(f"top chrome '{x['text'][:20]}' y={x['y']:.0f}")
        if x["y"] + x["h"] > SAFE_BOT + 0.5:
            bad.append(f"bottom chrome '{x['text'][:20]}' {x['y'] + x['h']:.0f}")
        if x["size"] < 27.5:
            bad.append(f"under 28px '{x['text'][:20]}' {x['size']:.0f}")
        if x.get("over"):
            bad.append(f"clipped '{x['text'][:20]}'")
    rects = sorted(m, key=lambda x: x["y"])
    for i, a in enumerate(rects):
        for b in rects[i + 1:]:
            if (b["y"] < a["y"] + a["h"] - 1 and b["x"] < a["x"] + a["w"] - 1
                    and a["x"] < b["x"] + b["w"] - 1 and a["y"] < b["y"] + b["h"] - 1):
                bad.append(f"overlap '{a['text'][:16]}' / '{b['text'][:16]}'")
    print(f"slide-{n}.png {png.stat().st_size // 1024}kb · {len(m)} text nodes · "
          + ("clean" if not bad else " / ".join(bad)))
    print("   " + " | ".join(f"{x['y']:.0f}+{x['h']:.0f} {x['size']:.0f}px {x['text'][:16]}"
                             for x in rects))

# ── point slides 2-5 at the rendered pixels ────────────────────────────────
spec = json.loads((POST / "carousel.json").read_text())
for n in (2, 3, 4, 5, 6, 7):
    spec["slides"][n - 1]["src"] = f"studio/carousels/{SLUG}/build/slide-{n}.png"
    spec["slides"][n - 1]["frame"] = 0
(POST / "carousel.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n")
print("carousel.json: slides 2-7 got src + frame:0")
