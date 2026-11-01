// @shot {"props": ["words", "ratio", "fxBuy", "fxSell"], "anchors": ["in", "words", "outline", "full"]}
// Blue ground, a white statement at the top, things pile at the bottom (reference 37–40 s, envelopes): here ₹ coin
// stacks rise in 15 Hz steps under a dotted line at the old rate and stop short of it (heights in the exact 90 : 95).
'use strict';
E.shot('SolRain', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, times = E.arr(at.words);
  const HM = 290, HF = HM * p.ratio.value, NS = 7, SW = 92, G0 = 230;
  let st, stacks = [], drops = [], line, l95, l90;
  const g0 = times[1] ?? T + 0.2, g1 = at.full;
  return {
    win: [T, N],
    events: [T, ...times, at.outline],
    build() {
      const scr = S.screen(cam, 'linear-gradient(165deg,#64b4f7 0%,#3a90ec 45%,#2a76dc 100%)');
      st = S.statement(scr, p.words, times, { size: 38, y: 76 });
      const span = (S.W - G0 - 40 - SW) / (NS - 1);
      for (let i = 0; i < NS; i++) {
        const s = S.stack(SW); css(s, { left: (G0 + i * span) + 'px', top: 'auto', bottom: '0px' }); scr.append(s); stacks.push(s);
        const c = S.coin(SW * 0.72); css(c, { left: (G0 + i * span + SW * 0.14) + 'px', top: '-200px' }); scr.append(c); drops.push(c);
      }
      line = E.el(`<div data-asset="rate-line" class="abs" style="left:24px;right:24px;top:${S.H - HM}px;height:0;border-top:3px dashed rgba(255,255,255,.85);transform-origin:0 50%"></div>`); scr.append(line);
      l95 = E.el(`<div class="abs" style="left:30px;top:${S.H - HM - 38}px;font-weight:600;font-size:22px;color:#fff">${S.inr(p.fxBuy.value)} a dollar</div>`); scr.append(l95);
      l90 = E.el(`<div class="abs" style="left:30px;top:${S.H - HF + 8}px;font-weight:600;font-size:22px;color:${S.YEL}">${S.inr(p.fxSell.value)} a dollar</div>`); scr.append(l90);
    },
    render(t) {
      E.frame.sub = 'off';
      st.render(t);
      const tq = S.q(t);
      stacks.forEach((s, i) => {
        const a = g0 + i * 0.067, u = P(tq, a, g1), h = HF * E.eOut(u);
        s.style.height = h + 'px';
        const ph = ((tq - a) * 15) % 4, falling = tq >= a && tq < g1;     // a coin drops onto each stack every 4 grid frames
        css(drops[i], { display: falling ? 'flex' : 'none', top: (S.H - h - SW * 0.72 - 120 + ph * 30) + 'px', transform: `rotate(${(S.hash(i) - .5) * 40}deg) scaleY(.55)` });
      });
      line.style.transform = `scaleX(${E.eOut(P(t, at.outline, at.outline + 0.3))})`;
      l95.style.opacity = t >= at.outline + 0.2 ? 1 : 0;
      l90.style.opacity = t >= g1 ? 1 : 0;
    },
  };
});
