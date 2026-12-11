"""slides 2-7: Seedream slide-N.png + copy from carousel.json, colour tokens from color.json. -> build/slide-N.png"""
import json, html
from pathlib import Path
from playwright.sync_api import sync_playwright
T = Path(__file__).resolve().parent; B = T.parent / "build"
C = json.load(open(T.parent / "color.json")); D = json.load(open(T.parent / "carousel.json"))["slides"]
G, INK, RED, COB, SOFT = C["ground"][0], C["type"], C["accent"], C["counter"], C["type_soft"]
def rgba(h, a): h = h.lstrip("#"); return f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{a})"
HEAD = '<!doctype html><meta charset="utf-8">\n<link rel="stylesheet" href="../../../../engine/runtime/fonts/library.css">\n'
CSS = f"""html,body{{margin:0}}section{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{G};font-family:Inter,sans-serif}}
.k{{position:absolute;left:64px;top:186px;font:600 28px Inter;color:{RED}}}
.t{{position:absolute;left:64px;top:250px;width:940px;font:600 96px Inter;line-height:1.04;color:{INK}}}
.b{{position:absolute;left:64px;width:880px;font:400 44px Inter;line-height:1.14;color:{INK}}}
.s{{position:absolute;left:64px;width:880px;font:400 36px Inter;line-height:1.2;color:{SOFT}}}
.f{{position:absolute;left:40px;top:1196px;width:952px;padding:14px 24px;background:{G};font:800 46px Inter;color:{RED}}}"""
def e(x): return html.escape(x).replace("\n", "<br>")
def sec3():
    k=D[2]["kicker"]; t=D[2]["copy"][0]
    return (f'<section id="s3">\n <img src="../assets/seedream/slide-3.png" style="position:absolute;left:0;top:110px;width:1080px;height:300px;object-fit:cover">\n'
      f' <div style="position:absolute;left:0;top:290px;width:1080px;height:110px;background:linear-gradient(180deg,{rgba(G,0)} 0%,{G} 100%)"></div>\n'
      f' <div style="position:absolute;left:0;top:400px;width:1080px;height:950px;background:{G}"></div>\n'
      f' <div class="k" style="top:440px">{e(k)}</div><div class="t" style="top:506px;font-size:84px">{e(t)}</div>\n'
      f' <div class="b" style="top:760px">{e(cp(3)[1])}</div>\n <div class="f" style="top:1210px;padding:0 24px;left:40px">{e(D[2]["follow"])}</div>\n</section>')
def sec(n, k, t, bs, art_top=830, flw=None, pic=None, **_):
    s = f'<section id="s{n}">\n' + ('' if pic else f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:0;top:{art_top}px;width:1080px;height:{1350-art_top}px;object-fit:cover">\n')
    if not pic: s += f' <div style="position:absolute;left:0;top:0;width:1080px;height:{art_top+110}px;background:linear-gradient(180deg,{G} 0%,{G} {int(100*art_top/(art_top+110))}%,{rgba(G,0)} 100%)"></div>\n'
    if not pic: s += f' <div style="position:absolute;left:0;top:1230px;width:1080px;height:120px;background:linear-gradient(180deg,{rgba(G,0)} 0%,{G} 70%)"></div>\n'
    if pic: s += pic
    s += f' <div class="k">{e(k)}</div><div class="t">{e(t)}</div>\n'
    for y, x, c in bs: s += f' <div class="{c}" style="top:{y}px">{e(x)}</div>\n'
    if flw: s += f' <div class="f">{e(flw)}</div>\n'
    return s + "</section>"
cp = lambda i: D[i - 1]["copy"]
face = D[5].get("leaderFace", {}).get("photo")
pic6 = (f' <img src="../../../../{face}" style="position:absolute;left:0;top:520px;width:470px;height:700px;object-fit:cover;object-position:top;filter:grayscale(1) contrast(1.15);mix-blend-mode:multiply">\n'
        f' <div style="position:absolute;left:0;top:520px;width:470px;height:700px;background:{rgba(RED,.28)};mix-blend-mode:screen"></div>\n') if face else None
SL = {
 2: sec(2, D[1]["kicker"], D[1]["heading"], [(560, cp(2)[1], "b"), (840, cp(2)[2], "s")], art_top=900),
 3: sec3(),
 4: sec(4, D[3]["kicker"], D[3]["heading"], [(570, cp(4)[1], "b"), (730, cp(4)[2], "b"), (900, cp(4)[3], "s")], art_top=1000),
 5: sec(5, "The margin illusion", D[4]["heading"], [(560, cp(5)[1], "b"), (700, cp(5)[2], "b"), (840, cp(5)[3], "s")], art_top=920),
 6: sec(6, "11 December · Midday", D[5]["heading"], [(560, cp(6)[0], "b") if not face else (560, "", "b")] , pic=pic6),
 7: sec(7, "What to watch", D[6]["heading"], [(540, cp(7)[1], "b"), (680, cp(7)[2], "b"), (820, cp(7)[3], "b"), (950, cp(7)[4], "s")], art_top=1080),
}
if face:  # peers as right-half cards
    SL[6] = SL[6].replace("</section>", "".join(f'<div class="b" style="left:500px;width:520px;top:{y}px;font-size:36px">{e(x)}</div>' for y, x in zip((540, 790, 1000), cp(6))) + "</section>")
else:
    SL[6] = SL[6].replace('<div class="b" style="top:560px"></div>', "").replace("</section>", "".join(f'<div class="b" style="top:{y}px">{e(x)}</div>' for y, x in zip((560, 700, 840), cp(6))) + "</section>")
(B / "slides.html").write_text(HEAD + f"<style>{CSS}</style>\n" + "\n".join(SL.values()))
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); t = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    t.goto((B / "slides.html").as_uri()); t.evaluate("document.fonts.ready"); t.wait_for_timeout(600)
    for n in SL: t.locator(f"#s{n}").screenshot(path=B / f"slide-{n}.png")
    b.close()
