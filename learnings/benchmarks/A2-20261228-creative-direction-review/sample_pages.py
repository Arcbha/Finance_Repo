import json,sys,asyncio
from pathlib import Path
P=json.load(open('/tmp/ad/palettes.json'));S='file:///tmp/ad/src/'
CSS='''@font-face{font-family:Inter;src:url(file:///home/user/finance_repo/engine/runtime/fonts/Inter-Variable.woff2);font-weight:100 900}
@font-face{font-family:Mono;src:url(file:///home/user/finance_repo/engine/runtime/fonts/JetBrainsMono.ttf);font-weight:100 800}
@font-face{font-family:'RM Logo';src:url(file:///home/user/finance_repo/engine/runtime/fonts/DMSerifDisplay.ttf)}*{box-sizing:border-box;margin:0;padding:0}body{background:#888}
.p{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Inter;background:var(--bg);color:var(--ink);font-feature-settings:"tnum" 1;margin-bottom:20px}
.p>*{position:absolute}.wm{left:72px;top:58px;font:700 30px/1.2 Inter;letter-spacing:-.01em}.wm b{color:var(--acc)}
.ft{left:72px;right:72px;top:1262px;display:flex;justify-content:space-between;font:500 24px/1.2 Inter;color:var(--soft)}
.dt{font:600 28px/1.2 Inter}.h{font:800 96px/1.0 Inter;letter-spacing:-.035em}.h2{font:750 72px/1.04 Inter;letter-spacing:-.03em}
.d{font:500 40px/1.3 Inter;letter-spacing:-.01em}.b{font:450 36px/1.38 Inter;color:var(--soft)}.s{font:600 28px/1.25 Inter}
.fo{font:700 34px/1.25 Inter;color:var(--acc)}.L{left:72px;right:72px}
.img{background-size:cover;background-position:center}'''
def pal(k,mode='paper'):
    p=P[k];
    if mode=='paper':return f"--bg:{p['paper']};--ink:{p['ink']};--soft:{p['ink_soft']};--acc:{p['accent_text']}"
    if mode=='ground':
        inv=k in('uschina','spicejet');return f"--bg:{p['ground']};--ink:{p['paper'] if inv else p['ink']};--soft:{p['paper'] if inv else p['ink']};--acc:{p['paper'] if inv else p['ink']}"
    if mode=='dark':return f"--bg:{p['dark']};--ink:{p['paper']};--soft:{p['paper']};--acc:{p['paper']}"
def box(x,y,w,h,st='',inner='',c=''):return f'<div class="{c}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{st}">{inner}</div>'
def tx(c,x,y,w,t,st=''):return f'<div class="{c}" style="left:{x}px;top:{y}px;width:{w}px;{st}">{t}</div>'
def page(id,k,mode,body,n=None,extra=''):
    wm='<div class="wm">The Rupee <b>Magazine</b></div>'
    ft=f'<div class="ft"><span>{n:02d} / 08</span><span>Swipe →</span></div>' if n and n<8 else ('' if n else '<div class="ft"><span></span><span>Swipe →</span></div>')
    return f'<section class="p" id="{id}" style="{pal(k,mode)};{extra}">{body}{wm}{ft}</section>'
def follow(k,line,sub,art,mode='paper'):
        return art+tx('h',72,300,936,line,'font-size:92px')+f'<div style="left:72px;top:800px">{LOGO}</div>'+tx('d',192,806,700,'<b>The Rupee Magazine</b><br><span style="font-size:28px;font-weight:450">@rupee.magazine</span>')+tx('d',72,960,860,sub)
import sys;sys.path.insert(0,'/home/user/finance_repo/engine')
sys.dont_write_bytecode=True
import compose
LOGO=compose.logo(48).replace('flex:none;','')
O=[]
# ---------- STYLAM
st=P['stylam'];wood='teak_veneer.jpg'
def strips(x,y,w,h,n,gap,tex=wood,lab=None,shift=0,size=None):
    sw=(w-gap*(n-1))/n;o='';size=size or w
    for i in range(n):
        X=x+i*(sw+gap);bx=-(i*sw)
        o+=box(X,y+(i*shift),sw,h,f"background-image:url({S}{tex});background-size:{size}px;background-position:{bx}px 0;box-shadow:0 2px 0 rgba(255,255,255,.35) inset,0 18px 34px rgba(0,0,0,.20),0 3px 6px rgba(0,0,0,.25)",f'<span style="position:absolute;left:0;right:0;bottom:36px;margin:auto;width:112px;text-align:center;background:{st["ground"]};color:{st["ink"]};font:800 44px/72px Inter">{lab}</span>' if lab else '')
    return o
O.append(page('stylam-a','stylam','ground',strips(72,560,936,860,5,16,lab=None,size=1300)+''.join(box(72+i*(174.4+16)+31,1130,112,72,f"background:{st['ground']};font:800 46px/72px Inter;text-align:center",'₹1') for i in range(5))+tx('dt',72,136,900,'27 December · Evening')+tx('h',72,196,960,'Stylam Industries will split each share into five')))
O[-1]=O[-1].replace('class="ft"','class="ft" style="display:none"')
chips=[('teak_veneer.jpg',''),('oak_veneer_02.jpg',''),('black_walnut_veneer_01.jpg',''),('silver_oak_veneer_01.jpg',''),('cherry_veneer.jpg','')]
def chip(x,y,w,h,t,a,b,big=44):
    return box(x,y,w,h,'background:#fff;box-shadow:0 1px 0 #fff inset,0 10px 26px rgba(0,0,0,.14)',f'<div style="position:absolute;inset:0 0 118px 0;background:url({S}{t});background-size:900px"></div><div style="position:absolute;left:20px;bottom:18px;font:800 {big}px/1 Inter;color:{st["ink"]}">{a}</div><div style="position:absolute;right:20px;bottom:22px;font:600 28px/1 Inter;color:{st["ink_soft"]}">{b}</div>')
O.append(page('stylam-b','stylam','paper',tx('dt',72,136,900,'27 December · Evening')+tx('h',72,196,960,'One share in.<br>Five shares out.')+chip(72,452,936,300,'teak_veneer.jpg','₹5','1 share',64)+''.join(chip(72+i*192,800,168,390,chips[i][0],'₹1','',44) for i in range(5))))
lay=''.join(box(0,560+i*138,1080,138,f"background:url({S}{t});background-size:{900+i*170}px;box-shadow:0 7px 0 rgba(0,0,0,.38) inset,0 -5px 0 rgba(255,255,255,.22) inset",f'<span style="position:absolute;right:72px;top:33px;background:{st["ground"]};color:{st["ink"]};font:800 44px/72px Inter;width:112px;text-align:center">₹1</span>') for i,t in enumerate(['cherry_veneer.jpg','oak_veneer_02.jpg','teak_veneer.jpg','silver_oak_veneer_01.jpg','plywood.jpg']))
O.append(page('stylam-c','stylam','dark',tx('dt',72,136,900,'27 December · Evening')+tx('h',72,196,960,'Stylam’s ₹5 share comes apart in five layers')+lay))
# ---------- US CHINA
us=P['uschina']
W=1080;import numpy as np
from PIL import Image
a=np.asarray(Image.open('/tmp/ad/src/land.png'))  # x: 0..1440 = lon 0..360 ; 4px/deg
dots='';L0,L1,B0,B1=96,262,66,-14
for iy in range(48):
    for ix in range(96):
        lon=L0+(L1-L0)*(ix+.5)/96;lat=B0-(B0-B1)*(iy+.5)/48
        if a[int((90-lat)*4),int(lon*4)]>127:dots+=f'<circle cx="{ix*11.25+5.6:.1f}" cy="{iy*11.25+5.6:.1f}" r="4.1"/>'
def ll(lon,lat):return ((lon-L0)/(L1-L0)*1080,(B0-lat)/(B0-B1)*540)
s=ll(121.5,31.2);l=ll(241.8,33.7)
mp=f'<svg width="1080" height="560" style="left:0;top:640px"><g fill="{us["paper"]}" opacity=".5">{dots}</g><path d="M{s[0]},{s[1]} C{s[0]+180},{s[1]-130} {l[0]-200},{l[1]-150} {l[0]},{l[1]}" fill="none" stroke="{us["accent2"]}" stroke-width="12"/><circle cx="{s[0]}" cy="{s[1]}" r="17" fill="{us["accent"]}" stroke="{us["paper"]}" stroke-width="5"/><circle cx="{l[0]}" cy="{l[1]}" r="17" fill="{us["accent"]}" stroke="{us["paper"]}" stroke-width="5"/></svg>'
O.append(page('uschina-a','uschina','ground',mp+tx('s',s[0]-70,640+s[1]+34,150,'Shanghai',f"background:{us['ground']};padding:4px 10px")+tx('s',l[0]-170,640+l[1]+34,230,'Los Angeles')+tx('dt',72,136,900,'27 December · Evening')+tx('h',72,196,960,'The lane stays open. The Dow rose.')+tx('d',72,430,860,'A longer US-China trade truce helped lift US shares on Christmas Eve.')))
def cont(x,y,w,h,col,flip=False):return box(x,y,w,h,f"background:{col}")+box(x,y,w,h,f"background:url({S}container_side.jpg);background-size:900px;filter:grayscale(1) contrast(2.6) brightness(1.25);mix-blend-mode:multiply")
frame=f'box-shadow:0 0 0 14px rgba(0,0,0,.28) inset'
O.append(page('uschina-b','uschina','paper',cont(0,124,1080,470,us['accent'])+box(0,124,1080,470,frame)+cont(0,602,1080,470,us['ground'])+box(0,602,1080,470,frame)+
 tx('h',72,196,960,'US',f'color:{us["paper"]};font-size:300px;line-height:.95')+tx('h',72,680,960,'CHINA',f'color:{us["paper"]};font-size:300px;line-height:.95')+box(520,558,90,82,f'background:{us["accent2"]};box-shadow:0 6px 14px rgba(0,0,0,.4)')+box(536,574,58,50,f'border:7px solid {us["ink"]}')+
 tx('h',72,1104,960,'Truce locked for longer. Dow up.','font-size:60px')+tx('s',72,1186,960,'27 December · Evening','')))
O.append(page('uschina-c','uschina','dark',box(0,0,1080,860,f"background-image:url({S}nysexmas.jpg);background-position:42% 30%",c='img')+box(0,0,1080,124,'background:linear-gradient(rgba(0,0,0,.0),rgba(0,0,0,0))')+tx('dt',72,900,900,'27 December · Evening')+tx('h',72,950,960,'Why did the Dow rise on Christmas Eve?','font-size:92px')+tx('s',72,1170,930,'A longer US-China trade truce helped US shares.','font-weight:500;font-size:34px'),extra='--wm:1').replace('<div class="wm">',f'<div class="wm" style="background:{us["dark"]};padding:10px 18px;left:54px;top:46px">'))
# ---------- PATANJALI
pt=P['patanjali'];lvl=1350-int(1350*.62*311.4/400);cap=1350-int(1350*.62)
O.append(page('patanjali-a','patanjali','paper',box(0,lvl,1080,1350-lvl,f"background:{pt['ground']}")+box(0,lvl,1080,10,f"background:{pt['accent2']}")+box(0,cap,1080,0,f"border-top:6px dashed {pt['ink']}")+tx('s',72,cap+16,700,'₹400 · the most it would pay a share')+tx('h',72,lvl+60,960,'₹311.40','font-size:210px;letter-spacing:-.055em')+tx('d',72,lvl+290,860,'Where the share closed on 18 December, against ₹313 a day earlier.')+tx('dt',72,136,900,'19 December · Evening')+tx('h',72,190,960,'Patanjali pauses its ₹965-crore buyback')))
def line(a,b,w=500):return f'<div style="display:flex;justify-content:space-between;font-weight:{w}"><span>{a}</span><span>{b}</span></div>'
rc='<div style="text-align:center;font-weight:800;font-size:44px">PATANJALI FOODS</div><div style="text-align:center">buyback order</div><div style="border-top:4px dashed;margin:26px 0"></div>'+line('Shares','up to 2.41 crore')+line('Price each','up to ₹400')+line('Of the company','2.22%')+'<div style="border-top:4px dashed;margin:26px 0"></div>'+'<div style="display:flex;justify-content:space-between;font-weight:800;font-size:52px"><span>AT MOST</span><span>₹965 cr</span></div>'
zig='polygon(0 0,100% 0,100% 100%,'+','.join(f'{100-i*2.5}% {"calc(100% - 22px)" if i%2 else "100%"}' for i in range(1,40))+',0 100%)'
O.append(page('patanjali-b','patanjali','dark',tx('dt',72,136,900,'19 December · Evening')+tx('h',72,190,960,'Patanjali’s order for its own shares is on hold')+box(150,540,780,900,'background:rgba(0,0,0,.35);transform:rotate(-2.2deg) translate(14px,18px);filter:blur(18px)')+f'<div style="left:150px;top:520px;width:780px;height:640px;background:{pt["paper"]};color:{pt["ink"]};transform:rotate(-2.2deg);padding:48px 52px;font:500 36px/1.5 Mono;clip-path:{zig}">{rc}</div>'+f'<div style="left:430px;top:1050px;transform:rotate(-9deg);border:10px solid {pt["loss"]};color:{pt["loss"]};background:{pt["paper"]};font:900 84px/1 Inter;padding:18px 28px;letter-spacing:-.02em">ON HOLD</div>'))
bar=lambda x,off:box(x,520,300,640,f"background-image:url({S}ramdev.png);background-size:960px;background-position:{off}px -120px")
O.append(page('patanjali-c','patanjali','ground',bar(190,-130)+bar(590,-530)+tx('dt',72,136,900,'19 December · Evening')+tx('h',72,190,960,'Patanjali hits pause on a ₹965-crore buyback')+tx('s',190,1176,700,'Baba Ramdev, Patanjali')))
# ---------- RBI
r=P['rbi']
def grid(x,y,cols,rows,cw,ch,g,cols_of):
    o=''
    for i in range(cols*rows):
        c=cols_of(i)
        X=(i%cols)*(cw+g);Y=(i//cols)*(ch+g)
        o+=f'<rect x="{X}" y="{Y}" width="{cw}" height="{ch}" rx="2" {c}/>'
    return f'<svg width="{cols*(cw+g)}" height="{rows*(ch+g)}" style="left:{x}px;top:{y}px;overflow:visible">{o}</svg>'
miss=600-1-11
O.append(page('rbi-a','rbi','ground',grid(72,640,30,20,25.4,22,6,lambda i:f'fill="none" stroke="{r["ink"]}" stroke-width="3"' if i==599 else f'fill="{r["accent"]}"')+tx('dt',72,136,900,'27 December · Evening')+tx('h',72,190,960,'RBI reserves fell by $1.17 billion')+tx('d',72,410,936,'That is the one box that fell out. The other 599 are the $700.87 billion still there.')+box(962,1212,40,34,f"background:{r['accent']};transform:rotate(24deg);box-shadow:0 8px 12px rgba(0,0,0,.3)")+tx('s',72,1212,860,'1 box = about $1.17 billion','font-weight:500')))
O.append(page('rbi-b','rbi','ground',f'<div class="img" style="left:210px;top:470px;width:1000px;height:1000px;border-radius:50%;background-image:url({S}mohur.jpg);background-size:102%;box-shadow:0 30px 60px rgba(0,0,0,.35)"></div>'+tx('dt',72,136,900,'27 December · Evening')+tx('h',72,190,960,'India’s gold lost $2.089 billion in a week')+tx('s',72,560,170,'Two mohurs, 1835: the coin behind RBI’s seal','font-size:26px;font-weight:600')))
k=1.9
O[-1]=O[-1].replace('class="ft"','class="ft" style="display:none"')
O.append(page('rbi-c','rbi','paper',tx('dt',72,136,900,'27 December · Evening')+tx('h',72,196,1000,'−2.089',f'font-size:290px;letter-spacing:-.07em;line-height:.9;color:{r["accent_text"]}')+tx('s',80,512,900,'Gold, $ billion')+tx('h',72,600,900,'+0.920',f'font-size:{290*.44:.0f}px;letter-spacing:-.06em;color:{r["accent2"]}')+tx('s',80,752,900,'Foreign currency, $ billion')+tx('h',72,816,900,'−0.133',f'font-size:{290*.17:.0f}px;letter-spacing:-.04em')+tx('s',80,880,900,'Special Drawing Rights, $ billion')+tx('h',72,980,936,'Gold pulled RBI reserves down to $700.87 billion','font-size:84px')))
# ---------- SPICEJET
j=P['spicejet']
def flap(t,x,y,cw,ch,fs,col=None,n=None):
    t=t.ljust(n or len(t));o=''
    for i,c in enumerate(t):
        o+=f'<div style="position:absolute;left:{i*(cw+5)}px;top:0;width:{cw}px;height:{ch}px;border-radius:7px;background:linear-gradient({j["dark"]} 0 49%,#000 49% 51.5%,#2b3136 51.5%);color:{col or j["paper"]};font:700 {fs}px/{ch}px Inter;text-align:center;overflow:hidden">{c}<i style="position:absolute;left:0;right:0;top:49.2%;height:3px;background:#000;opacity:.75"></i></div>'
    return f'<div style="left:{x}px;top:{y}px">{o}</div>'
rows=[('FUNDS','SEEKING',j['accent2']),('AUDITOR','RESIGNED',j['accent']),('SHARES','HALTED',j['accent']),('FLIGHTS','SUSPENDED',j['accent'])]
O.append(page('spicejet-a','spicejet','ground',tx('dt',72,136,900,'27 December · Evening')+tx('h',72,190,960,'SpiceJet seeks up to ₹55 billion')+''.join(flap(a,72,500+i*166,49,96,60,n=7)+flap(b,72+7*54+28,500+i*166,54,96,62,'#fff',n=9) +box(72,606+i*166,936,6,f'background:{c}') for i,(a,b,c) in enumerate(rows))))
O.append(page('spicejet-b','spicejet','ground',box(0,560,1080,790,f"background-image:url({S}sj2.jpg);background-size:3150px;background-position:0px -520px",c='')+tx('dt',72,136,900,'27 December · Evening')+tx('h',72,190,960,'SpiceJet seeks up to ₹55 billion to steady itself')).replace('class="ft"','class="ft" style="display:none"'))
O.append(page('spicejet-c','spicejet','paper',box(0,470,1080,880,f"background-image:url({S}masala_e.jpg);background-size:cover;background-position:50% 50%")+tx('dt',72,136,900,'27 December · Evening')+tx('h',72,190,960,'SpiceJet is missing one ingredient: ₹55 billion','font-size:88px')).replace('class="ft"','class="ft" style="display:none"'))
CSSN=CSS
# ================= STORYBOARDS
def story(k,items):
    for i,(mode,b) in enumerate(items,2):O.append(page(f'{k}-s{i}',k,mode,b,i))
T=lambda y,t,st='':tx('h2',72,y,936,t,st)
teak=f"background:url({S}teak_veneer.jpg);background-size:1300px"
cut="box-shadow:0 12px 26px rgba(0,0,0,.18)"
story('stylam',[
 ('paper',T(150,'Stylam Industries closed at')+tx('h',62,250,1000,'₹3225.70','font-size:228px;letter-spacing:-.065em')+tx('d',72,500,936,'<b>Market price</b> is what buyers pay. It moves every trading day.')+box(72,690,936,4,f"background:{st['ink']}")+tx('h',72,740,400,'₹5','font-size:96px;color:'+st['accent_text'])+tx('d',250,744,758,'<b>Face value</b> is a fixed amount assigned to each share. The split changes this one.')+tx('b',72,1040,936,'The shares rose 0.69% on BSE on Thursday, 24 December 2026. The whole company was valued at ₹5,466.94 crore.')),
 ('paper',T(150,'Stylam Industries sets a 5:1 split')+tx('s',72,356,600,'Before: one share, face value ₹5')+box(72,404,936,220,teak+';'+cut)+tx('s',72,690,600,'After: five shares, face value ₹1 each')+strips(72,738,936,220,5,14,size=1300)+tx('d',72,1010,936,'The same board, cut five ways. Owners hold more shares and the same stake.')+tx('fo',72,1130,936,'Follow The Rupee Magazine for what the split does to each share')),
 ('paper',box(0,124,1080,560,teak)+box(1080-21.4-60,124,21.4,560,f"background:{st['ground']}")+box(1080-81.4,690,21.4,34,f"background:{st['ink']}")+tx('s',560,734,460,'1.98%, to scale','text-align:right')+T(810,'An Abakkus fund holds nearly 1.98% of Stylam Industries','font-size:64px')+tx('b',72,1050,936,'That is 3.35 lakh shares, held by Abakkus Growth Funds-2. If it still holds them on the record date, they split too.')),
 ('paper',T(150,'Stylam Industries traded at widely different prices')+box(72,560,936,150,f"background:url({S}oak_veneer_02.jpg);background-size:1100px;"+cut)+''.join(box(72+i*46.8-1,560,3,75 if i%5==0 else 40,f"background:{st['ink']}") for i in range(21))+box(72+936*(3225.7-2118.55)/(4160.25-2118.55)-5,500,10,290,f"background:{st['accent_text']}")+tx('s',72+936*.542-160,440,320,'₹3225.70 now','text-align:center;color:'+st['accent_text'])+tx('h',72,810,460,'₹2,118.55','font-size:84px')+tx('s',72,908,400,'52-week low<br>26 December 2025','font-weight:500')+tx('h',548,810,460,'₹4,160.25','font-size:84px;text-align:right')+tx('s',608,908,400,'52-week high<br>22 July 2026','font-weight:500;text-align:right')+tx('b',72,1070,936,'This shows the range, not the return over the whole year.')),
 ('paper',tx('h',60,140,1000,'+40%',f'font-size:345px;letter-spacing:-.07em;color:{st["gain"]};line-height:.95')+T(540,'Stylam Industries gained 40% over one year')+tx('s',72,790,500,'A year ago')+box(72,834,668.6,90,f"background:url({S}silver_oak_veneer_01.jpg);background-size:900px;"+cut)+tx('s',72,966,500,'Now')+box(72,1010,936,90,teak+';'+cut)+tx('b',72,1150,936,'This rise happened before the split takes effect.')),
 ('dark',T(150,'Stylam Industries moves its split record date into January')+tx('h',72,470,900,'<s style="text-decoration-thickness:10px">28 Dec</s>','font-size:120px;opacity:.55;font-weight:600')+tx('h',60,600,1000,'8 Jan','font-size:380px;letter-spacing:-.07em')+tx('d',72,1010,936,'Friday, 8 January 2027. The record date decides which shareholders qualify for the split.')),
 ('paper',follow('stylam','Follow The Rupee Magazine for more on Stylam Industries','See how company decisions change the shares you own.',strips(72,1130,936,260,5,16,size=1300)))])
C=lambda n,c,rest:lambda i:f'fill="{c}"' if i<n else rest(i)
o_=lambda i:f'fill="none" stroke="{r["ink_soft"]}" stroke-width="2"'
story('rbi',[
 ('paper',T(150,'Gold fell. Foreign currency rose.<br>The total slipped.','font-size:62px')+box(538,440,4,470,f"background:{r['ink']}")+box(538-2.089*220,450,2.089*220,120,f"background:{r['accent']}")+tx('s',560,486,440,'Gold, −$2.089 billion')+box(542,610,.92*220,120,f"background:{r['accent2']}")+tx('s',72,646,440,'Foreign currency, +$920 million','text-align:right')+box(538-.133*220,770,.133*220,120,f"background:{r['ink']}")+tx('s',560,790,450,'Special Drawing Rights,<br>−$133 million')+tx('d',72,970,936,'RBI reserves fell by $1.17 billion in the week ended 18 December.')+tx('b',72,1120,936,'Bars are drawn to one scale. India’s reserve position at the IMF is not shown.','font-size:30px')),
 ('dark',f'<div class="img" style="left:-130px;top:124px;width:900px;height:900px;border-radius:50%;background-image:url({S}mohur.jpg);background-size:102%"></div>'+box(0,770,1080,580,f"background:{r['dark']}")+T(810,'RBI gold value fell by $2.089 billion')+tx('d',72,990,936,'India’s gold was worth less than the week before. That was the biggest fall among its reserves.')+tx('s',800,560,230,'Two mohurs, 1835: the coin behind RBI’s seal','font-size:26px')+tx('fo',72,1130,936,'Follow The Rupee Magazine for why gold moves India’s reserves.')),
 ('paper',T(150,'RBI foreign currency assets rose by $920 million')+grid(72,360,30,20,25.4,22,6,lambda i:f'fill="{r["accent2"]}"' if i<500 else (f'fill="{r["accent"]}"' if i<580 else f'fill="{r["ink"]}"'))+tx('s',72,950,936,f'<span style="color:{r["accent2"]}">■</span> Foreign currency &nbsp; <span style="color:{r["accent"]}">■</span> Gold &nbsp; <span style="color:{r["ink"]}">■</span> Everything else')+tx('d',72,1030,936,'At $584.629 billion, foreign currency is the largest share of India’s reserves.')+tx('b',72,1160,936,'1 box = about $1.17 billion','font-size:30px')),
 ('paper',tx('h',56,150,1000,'SDR','font-size:470px;letter-spacing:-.075em;line-height:.9')+box(72,610,936,4,f"background:{r['ink']}")+tx('d',72,650,936,'<b>Special Drawing Rights.</b> Reserve assets created by the International Monetary Fund. Member countries hold them.')+T(900,'RBI’s fell by $133 million, to $18.224 billion','font-size:64px')+tx('b',72,1080,936,'Week ended 18 December 2026.')),
 ('dark',T(150,'RBI reserves gained $9.762 billion since March-end')+''.join(box(72+i*104,440,88 if i<8 else 88*.34,310,f"background:{r['accent']}") for i in range(9))+tx('s',72,772,600,'Added since the end of March 2026')+box(72,846,88,310,f"border:5px solid {r['paper']}")+tx('d',204,920,800,'Lost in the latest week. One week’s drop is smaller than the rise built up over those months.')),
 ('paper',box(0,124,1080,640,f"background-image:url({S}rbi.png);background-position:50% 38%;filter:grayscale(1) contrast(1.1)",c='img')+T(806,'RBI reserves were $7.551 billion above year-ago levels')+tx('d',72,1050,936,'The next weekly release lands on Friday and will show if the yearly gain shrinks.')+tx('s',72,1190,900,'Reserve Bank of India, Mumbai. File photo.','font-size:26px;font-weight:500')),
 ('paper',follow('rbi','Follow The Rupee Magazine to read India’s next reserves update.','See which holdings changed in value.',grid(72,1160,30,8,25.4,22,6,lambda i:f'fill="{r["accent"]}"')))])
sj=lambda y,h,pos,size,x=0,w=1080,f='':box(x,y,w,h,f"background-image:url({S}{f or 'sj2.jpg'});background-size:{size}px;background-position:{pos}")
story('spicejet',[
 ('paper',tx('h',72,150,1000,'₹55,<br>00,00,<br>00,000','font-size:270px;letter-spacing:-.06em;line-height:.9;color:'+j['accent_text'])+T(945,'SpiceJet Limited seeks up to ₹55 billion','font-size:68px')+tx('b',72,1110,936,'About $596.66 million. The Gurgaon-based airline is short of cash and wants to shore up its finances.')),
 ('paper',T(150,'SpiceJet Limited’s auditor resigns')+tx('d',72,340,936,'The firm said it repeatedly couldn’t get enough evidence to check the accounts.')+box(72,860,936,5,f"background:{j['ink']}")+tx('h',72,770,60,'✕','font-size:80px;color:'+j['accent'])+tx('s',72,886,900,'Auditor’s signature')+tx('b',72,980,936,'An auditor checks a company’s records. SpiceJet’s left in early December.')+tx('fo',72,1120,936,'Follow The Rupee Magazine to see why audit evidence matters.')),
 ('ground',flap('22 DEC',72,190,146,250,170)+flap('PROBE OPEN',72,480,88,150,100,'#fff')+T(740,'Sebi investigates SpiceJet Limited’s auditor resignation')+tx('d',72,990,936,'Sebi is India’s markets regulator. Chairman Tuhin Kanta Pandey confirmed the probe. Its findings are still awaited.')),
 ('paper',box(0,124,1080,660,f"background-image:url({S}bse.jpg);background-position:50% 30%;filter:grayscale(1) contrast(1.12)",c='img')+box(0,430,1080,92,f"background:{j['accent']};color:#fff;font:800 56px/92px Inter;padding-left:72px;letter-spacing:-.01em",'Trading suspended · 10 December')+T(824,'BSE halts trading in SpiceJet Limited shares','font-size:68px')+tx('b',72,1000,936,'The airline challenged this at the Securities Appellate Tribunal, which hears market appeals. The challenge failed.')+tx('s',72,1196,900,'BSE, Dalal Street. File photo.','font-size:26px;font-weight:500')),
 ('paper',T(150,'Sebi checks how SpiceJet Limited used funds')+''.join(box(72,400+i*250,936,4,f"background:{j['ink']}")+tx('h',72,428+i*250,936,a,'font-size:104px')+tx('b',72,548+i*250,936,b) for i,(a,b) in enumerate([('Accounts','The money coming in and going out.'),('Use of funds','Where the money was spent.'),('Results','How the business performed.')]))+tx('s',72,1176,936,'The review covers the past couple of years.')),
 ('paper',sj(124,560,'0px -455px',2700)+flap('31 DEC',72,740,146,230,160)+T(1000,'SpiceJet Limited extends its flight suspension','font-size:60px')+tx('b',72,1150,936,'Regular timetabled services stay suspended until then.')),
 ('ground',follow('spicejet','Follow The Rupee Magazine as the audit probe develops.','See what the review of SpiceJet Limited’s accounts turns up.',flap('NEXT SEBI FINDINGS',72,1130,47,90,54,'#fff')))])
Path('/tmp/ad/comps.html').write_text('<!doctype html><meta charset=utf-8><style>'+CSS+'</style>'+''.join(O))
