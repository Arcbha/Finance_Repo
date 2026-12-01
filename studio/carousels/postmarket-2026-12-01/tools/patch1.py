from pathlib import Path
p = Path(__file__).resolve().parents[1] / "build/slides.html"
s = p.read_text()
a = s.index("  g.save();g.lineWidth=7;g.lineJoin='miter';")
b = s.index("  // square markers")
new = """  const trace=()=>{g.beginPath();CL.forEach((v,i)=>{const x=X[i],y=ys(v);i?g.lineTo(x,y):g.moveTo(x,y)})};
  g.save();g.lineWidth=8;g.lineJoin='miter';
  g.save();g.beginPath();g.rect(0,440,540,560);g.clip();trace();g.strokeStyle=C.teal;g.stroke();g.restore();
  g.save();g.beginPath();g.rect(540,440,540,560);g.clip();trace();g.strokeStyle=C.ink;g.stroke();g.restore();
  g.restore();
"""
s = s[:a] + new + s[b:]
s = s.replace("const X=[0,90,190,290,390,490,640].map((x,i)=>i<6?x+10:x)", "const X=[10,110,210,310,410,500,640]")
s = s.replace(".h{font:", ".h{text-wrap:balance;font:")
s = s.replace("left:470px;top:322px;width:260px", "left:470px;top:150px;width:260px")
s = s.replace("bar(-40,360,false);", "bar(-120,360,false);").replace("g.fillText('30 Nov',-20,410)", "g.fillText('30 Nov',20,410)")
s = s.replace("const s=.68, fx=560", "const s=.8, fx=590")
p.write_text(s)
