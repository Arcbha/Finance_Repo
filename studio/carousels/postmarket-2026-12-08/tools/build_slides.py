import json
P='studio/carousels/postmarket-2026-12-08'
A='/'+P+'/assets/seedream/'
pts=json.load(open(P+'/intraday-nifty.json'))
vals=[v for _,v in pts]; lo,hi=25850,26170; W,H=936,380
def X(i): return i*W/(len(vals)-1)
def Y(v): return H-(v-lo)/(hi-lo)*H
path='M'+' L'.join(f'{X(i):.1f} {Y(v):.1f}' for i,v in enumerate(vals))
ip=vals.index(max(vals))
hx,hy=X(ip),Y(26142.05); cx,cy=X(len(vals)-1),Y(25935.35); by=Y(26000)
css='''
*{box-sizing:border-box}body{margin:0}
section{display:none;position:relative;width:1080px;height:1350px;overflow:hidden;background:var(--ground);color:var(--ink);font:500 44px/1.15 Inter,sans-serif}
section:target{display:block}
article{position:absolute;left:72px;top:150px;width:936px}
header{font:650 28px/1.2 Inter,sans-serif;margin:0 0 32px}
h1{font:400 88px/1.02 "DM Serif Display",Georgia,serif;margin:0 0 40px}
p{margin:0 0 24px}
.r{font-family:Archivo,sans-serif}
.art{position:absolute;left:0;width:1080px;height:1350px;object-fit:cover}
#s2 .floor{position:absolute;left:0;top:880px;width:1080px;height:470px;background:url(@A@c-slide-4-x2.png) 0 0/2160px auto no-repeat;mask-image:linear-gradient(transparent,#000 40%);opacity:.5}
#s2 article{z-index:2}
.paper{position:absolute;inset:0;background:linear-gradient(rgba(248,230,224,.78),rgba(248,230,224,.78)),url(@A@c-slide-4-x2.png) 0 0/2160px auto repeat-y}
#s2 svg{display:block;margin:44px 0 28px;overflow:visible}
#s2 .tbl{border-top:3px solid var(--ink)}
#s2 .row{display:flex;justify-content:space-between;align-items:baseline;height:64px;border-bottom:1.5px solid rgba(36,18,14,.2);font-size:38px}
#s2 .row b{font-weight:700;width:300px}#s2 .row i{font-style:normal;font-weight:700;width:150px;text-align:right}
.up{color:#2F7A5B}.dn{color:#A3301C}
#s3 .art{top:0;object-position:50% 0}
#s3 .scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(46,14,22,.9) 0,rgba(46,14,22,.82) 30%,rgba(46,14,22,0) 52%)}
#s3 article{width:760px}
#s3 h1{font-size:84px}
#s3 aside{position:absolute;left:72px;top:1010px;width:600px;color:#F7B548;font:650 31px/1.2 Inter,sans-serif;padding:12px 18px;margin-left:-18px;background:rgba(46,14,22,.8);border-left:5px solid #F7B548}
#s4 .art{top:0}
#s4 .scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(46,14,22,.88) 0,rgba(46,14,22,.7) 22%,rgba(46,14,22,0) 40%,rgba(46,14,22,0) 62%,rgba(46,14,22,.82) 74%)}
#s4 .cols{position:absolute;left:72px;top:990px;width:936px;display:grid;grid-template-columns:1fr 1fr;gap:48px}
#s4 .cols h2{font:650 28px/1.2 Inter,sans-serif;margin:0 0 16px}
#s4 .up{color:#6CC79A}#s4 .dn{color:#FF6F4F}
#s4 .c{display:flex;justify-content:space-between;align-items:baseline;font-size:32px;white-space:nowrap;height:56px;border-top:1.5px solid rgba(245,230,200,.22)}
#s4 .c b{font-weight:700}
#s5 .art{top:-250px}
#s5 .scrim{position:absolute;inset:0;background:linear-gradient(180deg,#2E0E16 0,rgba(46,14,22,0) 22%,rgba(46,14,22,0) 52%,rgba(46,14,22,.9) 70%)}
#s5 article{top:760px}
#s5 h1{font-size:150px;line-height:1;color:#6CC79A;margin:0 0 32px}
#s5 p{font-size:41px}
#s6 .strip{position:absolute;left:0;top:0;width:44px;height:1350px;background:url(@A@c-slide-4-x2.png) 0 0/2160px auto repeat-y;opacity:.85}
#s6 ul{list-style:none;margin:0;padding:0}
#s6 li{height:124px;border-top:1.5px solid rgba(36,18,14,.2);padding-top:12px;font-size:34px;line-height:1.16}
#s6 li div{display:flex;justify-content:space-between}
#s6 li b{font-weight:700}#s6 li span{font-weight:700}
#s6 li em{display:block;margin-top:16px;font-style:normal;color:#6B4A3A;font-size:34px}
#s7 .art{top:0}
#s7 .scrim{position:absolute;inset:0;background:linear-gradient(90deg,rgba(46,14,22,0) 38%,rgba(46,14,22,.9) 56%)}
#s7 .scrim{background:linear-gradient(90deg,rgba(46,14,22,0) 38%,rgba(46,14,22,.9) 56%),linear-gradient(0deg,rgba(46,14,22,.85) 0,rgba(46,14,22,0) 16%),linear-gradient(180deg,rgba(46,14,22,.95) 0,rgba(46,14,22,.9) 6%,rgba(46,14,22,0) 16%)}
#s7 article{left:570px;width:438px}
#s7 h1{font-size:64px}
#s7 p{font-size:32px;margin-bottom:28px;line-height:1.2}
#s7 .d{color:#D9BFA0;font:650 28px/1.2 Inter,sans-serif;display:block;margin-bottom:8px}
#s7 .fed{color:#8FB6C9}
#s8 .art{top:0}
#s8 .scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(46,14,22,.9) 0,rgba(46,14,22,.78) 20%,rgba(46,14,22,0) 33%)}
#s8 article{top:150px;width:936px}
#s8 h1{font-size:76px}
#s8 .plate{position:absolute;left:410px;top:395px;width:320px;height:380px;display:flex;align-items:center;justify-content:center;text-align:center;padding:0 22px}
#s8 .plate p{margin:0;font:700 36px/1.2 Inter,sans-serif;color:#24120E}
'''.replace('@A@',A)
def sec(n,style,inner): return f'<section id="s{n}" style="{style}">{inner}</section>'
cream='--ground:#F8E6E0;--ink:#24120E'; dark='--ground:#2E0E16;--ink:#F5E6C8'
s2=sec(2,cream,f'''<div class="paper"></div><div class="floor"></div><article><header data-t="kicker">8 December · Close</header><h1 data-t="heading">It crossed 26,000,<br>then gave it back.</h1><p data-t="body" style="font-size:40px">It closed 64.65 points under 26,000, a hair above Monday's close.</p>
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect x="0" y="{by-8:.1f}" width="{W}" height="16" fill="#F7B548"/><path d="{path}" fill="none" stroke="#24120E" stroke-width="5" stroke-linejoin="round"/><circle cx="{hx:.1f}" cy="{hy:.1f}" r="9" fill="#24120E"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="11" fill="#D2462B"/>
<text x="{hx+22:.1f}" y="{hy-6:.1f}" font-family="Inter" font-weight="700" font-size="30" fill="#24120E" data-t="figure" data-cite="F16">26,142.05 high</text>
<text x="{W}" y="{cy+48:.1f}" text-anchor="end" font-family="Inter" font-weight="700" font-size="30" fill="#A3301C" data-t="figure" data-cite="F02">25,935.35 close</text>
<text x="{W}" y="{by-22:.1f}" text-anchor="end" font-family="Inter" font-weight="700" font-size="28" fill="#24120E">26,000</text></svg>
<div class="tbl"><div class="row"><b>Nifty 50</b><span>25,935.35</span><i class="up">+0.05%</i></div><div class="row"><b>Sensex</b><span>84,406.94</span><i class="dn">−0.08%</i></div><div class="row"><b>Nifty Bank</b><span>64,155.65</span><i class="dn">−0.17%</i></div></div></article>''')
s3=sec(3,dark,f'''<img class="art" src="{A}c-slide-3-x2.png" alt=""><div class="scrim"></div><article><header data-t="kicker">Why it slipped</header><h1 data-t="heading">Traders held back from the high.</h1><p>The Nifty touched 26,142.05. Some traders then booked profits, with the US Fed decision still ahead.</p></article><aside data-t="follow">Follow The Rupee Magazine to watch where the water stands next.</aside>''')
s4=sec(4,dark,f'''<img class="art" src="{A}c-slide-4-x2.png" alt=""><div class="scrim"></div><article><header data-t="kicker">Sector indices · 8 December</header><h1 data-t="heading">Durables up,<br>media down</h1></article>
<div class="cols"><div><h2>Led</h2><div class="c"><b>Consumer Durables</b><span class="up">+2.19%</span></div><div class="c"><b>Realty</b><span class="up">+2.03%</span></div></div><div><h2>Lagged</h2><div class="c"><b>Media</b><span class="dn">−0.98%</span></div><div class="c"><b>PSU Bank</b><span class="dn">−0.35%</span></div></div></div>''')
s5=sec(5,dark,f'''<img class="art" src="{A}c-slide-5-x2.png" alt=""><div class="scrim"></div><article><header data-t="kicker">Data Patterns (India) Limited</header><h1 data-t="hero">+9.61%</h1><p>Reports name a Bharat Forge-led group front-runner for fighter-jet prototypes. Data Patterns confirmed its bid; no official result yet.</p></article>''')
s6=sec(6,cream,f'''<div class="paper"></div><div class="strip"></div><article><header data-t="kicker">Stocks in the news</header><h1 data-t="heading">Five stocks<br>on the move.</h1><ul>
<li><div><b>Data Patterns</b><span class="up">+9.61%</span></div><em>Fighter-jet bid; no result yet.</em></li>
<li><div><b>Bharat Forge</b><span class="up">+6.80%</span></div><em>Reported bid front-runner.</em></li>
<li><div><b>Bharat Electronics</b><span class="dn">−2.77%</span></div><em>Reported in the rival group.</em></li>
<li><div><b>Adani Power</b><span class="dn">−5.47%</span></div><em>Selling eased by the close.</em></li>
<li><div><b>BEML</b><span class="up">+1.32%</span></div><em>Rose on the same bid reports.</em></li></ul></article>''')
s7=sec(7,dark,f'''<img class="art" src="{A}c-slide-7-x2.png" alt=""><div class="scrim"></div><article><header data-t="kicker">What to watch</header><h1 data-t="heading">The Fed speaks after the close.</h1>
<p class="fed">The US Fed decides at 12:30 am IST on Thursday 10 December.</p>
<p>The rupee held near <span class="r">₹92.5</span> a dollar; Brent traded below $90.</p></article>''')
s8=sec(8,dark,f'''<img class="art" src="{A}c-slide-8b-x2.png" alt=""><div class="scrim"></div><article><h1 data-t="heading">Where does the water stand after the Fed?</h1></article><div class="plate"><p data-t="follow">Follow The Rupee Magazine for tomorrow's waterline.</p></div>''')
html=f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/engine/runtime/fonts/library.css"><style>{css}</style></head><body>{s2}{s3}{s4}{s5}{s6}{s7}{s8}<script>function show(n){{location.hash="s"+n;}}</script></body></html>'
open(P+'/build/slides.html','w').write(html)
