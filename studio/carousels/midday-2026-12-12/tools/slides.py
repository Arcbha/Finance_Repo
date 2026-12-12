"""slides 2-3: Seedream slide-N.png + copy from carousel.json, colour tokens from color.json. -> build/slide-N.png"""
import json, html, re
from pathlib import Path
from playwright.sync_api import sync_playwright
T = Path(__file__).resolve().parent; B = T.parent / "build"
C = json.load(open(T.parent / "color.json")); D = json.load(open(T.parent / "carousel.json"))["slides"]
INK, ACC, CNT, SOFT = C["type"], C["accent"], C["counter"], C["type_soft"]
SCRIM = C["scrim"]
def rgba(h, a): h = h.lstrip("#"); return f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{a})"
def gnd(n): return C["slides"][str(n)]["palette"]["ground"]
HEAD = '<!doctype html><meta charset="utf-8">\n<link rel="stylesheet" href="../../../../engine/runtime/fonts/library.css">\n'
CSS = f"""html,body{{margin:0}}section{{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Inter,sans-serif}}
.k{{position:absolute;left:64px;top:186px;font:600 30px Inter;letter-spacing:.02em;color:{ACC}}}
.t{{position:absolute;left:64px;top:250px;width:952px;font:600 95px Inter;line-height:1.04;letter-spacing:-.012em;color:{INK}}}
.b{{position:absolute;left:64px;width:900px;font:400 44px Inter;line-height:1.16;color:{INK}}}
.s{{position:absolute;left:64px;width:900px;font:400 38px Inter;line-height:1.2;color:{SOFT}}}
.em{{font-style:italic}}
.f{{position:absolute;left:64px;top:1236px;width:952px;font:600 30px Inter;letter-spacing:.01em;color:{ACC}}}
.fr{{position:absolute;left:64px;top:1214px;width:104px;height:5px;background:{ACC}}}
.rail{{position:absolute;left:41px;width:3px;background:{rgba(INK,.16)}}}
.dot{{position:absolute;left:35px;width:15px;height:15px;border-radius:50%;background:{ACC}}}
.n{{position:absolute;font:600 320px/0.82 Inter;letter-spacing:-.035em;color:{ACC};white-space:nowrap}}
"""
def e(x):
    x = re.sub(r"\*([^*]+)\*", r'<em class="em">\1</em>', html.escape(x))
    return x.replace("\n", "<br>")
def follow_line(i):
    s = D[i - 1]; f = s.get("follow")
    if s.get("followStyle") != "accent-rule": return None
    if f == "own":
        last = s["copy"][-1]
        return last if "Follow The Rupee" in last else "Follow The Rupee Magazine"
    return f or None
def sec(n, kicker, heading, body, art_top, follow=None, head_top=250, extra=""):
    G = gnd(n); h = 1350 - art_top
    s = f'<section id="s{n}" style="background:{G}">\n'
    s += f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:0;top:{art_top}px;width:1080px;height:{h}px;object-fit:cover">\n'
    s += f' <div style="position:absolute;left:0;top:0;width:1080px;height:{art_top+120}px;background:linear-gradient(180deg,{G} 0%,{G} {int(100*art_top/(art_top+120))}%,{rgba(G,0)} 100%)"></div>\n'
    s += f' <div style="position:absolute;left:64px;top:250px;width:110px;height:4px;background:{rgba(INK,.16)}"></div>\n'
    s += f' <div class="k">{e(kicker)}</div><div class="t" style="top:{head_top}px">{e(heading)}</div>\n'
    if extra: s += extra
    for y, x, c in body: s += f' <div class="{c}" style="top:{y}px">{e(x)}</div>\n'
    if follow:
        s += f' <div style="position:absolute;left:0;top:1156px;width:1080px;height:194px;background:linear-gradient(180deg,{rgba("#F5CFC2",0)} 0%,{SCRIM} 46%)"></div>\n'
        s += f' <div class="fr"></div>\n <div class="f">{e(follow)}</div>\n'
    return s + "</section>"
cp = lambda i: D[i - 1]["copy"]
NUM5 = (D[4].get("hero") or "6.74x")
RAIL4 = ' <div class="rail" style="top:596px;height:364px"></div>\n' + "".join(
    f' <div class="dot" style="top:{y - 7}px"></div>\n' for y in (611, 723, 871))
NUMDIV5 = f' <div class="n" style="top:192px;left:-6px">{e(NUM5)}</div>\n'
def poster(n, kicker, heading, body, art_top):
    G = gnd(n); h = 1350 - art_top
    A = globals().get("ACC", "#B23F0C"); I = globals().get("INK", "#13284A"); S = globals().get("SOFT", "#4B5873")
    s = f'<section id="s{n}" style="background:{G}">\n'
    s += f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:0;top:{art_top}px;width:1080px;height:{h}px;object-fit:cover">\n'
    s += f' <div style="position:absolute;left:0;top:0;width:1080px;height:{art_top+120}px;background:linear-gradient(180deg,{G} 0%,{G} {int(100*art_top/(art_top+120))}%,{rgba(G,0)} 100%)"></div>\n'
    s += f' <div style="position:absolute;left:485px;top:470px;width:110px;height:4px;background:{rgba(I,.16)}"></div>\n'
    s += f' <div style="position:absolute;left:64px;top:506px;width:952px;text-align:center;font:600 30px Inter;letter-spacing:.02em;color:{A}">{e(kicker)}</div>\n'
    s += f' <div style="position:absolute;left:64px;top:556px;width:952px;text-align:center;font:600 88px Inter;line-height:1.04;letter-spacing:-.012em;color:{I}">{e(heading)}</div>\n'
    for y, x, fs in body:
        s += f' <div style="position:absolute;left:90px;top:{y}px;width:900px;text-align:center;font:400 {fs}px Inter;line-height:1.2;color:{S}">{e(x)}</div>\n'
    return s + "</section>"
SL = {
 2: sec(2, D[1]["kicker"], D[1]["heading"], [(600, cp(2)[0], "b"), (760, cp(2)[1], "s")], art_top=900),
 3: sec(3, D[2]["kicker"], D[2]["heading"], [(590, cp(3)[0], "b"), (688, cp(3)[1], "b"), (800, cp(3)[2], "s")], art_top=980, follow=follow_line(3)),
 4: sec(4, D[3]["kicker"], D[3]["heading"], [(600, cp(4)[0], "b"), (712, cp(4)[1], "s"), (860, cp(4)[2], "s")], art_top=980, extra=RAIL4),
 5: sec(5, D[4]["kicker"], D[4]["heading"].replace(NUM5, "", 1).strip("\n "), [(682, cp(5)[0], "b"), (792, cp(5)[1], "s"), (841, cp(5)[2], "s")], art_top=1000, head_top=470, extra=NUMDIV5),
 6: sec(6, D[5]["kicker"], D[5]["heading"], [(600, cp(6)[0], "b"), (712, cp(6)[1], "s"), (820, cp(6)[2], "s")], art_top=940),
 7: poster(7, D[6]["kicker"], D[6]["heading"], [(780, cp(7)[0], 34), (836, cp(7)[1], 34), (892, cp(7)[2], 34)], art_top=960),
}
B.mkdir(parents=True, exist_ok=True)
(B / "slides.html").write_text(HEAD + f"<style>{CSS}</style>\n" + "\n".join(SL.values()))
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); t = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    t.goto((B / "slides.html").as_uri()); t.evaluate("document.fonts.ready"); t.wait_for_timeout(600)
    for n in SL: t.locator(f"#s{n}").screenshot(path=B / f"slide-{n}.png")
    b.close()
