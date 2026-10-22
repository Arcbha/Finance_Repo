// @shot {"props": ["series", "labels", "span"], "anchors": ["in", "hinge", "a", "aEnd", "b", "bEnd"]}
// Scissors — price verdict as a slope chart that opens like a pair of blades. Both series rebased to 100 at one hinge
// (the window's first close); blade A (series[0]) swings up while its % counts, blade B (series[1]) swings down while
// its % counts, then the gap between them shades. Two points per blade: first and last close, nothing interpolated.
'use strict';
E.shot('Scissors', ctx => {
  const { props: p, at, cam } = ctx;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const [A, B] = p.series, [la, lb] = p.labels, [d0, d1] = p.span;
  const HX = 170, HY = 900, RX = 760, K = 13;                // hinge, right axis, px per index point
  const ya = HY - A.pct * K, yb = HY - B.pct * K;
  let card, cv, g, tl, t0, t1, ra, rb, na, nb;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 500, 840, 1.08]],
    events: [T, at.hinge, at.a, at.aEnd, at.b, at.bEnd],
    build() {
      card = E.el(`<div class="abs surf" style="left:90px;top:400px;width:800px;height:820px"></div>`);
      cv = E.el(`<canvas width="1080" height="1920" class="abs" style="left:0;top:0"></canvas>`);
      g = cv.getContext('2d');
      const micro = 'font-size:24px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--sub);white-space:nowrap';
      tl = E.el(`<div class="abs" style="left:150px;top:450px;${micro}">Rebased to 100</div>`);
      t0 = E.el(`<div class="abs" style="left:${HX - 50}px;top:1160px;${micro}">${E.esc(d0)}</div>`);
      t1 = E.el(`<div class="abs" style="left:${RX - 60}px;top:1160px;${micro}">${E.esc(d1)}</div>`);
      const big = 'font-size:96px;font-weight:500;letter-spacing:-.04em;white-space:nowrap';
      na = E.el(`<div class="abs" style="left:${RX - 290}px;top:${ya - 150}px;font-size:30px;font-weight:600;color:var(--ink);white-space:nowrap">${E.esc(la)}</div>`);
      ra = E.el(`<div class="abs d" style="left:${RX - 296}px;top:${ya - 116}px;${big};color:var(--${E.tone(A)})">${E.esc(E.figAny(A))}</div>`);
      nb = E.el(`<div class="abs" style="left:${RX - 290}px;top:${yb + 26}px;font-size:30px;font-weight:600;color:var(--ink);white-space:nowrap">${E.esc(lb)}</div>`);
      rb = E.el(`<div class="abs d" style="left:${RX - 296}px;top:${yb + 60}px;${big};color:var(--${E.tone(B)})">${E.esc(E.figAny(B))}</div>`);
      cam.append(card, cv, tl, t0, t1, na, ra, nb, rb);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.4)), out = ctx.next ? E.P(t, N, N + 0.4) : 0;
      E.css(ctx.layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 16}px)` });
      const cd = E.eOut(E.P(t, T + 0.1, T + 0.45));
      E.css(card, { opacity: cd, transform: `scale(${E.lerp(1.04, 1, cd)})` });
      E.blurIn(tl, t, T + 0.25); E.blurIn(t0, t, at.hinge - 0.1); E.blurIn(t1, t, at.hinge + 0.1);
      const ink = E.T.inkRGB, acc = E.T.accentRGB;
      g.clearRect(0, 0, 1080, 1920);
      // baseline at 100 + right axis
      const base = E.eOut(E.P(t, at.hinge - 0.15, at.hinge + 0.5));
      g.strokeStyle = `rgba(${ink},.14)`; g.lineWidth = 2; g.setLineDash([6, 10]);
      g.beginPath(); g.moveTo(HX, HY); g.lineTo(E.lerp(HX, RX, base), HY); g.stroke(); g.setLineDash([]);
      g.beginPath(); g.moveTo(RX, 520); g.lineTo(RX, E.lerp(520, 1100, base)); g.stroke();
      // blades: each swings out from the hinge while its % counts (count lands at the end of the spoken figure)
      const ka = E.eIO(E.P(t, at.a, at.aEnd)), kb = E.eIO(E.P(t, at.b, at.bEnd));
      const gap = E.eOut(E.P(t, at.bEnd, at.bEnd + 0.6));
      if (gap > 0) {
        g.fillStyle = `rgba(${acc},${0.1 * gap})`;
        g.beginPath(); g.moveTo(HX, HY); g.lineTo(RX, ya); g.lineTo(RX, yb); g.closePath(); g.fill();
      }
      const blade = (k, y, col) => { if (k <= 0) return; g.strokeStyle = col; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(HX, HY); g.lineTo(E.lerp(HX, RX, k), E.lerp(HY, y, k)); g.stroke(); g.beginPath(); g.arc(E.lerp(HX, RX, k), E.lerp(HY, y, k), 11, 0, Math.PI * 2); g.fillStyle = col; g.fill() };
      blade(ka, ya, E.T[E.tone(A)] || E.T.ink); blade(kb, yb, E.T[E.tone(B)] || E.T.ink);
      // hinge pin
      const hp = E.eBack(E.P(t, at.hinge - 0.05, at.hinge + 0.3));
      g.fillStyle = E.T.ink; g.beginPath(); g.arc(HX, HY, 14 * hp, 0, Math.PI * 2); g.fill();
      g.fillStyle = E.T.surf0; g.beginPath(); g.arc(HX, HY, 6 * hp, 0, Math.PI * 2); g.fill();
      E.blurIn(na, t, at.a); E.blurIn(ra, t, at.a + 0.05); ra.textContent = E.figAny(A, ka);
      E.blurIn(nb, t, at.b); E.blurIn(rb, t, at.b + 0.05); rb.textContent = E.figAny(B, kb);
    },
  };
});
