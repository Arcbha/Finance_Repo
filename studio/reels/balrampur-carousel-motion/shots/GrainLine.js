// @shot {"props": ["stock", "bench", "kicker", "benchLabel", "last", "photo"], "anchors": ["in", "pct", "bench", "cold", "last"]}
// GrainLine: carousel slide 2 (INCITING · LOCK-IN, double-down · share price), storyboard FINAL v3.
// The amber spine enters from the left edge and becomes the year's price line, drawn by sugar grains settling along
// 54 two-source weekly closes (prices.json, never typed) like a heap's profile. The % lands whole when the line
// arrives; the Nifty's slate ghost draws on the same %-from-start axis; the endpoint cools into a small grey plant with
// a cold chimney; "But the plant hasn't sold one kilo yet." types in word by word. Behind it all, a real sugar-pour photo,
// duotoned into the molasses ground (≤ 3 % push).
// Composed for the 4:5 crop: slide (0..1350) = world y 285..1635; text inside slide y 150..1180, x 72..1008.
'use strict';
E.shot('GrainLine', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 4.5, END = T0 + 4.5;
  const C = { amber: '#F2A93B', amberRGB: '242,169,59', type: '#F7EFE3', typeRGB: '247,239,227', slate: '#7E93A6', slateRGB: '126,147,166', g1: '#160C07' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), draw = E.bez(.45, .05, .25, 1), fall = E.bez(.32, 0, .67, 0), land = E.bez(.08, .55, .2, 1);
  const DISP = 'Archivo, Inter, sans-serif';
  const S = p.stock, B = p.bench, n = S.points.length;
  const pctS = S.points.map(q => (q.close / S.first - 1) * 100), pctB = B.points.map(q => (q.close / B.first - 1) * 100);
  const lo = Math.min(0, ...pctS, ...pctB), hi = Math.max(...pctS, ...pctB);
  const X0 = 72, X1 = 960, Y0 = sy(930), Y1 = sy(520);                       // chart box (world)
  const xAt = i => X0 + (X1 - X0) * i / (n - 1), yAt = v => Y0 + (Y1 - Y0) * (v - lo) / (hi - lo);
  const big = E.fig(S, 1, 0), benchTxt = E.fig(B, 1, 1);                    // "+39%" · "−2.4%" computed from the closes
  const D0 = T0 + .3, D1 = at.pct - .08;                                    // the line draws D0 → D1, the % lands on its arrival
  const fmtD = d => new Date(d + 'T00:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
  const rs = v => '₹' + v.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  let cv, gx, photo, kick, l1, hero, rest, chip, plant, tagL, tagR, last, words = [];
  // the grains: each belongs to a point on the path and rests in a thin heap under the line
  const rnd = E.rng(5202611), grains = [];
  for (let k = 0; k < 900; k++) {
    const u = rnd(), f = u * (n - 1), i = Math.floor(f), w = f - i, v = pctS[i] + (pctS[Math.min(n - 1, i + 1)] - pctS[i]) * w;
    const depth = Math.pow(rnd(), 2.2) * 46;
    grains.push({ u, x: X0 + (X1 - X0) * u + (rnd() - .5) * 6, y: yAt(v) + 4 + depth, s: 4 + rnd() * 4.5, r: rnd() * 6.28, h: rnd(), d: depth });
  }
  const head = t => draw(E.P(t, D0, D1));                                   // 0..1 along the year
  const pathTo = (g, arr, k, lead) => {
    const m = k * (n - 1), i = Math.floor(m), w = m - i;
    g.beginPath(); if (lead) { g.moveTo(0, yAt(arr[0])); g.lineTo(xAt(0), yAt(arr[0])) } else g.moveTo(xAt(0), yAt(arr[0]));
    for (let j = 1; j <= i; j++) g.lineTo(xAt(j), yAt(arr[j]));
    if (i < n - 1) g.lineTo(xAt(i) + (xAt(i + 1) - xAt(i)) * w, yAt(arr[i] + (arr[i + 1] - arr[i]) * w));
    return [i < n - 1 ? xAt(i) + (xAt(i + 1) - xAt(i)) * w : xAt(n - 1), yAt(i < n - 1 ? arr[i] + (arr[i + 1] - arr[i]) * w : arr[n - 1])];
  };

  return {
    z: 5,
    win: [T0 - .02, END + .5],
    keys: [[T0, 478, 860, 1], [END, 478, 860, 1]],
    fast: [],
    events: [T0, T0 + .3, T0 + 1.2, T0 + 1.6, at.pct, at.bench, at.bench + .2, at.cold, at.last, at.last + .5, END - .5],
    build() {
      photo = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;z-index:0;overflow:hidden">
        <img data-asset="photo-sugarpour" src="${E.asset(p.photo)}" style="position:absolute;left:-10%;top:${sy(80)}px;width:120%;height:${1350}px;object-fit:cover;filter:grayscale(1) contrast(1.2) brightness(.78);transform-origin:50% 40%">
        <div style="position:absolute;inset:0;background:${C.g1};mix-blend-mode:multiply;opacity:.78"></div>
        <div style="position:absolute;inset:0;background:rgba(${C.amberRGB},.5);mix-blend-mode:color"></div>
        <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,4,3,.84) 0,rgba(7,4,3,.5) 40%,rgba(7,4,3,.62) 70%,rgba(7,4,3,.9) 100%)"></div></div>`);
      cv = E.el(`<canvas class="abs" data-asset="grain-price-line" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px;z-index:2"></canvas>`);
      gx = cv.getContext('2d');
      kick = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;font:600 26px Inter,sans-serif;letter-spacing:.12em;color:rgba(${C.typeRGB},.78);z-index:5;opacity:0">${E.esc(p.kicker)}</div>`);
      l1 = E.el(`<div class="abs" style="left:72px;top:${sy(205)}px;font-family:${DISP};font-weight:800;font-stretch:112%;font-size:88px;line-height:1;color:${C.type};z-index:5;white-space:nowrap;opacity:0">The stock is up</div>`);
      hero = E.el(`<div class="abs" data-hero="1" style="left:72px;top:${sy(300)}px;font-family:${DISP};font-weight:800;font-stretch:112%;font-size:150px;line-height:1;color:rgb(${C.amberRGB});z-index:5;white-space:nowrap;opacity:0;text-shadow:0 0 30px rgba(${C.amberRGB},.35)">${E.esc(big)}</div>`);
      rest = E.el(`<div class="abs" style="top:${sy(352)}px;font-family:${DISP};font-weight:800;font-stretch:112%;font-size:88px;line-height:1;color:${C.type};z-index:5;white-space:nowrap;opacity:0">in a year.</div>`);
      chip = E.el(`<div class="abs" style="right:72px;top:${sy(958)}px;display:flex;align-items:center;gap:14px;padding:12px 20px;border-radius:999px;background:rgba(${C.slateRGB},.16);border:1.5px solid rgba(${C.slateRGB},.55);z-index:5;opacity:0;font:600 28px Inter,sans-serif;color:${C.type}">
        <span style="width:26px;height:4px;border-radius:2px;background:${C.slate}"></span>${E.esc(p.benchLabel)} <b style="color:#B9C7D3">${E.esc(benchTxt)}</b></div>`);
      tagL = E.el(`<div class="abs" style="left:72px;top:${sy(958)}px;font:600 24px Inter,sans-serif;color:rgba(${C.typeRGB},.66);z-index:5;opacity:0">${fmtD(S.firstDate)} · ${rs(S.first)}</div>`);
      tagR = E.el(`<div class="abs" style="right:120px;top:${sy(470)}px;font:600 24px Inter,sans-serif;color:rgba(${C.typeRGB},.66);z-index:5;opacity:0;text-align:right">${fmtD(S.lastDate)} · ${rs(S.last)}</div>`);
      plant = E.el(`<svg class="abs" data-asset="cold-plant" width="96" height="84" viewBox="0 0 96 84" style="z-index:4;opacity:0;overflow:visible">
        <path d="M6 82 V44 L28 56 V44 L50 56 V44 L72 56 V30 H80 V8 H88 V82 Z" fill="rgba(${C.slateRGB},.22)" stroke="${C.slate}" stroke-width="3" stroke-linejoin="round"/>
        <rect x="16" y="64" width="10" height="10" fill="${C.slate}" opacity=".7"/><rect x="38" y="64" width="10" height="10" fill="${C.slate}" opacity=".7"/><rect x="60" y="64" width="10" height="10" fill="${C.slate}" opacity=".7"/></svg>`);
      last = E.el(`<div class="abs" style="left:72px;width:936px;top:${sy(1058)}px;font:650 48px Inter,sans-serif;line-height:1.15;color:${C.type};z-index:5"></div>`);
      words = p.last.split(' ').map(w => { const s = E.el(`<span style="display:inline-block;margin-right:.26em;opacity:0">${E.esc(w)}</span>`); last.appendChild(s); return s });
      [photo, cv, kick, l1, hero, rest, chip, tagL, tagR, plant, last].forEach(el => layer.appendChild(el));
    },
    render(t) {
      const tt = t - T0;
      E.css(photo.firstElementChild, { transform: `scale(${1 + .03 * E.P(t, T0, END)})` });
      E.css(kick, { opacity: String(out(E.P(t, T0, T0 + .3))) });
      const k1 = out(E.P(t, T0 + .05, T0 + .45));
      E.css(l1, { opacity: String(k1), transform: `translateX(${(1 - k1) * -40}px)` });
      const kh = out(E.P(t, at.pct, at.pct + .3));
      E.css(hero, { opacity: String(kh), filter: `blur(${(1 - kh) * 12}px)`, transform: `scale(${1.05 - .05 * kh})`, transformOrigin: '0 50%' });
      E.css(rest, { left: (72 + hero.scrollWidth + 30) + 'px', opacity: String(out(E.P(t, at.pct + .16, at.pct + .46))) });
      E.css(tagL, { opacity: String(out(E.P(t, D0, D0 + .4)) * .9) });
      E.css(tagR, { opacity: String(out(E.P(t, at.pct, at.pct + .4))) });
      const kc = out(E.P(t, at.bench + .1, at.bench + .45));
      E.css(chip, { opacity: String(kc), transform: `translateX(${(1 - kc) * -40}px)` });
      words.forEach((w, i) => { const k = out(E.P(t, at.last + i * .085, at.last + i * .085 + .22)); E.css(w, { opacity: String(k), transform: `translateX(${(1 - k) * -10}px)` }) });

      // the canvas: ghost, grains, line, endpoint
      const g = gx; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920);
      // zero line, faint
      g.strokeStyle = `rgba(${C.typeRGB},.14)`; g.lineWidth = 2; g.setLineDash([6, 10]); g.beginPath(); g.moveTo(X0, yAt(0)); g.lineTo(X1, yAt(0)); g.stroke(); g.setLineDash([]);
      // the Nifty ghost on the same axis
      const kb = draw(E.P(t, at.bench - .05, at.bench + .7));
      if (kb > 0) { pathTo(g, pctB, kb, false); g.strokeStyle = `rgba(${C.slateRGB},.85)`; g.lineWidth = 4; g.lineJoin = 'round'; g.stroke() }
      // grains settle behind the head
      const hk = head(t);
      for (const q of grains) {
        const tl = D0 + (D1 - D0) * q.u + .06 + q.h * .12, fd = .3 + q.h * .12;
        if (t < tl - fd) continue;
        const k = E.P(t, tl - fd, tl), y = q.y - (180 + q.h * 160) * (1 - fall(k));
        const glintA = .55 + .45 * Math.max(0, Math.sin(tt * 2.1 + q.h * 40));
        g.setTransform(Math.cos(q.r), Math.sin(q.r), -Math.sin(q.r), Math.cos(q.r), q.x, y);
        g.globalAlpha = Math.min(1, k * 2.5) * (1 - q.d / 60) * glintA;
        g.fillStyle = q.h > .8 ? `rgb(${C.amberRGB})` : C.type; g.fillRect(-q.s / 2, -q.s / 2, q.s, q.s);
        g.fillStyle = 'rgba(22,12,7,.35)'; g.fillRect(-q.s / 2, 0, q.s, q.s / 2);
      }
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
      // the amber line (enters from the left edge: the spine of slide 1)
      const lead = out(E.P(t, T0 - .02, T0 + .3));
      if (lead > 0) { g.strokeStyle = `rgb(${C.amberRGB})`; g.lineWidth = 6; g.beginPath(); g.moveTo(0, yAt(0)); g.lineTo(X0 * lead, yAt(0)); g.stroke() }
      if (hk > 0) {
        const [hx, hy] = pathTo(g, pctS, hk, true);
        g.shadowColor = `rgba(${C.amberRGB},.7)`; g.shadowBlur = 18; g.strokeStyle = `rgb(${C.amberRGB})`; g.lineWidth = 6; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); g.shadowBlur = 0;
        // the endpoint: a pulse on arrival, then it cools into the plant
        const kp = E.P(t, at.pct, at.pct + .55), kcool = out(E.P(t, at.cold, at.cold + .45));
        const r = 11 + 16 * Math.sin(Math.PI * kp) * (kp > 0 && kp < 1 ? 1 : 0);
        g.fillStyle = kcool > 0 ? `rgba(${C.amberRGB},${1 - kcool})` : `rgb(${C.amberRGB})`;
        g.beginPath(); g.arc(hx, hy, r * (1 - .6 * kcool), 0, 6.283); g.fill();
        if (kp > 0 && kp < 1) { g.strokeStyle = `rgba(${C.amberRGB},${.6 * (1 - kp)})`; g.lineWidth = 3; g.beginPath(); g.arc(hx, hy, 14 + 46 * kp, 0, 6.283); g.stroke() }
        E.css(plant, { left: (hx - 48) + 'px', top: (hy - 92) + 'px', opacity: String(kcool), transform: `scale(${.7 + .3 * kcool})`, transformOrigin: '50% 100%' });
      }
    },
  };
});
