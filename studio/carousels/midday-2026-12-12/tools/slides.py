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
    if s.get("followStyle") != "hang-tag": return None
    if f == "own":
        last = s["copy"][-1]
        return last if "Follow The Rupee" in last else "Follow The Rupee Magazine"
    return f or None
CSS2 = f"""
.col{{position:absolute;left:72px;top:190px;width:880px;display:flex;flex-direction:column}}
.col .k{{position:static;font:600 28px Inter;letter-spacing:0}}
.col .t{{position:static;width:100%;font:600 96px Inter;line-height:1.04;letter-spacing:-.012em;margin-top:32px}}
.col .b{{position:static;width:100%;font:400 44px Inter;line-height:1.16;margin-top:22px}}
.col .t+.b{{margin-top:34px}}
.col .n{{position:static;font:600 320px/0.82 Inter;margin-top:38px;letter-spacing:-.035em}}
.tag{{position:absolute;left:72px;top:1196px;width:870px;box-sizing:border-box;padding:18px 34px 18px 70px;border-radius:12px;background:#FDF4EF;font:600 30px Inter;color:{ACC};box-shadow:0 6px 18px rgba(19,40,74,.18)}}
.tag:before{{content:"";position:absolute;left:28px;top:50%;width:18px;height:18px;margin-top:-9px;border-radius:50%;background:{gnd(3)};box-shadow:inset 0 2px 4px rgba(19,40,74,.35)}}
"""
def sec(n, art_top, hero=None, follow=None, heading=None, top=False, mode=None):
    s0 = D[n - 1]; G = gnd(n); h = 1350 - art_top
    hd = heading if heading is not None else s0["heading"]
    s = f'<section id="s{n}" style="background:{G}">\n'
    if mode == 'full':
        s += f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:0;top:0;width:1080px;height:1350px;object-fit:cover">\n'
    elif mode == 'sideL':
        s += f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:0;top:0;width:400px;height:1350px;object-fit:cover">\n'
    elif mode == 'side':
        s += f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:640px;top:0;width:440px;height:1350px;object-fit:cover">\n'
    elif top:
        s += f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:0;top:0;width:1080px;height:{art_top}px;object-fit:cover">\n'
        s += f' <div style="position:absolute;left:0;top:{art_top-120}px;width:1080px;height:{1350-art_top+120}px;background:linear-gradient(180deg,{rgba(G,0)} 0%,{G} {int(100*120/(1350-art_top+120))}%,{G} 100%)"></div>\n'
    else:
        s += f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:0;top:{art_top}px;width:1080px;height:{h}px;object-fit:cover">\n'
        s += f' <div style="position:absolute;left:0;top:0;width:1080px;height:{art_top+120}px;background:linear-gradient(180deg,{G} 0%,{G} {int(100*art_top/(art_top+120))}%,{rgba(G,0)} 100%)"></div>\n'
    body = s0["copy"][:-1] if follow else s0["copy"]
    if mode == 'full': s += f' <div class="col" style="left:40px;top:170px;width:1000px;box-sizing:border-box;padding:36px 44px 44px;background:{rgba(G,.93)};border-radius:26px">'
    elif mode == 'side': s += ' <div class="col" style="width:540px">'
    elif mode == 'sideL': s += ' <div class="col" style="left:440px;width:580px">'
    else: s += f' <div class="col" style="top:{art_top+10}px">' if top else ' <div class="col">'
    s += f'<div class="k">{e(s0["kicker"])}</div>'
    if hero: s += f'<div class="n">{e(hero)}</div>'
    s += f'<div class="t">{e(hd)}</div>'
    for x in body: s += f'<div class="b">{e(x)}</div>'
    s += '</div>\n'
    if follow: s += f' <div class="tag">{e(follow)}</div>\n'
    return s + "</section>"
CSS += CSS2
NUM5 = D[4].get("hero") or "6.74x"
SL = {
 2: sec(2, 960, mode='side'),
 3: sec(3, 1000, follow=follow_line(3), mode='full'),
 4: sec(4, 380, top=True),
 5: sec(5, 380, top=True),
 6: sec(6, 980, mode='sideL'),
 7: sec(7, 1000, mode='full'),
}
B.mkdir(parents=True, exist_ok=True)
(B / "slides.html").write_text(HEAD + f"<style>{CSS}</style>\n" + "\n".join(SL.values()))
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); t = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    t.goto((B / "slides.html").as_uri()); t.evaluate("document.fonts.ready"); t.wait_for_timeout(600)
    for n in SL: t.locator(f"#s{n}").screenshot(path=B / f"slide-{n}.png")
    b.close()
