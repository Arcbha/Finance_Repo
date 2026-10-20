// @shot {"props": ["value", "growth"], "optional": ["title", "sub", "ghost"], "anchors": ["in", "value", "valueEnd", "grow", "growEnd"]}
// StarlinkTrain — growth as a satellite train. Revenue is the one hero (counts on its spoken figure). Below it a Starlink
// train runs along an orbital arc: last year's run sits as hollow ghost dots; this year's train draws in to the same
// length, then on the spoken growth stretches (1 + growth/100)× longer, and "+66% YoY" rides as a small tag at its head.
// value = figures:STARLINK_REV, growth = figures:STARLINK_GROWTH (unit %).
'use strict';
E.shot('StarlinkTrain', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const ratio = 1 + p.growth.value / 100, U1 = 1, U0 = U1 / ratio;            // ghost run : this year's run = 1 : ratio
  const pt = u => [E.lerp(110, 850, u), 1060 - 190 * Math.sin(Math.PI * (0.12 + u * 0.76))];
  const GAP = 0.03;
  let ttl, fig, sub, cv, g, tag, gl;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.05]],
    fast: [[T, T + 0.35], [N, N + 0.4]],
    events: [T, at.value, at.valueEnd, at.grow, at.growEnd],
    build() {
      ttl = E.el(`<div class="abs lbl" style="left:70px;top:330px">${E.esc(p.title || 'Starlink · Q2 2026')}</div>`);
      fig = E.el(`<div class="abs d" style="left:60px;top:380px;font-weight:300;font-size:210px;white-space:nowrap;color:var(--ink)"></div>`);
      sub = E.el(`<div class="abs" style="left:70px;top:600px;font-weight:450;font-size:34px;color:var(--sub)">${E.esc(p.sub || 'Connectivity revenue')}</div>`);
      cv = E.el(`<canvas width="1080" height="1920" class="abs" style="left:0;top:0"></canvas>`); g = cv.getContext('2d');
      gl = E.el(`<div class="abs" style="font-weight:600;font-size:24px;letter-spacing:.1em;color:var(--sub);white-space:nowrap">${E.esc(p.ghost || 'Q2 2025 RUN')}</div>`);
      tag = E.el(`<div class="abs" style="padding:6px 14px;border-radius:999px;background:var(--gain);color:var(--onAccent);font-weight:650;font-size:30px;white-space:nowrap">+${E.figText(p.growth)} YoY</div>`);
      cam.append(cv, ttl, fig, sub, gl, tag);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 18}px)` });
      E.blurIn(ttl, t, T, .3, 10); E.blurIn(fig, t, at.value - 0.1, .3, 24); E.blurIn(sub, t, at.valueEnd + 0.05, .3, 10);
      fig.textContent = E.figText(p.value, E.eOut(E.P(t, at.value + 0.05, at.valueEnd)));
      // train length: draws to last year's run with the revenue, then stretches on the growth
      const len = U0 * E.eOut(E.P(t, T + 0.2, at.valueEnd)) + (U1 - U0) * E.eIO(E.P(t, at.grow, at.growEnd));
      const ink = E.T.inkRGB, acc = E.T.accentRGB, drift = (t * 0.012) % GAP;
      g.clearRect(0, 0, 1080, 1920);
      // the orbit arc
      g.strokeStyle = `rgba(${ink},.10)`; g.lineWidth = 2; g.setLineDash([6, 10]); g.beginPath();
      for (let u = -0.05; u <= 1.05; u += 0.01) { const [x, y] = pt(u); u < -0.04 ? g.moveTo(x, y) : g.lineTo(x, y) } g.stroke(); g.setLineDash([]);
      // ghost run (hollow)
      const ga = E.eOut(E.P(t, T + 0.15, T + 0.6));
      for (let u = 0; u <= U0 + 1e-6; u += GAP) { const [x, y] = pt(u); g.strokeStyle = `rgba(${ink},${0.35 * ga})`; g.lineWidth = 2.5; g.beginPath(); g.arc(x, y + 46, 7, 0, 6.2832); g.stroke() }
      // this year's train (filled, drifting forward, glowing head)
      for (let u = drift; u <= len; u += GAP) {
        const [x, y] = pt(u), head = len - u < GAP;
        g.fillStyle = `rgba(${acc},${0.55 + 0.45 * (u / Math.max(len, 1e-3))})`; g.beginPath(); g.arc(x, y, head ? 11 : 8, 0, 6.2832); g.fill();
      }
      if (len > 0.01) { const [hx, hy] = pt(len); g.save(); g.shadowColor = `rgba(${acc},.9)`; g.shadowBlur = 30; g.fillStyle = '#fff'; g.beginPath(); g.arc(hx, hy, 6, 0, 6.2832); g.fill(); g.restore() }
      const [gx, gy] = pt(U0); E.css(gl, { left: (gx - 70) + 'px', top: (gy + 72) + 'px' }); E.blurIn(gl, t, T + 0.5, .3, 8);
      const [hx, hy] = pt(Math.max(len, 0.02));
      E.css(tag, { left: Math.min(hx - 150, 887 - 210) + 'px', top: (hy + 34) + 'px' }); E.blurIn(tag, t, at.growEnd - 0.05, .3, 10);
    },
  };
});
