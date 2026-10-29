// @shot {"props": ["value", "points", "hikeDate", "hikeLabel"], "anchors": ["in", "draw", "value", "valueEnd"]}
// NiftyWire — the Nifty's 2026 as a lit wire strung across the dark: it draws from the 31 Dec close to today on
// "down", a brass plumb line drops where the Fed hiked (16 Sep) as the wire passes it, and the move — computed from
// prices.json, never typed — counts on "twelve" and lands at the end of "percent". "Since January" rings the start.
// props: value (prices:SYM), points [{date, close}] (the same closes, for the wire's shape), hikeDate, hikeLabel
// anchors: in, nifty, draw, value, valueEnd, jan
'use strict';
E.shot('NiftyWire', ctx => {
  const { P, lerp, eOut, eIO, css, esc } = E;
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const { glow } = E.fed, A = k => at[k] ?? T + 1;
  const X0 = 96, X1 = 868, Y0 = 760, Y1 = 1100;
  const day = s => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) / 864e5;
  const d0 = day(p.points[0].date), d1 = day(p.points[p.points.length - 1].date);
  const cl = p.points.map(q => q.close), lo = Math.min(...cl), hi = Math.max(...cl);
  const pts = p.points.map(q => [lerp(X0, X1, (day(q.date) - d0) / (d1 - d0)), lerp(Y1, Y0, (q.close - lo) / (hi - lo))]);
  const hx = lerp(X0, X1, (day(p.hikeDate) - d0) / (d1 - d0));
  const months = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O'];
  let g, title, figEl, sub, hike, jan;
  const DRAW = () => [A('draw'), A('valueEnd') + 0.1];

  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 880, 1.05]],
    fast: [],
    events: [T, A('nifty'), A('draw'), A('value'), A('valueEnd'), A('jan')],
    capModes: [[T, N + 0.2, 'dark']],
    build() {
      [, g] = E.fed.canvas(cam);
      title = E.el(`<div class="abs" style="left:112px;top:300px;font-weight:600;font-size:26px;letter-spacing:.16em;color:rgba(var(--onFieldRGB),.84)">NIFTY 50 · 2026</div>`);
      figEl = E.el(`<div class="abs d" style="left:104px;top:346px;white-space:nowrap;font-weight:300;font-size:200px;color:var(--loss);text-shadow:0 8px 40px rgba(0,0,0,.55)"></div>`);
      sub = E.el(`<div class="abs" style="left:112px;top:556px;font-weight:450;font-size:30px;color:rgba(var(--onFieldRGB),.66)">since the last close of 2025</div>`);
      hike = E.el(`<div class="abs" style="left:${Math.min(850 - 300, hx - 150)}px;top:${Y0 - 92}px;width:300px;white-space:nowrap;text-align:center;padding:10px 0;border-radius:999px;background:rgba(214,178,106,.16);border:2px solid rgba(232,198,128,.8);font-weight:600;font-size:22px;letter-spacing:.12em;color:rgb(238,208,146)">${esc(p.hikeLabel)}</div>`);
      jan = E.el(`<div class="abs" style="left:${Math.max(112, X0 - 20)}px;top:${pts[0][1] - 70}px;font-weight:600;font-size:22px;letter-spacing:.12em;color:rgba(var(--onFieldRGB),.8)">31 DEC</div>`);
      cam.append(title, figEl, sub, hike, jan);
    },
    render(t) {
      E.fed.pull(layer, t, T, N);
      const bg = g.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, 'rgb(8,18,36)'); bg.addColorStop(1, 'rgb(3,7,15)');
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      glow(g, 300, 760, 760, '90,140,230', .22);
      // month hairlines on the dark
      g.font = '500 24px Inter'; g.textAlign = 'center';
      months.forEach((m, i) => {
        const x = lerp(X0, X1, (Date.UTC(2026, i, 15) / 864e5 - d0) / (d1 - d0));
        g.strokeStyle = 'rgba(160,195,240,.08)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, Y0 - 30); g.lineTo(x, Y1 + 40); g.stroke();
        g.fillStyle = 'rgba(200,220,250,.5)'; g.fillText(m, x, Y1 + 84);
      });
      // the wire draws left → right
      const [a, b] = DRAW(), k = eIO(P(t, a, b)), xEnd = lerp(X0, X1, k);
      const seg = []; for (let i = 0; i < pts.length; i++) { if (pts[i][0] <= xEnd) seg.push(pts[i]); else { const q = pts[i - 1], r = pts[i], u = (xEnd - q[0]) / (r[0] - q[0]); seg.push([xEnd, lerp(q[1], r[1], u)]); break } }
      if (seg.length > 1) {
        const fill = g.createLinearGradient(0, Y0, 0, Y1 + 120); fill.addColorStop(0, 'rgba(255,80,70,.20)'); fill.addColorStop(1, 'rgba(255,80,70,0)');
        g.fillStyle = fill; g.beginPath(); g.moveTo(seg[0][0], Y1 + 120); seg.forEach(q => g.lineTo(q[0], q[1])); g.lineTo(seg[seg.length - 1][0], Y1 + 120); g.fill();
        g.save(); g.shadowColor = 'rgba(255,120,100,.9)'; g.shadowBlur = 26; g.strokeStyle = 'rgba(255,214,206,.96)'; g.lineWidth = 6; g.lineJoin = 'round'; g.lineCap = 'round';
        g.beginPath(); seg.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke(); g.restore();
        const e = seg[seg.length - 1]; glow(g, e[0], e[1], 70, '255,150,130', .7); g.fillStyle = 'rgb(255,236,230)'; g.beginPath(); g.arc(e[0], e[1], 9, 0, 6.283); g.fill();
      }
      // the brass plumb line at the Fed's hike, dropped as the wire passes it
      const hk = eOut(P(t, a + (b - a) * ((hx - X0) / (X1 - X0)) - 0.05, a + (b - a) * ((hx - X0) / (X1 - X0)) + 0.35));
      if (hk > 0) { g.strokeStyle = `rgba(232,198,128,${.85 * hk})`; g.lineWidth = 3; g.setLineDash([10, 10]); g.beginPath(); g.moveTo(hx, Y0 - 34); g.lineTo(hx, lerp(Y0 - 34, Y1 + 40, hk)); g.stroke(); g.setLineDash([]) }
      css(hike, { opacity: String(hk), filter: `blur(${(1 - hk) * 8}px)` });
      // "since January": the start point rings
      const jk = eOut(P(t, A('jan') - 0.05, A('jan') + 0.4));
      if (jk > 0) { g.strokeStyle = `rgba(255,255,255,${.9 * jk})`; g.lineWidth = 3; g.beginPath(); g.arc(pts[0][0], pts[0][1], lerp(40, 22, jk), 0, 6.283); g.stroke(); glow(g, pts[0][0], pts[0][1], 90, '200,220,255', .4 * jk) }
      css(jan, { opacity: String(jk) });
      E.fed.vignette(g, .6); E.fed.grain(g, t, .035);
      E.blurIn(title, t, A('nifty') - 0.03, .3, 0);
      E.blurIn(figEl, t, A('value') - 0.06, .34, 20);
      figEl.textContent = E.fig(p.value, eOut(P(t, A('value') + 0.02, A('valueEnd'))));
      E.blurIn(sub, t, A('valueEnd') + 0.05, .3, 0);
    },
  };
});
