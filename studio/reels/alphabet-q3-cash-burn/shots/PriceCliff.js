// @shot {"props": ["series", "low", "name", "role", "market", "labels"], "anchors": ["in", "name"]}
// PriceCliff — the price verdict as a cliff edge in the dark. The month's ridge is every two-source close in
// prices.json (the compiler passes only the endpoints, so the shot reads the full points list from shots/0-series.js,
// generated from prices.json, and checks its endpoints against the compiled ones), then drops sheer to Thursday's low; sparks at the foot. The move is computed
// from prices.json (figures low vs prev), never typed. An optional pale benchmark line sits under the hero.
// props: series (prices:SYM), sym (key in prices.json series), low (figures: value = low, prev = last close), name, role,
//        market, labels [first date, ledge date, low date, low context, close word, low word],
//        bench (figures: value/prev → computed change), benchLabel [before, after]
// anchors: in (the ridge starts drawing), name (the company tag)
'use strict';
E.shot('PriceCliff', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const { P, eOut, eIO, eExpIn, lerp, css, esc } = E, s = p.series, L = p.low;
  const yOf = v => 1140 - (v - 276) * 4.6, XA = 140, XB = 580, XC = 622;
  // the full series from prices.json (same file the compiler checked); fall back to the two endpoints
  let closes = [s.first, s.last];
  const pts = ((E.reelSeries || {})[p.sym || 'GOOGL'] || []).map(q => q[1]);   // shots/0-series.js, generated from prices.json
  if (pts.length > 2 && Math.abs(pts[0] - s.first) < 1e-6 && Math.abs(pts[pts.length - 1] - s.last) < 1e-6) closes = pts;
  const R = closes.map((v, i) => [XA + i * (XB - XA) / (closes.length - 1), yOf(v)]);
  const segL = R.slice(1).map((q, i) => Math.hypot(q[0] - R[i][0], q[1] - R[i][1])), lr = segL.reduce((a, b) => a + b, 0);
  const along = u => { let d = u * lr; for (let i = 0; i < segL.length; i++) { if (d <= segL[i] || i === segL.length - 1) { const k = segL[i] ? Math.min(1, d / segL[i]) : 1; return [lerp(R[i][0], R[i + 1][0], k), lerp(R[i][1], R[i + 1][1], k)] } d -= segL[i] } };
  const A = R[0], B = R[R.length - 1], C = [XC, yOf(L.value)];
  const ridgeD = R.map((q, i) => `${i ? 'L' : 'M'}${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(' ');
  const pct = { pct: (L.value / s.last - 1) * 100 };       // = figures change; both computed from the two-source closes
  const money = v => E.money(v, s.currency);
  const RIDGE = T + 0.45, DROP = T + 0.78;
  const hash = n => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x) };
  let svg, ridge, cliff, dot, tag, tagR, mk, hero, s1, s2, d1, d2, d3, sparks, bench;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 870, 1.02]],
    capModes: [[T, N, 'dark']],
    events: [T, RIDGE, DROP, DROP + 0.1, at.name, DROP + 0.25, p.bench ? DROP + 0.34 : undefined].filter(x => x !== undefined),
    build() {
      svg = E.el(`<svg class="abs" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
        <defs><linearGradient id="${ctx.uid}land" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:rgb(var(--shadowRGB))" stop-opacity=".95"/><stop offset="1" stop-color="#000" stop-opacity=".2"/></linearGradient>
        <linearGradient id="${ctx.uid}face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--accent)" stop-opacity=".55"/><stop offset="1" style="stop-color:var(--loss)" stop-opacity=".9"/></linearGradient></defs>
        <path d="M${A[0] - 30},${A[1]} L${ridgeD.slice(1)} L${B[0]},1150 L${A[0] - 30},1150 Z" fill="url(#${ctx.uid}land)"/>
        <path class="face" d="M${B[0]},${B[1]} L${B[0] + 6},${C[1]} L${B[0]},1150 Z" fill="url(#${ctx.uid}face)" opacity="0"/>
        <path class="ridge" d="${ridgeD}" fill="none" style="stroke:var(--accentHi)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        <path class="cliff" d="M${B[0]},${B[1]} L${C[0]},${C[1]}" fill="none" style="stroke:var(--lossHi)" stroke-width="6" stroke-linecap="round"/>
        <circle class="dot" r="13" style="fill:var(--surf0)"/></svg>`);
      ridge = svg.querySelector('.ridge'); cliff = svg.querySelector('.cliff'); dot = svg.querySelector('.dot');
      [ridge, cliff].forEach(el => { const l = el.getTotalLength ? 0 : 0; el.style.filter = 'drop-shadow(0 0 10px rgba(var(--accentRGB),.9))' });
      sparks = Array.from({ length: 26 }, () => E.el(`<div class="abs" style="width:6px;height:6px;margin:-3px;border-radius:50%;background:var(--accentHi);box-shadow:0 0 10px var(--accent)"></div>`));
      tag = E.el(`<div class="abs" style="left:130px;top:282px;width:700px">
        <div style="font-weight:650;font-size:60px;letter-spacing:-.01em;text-transform:uppercase;color:var(--surf0)">${esc(p.name)}</div>
        <div style="margin-top:8px;font-weight:500;font-size:30px;color:rgba(255,250,243,.78)">${esc(p.role)}</div></div>`);
      tagR = tag.children[1];
      mk = E.el(`<div class="abs" style="left:130px;top:400px;font-weight:600;font-size:24px;letter-spacing:.12em;color:var(--accentHi)">${esc(p.market)}</div>`);
      hero = E.el(`<div class="abs d" style="left:124px;top:440px;font-weight:600;font-size:176px;background-image:linear-gradient(0deg,var(--lossHi),var(--surf0) 70%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 6px 26px rgba(0,0,0,.65))">${E.fig(pct)}</div>`);
      s1 = E.el(`<div class="abs" style="left:132px;top:622px;font-weight:600;font-size:28px;color:rgba(255,250,243,.8)">${esc(p.labels[4])} ${money(s.last)}</div>`);
      s2 = E.el(`<div class="abs" style="left:430px;top:622px;font-weight:650;font-size:28px;color:var(--lossHi)">→ ${esc(p.labels[5])} ${money(L.value)}</div>`);
      d1 = E.el(`<div class="abs" style="left:${A[0]}px;top:${A[1] + 22}px;font-weight:600;font-size:24px;color:rgba(255,250,243,.62)">${esc(p.labels[0])}</div>`);
      d2 = E.el(`<div class="abs" style="left:${B[0] - 200}px;top:${Math.max(...R.map(q => q[1])) + 26}px;width:190px;text-align:right;font-weight:600;font-size:24px;color:rgba(255,250,243,.72)">${esc(p.labels[1])}</div>`);
      d3 = E.el(`<div class="abs" style="left:${C[0] + 28}px;top:${C[1] - 30}px;width:200px">
        <div style="font-weight:650;font-size:28px;color:var(--surf0)">${esc(p.labels[2])}</div>
        <div style="margin-top:2px;font-weight:500;font-size:24px;color:var(--lossHi)">${esc(p.labels[3])}</div></div>`);
      bench = p.bench ? E.el(`<div class="abs" style="left:132px;top:676px;width:720px;font-weight:500;font-size:26px;color:rgba(255,250,243,.55)">${esc(p.benchLabel[0])} ${E.fig({ pct: p.bench.change })} ${esc(p.benchLabel[1])}</div>`) : null;
      cam.append(svg, ...sparks, tag, mk, hero, s1, s2, d1, d2, d3, ...(bench ? [bench] : []));
    },
    render(t) {
      const ex = P(t, N, N + 0.45); css(ctx.layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      const r = eIO(P(t, T, RIDGE)), f = eExpIn(P(t, RIDGE + 0.05, DROP));
      const lc = Math.hypot(C[0] - B[0], C[1] - B[1]);
      ridge.setAttribute('stroke-dasharray', `${lr * r} ${lr}`); cliff.setAttribute('stroke-dasharray', `${lc * f} ${lc}`);
      svg.querySelector('.face').setAttribute('opacity', String(.9 * eOut(P(t, DROP, DROP + 0.4))));
      const [x, y] = t < RIDGE + 0.05 ? along(r) : [lerp(B[0], C[0], f), lerp(B[1], C[1], f)];
      dot.setAttribute('cx', x); dot.setAttribute('cy', y); dot.setAttribute('opacity', String(P(t, T, T + 0.1)));
      dot.style.fill = t >= DROP ? 'var(--lossHi)' : 'var(--surf0)';
      sparks.forEach((sp, i) => {                       // impact: sparks spray out and fall
        const u = P(t, DROP, DROP + 0.9 + hash(i) * 0.5), a = (hash(i + 3) - .5) * 2.6, v = 140 + hash(i + 5) * 220;
        css(sp, { left: (C[0] + Math.sin(a) * v * u) + 'px', top: (C[1] - Math.cos(a) * v * .35 * u + 260 * u * u) + 'px', opacity: u > 0 && u < 1 ? (1 - u) : 0 });
      });
      E.blurIn(tag.children[0], t, at.name, .34, 0); E.blurIn(tagR, t, at.name + 0.12, .32, 0); E.blurIn(mk, t, at.name + 0.24, .3, 0);
      E.blurIn(d1, t, T + 0.1, .3, 0); E.blurIn(d2, t, RIDGE - 0.1, .3, 0); E.blurIn(d3, t, DROP + 0.05, .3, 0);
      E.blurIn(hero, t, DROP, .34, 0); hero.style.filter += ' drop-shadow(0 6px 26px rgba(0,0,0,.65))';
      E.blurIn(s1, t, DROP + 0.12, .3, 0); E.blurIn(s2, t, DROP + 0.22, .3, 0);
      if (bench) E.blurIn(bench, t, DROP + 0.34, .34, 0);
    },
  };
});
