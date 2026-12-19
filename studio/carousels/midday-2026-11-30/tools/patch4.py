from pathlib import Path
T = Path(__file__).resolve().parent
H = T.parent / "build/slides.html"
s = H.read_text()
a = s.index('  <div class="abs" data-t="object" data-bleed style="right:-330px')
b = s.index('  <div class="weave" style="opacity:.35"></div>\n  <div class="col">\n    <div class="k">25 November')
new = ('  <div class="abs" data-t="object" data-bleed style="left:712px;top:0;width:368px;height:1350px;background:var(--cnt);overflow:hidden">\n'
       '    <div class="abs" style="left:-70px;top:150px;font:700 1250px/0.8 \'Instrument Sans\',sans-serif;font-stretch:70%;color:var(--paper);white-space:nowrap;letter-spacing:0">1</div>\n'
       '  </div>\n')
s = s[:a] + new + s[b:]
# label goes at the panel's foot, on the teal
old = s[s.index('  <div class="abs lab" data-t="object" style="left:880px'):]
old = old[:old.index('</div>\n') + 7]
s = s.replace(old, '  <div class="abs lab" data-t="object" style="left:744px;top:1130px;width:300px;color:var(--paper);font-size:28px">One point apart: 17% and 18%</div>\n')
H.write_text(s)
