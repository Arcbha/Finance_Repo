// @shot {"props": ["series", "close", "bench", "name", "benchName"], "anchors": ["in", "name"]}
// PriceCliff — the price verdict as a cliff edge in the dark (v3: no axis, no dates, no prices — three labels only).
// The month's ridge is every two-source close in prices.json up to the day before (shots/0-series.js, generated from
// prices.json; its endpoints must equal the compiled ones, else the two endpoints only), then the line drops sheer to
// Thursday's close, sparks at the foot. The hero is computed by compile from `close` (value vs prev), never typed;
// the benchmark tag is computed the same way from `bench` (same day, close vs close).
// v4: the stock is named by Google's wordmark (an asset, not a word: the subtitle is saying 'Alphabet' — T29, no echo).
// props: series (prices:SYM), sym, close (figures: value = day close, prev = previous close), bench (figures, same basis),
//        name (alt text for the mark), benchName (benchmark label), logo (assets/… wordmark)
// anchors: in (the ridge starts drawing), name (label + hero)
'use strict';
E.shot('PriceCliff', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const { P, eOut, eIO, eExpIn, lerp, css, esc } = E, s = p.series;
  let closes = [s.first, s.last];
  const pts = ((E.reelSeries || {})[p.sym || 'GOOGL'] || []).map(q => q[1]);
  if (pts.length > 2 && Math.abs(pts[0] - s.first) < 1e-6 && Math.abs(pts[pts.length - 1] - s.last) < 1e-6) closes = pts;
  const lo = Math.min(...closes), hi = Math.max(...closes), yOf = v => 1120 - (v - lo) / (hi - lo) * 330, XA = 130, XB = 600, XC = 650;
  const ridge = closes.slice(0, -1), R = ridge.map((v, i) => [XA + i * (XB - XA) / (ridge.length - 1), yOf(v)]);
  const segL = R.slice(1).map((q, i) => Math.hypot(q[0] - R[i][0], q[1] - R[i][1])), lr = segL.reduce((a, b) => a + b, 0);
  const along = u => { let d = u * lr; for (let i = 0; i < segL.length; i++) { if (d <= segL[i] || i === segL.length - 1) { const k = segL[i] ? Math.min(1, d / segL[i]) : 1; return [lerp(R[i][0], R[i + 1][0], k), lerp(R[i][1], R[i + 1][1], k)] } d -= segL[i] } };
  const B = R[R.length - 1], C = [XC, yOf(closes[closes.length - 1])];
  const ridgeD = R.map((q, i) => `${i ? 'L' : 'M'}${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(' ');
  const RIDGE = T + 0.45, DROP = T + 0.78;
  const hash = n => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x) };
  let svg, cliff, rid, dot, sparks, name, hero, bench;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 870, 1.03]],
    events: [T, RIDGE, DROP, DROP + 0.1, at.name, DROP + 0.5],
    build() {
      svg = E.el(`<svg class="abs" data-asset="price-ridge" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
        <defs><linearGradient id="${ctx.uid}land" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1a22" stop-opacity=".95"/><stop offset="1" stop-color="#000" stop-opacity=".1"/></linearGradient>
        <linearGradient id="${ctx.uid}face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--lossHi)" stop-opacity=".5"/><stop offset="1" style="stop-color:var(--loss)" stop-opacity=".9"/></linearGradient></defs>
        <path d="M${R[0][0] - 30},${R[0][1]} L${ridgeD.slice(1)} L${B[0]},1200 L${R[0][0] - 30},1200 Z" fill="url(#${ctx.uid}land)"/>
        <path class="face" d="M${B[0]},${B[1]} L${B[0] + 8},${C[1]} L${B[0]},1200 Z" fill="url(#${ctx.uid}face)" opacity="0"/>
        <path class="ridge" d="${ridgeD}" fill="none" style="stroke:var(--ink)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        <path class="cliff" d="M${B[0]},${B[1]} L${C[0]},${C[1]}" fill="none" style="stroke:var(--lossHi)" stroke-width="7" stroke-linecap="round"/>
        <circle class="dot" r="13" style="fill:var(--ink)"/></svg>`);
      rid = svg.querySelector('.ridge'); cliff = svg.querySelector('.cliff'); dot = svg.querySelector('.dot');
      rid.style.filter = 'drop-shadow(0 0 10px rgba(255,255,255,.6))'; cliff.style.filter = 'drop-shadow(0 0 14px rgba(var(--lossRGB),.95))';
      sparks = Array.from({ length: 26 }, () => E.el(`<div class="abs" style="width:6px;height:6px;margin:-3px;border-radius:50%;background:var(--lossHi);box-shadow:0 0 10px var(--loss)"></div>`));
      name = E.el(`<img class="abs" alt="${esc(p.name)}" src="${E.asset(p.logo || 'assets/logo-google.svg')}" style="left:122px;top:282px;width:222px;height:72px;filter:brightness(0) invert(1) drop-shadow(0 2px 14px rgba(0,0,0,.7))">`);
      hero = E.el(`<div class="abs d" style="left:116px;top:356px;font-weight:650;font-size:${E.TY.hero}px;line-height:1;letter-spacing:-.03em;color:var(--lossHi);text-shadow:0 0 40px rgba(var(--lossRGB),.75),0 6px 26px rgba(0,0,0,.7)">${E.fig({ pct: p.close.change })}</div>`);
      bench = E.el(`<div class="abs" style="left:126px;top:552px;font-weight:500;font-size:${E.TY.tag}px;letter-spacing:.06em;color:var(--sub)">${esc(p.benchName)} ${E.fig({ pct: p.bench.change })}</div>`);
      cam.append(svg, ...sparks, name, hero, bench);
    },
    render(t) {
      const en = eOut(P(t, T, T + 0.3)), ex = P(t, N, N + 0.45);
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${(1 - en) * 12 + ex * 16}px)` });
      const r = eIO(P(t, T, RIDGE)), f = eExpIn(P(t, RIDGE + 0.05, DROP)), lc = Math.hypot(C[0] - B[0], C[1] - B[1]);
      rid.setAttribute('stroke-dasharray', `${lr * r} ${lr}`); cliff.setAttribute('stroke-dasharray', `${lc * f} ${lc}`);
      svg.querySelector('.face').setAttribute('opacity', String(.9 * eOut(P(t, DROP, DROP + 0.4))));
      const [x, y] = t < RIDGE + 0.05 ? along(r) : [lerp(B[0], C[0], f), lerp(B[1], C[1], f)];
      dot.setAttribute('cx', x); dot.setAttribute('cy', y + 2 * Math.sin(t * 5) * (t > DROP + .4 ? 1 : 0));
      dot.style.fill = t >= DROP ? 'var(--lossHi)' : 'var(--ink)';
      sparks.forEach((sp, i) => {
        const u = P(t, DROP, DROP + 0.9 + hash(i) * 0.5), a = (hash(i + 3) - .5) * 2.6, v = 140 + hash(i + 5) * 220;
        css(sp, { left: (C[0] + Math.sin(a) * v * u) + 'px', top: (C[1] - Math.cos(a) * v * .35 * u + 260 * u * u) + 'px', opacity: u > 0 && u < 1 ? (1 - u) : 0 });
      });
      E.blurIn(name, t, at.name, .3, 0); E.blurIn(hero, t, DROP, .34, 0); E.blurIn(bench, t, DROP + 0.5, .34, 0);
    },
  };
});
