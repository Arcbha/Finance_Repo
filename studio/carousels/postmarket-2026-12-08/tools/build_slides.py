import json
P='studio/carousels/postmarket-2026-12-08'
A='/'+P+'/assets/seedream/'
pts=json.load(open(P+'/intraday-nifty.json'))
vals=[v for _,v in pts]; lo,hi=25850,26170; W,H=936,430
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
header{font:650 28px/1.2 Inter,sans-serif;letter-spacing:.04em;margin:0 0 32px}
h1{font:400 88px/1.02 "DM Serif Display",Georgia,serif;letter-spacing:-.02em;margin:0 0 40px}
p{margin:0 0 24px}
.r{font-family:Archivo,sans-serif}
.art{position:absolute;left:0;width:1080px;height:1350px;object-fit:cover}
#s2 svg{display:block;margin:0 0 32px;overflow:visible}
#s2 .tbl{border-top:3px solid var(--ink)}
#s2 .row{display:flex;justify-content:space-between;align-items:baseline;height:58px;border-bottom:1.5px solid rgba(36,18,14,.2);font-size:38px}
#s2 .row b{font-weight:700;width:300px}#s2 .row i{font-style:normal;font-weight:700;width:150px;text-align:right}
.up{color:#2F7A5B}.dn{color:#A3301C}
#s3 .art{top:0;object-position:50% 0}
#s3 article{width:560px}
#s3 h1{font-size:84px}
#s3 aside{position:absolute;left:72px;top:1010px;width:600px;color:#F7B548;font:650 31px/1.2 Inter,sans-serif;padding:12px 18px;margin-left:-18px;background:rgba(42,18,16,.78);border-left:5px solid #F7B548}
#s4 .band{position:absolute;left:0;top:500px;width:1080px;height:470px;background:url(@A@slide-4-x2.png) 0 -300px/1080px 1350px no-repeat}
#s4 .cols{position:absolute;left:72px;top:990px;width:936px;display:grid;grid-template-columns:1fr 1fr;gap:48px}
#s4 .cols h2{font:650 28px/1.2 Inter,sans-serif;letter-spacing:.04em;margin:0 0 16px}
#s4 .c{display:flex;justify-content:space-between;align-items:baseline;font-size:32px;white-space:nowrap;height:56px;border-top:1.5px solid rgba(36,18,14,.2)}
#s4 .c b{font-weight:700}
#s5 .art{top:-330px}
#s5 article{top:830px}
#s5 h1{font-size:150px;line-height:1;color:#6CC79A;margin:0 0 32px}
#s5 p{font-size:41px}
#s6 ul{list-style:none;margin:0;padding:0}
#s6 li{height:106px;border-top:1.5px solid rgba(36,18,14,.2);padding-top:10px;font-size:34px;line-height:1.16}
#s6 li div{display:flex;justify-content:space-between}
#s6 li b{font-weight:700}#s6 li span{font-weight:700}
#s6 li em{display:block;font-style:normal;color:#6B4A3A;font-size:32px}
#s7 .art{top:0;left:-300px;mask-image:linear-gradient(90deg,#000 62%,transparent 98%)}
#s7 article{left:600px;width:408px}
#s7 h1{font-size:64px}
#s7 p{font-size:32px;margin-bottom:28px;line-height:1.2}
#s7 .d{color:#D9BFA0;font:650 28px/1.2 Inter,sans-serif;letter-spacing:.04em;display:block;margin-bottom:8px}
#s7 .fed{color:#8FB6C9}
#s8 .art{top:0}
#s8 article{top:150px;width:860px}
#s8 h1{font-size:96px}
#s8 p{font-size:44px;color:#A3301C;font-weight:650}
'''.replace('@A@',A)
def sec(n,style,inner): return f'<section id="s{n}" style="{style}">{inner}</section>'
cream='--ground:#F5E6C8;--ink:#24120E'; dark='--ground:#2A1210;--ink:#F5E6C8'
s2=sec(2,cream,f'''<article><header data-t="kicker">8 December · Close</header><h1 data-t="heading">It crossed 26,000,<br>then gave it back</h1>
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect x="0" y="{by-8:.1f}" width="{W}" height="16" fill="#F7B548"/><path d="{path}" fill="none" stroke="#24120E" stroke-width="5" stroke-linejoin="round"/><circle cx="{hx:.1f}" cy="{hy:.1f}" r="9" fill="#24120E"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="11" fill="#D2462B"/>
<text x="{hx+22:.1f}" y="{hy-6:.1f}" font-family="Inter" font-weight="700" font-size="30" fill="#24120E" data-t="figure" data-cite="F16">26,142.05 high</text>
<text x="{W}" y="{cy+48:.1f}" text-anchor="end" font-family="Inter" font-weight="700" font-size="30" fill="#A3301C" data-t="figure" data-cite="F02">25,935.35 close</text>
<text x="{W}" y="{by-22:.1f}" text-anchor="end" font-family="Inter" font-weight="700" font-size="28" fill="#24120E">26,000</text></svg>
<div class="tbl"><div class="row"><b>Nifty 50</b><span>25,935.35</span><i class="up">+0.05%</i></div><div class="row"><b>Sensex</b><span>84,406.94</span><i class="dn">−0.08%</i></div><div class="row"><b>Nifty Bank</b><span>64,155.65</span><i class="dn">−0.17%</i></div><div class="row"><b>India VIX</b><span>14.43</span><i></i></div></div></article>''')
s3=sec(3,dark,f'''<img class="art" src="{A}slide-3-x2.png" alt=""><article><header data-t="kicker">Why it slipped</header><h1 data-t="heading">Traders held back from the high</h1><p>The Nifty touched 26,142.05. Some traders then booked profits, with the US Fed decision still ahead.</p></article><aside data-t="follow">Follow The Rupee Magazine to see who gets the spotlight next.</aside>''')
s4=sec(4,cream,f'''<article><header data-t="kicker">Sector indices · 8 December</header><h1 data-t="heading">Durables up,<br>media down</h1></article><div class="band"></div>
<div class="cols"><div><h2>Led</h2><div class="c"><b>Consumer Durables</b><span class="up">+2.19%</span></div><div class="c"><b>Realty</b><span class="up">+2.03%</span></div></div><div><h2>Lagged</h2><div class="c"><b>Media</b><span class="dn">−0.98%</span></div><div class="c"><b>PSU Bank</b><span class="dn">−0.35%</span></div></div></div>''')
s5=sec(5,dark,f'''<img class="art" src="{A}slide-5-x2.png" alt=""><article><header data-t="kicker">Data Patterns (India) Limited</header><h1 data-t="hero">+9.61%</h1><p>Reports say its group led bidding to build fighter-jet prototypes. It confirmed its bid; no official result yet.</p></article>''')
s6=sec(6,cream,f'''<article><header data-t="kicker">Stocks in the news</header><h1 data-t="heading">Six stocks,<br>six stories</h1><ul>
<li><div><b>Data Patterns</b><span class="up">+9.61%</span></div><em>Fighter-jet prototype bid; result pending</em></li>
<li><div><b>Bharat Forge · BEML</b><span class="up">+6.80% · +1.32%</span></div><em>Rose on the same bid reports</em></li>
<li><div><b>Bharat Electronics</b><span class="dn">−2.77%</span></div><em>Reported in the rival group</em></li>
<li><div><b>Adani Green Energy</b><span class="up">+0.46%</span></div><em>More battery storage at Khavda</em></li>
<li><div><b>Adani Power</b><span class="dn">−5.47%</span></div><em>No confirmed cause found</em></li>
<li><div><b>Juniper Green Energy</b><span class="up">+3.26%</span></div><em>Last part of a project went online</em></li></ul></article>''')
s7=sec(7,dark,f'''<img class="art" src="{A}slide-7-x2.png" alt=""><article><header data-t="kicker">What to watch</header><h1 data-t="heading">The Fed speaks after the close</h1>
<p class="fed"><span class="d">12:30 am IST · Thursday 10 December</span>US Federal Reserve rate decision.</p>
<p><span class="d">Same session</span>Rupee about <span class="r">₹92.5</span> a dollar. Brent below $90. Nikkei +0.65%.</p>
<p><span class="d">7 December flows</span>Foreign <span class="r">₹684</span> crore, domestic <span class="r">₹3,345</span> crore net buying.</p></article>''')
s8=sec(8,cream,f'''<img class="art" src="{A}slide-8-x2.png" alt=""><article><h1 data-t="heading">Who holds the spotlight after the Fed?</h1><p>Follow The Rupee Magazine for tomorrow's cue.</p></article>''')
html=f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/engine/runtime/fonts/library.css"><style>{css}</style></head><body>{s2}{s3}{s4}{s5}{s6}{s7}{s8}<script>function show(n){{location.hash="s"+n;}}</script></body></html>'
open(P+'/build/slides.html','w').write(html)
