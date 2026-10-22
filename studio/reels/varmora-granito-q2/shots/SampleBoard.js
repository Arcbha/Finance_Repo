// @shot {"props": ["titles", "pair", "peers"], "anchors": ["in", "nifty", "niftyEnd", "flip", "listingEnd", "row", "peers", "peersEnd"]}
// SampleBoard — price verdict and sector check as a showroom sample board: each stock is a glazed tile sample with its
// move printed on it, the glaze tinted by the move (gain green / loss terracotta).
//   in → the stock's one-day tile; nifty → the benchmark's tile, counting to niftyEnd.
//   flip → both samples turn over (2D card flip) to their since-listing move; the stock's lands on listingEnd.
//   row → two empty dashed slots for the sector; each peer tile drops in on its name and counts to its end word.
// props: titles [before flip, after flip], pair [{label, day: "prices:…", since: "prices:…", sub: [before, after]}×2],
//        peers [{label, value: "prices:…", sub}×2]
'use strict';
E.shot('SampleBoard', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 8;
  const NF = at.nifty, NE = at.niftyEnd ?? NF + 0.8, FL = at.flip, LE = at.listingEnd ?? FL + 1.5, ROW = at.row;
  const PS = E.arr(at.peers), PE = PS.map((s, i) => E.arr(at.peersEnd)[i] ?? s + 0.9);
  const SZ = 360, XS = [100, 500], YS = [400, 822];
  const veins = i => [0, 1, 2].map(v => {
    const h = n => { const x = Math.sin((i * 13 + v * 5 + n) * 51.77) * 43758.5453; return x - Math.floor(x) };
    const y0 = 40 + h(1) * 300, y1 = 40 + h(2) * 300;
    return `<path d="M-10 ${y0} C 120 ${y0 + (h(3) - .5) * 160}, 250 ${y1 + (h(4) - .5) * 160}, ${SZ + 10} ${y1}" stroke="rgba(var(--inkRGB),.06)" stroke-width="${(1 + h(5) * 1.5).toFixed(1)}" fill="none"/>`;
  }).join('');
  const tileHTML = (i, x, y) => `<div class="abs" style="left:${x}px;top:${y}px;width:${SZ}px;height:${SZ}px;border-radius:14px;overflow:hidden;
      background:linear-gradient(150deg,var(--surf0),var(--surf1));
      box-shadow:0 1px 2px rgba(var(--shadowRGB),.08),0 8px 18px rgba(var(--shadowRGB),.08),0 26px 50px rgba(var(--shadowRGB),.10),0 60px 110px rgba(var(--shadowRGB),.08)">
      <svg width="${SZ}" height="${SZ}" style="position:absolute;left:0;top:0">${veins(i)}</svg>
      <div class="tint" style="position:absolute;inset:0"></div>
      <div class="lbl" style="position:absolute;left:34px;top:38px"></div>
      <div class="sb" style="position:absolute;left:34px;top:80px;font-size:26px;font-weight:500;color:var(--sub);white-space:nowrap"></div>
      <div class="v d" style="position:absolute;left:28px;bottom:44px;font-size:88px;font-weight:500;letter-spacing:-.045em;line-height:1;white-space:nowrap"></div></div>`;
  let title, tiles, slots;
  const paint = (el, v, k) => {
    const s = el.querySelector('.v'); s.textContent = E.fig(v, k);
    const tn = E.tone(v); s.style.color = tn === 'loss' ? 'var(--loss)' : tn === 'gain' ? 'var(--gain)' : 'var(--ink)';
    el.querySelector('.tint').style.background = tn === 'loss' ? `rgba(var(--lossRGB),${(0.10 * k).toFixed(3)})` : tn === 'gain' ? `rgba(var(--gainRGB),${(0.10 * k).toFixed(3)})` : 'transparent';
  };
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 800, 1.0], [N, 478, 800, 1.045]],
    fast: [],
    events: [T, NF, NE, FL, FL + 0.9, Math.max(FL + 0.45, LE - 0.95), LE, ROW, ...PS, ...PE],
    build() {
      title = E.el(`<div class="abs lbl" style="left:94px;top:330px;white-space:nowrap"></div>`);
      slots = PS.map((_, i) => E.el(`<div class="abs" style="left:${XS[i]}px;top:${YS[1]}px;width:${SZ}px;height:${SZ}px;border-radius:14px;border:3px dashed rgba(var(--inkRGB),.22)"></div>`));
      tiles = [...p.pair.map((_, i) => E.el(tileHTML(i, XS[i], YS[0]))), ...p.peers.map((_, i) => E.el(tileHTML(i + 2, XS[i], YS[1])))];
      cam.append(title, ...slots, ...tiles);
      p.peers.forEach((q, i) => { const el = tiles[2 + i]; el.querySelector('.lbl').textContent = q.label; el.querySelector('.sb').textContent = q.sub || '' });
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.4)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${((1 - inn) * 16 + out * 16).toFixed(1)}px)` });
      const flipped = t >= FL + 0.2;
      title.textContent = flipped ? p.titles[1] : p.titles[0];
      E.css(title, { opacity: Math.min(E.eOut(E.P(t, T + 0.1, T + 0.4)), 1 - E.P(t, FL, FL + 0.18) + E.eOut(E.P(t, FL + 0.2, FL + 0.45))) });
      p.pair.forEach((q, i) => {
        const el = tiles[i], t0 = i === 0 ? T : NF, f = E.P(t, FL + i * 0.12, FL + 0.4 + i * 0.12), back = f >= 0.5;
        E.blurIn(el, t, t0, .34, 0);
        el.querySelector('.lbl').textContent = q.label;
        el.querySelector('.sb').textContent = back ? q.sub[1] : q.sub[0];
        // front: the one-day move (the stock's was just said, so it settles fast; the benchmark counts to its word)
        const kd = i === 0 ? E.eOut(E.P(t, T + 0.1, T + 0.5)) : E.eOut(E.P(t, NF + 0.1, NE));
        // back: the stock's since-listing move counts over its spoken figure and settles exactly on LE; it stays hidden
        // until its count starts (no '0.0%' standing after the flip); the benchmark settles before the stock's count
        const S0 = Math.max(FL + 0.45, LE - 0.95);
        const ks = i === 0 ? (t >= LE ? 1 : E.eOut(E.P(t, S0, LE))) : (t >= FL + 0.9 ? 1 : E.eOut(E.P(t, FL + 0.4, FL + 0.9)));
        paint(el, back ? q.since : q.day, back ? ks : kd);
        el.querySelector('.v').style.opacity = back && i === 0 ? E.eOut(E.P(t, S0 - 0.12, S0 + 0.12)).toFixed(3) : 1;
        const sx = Math.abs(Math.cos(Math.PI * f));
        el.style.transform = `${el.style.transform || ''}`.replace(/scaleX\([^)]*\)/, '') + ` scaleX(${sx.toFixed(3)})`;
      });
      slots.forEach((s, i) => E.css(s, { opacity: E.eOut(E.P(t, ROW + i * 0.1, ROW + 0.35 + i * 0.1)) * (1 - E.P(t, PS[i], PS[i] + 0.3)) }));
      p.peers.forEach((q, i) => {
        const el = tiles[2 + i], d = E.eOut(E.P(t, PS[i] - 0.05, PS[i] + 0.35));
        E.css(el, { opacity: d, filter: `blur(${((1 - d) * 12).toFixed(1)}px)`, transform: `translateY(${((1 - d) * -60).toFixed(1)}px)` });   // drops down into its slot
        paint(el, q.value, E.eOut(E.P(t, PS[i] + 0.15, PE[i])));
      });
    },
  };
});
