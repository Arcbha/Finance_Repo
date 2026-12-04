"""Produce the selected archive-collage direction as seven 4:5 stills."""
import asyncio
import os
from pathlib import Path

from PIL import Image, ImageOps
from playwright.async_api import async_playwright

post = Path(__file__).resolve().parents[1]
root = post.parents[2]
art = root / 'studio/posters/evening-2026-12-04-cover/assets/statue-clean-x4.png'
build = post / 'build'
assets = post / 'assets'
build.mkdir(exist_ok=True)

with Image.open(art) as original:
    for name, box in {
        'column': (647, 326, 786, 536),
        'audience': (186, 429, 651, 536),
        'statue': (600, 5, 833, 330),
        'sash': (697, 139, 829, 268),
        'lamp': (604, 10, 634, 54),
    }.items():
        original.crop(tuple(4 * p for p in box)).save(assets / f'{name}.png')

with Image.open(assets / 'jalgaon-power-line.jpg') as original:
    print_photo = ImageOps.colorize(ImageOps.grayscale(original), '#033F66', '#FFF6E0')
    print_photo.save(assets / 'jalgaon-archive.jpg', quality=94)

font = os.path.relpath(root / 'engine/runtime/fonts/library.css', build)
css = '''
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1350px;overflow:hidden}
.slide{position:relative;width:1080px;height:1350px;overflow:hidden;background:linear-gradient(155deg,#033F66,#065788);color:#FFF6E0;font:600 44px/1.14 Satoshi,Arial}
main{position:absolute;inset:154px 72px 150px}
h1,p{margin:0}h1{font:400 94px/.99 Sentient,Georgia}
p{margin-top:32px;max-width:870px}
small{display:block;font:700 28px/1.2 Satoshi;margin-bottom:32px}
strong{font:400 128px/.9 Sentient,Georgia}
.gold{color:#FFC94A}.rust{color:#FF7B5C}
.open{position:absolute;bottom:0;margin:0}
.paper{background:linear-gradient(150deg,#033F66 0%,#086598 70%,#B8D2E6);color:#FFF6E0}
#s2{background:linear-gradient(148deg,#033F66 18%,#065788 59%,#B8D2E6)}
#s3{background:linear-gradient(160deg,#033F66 20%,#065788 58%,#086598 79%,#033F66)}
#s5{background:linear-gradient(172deg,#033F66 17%,#086598 59%,#033F66 84%)}
#s8{background:linear-gradient(146deg,#033F66 20%,#086598 70%,#065788)}
#s8 .art{width:480px!important;height:590px!important}
.ledger{background:#F4EBD6;color:#0B3F6E}
.excerpt{padding:36px 40px;background:linear-gradient(100deg,#C7BDA9,#F4EBD6 30%);color:#0B3F6E;border-left:10px solid #957545}
.excerpt p{padding-bottom:20px;border-bottom:2px solid #0B3F6E}
.follow-print{padding:18px 24px;background:rgba(3,63,102,0.80);border-left:5px solid #FFC94A;border-bottom:2px solid #B8D2E6}
#s7 main{inset:245px 72px 150px 142px}
#s7 main>p{max-width:700px}
#s2 .pair small{margin-bottom:28px}
#s6 .pair{position:relative;padding:22px 26px;background:#033F66;border-top:2px solid #B8D2E6}
#s6 .pair section:nth-child(2) p{color:#FF7B5C}
#s5 .grid{width:640px;margin:28px auto}
#s5 .grid img{height:44px}
.paper .rust{color:#E2553A}
.art{position:absolute;object-fit:cover}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:60px}
.pair p{margin-top:16px;font-size:38px}
.pair strong{display:block;font-size:106px}
#s2 .pair p{margin-top:32px}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,#033F66 18%,transparent 45%,#033F66 86%)}
.grid{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;width:660px;margin:40px auto}
.grid img{width:100%;height:49px;object-fit:cover}
.grid img:nth-child(-n+95){filter:sepia(1) saturate(2) hue-rotate(324deg)}
.ledger{margin-top:48px;padding:36px;border:2px solid #0B3F6E}
.ledger p:first-child{margin-top:0}
'''

def picture(name, style):
    return f'<img class="art" alt="" src="../assets/{name}" style="{style}">'

def page(body, art='', light=False):
    return art + f'<main>{body}</main>', light

lamp_grid = '<div class="grid">' + '<img src="../assets/lamp.png" alt="">' * 100 + '</div>'
pages = {
    2: page('''<small>Mahavitaran · Proposed share sale</small><h1>Most could go<br>to existing loans.</h1>
<div class="pair"><section><small>Up to</small><strong>₹10,000</strong><p>crore<br>Proposed share sale</p></section>
<section><small>Up to</small><strong class="rust">₹9,500</strong><p>crore<br>For existing loans</p></section></div>
<p style="max-width:630px">Maharashtra State Electricity Distribution Company Limited supplies most of the state.</p>
<p class="open">Who gets the cash first?</p>''', picture('column.png', 'width:320px;height:485px;right:0;bottom:0')),
    3: page('''<h1>New shares.<br>Cash for the utility.</h1><p style="max-width:440px">Buyers would pay Mahavitaran for newly issued shares.</p>
<p style="margin-top:48px">Where does it go next?</p>
<p class="open gold follow-print" style="max-width:830px;font-size:35px">Follow The Rupee Magazine for how power companies finance the grid.</p>''',
    picture('statue.png','width:530px;height:700px;right:-25px;top:358px;transform:rotate(8deg);mask-image:radial-gradient(ellipse at 56% 46%,#000 40%,transparent 73%)')),
    4: page('''<h1>From subscribers<br>to lenders</h1>
<div class="ledger"><p>Buyers would pay Mahavitaran for new shares.</p><p class="rust">After offer costs, Mahavitaran would repay lenders.</p></div>
<p class="open">How much of the offer could that represent?</p>''',
    picture('sash.png','width:1080px;height:450px;object-position:center 60%;right:0;bottom:145px;mask-image:linear-gradient(transparent,#000 28%,#000 65%,transparent)'), True),
    5: page('''<h1><span class="gold">₹95</span> per ₹100</h1><p>At Mahavitaran’s proposed limits, ₹95 of every ₹100 raised could repay loans.</p>''' + lamp_grid +
    '''<p style="font-size:36px">95 rust lamps show the loan share, before offer costs.</p><p class="open">How was the business doing before the offer?</p>'''),
    6: page('''<small>Mahavitaran’s historical accounts</small><h1>Sales rose.<br>Profit fell.</h1>
<div class="pair" style="margin-top:290px"><section><small>Operating revenue</small><p>FY25 · ₹1,21,664 crore<br>FY26 · ₹1,29,721 crore</p></section>
<section><small>Profit after tax</small><p>FY25 · ₹989 crore<br>FY26 · ₹894 crore</p></section></div>
<p style="font-size:32px">Rounded consolidated figures from before the farm-power business was separated.</p>''',
    picture( 'jalgaon-archive.jpg','width:1080px;height:460px;top:420px;object-position:center 42%;mask-image:linear-gradient(transparent,#000 13%,#000 72%,transparent)')),
    7: page('''<h1>Which loans<br>get paid first?</h1><div class="excerpt"><p>Repay or prepay certain existing borrowings.</p><p>General corporate purposes.</p></div>
<p>Check which loans Mahavitaran plans to repay. Their interest rates help show how much it could save.</p>''', picture('column.png','width:410px;height:1050px;left:0;top:115px;object-position:left;mask-image:linear-gradient(90deg,#000,transparent)'), True),
    8: page('''<h1 style="margin-top:210px">The money behind<br>your power bill</h1>
<p>Follow The Rupee Magazine for the business behind India’s electricity bills.</p>''',
    picture('lamp.png','width:270px;height:396px;right:122px;bottom:80px;transform:rotate(-13deg);mask-image:radial-gradient(#000 34%,transparent 71%)')),
}

async def render():
    sections = '\n'.join(
        f'<section id="s{i}" class="slide{" paper" if light else ""}" hidden>{body}</section>'
        for i, (body, light) in pages.items()
    )
    html = build / 'slides.html'
    html.write_text(
        f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{font}"><style>{css}</style>'
        f'<body>{sections}<script>'
        'function show(n){for(const slide of document.querySelectorAll(".slide"))slide.hidden=slide.id!=="s"+n}'
        'show(2);</script></body>'
    )
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(args=['--no-sandbox'])
        tab = await browser.new_page(viewport={'width': 1080, 'height': 1350})
        await tab.goto(html.as_uri())
        for i in pages:
            await tab.evaluate('show', i)
            await tab.evaluate('document.fonts.ready')
            await tab.screenshot(path=build / f'slide-{i}.png')
        await browser.close()

if __name__ == '__main__':
    asyncio.run(render())
