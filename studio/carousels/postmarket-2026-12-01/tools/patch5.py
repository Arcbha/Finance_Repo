import json
from pathlib import Path
D = Path(__file__).resolve().parents[1]
H = D / "build/slides.html"
s = H.read_text()


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b)


# ---- slide 3: cause attributed, Fed out, light ticket with ink type ----
rep('Holders cashed in before rate week.</div>', 'Analysts saw profit booking.</div>')
a = s.index('November lifted the Sensex')
b = s.index('</div>', a)
s = s[:a] + ('Analysts read it as profit booking, selling to bank gains, after November\'s rise: the Sensex gained <span class="f">14.18%</span> of its value, '
             'the Nifty <span class="f">13.43%</span>. The RBI decides on <span class="f">4 December</span>.') + s[b:]
rep('border:2px solid #1E8F86;background:#15123A', 'border:2px solid #F4EEF8;background:#F4EEF8')
rep('<i style="position:absolute;left:-9px;top:21px;width:16px;height:16px;background:#15123A"></i><i style="position:absolute;right:-9px;top:21px;width:16px;height:16px;background:#15123A"></i>',
    '<i style="position:absolute;left:-9px;top:21px;width:16px;height:16px;background:#15123A"></i><i style="position:absolute;right:-9px;top:21px;width:16px;height:16px;background:#15123A"></i>')
rep('color:#1E8F86;font-size:28px;font-weight:800', 'color:#1B1740;font-size:28px;font-weight:800')

# ---- slide 5: holding-company line inside the note ----
rep("Tata Sons, the group's parent company, listing push</div>",
    "Tata Sons, the group's holding company, is moving towards listing.</div>")
rep('left:40px;top:100px">Tata Sons', 'left:40px;top:100px;white-space:normal;width:700px;line-height:1.2">Tata Sons')
rep('left:40px;top:150px;font-size:130px', 'left:40px;top:180px;font-size:130px')
rep('left:40px;top:274px;font-size:44px">Tata Investment', 'left:40px;top:306px;font-size:44px">Tata Investment')
rep('left:40px;top:330px;font-size:44px;color:#B1249F">₹649.65', 'left:40px;top:362px;font-size:44px;color:#B1249F">₹649.65')
rep('left:40px;top:396px;width:700px;height:2px', 'left:40px;top:428px;width:700px;height:2px')
rep('left:40px;top:412px;font-size:44px">Tata Chemicals', 'left:40px;top:444px;font-size:44px">Tata Chemicals')
rep('left:40px;top:464px;font-size:28px">₹696.85', 'left:40px;top:496px;font-size:28px">₹696.85')
rep('left:500px;top:200px;width:240px', 'left:500px;top:232px;width:240px')
rep('left:150px;top:478px;width:780px;height:500px', 'left:150px;top:466px;width:780px;height:540px')
a = s.index("About $834 million was added across the group's stocks.")
rep("About $834 million was added across the group's stocks.", "That lifted Tata Investment Corporation, which holds group shares, and Tata Chemicals.")

# ---- slide 4: tile heat-grid ----
a = s.index("function d4(){")
b = s.index("// ---------- 5:")
s = s[:a] + """function d4(){
  const g=ctx('c4');vgrad(g,0,1350,C.i2,C.i1);
  hatch(g,[[0,0],[1080,0],[1080,1350],[0,1350]],C.cream,12,.04);
  const tiles=[['Bank',-.96],['Metal',-.63],['IT',-.45],['Pharma',-.37],['Energy',-.16],['FMCG',-.01]];
  const TW=296,TH=170,GX=24,GY=20,X0=72,Y0=650,SD=16;
  tiles.forEach(([n,v],i)=>{
    const x=X0+(i%3)*(TW+GX), y=Y0+Math.floor(i/3)*(TH+GY), k=Math.abs(v)/1.96;
    g.fillStyle=C.i1;g.fillRect(x,y,TW-SD,TH);
    g.save();g.globalAlpha=.22+.78*k;g.fillStyle=C.mul;g.fillRect(x,y,TW-SD,TH);g.restore();
    const side=[[x+TW-SD,y],[x+TW,y-6],[x+TW,y+TH],[x+TW-SD,y+TH]];poly(g,side,C.i2);hatch(g,side,C.cream,5,.6);
    poly(g,[[x,y],[x+6,y-6],[x+TW,y-6],[x+TW-SD,y]],C.fog);
    g.strokeStyle=C.cream;g.lineWidth=2;g.globalAlpha=.55;g.strokeRect(x,y,TW-SD,TH);g.globalAlpha=1;
    g.fillStyle=C.cream;g.textBaseline='alphabetic';g.font="700 28px 'Satoshi'";g.fillText(n,x+20,y+44);
    g.font="700 44px 'Bricolage Grotesque'";g.fillText('−'+Math.abs(v).toFixed(2)+'%',x+20,y+TH-28);
  });
  grain('c4',10);
}

""" + s[b:]
rep('<div class="t b" style="left:72px;top:1060px;width:936px;color:#F4EEF8">', '<div class="t b" style="left:72px;top:1048px;width:936px;color:#F4EEF8">')

# ---- slide 8: one dashed step and an empty road, no staircase ----
a = s.index("function d8(){")
b = s.index("function show(n)")
s = s[:a] + """function d8(){
  const g=ctx('c8');vgrad(g,0,1350,C.i2,C.i1);
  hatch(g,[[0,0],[1080,0],[1080,1350],[0,1350]],C.cream,12,.04);
  // the road: a flat ground line, a dashed centre line, one skid mark that ends at the dashed step
  g.fillStyle=C.ink;g.fillRect(0,1110,1080,240);hatch(g,[[0,1110],[1080,1110],[1080,1350],[0,1350]],C.cream,9,.08);
  g.fillStyle=C.fog;g.fillRect(0,1106,1080,6);
  g.save();g.strokeStyle=C.cream;g.lineWidth=4;g.setLineDash([36,28]);g.globalAlpha=.55;g.beginPath();g.moveTo(0,1230);g.lineTo(1080,1230);g.stroke();g.restore();
  g.save();g.globalAlpha=.6;g.fillStyle=C.i1;g.beginPath();g.moveTo(120,1092);g.lineTo(560,1086);g.lineTo(560,1100);g.lineTo(120,1104);g.closePath();g.fill();g.restore();
  // one dashed outline step, height unknown (4 December)
  const x=640,y=860,BW=300,DX=30,DY=-20,B=1110;
  g.save();g.strokeStyle=C.fog;g.lineWidth=4;g.setLineDash([14,10]);g.globalAlpha=.85;
  g.beginPath();g.moveTo(x,B);g.lineTo(x,y);g.lineTo(x+DX,y+DY);g.lineTo(x+BW+DX,y+DY);g.lineTo(x+BW+DX,B-8);g.stroke();
  g.beginPath();g.moveTo(x,y);g.lineTo(x+BW,y);g.lineTo(x+BW,B);g.stroke();g.restore();
  hatch(g,[[x,y],[x+BW,y],[x+BW,B],[x,B]],C.cream,14,.1);
  g.fillStyle=C.cream;g.font="700 28px 'Satoshi'";g.fillText('RBI · 4 Dec',x+20,y+46);
  g.font="700 64px 'Bricolage Grotesque'";g.fillText('?',x+20,y+130);
  grain('c8',10);
}
""" + s[b:]
H.write_text(s)

# ---- colour plan: slide 3 follow ink ----
c = D / "color.json"
j = json.loads(c.read_text())
j["slides"]["3"]["follow"] = {"accent": "#1B1740"}
c.write_text(json.dumps(j, indent=1, ensure_ascii=False))

# ---- carousel.json builder ----
w = D / "tools/write_json.py"
t = w.read_text()


def r2(a, b):
    global t
    assert a in t, a[:70]
    t = t.replace(a, b)


i = t.index('copy=["Why it fell"')
k = t.index('cite="notes.md rows 5', i)
t = t[:i] + ('copy=["Why it fell", "Analysts saw profit booking.",\n'
             '               "Analysts read it as profit booking, selling to bank gains, after November\'s rise: the Sensex gained 14.18% of its value, the Nifty 13.43%. The RBI decides on 4 December.",\n'
             '               "Follow The Rupee Magazine for the moves behind the month."],\n         ') + t[k:]
r2('cite="notes.md rows 5 (Sensex +14.18%, Nifty +13.43% in November), 8 (RBI 4 Dec), 9 (Fed 9 Dec)"', 'cite="notes.md rows 5 (Sensex +14.18%, Nifty +13.43% in November), 8 (RBI 4 Dec)"')
r2('followCarrier="a ticket stub with notched ends outlined in teal, holding the follow line"', 'followCarrier="a light ticket stub with notched ends, ink type, holding the follow line"')
i = t.index('copy=["Tata group"')
k = t.index('cite="notes.md row 11', i)
t = t[:i] + ('copy=["Tata group", "Tata stocks pop on a listing push.", "+9.30%",\n'
             '               "Tata Sons, the group\'s holding company, is moving towards listing.",\n'
             '               "That lifted Tata Investment Corporation, which holds group shares, and Tata Chemicals."],\n         ') + t[k:]
r2('cite="notes.md row 11 (Tata Investment +9.30% ₹649.65, Tata Chemicals +3.95% ₹696.85; about $834 million added across Tata group stocks)"',
   'cite="notes.md row 11 (Tata Investment +9.30% ₹649.65, Tata Chemicals +3.95% ₹696.85; Tata Sons listing push)"')
r2('art="a split-flap departure board of six sector rows, each with a mulberry bar sized to its fall"', 'art="a heat-grid of six hatched-edged sector tiles, each shaded mulberry by the size of its fall"')
r2('look="split-flap-sector-board"', 'look="sector-heat-tiles"')
r2('"Bank −0.96%", "Metal −0.63%", "IT −0.45%", "Pharma −0.37%", "Energy −0.16%", "FMCG −0.01%"', '"Bank −0.96%", "Metal −0.63%", "IT −0.45%", "Pharma −0.37%", "Energy −0.16%", "FMCG −0.01%"')
r2('layout="stack-top-left", medium="chart", motif="board"', 'layout="stack-top-left", medium="chart", motif="grid"')
r2('"art": "a staircase of lit mulberry bars climbing to a dashed last step on an indigo ground"', '"art": "an empty hatched road with one skid mark running to a single dashed outline step, the RBI day, height unknown"')
r2('"look": "bar-staircase-follow"', '"look": "empty-road-dashed-step"')
r2('"motif": "type", "source": "follow:own"', '"motif": "route", "source": "follow:own"')
r2(", and the Fed meets on 9 December", "")
r2("Holders cashed in after November added", "Analysts read it as profit booking after November added")
w.write_text(t)

n = D / "notes.md"
x = n.read_text()
x = x.replace("REHOOK 2: About $834 million was added across the group's stocks", "REHOOK 2: That lifted Tata Investment Corporation, which holds group shares, and Tata Chemicals")
x = x.replace("BODY 1 — insight: holders cashed in before a rate-decision week.", "BODY 1 — insight: analysts read the fall as profit booking before a rate-decision week.")
n.write_text(x)
