"""writes concepts/a*.html and b*.html (b = a's pages, palette swapped to color.json options.b, the art recoloured in pixels by
prep.py) — one template, two palettes. Colours: color.json only (colorist); black/white/greys are neutrals.
Run: python3 studio/posters/postmarket-2026-12-02-cover/recipes/pages.py
"""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
C = D / "concepts"
C.mkdir(exist_ok=True)
col = json.loads((D.parents[1] / "carousels/postmarket-2026-12-02/color.json").read_text())
ob = col["options"]["b"]

PAL = {
    "a": {"dark": col["base"], "dark2": "#000000", "on_dark": col["type"], "soft": col["type_soft"], "spike": col["accent"],
          "light": col["explainer"]["ground"][0], "light2": col["explainer"]["ground"][1], "ink": col["explainer"]["type"],
          "spike_l": "#B85A00", "art": "art-x4.png", "rot": "art-rot.png", "fur": "fur-dark.png", "cover_bg": "#000000"},
    "b": {"dark": ob["explainer"]["ground"][0], "dark2": ob["explainer"]["ground"][1], "on_dark": ob["explainer"]["type"],
          "soft": ob["ground"][0], "spike": ob["explainer"]["accent"], "light": ob["ground"][0], "light2": ob["ground"][1],
          "ink": ob["type"], "spike_l": ob["accent"], "art": "art-x4-b.png", "rot": "art-rot-b.png", "fur": "fur-b.png",
          "cover_bg": ob["explainer"]["ground"][0]},
}

HEAD = """<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="/engine/runtime/fonts/library.css">
<script src="/engine/runtime/poster-kit.js"></script>
<style>
/* {note} */
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:{bg}}}
.s{{position:absolute;inset:0;overflow:hidden;background:{bg}}}
.t{{position:absolute}}
"""


def cover(k, p):
    note = (f"option {k} · cover · the editor's blue torch creature (bookmark 20261128-191440-shots-04, 'Bad day and looking for a "
            "reason'), its own pixels upscaled x4 (Real-ESRGAN), framed 4:5 with its crown sinking into the dark; our words above "
            "it. " + ("Same art, own palette (keep)." if k == "a" else "Option b: the same pixels gradient-mapped into color.json options.b."))
    return HEAD.format(note=note, bg=p["cover_bg"]) + f"""
.art{{position:absolute;left:-50px;top:330px;width:1180px;height:909px;
  -webkit-mask-image:linear-gradient(180deg,transparent 0,rgba(0,0,0,.35) 14%,#000 36%,#000 88%,transparent 100%);
  mask-image:linear-gradient(180deg,transparent 0,rgba(0,0,0,.35) 14%,#000 36%,#000 88%,transparent 100%)}}
.date{{left:74px;top:132px;font:700 30px/1 'Satoshi',Arial,sans-serif;color:{p['soft']};white-space:nowrap}}
.h1{{left:70px;top:176px;font:800 128px/1 'Cabinet Grotesk',Arial,sans-serif;color:{p['on_dark']};white-space:nowrap;letter-spacing:-.02em}}
.h2{{left:72px;top:318px;font:800 104px/1 'Cabinet Grotesk',Arial,sans-serif;color:{p['spike']};white-space:nowrap;letter-spacing:-.02em}}
</style></head>
<body><section class="s">
  <img class="art" id="art" src="../assets/{p['art']}" alt="">
  <div class="t date" data-t="copy">2 December · Close</div>
  <div class="t h1" id="hero" data-t="headline" data-hero data-cite="Sensex −1.01% at 83,630.69: Kotak Neo close report + Mint (fall past 1%, 2nd day)">The Sensex fell 1%.</div>
  <div class="t h2" data-t="headline">Who pushed it?</div>
</section>
<script>window.posterReady = async () => {{ await PK.fonts(); PK.fitWidth('#hero', 936); }};</script>
</body></html>
"""


ROWS = [("Nifty IT, the worst sector", "−2.2%", 228, "Nifty IT −2.24%: Kotak Neo + Mint (~2%)"),
        ("Sensex", "−1.0%", 134, "Sensex −1.01%: Kotak Neo + Mint"),
        ("Nifty Midcap 100", "−1.0%", 134, "Midcap100 −1.04%: Kotak Neo (rounded)"),
        ("Nifty 50", "−0.9%", 124, "Nifty −0.86%: Kotak Neo + Mint"),
        ("Nifty Smallcap 100", "−0.4%", 72, "Smallcap100 −0.42%: Kotak Neo (rounded)")]


def slide2(k, p):
    note = (f"option {k} · slide 2 · the close: each figure is cut from the creature's own fur (a swatch of the x4 art, "
            "background-clip text) and set at a size that acts its fall — IT, the worst, is the biggest. Data made from the material.")
    rows, y = [], 392
    for lab, fig, px, cite in ROWS:
        rows.append(f'  <div class="t lab" style="top:{y + px - 46}px" data-t="copy">{lab}</div>\n'
                    f'  <div class="t fig" style="top:{y}px;font-size:{px}px" data-t="figure" data-cite="{cite}">{fig}</div>')
        y += px + 18
    return HEAD.format(note=note, bg=p["light"]) + f"""
.s{{background:linear-gradient(180deg,{p['light']} 0,{p['light2']} 100%)}}
.k{{left:72px;top:140px;font:700 30px/1 'Satoshi',Arial,sans-serif;color:{p['spike_l']};white-space:nowrap}}
.h{{left:70px;top:186px;font:800 84px/1 'Cabinet Grotesk',Arial,sans-serif;color:{p['ink']};white-space:nowrap;letter-spacing:-.015em}}
.sub{{left:72px;top:290px;width:900px;font:500 32px/1.25 'Satoshi',Arial,sans-serif;color:{p['ink']}}}
.lab{{left:72px;font:700 30px/1 'Satoshi',Arial,sans-serif;color:{p['ink']};white-space:nowrap}}
.fig{{right:66px;font-family:'Cabinet Grotesk',Arial,sans-serif;font-weight:900;line-height:1;letter-spacing:-.03em;white-space:nowrap;
  background:url(../assets/{p['fur']}) center/cover;-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 8px 10px rgba(0,0,0,.28))}}
</style></head>
<body><section class="s">
  <div class="t k" data-t="copy">The close, 2 December</div>
  <div class="t h" data-t="headline">A second day down.</div>
  <div class="t sub" data-t="copy">After the Nifty's best month in six years, in November.</div>
{chr(10).join(rows)}
</section></body></html>
"""


def slide3(k, p):
    note = (f"option {k} · slide 3 (signature-follow, coverEcho): the cover's creature returns turned on its side, peeking in from "
            "the right edge, its torch now swinging left across the three outside pushes — the same x4 pixels, rotated, its own beam. "
            "Subtle follow footer in the accent, no arrow.")
    items = [("5.06%", "The US 10-year bond yield. Money leans back to America.", "US 10-yr 5.06%: Mint (Geojit) + ET (US 2-yr 4.84%, hawkish bets)"),
             ("$95", "Brent crude, a barrel. Dearer oil for India.", "Brent ~$95: Mint + Kotak Neo ($96.31)"),
             ("Friday", "The RBI decides. Markets price a 0.50-point hike; most economists polled say 0.25.", "RBI Friday, 50 bp priced vs 25 bp polled: ET (Reuters poll) + Mint")]
    out, y = [], 452
    for fig, cap, cite in items:
        out.append(f'  <div class="t f" style="top:{y}px" data-t="figure" data-cite="{cite}">{fig}</div>\n'
                   f'  <div class="t c" style="top:{y + 66}px" data-t="copy">{cap}</div>')
        y += 210
    return HEAD.format(note=note, bg=p["dark"]) + f"""
.art{{position:absolute;left:330px;top:120px;width:982px;height:1275px;
  -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 27%),linear-gradient(180deg,transparent 0,#000 12%,#000 86%,transparent 100%);
  -webkit-mask-composite:source-in;mask-image:linear-gradient(90deg,transparent 0,#000 27%),linear-gradient(180deg,transparent 0,#000 12%,#000 86%,transparent 100%);mask-composite:intersect}}
.beam{{position:absolute;inset:0;background:radial-gradient(ellipse 560px 300px at 560px 640px,rgba(255,255,255,.10),transparent 72%)}}
.k{{left:72px;top:150px;font:700 28px/1 'Satoshi',Arial,sans-serif;color:{p['spike']};white-space:nowrap}}
.h{{left:72px;top:194px;width:470px;font:800 66px/1.04 'Cabinet Grotesk',Arial,sans-serif;color:{p['on_dark']};letter-spacing:-.015em}}
.f{{left:72px;font:800 58px/1 'Cabinet Grotesk',Arial,sans-serif;color:{p['spike']};white-space:nowrap}}
.c{{left:72px;width:420px;font:500 28px/1.25 'Satoshi',Arial,sans-serif;color:{p['on_dark']}}}
.foot{{left:72px;top:1150px;width:500px;font:700 28px/1.25 'Satoshi',Arial,sans-serif;color:{p['spike']}}}
</style></head>
<body><section class="s">
  <img class="art" src="../assets/{p['rot']}" alt="">
  <div class="beam"></div>
  <div class="t k" data-t="copy">Why it fell</div>
  <div class="t h" data-t="headline">Analysts point to three outside pushes.</div>
{chr(10).join(out)}
  <div class="t foot" data-t="copy">Follow The Rupee Magazine. We find the reason behind every red day.</div>
</section></body></html>
"""


for k, p in PAL.items():
    (C / f"{k}.html").write_text(cover(k, p))
    (C / f"{k}-2.html").write_text(slide2(k, p))
    (C / f"{k}-3.html").write_text(slide3(k, p))
print("✓ a/b pages")
