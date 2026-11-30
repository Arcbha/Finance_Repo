from pathlib import Path
T = Path(__file__).resolve().parent
H = T.parent / "build/slides.html"
s = H.read_text()


def between(s, a, b, new, incl_b=False):
    i = s.index(a)
    j = s.index(b, i)
    return s[:i] + new + s[j:]


# ---------- slide 3: no hang tags; the rates stamped as ink on the cloth, a flat label on the bag ----------
s = between(s, '    <g>\n      <path d="M470 292C400 330', '    </g>\n  </svg>\n  <div class="weave" style="opacity:.35"></div>\n  <div class="col" style="top:716px">',
            '''    <g transform="rotate(4 560 420)">
      <rect x="532" y="476" width="176" height="80" rx="4" fill="var(--blush)"/>
      <text x="544" y="504" font-family="Satoshi" font-weight="700" font-size="22" fill="var(--btn)">Made in India</text>
      <rect x="544" y="513" width="152" height="3" fill="var(--acc)"/>
      <text x="544" y="540" font-family="Satoshi" font-weight="600" font-size="16" fill="var(--btn)">Ship to: United States</text>
    </g>
''')
s = s.replace('<defs>\n      <linearGradient id="dye"', '<defs>\n      <filter id="ink" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2"/></filter>\n      <linearGradient id="dye"', 1)
s = s.replace('<g fill="var(--ink)"><text x="394" y="452"', '<g fill="var(--ink)" filter="url(#ink)"><text x="394" y="452"')
s = s.replace('<g fill="var(--acc)"><text x="394" y="534"', '<g fill="var(--acc)" filter="url(#ink)"><text x="394" y="534"')

# ---------- slide 5: a departure board ----------
CSS5 = '''  /* departure board */
  .bd{position:absolute;top:340px;width:456px;border-radius:16px;background:var(--plate);box-shadow:0 22px 44px var(--shadow);padding:18px 22px 14px;box-sizing:border-box}
  .bd .hd{font:700 44px/1 'Satoshi',sans-serif;color:var(--ink);padding-bottom:14px;margin-bottom:12px;border-bottom:3px solid var(--hl)}
  .bd .rw{display:flex;align-items:center;justify-content:space-between;height:104px;margin-bottom:8px;border-radius:10px;padding:0 10px 0 12px}
  .bd .rw .cn{font:600 28px/1 'Satoshi',sans-serif;color:var(--soft)}
  .bd .rw .fl{display:flex;gap:6px}
  .bd .rw .fl i{position:relative;display:block;width:60px;height:96px;border-radius:7px;background:var(--tint);font:700 96px/96px 'Instrument Sans','Satoshi',sans-serif;font-style:normal;font-stretch:78%;color:var(--ink);text-align:center;overflow:hidden}
  .bd .rw .fl i::after{content:'';position:absolute;left:0;right:0;top:47px;height:3px;background:var(--plate)}
  .bd .rw.lit{background:var(--hl)}
  .bd .rw.lit .cn{color:var(--ink);font-weight:700}
  .bd .rw.lit .fl i{background:var(--acc);color:var(--plate)}
'''
s = s.replace("  .rail{position:relative", CSS5 + "  .rail{position:relative", 1)
s = between(s, '<!-- ============ 5 · WILD', '<!-- ============ 6 · proof', '''<!-- ============ 5 · WILD · split-vertical · a departure board ============ -->
<div class="s dk" id="s5">
  <div class="weave" style="opacity:.5"></div>
  <div class="col">
    <div class="k">Proposed rates, 25 Nov</div>
    <div class="h">A deal puts India <em>first</em>.</div>
  </div>
  <div id="board"></div>
  <div class="abs open" style="left:72px;top:1052px;width:936px">Which Indian companies feel it?</div>
</div>

''')
s = s.replace("  const q=document.getElementById('queue');", "  const bd=document.getElementById('board');", 1)
i = s.index("  const rows=[")
j = s.index("  const cards=[")
board = '''  const sets=[{x:72,t:'No deal',r:[['Bangladesh','18%'],['Cambodia','18%'],['China','20%'],['India','25%',1],['Vietnam','35%']]},
              {x:552,t:'With a deal',r:[['India','17%',1],['Bangladesh','18%'],['Cambodia','18%'],['China','20%'],['Vietnam','35%']]}];
  sets.forEach(b=>{
    let h=`<div class="bd" data-t="object" style="left:${b.x}px"><div class="hd">${b.t}</div>`;
    b.r.forEach(r=>{h+=`<div class="rw${r[2]?' lit':''}"><span class="cn">${r[0]}</span><span class="fl">${[...r[1]].map(c=>`<i>${c}</i>`).join('')}</span></div>`;});
    bd.insertAdjacentHTML('beforeend',h+'</div>');
  });
'''
s = s[:i] + board + s[j:]

# ---------- slide 7: split screen, the dates are stops on the dividing edge ----------
CSS7 = '''  /* split screen */
  .sp{position:absolute;left:72px;width:936px;box-sizing:border-box;padding:22px 30px}
  .sp .t{font:700 96px/1 'Instrument Sans','Satoshi',sans-serif;font-stretch:84%}
  .sp .u{font:600 28px/1.2 'Satoshi',sans-serif;margin-top:10px}
  .stops{position:absolute;left:72px;top:600px;width:936px;height:150px}
  .stops .ln{position:absolute;left:0;right:0;top:20px;height:6px;background:var(--ink)}
  .stops .st{position:absolute;top:0;width:200px}
  .stops .st i{display:block;width:46px;height:46px;border-radius:50%;background:var(--acc);border:6px solid var(--ink);box-sizing:border-box}
  .stops .st b{display:block;font:800 44px/1 'Satoshi',sans-serif;color:var(--ink);margin-top:14px}
  .stops .st span{display:block;font:600 28px/1.2 'Satoshi',sans-serif;color:var(--soft);margin-top:4px}
'''
s = s.replace("  .rail{position:relative", CSS7 + "  .rail{position:relative", 1)
s = between(s, '<!-- ============ 7 · closing', '<!-- ============ 8 · solo follow', '''<!-- ============ 7 · closing + CTA · split-horizontal · a split screen, the dates are stops on the edge ============ -->
<div class="s" id="s7" style="background:var(--g0)">
  <div class="abs" data-t="object" style="left:0;right:0;top:826px;height:524px;background:linear-gradient(180deg,var(--tint) 0%,var(--g1) 100%)"></div>
  <div class="weave" style="opacity:.4"></div>
  <div class="col">
    <div class="k">What decides it</div>
    <div class="h">Talks end 2 December.</div>
  </div>
  <div class="sp" style="top:360px"><div class="t" style="color:var(--acc)">Deal by 2 Dec</div><div class="u" style="color:var(--soft)">India pays 17% of the price.</div></div>
  <div class="stops" data-t="object" style="top:600px"><div class="ln"></div>
    <div class="st" style="left:0"><i></i><b>2 Dec</b><span>talks end</span></div>
    <div class="st" style="left:360px"><i></i><b>5 Jan</b><span>comments due</span></div>
    <div class="st" style="left:736px"><i></i><b>25 Jan</b><span>hearings begin</span></div>
  </div>
  <div class="sp" style="top:846px"><div class="t" style="color:var(--ink)">No deal</div><div class="u" style="color:var(--ink)">India pays 25% of the price.</div></div>
  <div class="abs lab" style="left:72px;top:1010px;width:760px;text-wrap:balance;font-size:28px;color:var(--ink)">Steel, aluminium, car parts, patented medicines and chips have their own US duties.</div>
  <div class="pill" style="position:absolute;left:72px;top:1080px;width:936px">Deal by 2 December: yes or no? Say it in the comments.</div>
</div>

''')

# ---------- slide 8: the same flat customs label ----------
s = between(s, '    <line x1="540" y1="100"', '  </svg>\n  <div class="col" style="top:700px;text-align:center">', '''    <g transform="rotate(-2 540 360)">
      <rect x="360" y="240" width="360" height="240" rx="6" fill="var(--paper)"/>
      <text x="392" y="304" font-family="Satoshi" font-weight="700" font-size="44" fill="var(--ink)">Made in India</text>
      <rect x="392" y="326" width="296" height="4" fill="var(--acc)"/>
      <text x="392" y="372" font-family="Satoshi" font-weight="600" font-size="28" fill="var(--soft)">Ship to: United States</text>
      <g fill="var(--ink)"><rect x="392" y="410" width="6" height="42"/><rect x="404" y="410" width="3" height="42"/><rect x="414" y="410" width="9" height="42"/><rect x="430" y="410" width="3" height="42"/><rect x="440" y="410" width="6" height="42"/><rect x="454" y="410" width="12" height="42"/><rect x="474" y="410" width="3" height="42"/><rect x="484" y="410" width="6" height="42"/><rect x="498" y="410" width="9" height="42"/><rect x="514" y="410" width="3" height="42"/><rect x="524" y="410" width="12" height="42"/><rect x="544" y="410" width="6" height="42"/><rect x="558" y="410" width="3" height="42"/><rect x="568" y="410" width="9" height="42"/><rect x="584" y="410" width="6" height="42"/><rect x="598" y="410" width="3" height="42"/><rect x="608" y="410" width="12" height="42"/></g>
    </g>
''')
H.write_text(s)
