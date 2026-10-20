// @shot {"props": ["path", "peak", "drop", "last", "pad", "trough"], "optional": ["subject"], "anchors": ["in", "value", "valueEnd", "apogee"]}
// Trajectory — the share price flown as a launch: a lime flight path climbs from the first close to the APOGEE
// (post-IPO intraday high), falls through the IPO "pad" line to the August trough, and climbs back to today.
// The altitude readout counts in dollars from frame 0; on the spoken figure it gives way to the drawdown, which
// enters oversize (bleeding off the frame) and settles. Waypoints are data (prices:/figures:), the curve between
// them is a monotone spline — a flight path, not a daily chart.
'use strict';
E.shot('Trajectory', ctx => {
  const { props: p, at, cam } = ctx;
  const N = ctx.next ? ctx.next.at.in : at.valueEnd + 3;
  const day = s => (Date.parse(s) - Date.parse(p.path.firstDate)) / 864e5;
  // waypoints [day, price]: first close → apogee (intraday high, 16 Jun) → trough (5 Aug close) → last close
  const W = [[0, p.path.first], [4, p.peak.value], [day(p.trough.lastDate), p.trough.last], [day(p.path.lastDate), p.path.last]];
  const D1 = W[3][0], PMIN = 95, PMAX = 240;
  const X0 = 120, X1 = 860, Y0 = 1130, Y1 = 640;                 // chart box (world px)
  const X = d => X0 + (X1 - X0) * d / D1, Y = v => Y0 - (Y0 - Y1) * (v - PMIN) / (PMAX - PMIN);
  // monotone cubic (Fritsch–Carlson) through the waypoints, sampled densely
  const n = W.length, dx = [], m = [], sl = [];
  for (let i = 0; i < n - 1; i++) { dx[i] = W[i + 1][0] - W[i][0]; sl[i] = (W[i + 1][1] - W[i][1]) / dx[i]; }
  m[0] = sl[0]; m[n - 1] = sl[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = sl[i - 1] * sl[i] <= 0 ? 0 : 3 * (dx[i - 1] + dx[i]) / ((2 * dx[i] + dx[i - 1]) / sl[i - 1] + (dx[i] + 2 * dx[i - 1]) / sl[i]);
  const pts = [];
  for (let i = 0; i < n - 1; i++) {
    const S = 60;
    for (let j = 0; j < S; j++) {
      const u = j / S, h = dx[i], u2 = u * u, u3 = u2 * u;
      const v = (2 * u3 - 3 * u2 + 1) * W[i][1] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * W[i + 1][1] + (u3 - u2) * h * m[i + 1];
      pts.push([W[i][0] + u * h, v]);
    }
  }
  pts.push(W[n - 1]);
  // arc length (screen) so the head travels at an even, launch-like pace
  const L = [0];
  for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(X(pts[i][0]) - X(pts[i - 1][0]), Y(pts[i][1]) - Y(pts[i - 1][1])));
  const LT = L[L.length - 1], iApo = 60;                       // sample index of the apogee
  const kApo = L[iApo] / LT;
  // draw schedule: lift-off to apogee by the time "down" is said, then the fall + recovery ends on the figure's end
  const tApo = Math.max(at.in + 0.75, at.value - 0.35), tEnd = at.valueEnd;
  const prog = t => t < tApo ? kApo * E.eOut(E.P(t, at.in, tApo)) : kApo + (1 - kApo) * E.eIO(E.P(t, tApo, tEnd));
  const headAt = k => { const s = k * LT; let i = 1; while (i < L.length - 1 && L[i] < s) i++; const f = (s - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]); return [E.lerp(pts[i - 1][0], pts[i][0], f), E.lerp(pts[i - 1][1], pts[i][1], f), i]; };
  const money = v => '$' + v.toFixed(2);
  const acc = E.rgb('accentRGB'), loss = E.rgb('lossRGB'), ink = E.rgb('inkRGB');
  let cv, g, lab, ro, roSub, fig, apo, pad, now, root;
  return {
    z: 5,
    win: [-1e9, N + 0.6],
    keys: [[at.in, 478, 880, 1.0], [N - 0.05, 478, 880, 1.07]],
    fast: [[N - 0.05, N + 0.45]],
    events: [at.in, at.in + 0.8, at.value, at.valueEnd, at.apogee],
    build() {
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      cv = E.el(`<canvas class="abs" width="1080" height="1920" style="left:0;top:0"></canvas>`); g = cv.getContext('2d');
      lab = E.el(`<div class="abs" style="left:120px;top:300px;font-size:26px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--sub)">${E.esc(p.subject || 'SPCX')} · flight path</div>`);
      ro = E.el(`<div class="abs d" style="left:114px;top:350px;font-size:150px;font-weight:450;letter-spacing:-.045em;color:var(--ink);white-space:nowrap;font-variant-numeric:tabular-nums"></div>`);
      roSub = E.el(`<div class="abs" style="left:122px;top:540px;font-size:30px;font-weight:500;color:var(--sub);letter-spacing:-.01em">altitude · share price</div>`);
      fig = E.el(`<div class="abs d" style="left:114px;top:330px;font-weight:450;letter-spacing:-.05em;color:var(--loss);white-space:nowrap"></div>`);
      apo = E.el(`<div class="abs" style="font-size:24px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--accentText);white-space:nowrap">Apogee · ${E.esc(money(p.peak.value))}<div style="font-size:24px;font-weight:500;letter-spacing:0;text-transform:none;color:var(--sub);margin-top:6px">16 Jun · intraday high</div></div>`);
      pad = E.el(`<div class="abs" style="font-size:24px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--sub);white-space:nowrap">IPO pad · ${E.esc(money(p.pad.value))}</div>`);
      now = E.el(`<div class="abs" style="font-size:28px;font-weight:600;color:var(--ink);white-space:nowrap">${E.esc(money(p.last.value))}<span style="color:var(--sub);font-weight:500"> · 19 Oct</span></div>`);
      root.append(cv, lab, ro, roSub, fig, apo, pad, now); cam.append(root);
      ctx.fadeEls = [root];
    },
    render(t) {
      const out = E.eOut(E.P(t, N - 0.05, N + 0.4));
      E.css(root, { opacity: 1 - out, filter: `blur(${out * 16}px)` });
      g.clearRect(0, 0, 1080, 1920);
      const k = prog(t), [hd, hv, hi] = headAt(k);
      // grid: faint altitude rules
      g.lineWidth = 2;
      for (let v = 100; v <= 225; v += 25) { g.strokeStyle = `rgba(${ink},.07)`; g.beginPath(); g.moveTo(X0, Y(v)); g.lineTo(X1, Y(v)); g.stroke(); }
      // IPO pad line (dashed)
      const pe = E.eOut(E.P(t, at.in + 0.15, at.in + 0.6));
      g.save(); g.setLineDash([14, 12]); g.strokeStyle = `rgba(${ink},${.45 * pe})`; g.lineWidth = 3;
      g.beginPath(); g.moveTo(X0, Y(p.pad.value)); g.lineTo(X0 + (X1 - X0) * pe, Y(p.pad.value)); g.stroke(); g.restore();
      E.css(pad, { left: (X1 - 300) + 'px', top: (Y(p.pad.value) + 14) + 'px', opacity: pe });
      // flight path up to the head; below the pad it burns loss-red
      const drawTo = Math.min(hi, pts.length - 1);
      g.lineCap = 'round'; g.lineJoin = 'round';
      for (let pass = 0; pass < 2; pass++) {
        g.lineWidth = pass ? 7 : 22;
        for (let i = 1; i <= drawTo; i++) {
          const a = pts[i - 1], b = i === drawTo ? [hd, hv] : pts[i];
          const below = (a[1] + b[1]) / 2 < p.pad.value, c = below ? loss : acc;
          g.strokeStyle = pass ? `rgb(${c})` : `rgba(${c},.12)`;
          g.beginPath(); g.moveTo(X(a[0]), Y(a[1])); g.lineTo(X(b[0]), Y(b[1])); g.stroke();
        }
      }
      // the head: a bright point with a soft exhaust glow while it is moving
      const moving = 1 - E.P(t, tEnd, tEnd + 0.5);
      const gr = g.createRadialGradient(X(hd), Y(hv), 0, X(hd), Y(hv), 46);
      gr.addColorStop(0, `rgba(${acc},${.75 * moving + .25})`); gr.addColorStop(1, `rgba(${acc},0)`);
      g.fillStyle = gr; g.beginPath(); g.arc(X(hd), Y(hv), 46, 0, 7); g.fill();
      g.fillStyle = `rgb(${ink})`; g.beginPath(); g.arc(X(hd), Y(hv), 9, 0, 7); g.fill();
      // apogee pin once passed
      const pa = E.P(t, tApo - 0.1, tApo + 0.2);
      if (pa > 0) {
        g.strokeStyle = `rgba(${acc},${.5 * pa})`; g.setLineDash([6, 8]); g.lineWidth = 2;
        g.beginPath(); g.moveTo(X(4), Y(p.peak.value)); g.lineTo(X(4), Y0); g.stroke(); g.setLineDash([]);
        g.fillStyle = `rgba(${acc},${pa})`; g.beginPath(); g.arc(X(4), Y(p.peak.value), 11, 0, 7); g.fill();
      }
      E.css(apo, { left: (X(4) - 14) + 'px', top: (Y(p.peak.value) - 92) + 'px' });
      E.blurIn(apo, t, at.apogee, .32, 14);
      // now-tag at the end of the path
      E.css(now, { left: (X(D1) - 150) + 'px', top: (Y(p.last.value) - 70) + 'px' });
      E.blurIn(now, t, tEnd + 0.05, .3, 12);
      // readout counts the head's altitude, then hands over to the drawdown on the spoken figure
      const hand = E.eIO(E.P(t, at.value - 0.05, at.value + 0.3));
      ro.textContent = money(hv);
      E.css(ro, { opacity: E.eOut(E.P(t, at.in - 0.1, at.in + 0.2)) * (1 - hand), filter: `blur(${hand * 14}px)` });
      E.css(roSub, { opacity: (1 - hand) * E.P(t, at.in, at.in + 0.3) });
      E.css(lab, { opacity: E.P(t, at.in, at.in + 0.3) });
      const fe = E.eOut(E.P(t, at.value, at.value + 0.35)), ov = E.eIO(E.P(t, at.value, at.valueEnd));
      fig.textContent = E.figAny(p.drop, E.eOut(E.P(t, at.value + 0.05, at.valueEnd)));
      E.css(fig, { fontSize: E.lerp(330, 230, ov) + 'px', left: E.lerp(-40, 112, ov) + 'px', top: E.lerp(290, 336, ov) + 'px', opacity: fe, filter: `blur(${(1 - fe) * 16}px)` });
    },
  };
});
