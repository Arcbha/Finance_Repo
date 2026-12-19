// @shot {"props": ["title", "dates", "series", "labels", "verdict"], "anchors": ["in", "dates", "bar1", "bar1End", "bar2", "bar2End", "verdict"]}
// MoveSplit — the price verdict, in the reel's lot tiles. The stock's bar stacks to its % (prices:SYM), the benchmark's
// stacks beside it, then the benchmark's height is carried across the stock's bar as a dashed line: below it the
// tiles cool to grey ("market move"), above it they stay lit ("stock move"). Heights to scale from prices.json.
'use strict';
E.shot('MoveSplit', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const [s1, s2] = p.series, BASE = 1150, PITCH = 30, TILE = 25, COLS = 6, X1 = 120, X2 = 380, MAXH = 600;
  const pc1 = Math.abs(s1.pct), pc2 = Math.abs(s2.pct), top = Math.max(pc1, pc2);
  const R1 = Math.round(MAXH / PITCH * pc1 / top), R2 = Math.round(MAXH / PITCH * pc2 / top);
  const y1 = BASE - R1 * PITCH, y2 = BASE - R2 * PITCH;
  const hash = i => { const x = Math.sin(i * 33.7 + 2.9) * 43758.5453; return x - Math.floor(x); };
  let cv, g, ttl, dts, f1, f2, n1, n2, v1, v2, b1, b2;
  const lbl = (x, y, w, txt, css) => E.el(`<div class="abs" style="left:${x}px;top:${y}px;width:${w}px;white-space:nowrap;${css}">${E.esc(txt)}</div>`);
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.06]],
    fast: [[T, T + 0.3]],
    events: [T, at.dates, at.bar1, at.bar1End, at.bar2, at.bar2End, at.verdict, at.verdict + 0.3],
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0"></canvas>`); cam.append(cv); g = cv.getContext('2d');
      ttl = lbl(X1, 300, 760, p.title, 'color:var(--accentText);font-weight:600;font-size:24px;letter-spacing:.12em;text-transform:uppercase');
      dts = lbl(X1, 338, 760, p.dates, 'color:var(--ink);font-weight:500;font-size:44px;letter-spacing:-.02em');
      const W = COLS * PITCH;
      f1 = lbl(X1, y1 - 84, 300, '', 'color:var(--gain);font-weight:500;font-size:60px;letter-spacing:-.035em');
      f2 = lbl(X2, y2 - 84, 300, '', 'color:var(--sub);font-weight:500;font-size:60px;letter-spacing:-.035em');
      n1 = lbl(X1, BASE + 20, W + 40, p.labels[0], 'color:var(--ink);font-weight:600;font-size:32px');
      n2 = lbl(X2, BASE + 20, W + 40, p.labels[1], 'color:var(--sub);font-weight:500;font-size:32px');
      v1 = lbl(660, (y1 + y2) / 2 - 22, 230, p.verdict[0], 'color:var(--accentText);font-weight:600;font-size:34px');
      v2 = lbl(660, (y2 + BASE) / 2 - 22, 230, p.verdict[1], 'color:var(--sub);font-weight:500;font-size:34px');
      b1 = E.el(`<div class="abs" style="left:636px;top:${y1}px;width:3px;height:${y2 - y1 - 8}px;background:var(--accent)"></div>`);
      b2 = E.el(`<div class="abs" style="left:636px;top:${y2 + 8}px;width:3px;height:${BASE - y2 - 8}px;background:var(--sub)"></div>`);
      cam.append(ttl, dts, f1, f2, n1, n2, v1, v2, b1, b2);
    },
    render(t) {
      g.clearRect(0, 0, 1080, 1920);
      const acc = E.rgb('accentRGB'), ink = E.rgb('inkRGB');
      const vd = E.eOut(E.P(t, at.verdict, at.verdict + 0.4));
      g.globalAlpha = 0.22; g.fillStyle = E.T.ink; g.fillRect(X1 - 20, BASE + 4, 560, 2);
      const stack = (x0, rows, a0, a1, col, isStock, seed) => {
        for (let r = 0; r < rows; r++) for (let c = 0; c < COLS; c++) {
          const j = r * COLS + c, t0 = a0 + (a1 - 0.18 - a0) * r / Math.max(1, rows - 1) + hash(j + seed) * 0.04, a = E.P(t, t0, t0 + 0.18);
          if (a <= 0) continue;
          const fall = (1 - a) * (1 - a) * 70, cool = isStock && r < R2 ? vd : 0;
          g.globalAlpha = a * (isStock ? 1 - 0.72 * cool : 0.34);
          g.fillStyle = `rgb(${isStock && cool < 0.5 ? acc : ink})`;
          if (isStock && cool > 0) { g.globalAlpha = a * (1 - cool); g.fillStyle = `rgb(${acc})`;
            g.beginPath(); g.roundRect(x0 + c * PITCH, BASE - (r + 1) * PITCH + (PITCH - TILE) - fall, TILE, TILE, 5); g.fill();
            g.globalAlpha = a * cool * 0.34; g.fillStyle = `rgb(${ink})`; }
          g.beginPath(); g.roundRect(x0 + c * PITCH, BASE - (r + 1) * PITCH + (PITCH - TILE) - fall, TILE, TILE, 5); g.fill();
        }
      };
      stack(X1, R1, at.bar1, at.bar1End, acc, true, 0);
      stack(X2, R2, at.bar2, at.bar2End, ink, false, 300);
      if (vd > 0) { // the benchmark's height carried across the stock's bar
        g.save(); g.globalAlpha = 1; g.setLineDash([12, 9]); g.lineWidth = 3; g.strokeStyle = `rgba(${ink},.55)`;
        g.beginPath(); g.moveTo(X1 - 16, y2 - 3); g.lineTo(X1 - 16 + (650 - X1) * vd, y2 - 3); g.stroke();
        g.strokeStyle = `rgba(${acc},.7)`; g.beginPath(); g.moveTo(X1 - 16, y1 - 3); g.lineTo(X1 - 16 + (650 - X1) * vd, y1 - 3); g.stroke(); g.restore();
      }
      g.globalAlpha = 1;
      E.blurIn(ttl, t, T, .3, 12); E.blurIn(dts, t, at.dates, .3, 12);
      E.blurIn(n1, t, at.bar1 - 0.1, .3, 10); E.blurIn(n2, t, at.bar2 - 0.1, .3, 10);
      E.blurIn(f1, t, at.bar1End - 0.25, .3, 10); f1.textContent = E.figAny(s1, E.eOut(E.P(t, at.bar1, at.bar1End)));
      E.blurIn(f2, t, at.bar2End - 0.25, .3, 10); f2.textContent = E.figAny(s2, E.eOut(E.P(t, at.bar2, at.bar2End)));
      E.blurIn(v1, t, at.verdict + 0.05, .3, 10); E.blurIn(v2, t, at.verdict + 0.12, .26, 10);
      E.css(b1, { transform: `scaleY(${vd})`, transformOrigin: 'top' }); E.css(b2, { transform: `scaleY(${E.eOut(E.P(t, at.verdict + 0.1, at.verdict + 0.4))})`, transformOrigin: 'top' });
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N, N + 0.42);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 14 + out * 16}px)` });
    },
  };
});
