from pathlib import Path
p = Path(__file__).resolve().parents[1] / "build/slides.html"
s = p.read_text()
a = s.index('    <div class="li" style="margin-left:56px"><b>Mon 30')
b = s.index('    <div class="body gap40"')
new = '''    <div class="rail">
      <div class="li"><b>Mon 30 Nov</b><span>Q2 GDP, nowcast 7.35%</span></div>
      <div class="li"><b>Fri 4 Dec</b><span>RBI decision<br><i>economists see +25 bps</i></span></div>
      <div class="li"><b>Mon 14 Dec</b><span>November CPI</span></div>
    </div>
'''
s = s[:a] + new + s[b:]
s = s.replace("  .li b{", "  .rail{margin:0 0 0 24px;padding-left:48px;border-left:4px solid var(--sage);display:flex;flex-direction:column}\n  .li{position:relative}.li::before{content:'';position:absolute;left:-64px;top:14px;width:18px;height:18px;border-radius:50%;background:var(--acc)}\n  .li i{font:600 28px/1.2 'Satoshi',sans-serif;color:var(--soft);font-style:normal;display:block;margin-top:6px}\n  .li b{", 1)
s = s.replace("s.style.setProperty('--plate', C.plate); };", "s.style.setProperty('--plate', C.plate); s.style.setProperty('--sage', c.gain); };")
s = s.replace('<div class="body gap40" style="font-weight:700">Inflation', '<div class="body" style="font-weight:700;margin-top:48px">Inflation')
# drop the old svg rail
i = s.index("// ---- slide 7: calendar rail")
j = s.index("// ---- slide 8")
s = s[:i] + "// ---- slide 7: calendar rail is CSS (.rail)\ngrain(document.getElementById('a7'));\n\n" + s[j:]
p.write_text(s)
