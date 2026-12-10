"""slide 3 still: the cover's marble dome comes back under a two-notch ratchet. Art = Seedream slide-3.png; copy final.
Writes build/slides.html (section #s3, read by engine/spacing.py) and build/slide-3.png at 2x for the clip slide."""
from pathlib import Path
from playwright.sync_api import sync_playwright
B = Path(__file__).resolve().parents[1] / "build"; B.mkdir(exist_ok=True)
PORC, INK, OX, SOFT = "#F3E3E0", "#3A0B1C", "#8E1537", "#8A4F5C"
html = f'''<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="../../../../engine/runtime/fonts/library.css">
<style>html,body{{margin:0}}
#s3{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{PORC};font-family:Inter,sans-serif}}
#s3 .k{{position:absolute;left:64px;top:198px;font:600 27px Inter;letter-spacing:0;color:{SOFT}}}
#s3 .hero{{position:absolute;left:64px;top:264px;font:600 180px Archivo;letter-spacing:0;line-height:1;color:{INK}}}
#s3 .lab{{position:absolute;left:64px;top:478px;width:700px;font:600 47px Inter;line-height:1.12;color:{INK}}}
#s3 .note{{position:absolute;left:64px;top:668px;width:720px;font:400 31px Inter;line-height:1.36;color:{INK}}}
#s3 .rule{{position:absolute;left:64px;top:1035px;width:200px;height:3px;background:{OX}}}
#s3 .phr{{position:absolute;left:64px;top:1075px;font:600 37px Inter;color:{OX}}}
#s3 .flw{{position:absolute;left:64px;top:1155px;width:880px;font:400 31px Inter;line-height:1.3;color:{INK}}}
</style>
<section id="s3">
 <img src="../assets/seedream/slide-3.png" style="position:absolute;left:0;top:0;width:1080px;height:1350px;object-fit:cover">
 <div style="position:absolute;left:0;top:0;width:1080px;height:350px;background:linear-gradient(180deg,{PORC} 0%,rgba(243,227,224,.96) 58%,rgba(243,227,224,0) 100%)"></div>
 <div style="position:absolute;left:0;top:590px;width:1080px;height:760px;background:linear-gradient(180deg,rgba(243,227,224,0) 0%,rgba(243,227,224,.93) 22%,{PORC} 46%,{PORC} 100%)"></div>
 <div class="k">Here is the bill for the tone.</div>
 <div class="hero">+50 bps</div>
 <div class="lab">The Fed has pencilled in two more quarter-point rises for 2027.</div>
 <div class="note">The Fed's rate band is now 4.00-4.25 per cent. The US 10-year yield closed at 4.92 per cent. US November inflation lands at 7 pm tonight.</div>
 <div class="rule"></div>
 <div class="phr">Follow The Rupee Magazine</div>
 <div class="flw">We track what the Fed plans, not what it just did.</div>
</section>'''
(B / "slides.html").write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); t = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    t.goto((B / "slides.html").as_uri() + "#s3"); t.evaluate("document.fonts.ready"); t.wait_for_timeout(400)
    box = t.evaluate("""()=>{const r=[...document.querySelectorAll('#s3 .k,#s3 .hero,#s3 .lab,#s3 .note,#s3 .phr,#s3 .flw')].map(e=>{const b=e.getBoundingClientRect();return [e.className,+b.left.toFixed(0),+b.top.toFixed(0),+b.right.toFixed(0),+b.bottom.toFixed(0)]});return r}""")
    t.locator("#s3").screenshot(path=B / "slide-3.png"); b.close()
for c,l,t_,r,bt in box: print(f"{c:5s} L{l} T{t_} R{r} B{bt}", "OK" if l>=64 and r<=1016 and bt<=1300 else "OUT")
