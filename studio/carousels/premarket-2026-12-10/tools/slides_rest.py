"""slides 2, 4, 6, 7, 8 (+ the kept 3 and 5): art = Seedream slide-N.png on the porcelain ground, copy as final.
Writes build/slides.html (s2 s3 s4), build/slides-5-8.html (s5 s6 s7 s8) read by engine/spacing.py, and build/slide-N.png at 2x."""
import re
from pathlib import Path
from playwright.sync_api import sync_playwright
T = Path(__file__).resolve().parent; B = T.parent / "build"
PORC, INK, OX, SOFT = "#F3E3E0", "#3A0B1C", "#8E1537", "#8A4F5C"
HEAD = '<!doctype html><meta charset="utf-8">\n<link rel="stylesheet" href="../../../../engine/runtime/fonts/library.css">\n'
def parts(f):
    h = (T / f).read_text()
    return re.search(r"<style>(.*?)</style>", h, re.S).group(1), re.search(r"(<section.*?</section>)", h, re.S).group(1)
def css(n): return (f"#s{n}{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{PORC};font-family:Inter,sans-serif}}"
  f"#s{n} .k{{position:absolute;left:64px;top:186px;font:600 28px Inter;letter-spacing:0;color:{OX}}}"
  f"#s{n} .t{{position:absolute;left:64px;top:250px;width:940px;font:600 96px Inter;letter-spacing:0;line-height:1.04;color:{INK}}}"
  f"#s{n} .b{{position:absolute;left:64px;width:940px;font:400 44px Inter;letter-spacing:0;line-height:1.14;color:{INK}}}")
def art(n, dy, fade):
    flip = ';transform:scaleX(-1)' if n == 8 else ''
    return (f' <img src="../assets/seedream/slide-{n}.png" style="position:absolute;left:0;top:{dy}px;width:1080px;height:1350px;object-fit:cover{flip}">\n'
            f' <div style="position:absolute;left:0;top:0;width:1080px;height:{fade}px;background:linear-gradient(180deg,{PORC} 0%,{PORC} 78%,rgba(243,227,224,0) 100%)"></div>\n'
            f' <div style="position:absolute;left:0;top:1230px;width:1080px;height:120px;background:linear-gradient(180deg,rgba(243,227,224,0) 0%,{PORC} 100%)"></div>\n')
def sec(n, dy, fade, k, t, bs, hero=None):
    s = f'<section id="s{n}">\n' + art(n, dy, fade) + f' <div class="k">{k}</div>\n'
    if hero:
        s += f' <div class="h" style="position:absolute;left:64px;top:252px;font:600 180px Archivo;letter-spacing:0;line-height:1;color:{INK}">{hero}</div>\n'
        s += f' <div class="b" style="top:466px;font-weight:600">{t}</div>\n'
    else:
        s += f' <div class="t">{t}</div>\n'
    for y, x in bs: s += f' <div class="b" style="top:{y}px">{x}</div>\n'
    return s + '</section>'
SL = {
 2: sec(2, 190, 800, "Nifty 50 · 9 December close", "Nifty closed 36.65 points under 26,000.",
        [(592, "Sensex closed at 84,512.45. Wall Street was flat, with the S&amp;P 500 at 7,258.07. The rupee is 92.54, Brent about $90, the US 10-year yield 4.92 per cent.")]),
 4: sec(4, 190, 800, "Tata Sons · RBI", "Tata Sons answers the RBI on 11 December.",
        [(592, "Two people familiar say it plans to list within six months of shareholder approval. Tata Sons holds stakes in listed Tata companies but cannot be bought today; a listing would change that.")]),
 6: sec(6, 250, 900, "Stocks in focus", "Two floors price the open.",
        [(500, "Blackstone sells up to 1.74 crore Mphasis shares in a block deal. The floor, its lowest price, is ₹2,390, 5.3 per cent under Wednesday's close."),
         (720, "The government sells 3% of Steel Authority of India in an exchange stake sale, with a ₹148 floor.")]),
 7: sec(7, 190, 800, "What to watch, India time", "US November inflation",
        [(548, "7.30 am the Mphasis order book closes. 9:15 am the Steel Authority floor meets the open. The Fed's hike is already in the price; tonight's number is the one that isn't.")], hero="7 pm"),
 8: sec(8, 200, 760, "The Rupee Magazine", "The hike is already in the price.",
        [(590, "Follow The Rupee Magazine for tonight's 7 pm inflation read.")]),
}
def page(ns, extra):
    st = "html,body{margin:0}" + "".join(css(n) for n in ns) + extra
    return HEAD + "<style>" + st + "</style>\n" + "\n".join(SL[n] if n in SL else extra_sec[n] for n in ns)
s3css, s3sec = parts("s3-page.html"); s5css, s5sec = parts("s5-page.html")
extra_sec = {3: s3sec, 5: s5sec}
def build(ns, name, extra):
    (B / name).write_text(page(ns, extra))
build([2, 3, 4], "slides.html", s3css.replace("html,body{margin:0}", ""))
build([5, 6, 7, 8], "slides-5-8.html", s5css.replace("html,body{margin:0}", ""))
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); t = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    for name, ns in (("slides.html", [2, 3, 4]), ("slides-5-8.html", [5, 6, 7, 8])):
        t.goto((B / name).as_uri()); t.evaluate("document.fonts.ready"); t.wait_for_timeout(500)
        for n in ns:
            box = t.evaluate(f"""()=>[...document.querySelectorAll('#s{n} .k,#s{n} .t,#s{n} .b,#s{n} .h')].map(e=>{{const b=e.getBoundingClientRect(),s=document.querySelector('#s{n}').getBoundingClientRect();return [e.className,+(b.left-s.left).toFixed(0),+(b.top-s.top).toFixed(0),+(b.right-s.left).toFixed(0),+(b.bottom-s.top).toFixed(0),+parseFloat(getComputedStyle(e).fontSize)]}})""")
            t.locator(f"#s{n}").screenshot(path=B / f"slide-{n}.png")
            for c, l, tp, r, bt, px in box: print(n, f"{c:3s} {px:.0f}px L{l} T{tp} R{r} B{bt}", "OK" if l >= 60 and r <= 1020 and bt <= 1240 else "OUT")
    b.close()
