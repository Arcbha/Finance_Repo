// @shot {"props": ["label", "value", "subLead", "whole"], "anchors": ["in", "reveal", "value", "valueEnd", "sub"]}
// Sliver — the signature. The record-breaking tower (RecordTowers' Jio stack) collapses into one thin column while the
// rest of the company fills in around it, tile by tile, right to left: a 34 × 34 block in which the lit column is
// 1/34 = 2.9%. The biggest IPO ever is a sliver of Jio. The share counts in above the column and lands on its word.
// props: label (micro), value (figures:%), subLead (text), whole (figures:market cap)
'use strict';
E.shot('Sliver', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  // RecordTowers geometry (start state)
  const P0 = 38, T0 = 32, BASE = 1180, COLS0 = 6, XN = 540, NT = 120;
  // block geometry (end state)
  const G = 34, P1 = 20, T1 = 16, BX = 887 - G * P1 + (P1 - T1), BY = 520;
  const hash = i => { const x = Math.sin(i * 57.3 + 9.1) * 43758.5453; return x - Math.floor(x); };
  const from = j => ({ x: XN + (j % COLS0) * P0, y: BASE - (Math.floor(j / COLS0) + 1) * P0 + (P0 - T0) });
  const slot = r => ({ x: BX + (G - 1) * P1, y: BY + r * P1 });
  let cv, g, lab, fig, sub, lead;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.04], [N, 478, 860, 0.98]],
    fast: [[T, T + 0.5]],
    events: [T, at.reveal, at.value, at.valueEnd, at.sub],
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0"></canvas>`); cam.append(cv); g = cv.getContext('2d');
      lab = E.el(`<div class="abs" style="left:287px;width:600px;top:262px;text-align:right;color:var(--accentText);font-weight:600;font-size:24px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.label)}</div>`);
      fig = E.el(`<div class="abs d" style="left:187px;width:700px;top:300px;text-align:right;color:var(--ink);font-weight:450;font-size:190px;letter-spacing:-.045em;line-height:1"></div>`);
      sub = E.el(`<div class="abs" style="left:70px;width:817px;top:${BY + G * P1 + 26}px;text-align:right;color:var(--sub);font-weight:500;font-size:34px;letter-spacing:-.01em"></div>`);
      lead = E.el(`<div class="abs" style="left:${BX + (G - 1) * P1 + T1 / 2 - 1}px;top:500px;width:3px;height:0;background:var(--accent)"></div>`);
      cam.append(lab, fig, sub, lead);
    },
    render(t) {
      g.clearRect(0, 0, 1080, 1920);
      const acc = E.rgb('accentRGB'), ink = E.rgb('inkRGB');
      // the rest of Jio fills in, right to left
      for (let c = 0; c < G - 1; c++) for (let r = 0; r < G; r++) {
        const i = c * G + r, t0 = T + 0.3 + 1.0 * (1 - c / (G - 1)) * 0.9 + hash(i) * 0.18, a = E.eOut(E.P(t, t0, t0 + 0.28));
        if (a <= 0) continue; const s = T1 * (0.4 + 0.6 * a), o = (T1 - s) / 2;
        g.globalAlpha = a * 0.2; g.fillStyle = `rgb(${ink})`;
        g.beginPath(); g.roundRect(BX + c * P1 + o, BY + r * P1 + o, s, s, 4); g.fill();
      }
      // the tower collapses into the one lit column
      const pulse = E.P(t, at.valueEnd - 0.05, at.valueEnd + 0.15) * (1 - E.P(t, at.valueEnd + 0.15, at.valueEnd + 0.7));
      for (let j = 0; j < NT; j++) {
        const r = Math.floor(j * G / NT), a0 = from(j), a1 = slot(r);
        const t0 = T + 0.05 + hash(j + 7) * 0.25, k = E.eIO(E.P(t, t0, t0 + 0.75));
        const keep = (Math.floor((j + 1) * G / NT) !== r) || j === NT - 1;          // one tile per slot stays
        const s = E.lerp(T0, T1, k), x = E.lerp(a0.x, a1.x, k), y = E.lerp(a0.y, a1.y, k);
        g.globalAlpha = keep ? 1 : 1 - E.P(t, t0 + 0.4, t0 + 0.75);
        if (g.globalAlpha <= 0) continue;
        g.fillStyle = `rgb(${acc})`; g.beginPath(); g.roundRect(x, y, s, s, E.lerp(6, 4, k)); g.fill();
      }
      const bk = E.eOut(E.P(t, at.valueEnd, at.valueEnd + 0.4));
      if (bk > 0) { // a bracket hugging the sliver, full height
        const bx = BX + (G - 1) * P1 + T1 + 10; g.globalAlpha = bk; g.strokeStyle = `rgb(${acc})`; g.lineWidth = 3;
        g.beginPath(); g.moveTo(bx, BY + 2); g.lineTo(bx + 10, BY + 2); g.lineTo(bx + 10, BY + 2 + (G * P1 - 8) * bk); g.lineTo(bx, BY + 2 + (G * P1 - 8) * bk); g.stroke();
      }
      if (pulse > 0) { // glow on the landing
        g.globalAlpha = 0.35 * pulse; g.fillStyle = `rgb(${acc})`;
        g.beginPath(); g.roundRect(BX + (G - 1) * P1 - 8, BY - 8, T1 + 16, G * P1 + 12, 10); g.fill();
      }
      g.globalAlpha = 1;
      E.blurIn(lab, t, at.value - 0.3, .3, 12); E.blurIn(fig, t, at.value - 0.05, .3, 20);
      fig.textContent = E.figAny(p.value, E.eOut(E.P(t, at.value, at.valueEnd)));
      E.css(lead, { height: `${E.eOut(E.P(t, at.valueEnd, at.valueEnd + 0.3)) * 26}px`, top: '496px' });
      sub.textContent = `${p.subLead} ${E.figAny(p.whole, 1)}`;
      E.blurIn(sub, t, at.sub, .32, 12);
      const out = E.P(t, N, N + 0.42);
      E.css(layer, { opacity: 1 - out, filter: `blur(${out * 16}px)` });
    },
  };
});
