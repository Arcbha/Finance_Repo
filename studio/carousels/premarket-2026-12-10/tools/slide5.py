"""slide 5 (the wild): the Strait of Hormuz as an engraved plate — art = Seedream slide-5.png, copy final, untouched.
Writes build/slides-5-8.html (section #s5, read by engine/spacing.py) and build/slide-5.png at 2x for the clip slide."""
from pathlib import Path
from playwright.sync_api import sync_playwright
B = Path(__file__).resolve().parents[1] / "build"; B.mkdir(exist_ok=True)
PORC, INK, OX = "#F3E3E0", "#3A0B1C", "#8E1537"
KICKER = "Strait of Hormuz"
TITLE = "Attacks on ships hold crude near $90"
ITEMS = ["Washington says only Iranian crude is blocked.",
         "Indian Oil Corporation, Bharat Petroleum, Hindustan Petroleum pay more.",
         "Oil and Natural Gas Corporation earns more; rupee 92.54 lifts costs."]
html = f'''<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="../../../../engine/runtime/fonts/library.css">
<style>html,body{{margin:0}}
#s5{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{PORC};font-family:Inter,sans-serif}}
#s5 .k{{position:absolute;left:64px;top:186px;font:600 28px Inter;letter-spacing:0;color:{OX}}}
#s5 .t{{position:absolute;left:64px;top:250px;width:940px;font:600 96px Inter;letter-spacing:0;line-height:1.04;color:{INK}}}
#s5 .li{{position:absolute;left:64px;width:900px;font:400 44px Inter;letter-spacing:0;line-height:1.14;color:{INK}}}
</style>
<section id="s5">
 <img src="../assets/seedream/slide-5.png" style="position:absolute;left:0;top:0;width:1080px;height:1350px;object-fit:cover">
 <div style="position:absolute;left:0;top:0;width:1080px;height:900px;background:linear-gradient(180deg,{PORC} 0%,{PORC} 90%,rgba(243,227,224,0) 100%)"></div>
 <div style="position:absolute;left:0;top:1190px;width:1080px;height:160px;background:linear-gradient(180deg,rgba(243,227,224,0) 0%,rgba(243,227,224,.92) 55%,{PORC} 100%)"></div>
 <div class="k">{KICKER}</div>
 <div class="t">{TITLE}</div>
''' + "".join(f' <div class="li" style="top:{480 + i * 124}px">{t}</div>\n' for i, t in enumerate(ITEMS)) + '''</section>'''
(B / "slides-5-8.html").write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); t = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    t.goto((B / "slides-5-8.html").as_uri() + "#s5"); t.evaluate("document.fonts.ready"); t.wait_for_timeout(400)
    box = t.evaluate("""()=>[...document.querySelectorAll('#s5 .k,#s5 .t,#s5 .li')].map(e=>{const b=e.getBoundingClientRect();return [e.className,+b.left.toFixed(0),+b.top.toFixed(0),+b.right.toFixed(0),+b.bottom.toFixed(0),+parseFloat(getComputedStyle(e).fontSize)]})""")
    t.locator("#s5").screenshot(path=B / "slide-5.png"); b.close()
for c, l, tp, r, bt, px in box:
    print(f"{c:3s} {px:.0f}px L{l} T{tp} R{r} B{bt}", "OK" if l >= 60 and r <= 1020 and bt <= 1240 else "OUT")
