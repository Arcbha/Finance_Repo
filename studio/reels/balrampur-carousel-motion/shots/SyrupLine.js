// @shot {"props": ["stock", "bench", "kicker", "benchLabel", "last"], "anchors": ["in", "pct", "bench", "cold", "last"]}
// SyrupLine: carousel slide 2 (INCITING · LOCK-IN, double-down · share price), v2 (editor 2026-11-17: "a bit upgraded …
// different in same palette or contrast palette, so it looks a continuation, not a repeat boring ppt").
// Contrast flip after the dark cover: sugar-white ground, molasses ink, the amber thread kept. A thin caramel syrup stream
// pours from above and its touch-point draws the year's price line (54 two-source weekly closes, prices.json, never
// typed): the pour is the pen. When it reaches today the stream lifts and the % lands whole, huge. The Nifty draws as a
// slate dashed ghost on the same %-from-start axis; the endpoint cools into a grey plant; "But the plant hasn't sold one
// kilo of plastic yet." types in. New material vs slide 1 (syrup, not grains or 3D); same family (sugar), same thread.
// Composed for the 4:5 crop: slide (0..1350) = world y 285..1635; text inside slide y 150..1180, x 72..1008.
'use strict';
E.shot('SyrupLine', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, END = T0 + 4.5;
  const C = { ground0: '#F6F0E6', ground1: '#E9DDC9', ink: '#2A1810', inkRGB: '42,24,16', sub: '#6B5644', amber: '#F2A93B', amberRGB: '242,169,59',
    deep: '#B8650C', caramel: '#7A3F0E', caramelRGB: '122,63,14', slate: '#5F7487', slateRGB: '95,116,135' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), draw = E.bez(.42, .02, .3, 1), lift = E.bez(.5, 0, .75, .3);
  const DISP = "'Clash Display', Archivo, sans-serif"   // the post's headline + numbers face (has ₹); body = Satoshi;
  const S = p.stock, B = p.bench, n = S.points.length;
  const pctS = S.points.map(q => (q.close / S.first - 1) * 100), pctB = B.points.map(q => (q.close / B.first - 1) * 100);
  const lo = Math.min(0, ...pctS, ...pctB), hi = Math.max(...pctS, ...pctB);
  const X0 = 72, X1 = 948, Y0 = sy(975), Y1 = sy(730);   // the line ends 60 px inside the margin so the plant icon above it stays inside x 1008                      // chart box (world)
  const xAt = i => X0 + (X1 - X0) * i / (n - 1), yAt = v => Y0 + (Y1 - Y0) * (v - lo) / (hi - lo);
  const big = E.fig(S, 1, 0), benchTxt = E.fig(B, 1, 1);
  const D0 = T0 + .45, D1 = at.pct - .06, POUR_TOP = sy(640);
  const fmtD = d => new Date(d + 'T00:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
  const rs = v => '₹' + v.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  let cv, gx, kick, l1, hero, rest, chip, leg1, plant, tagL, tagR, last, words = [], aligned = false;
  const at01 = (arr, k) => { const m = k * (n - 1), i = Math.min(n - 2, Math.floor(m)), w = m - i; return [xAt(i) + (xAt(i + 1) - xAt(i)) * w, yAt(arr[i] + (arr[i + 1] - arr[i]) * w)] };
  const trace = (g, arr, k) => {
    const m = k * (n - 1), i = Math.floor(m);
    g.beginPath(); g.moveTo(xAt(0), yAt(arr[0]));
    for (let j = 1; j <= Math.min(i, n - 1); j++) g.lineTo(xAt(j), yAt(arr[j]));
    if (i < n - 1) { const h = at01(arr, k); g.lineTo(h[0], h[1]) }
  };

  return {
    z: 6,
    win: [T0 - .02, END + .5],
    keys: [[T0, 478, 860, 1], [END, 478, 860, 1]],
    fast: [],
    events: [T0, T0 + .2, T0 + .45, T0 + 1.2, at.pct, at.pct + .2, at.bench, at.bench + .2, at.cold, at.last, at.last + .5, END - .5],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="sugar-paper" style="left:0;top:0;width:1080px;height:1920px;z-index:0;
        background:radial-gradient(ellipse 900px 700px at 620px ${sy(820)}px, ${C.ground0}, ${C.ground1} 75%),${C.ground1}"></div>`));
      // a faint crystalline paper tooth (deterministic speckle) so the light ground isn't a flat slide
      const tooth = E.el(`<canvas class="abs" width="1080" height="1350" style="left:0;top:${BAND}px;width:1080px;height:1350px;z-index:1;opacity:.5;mix-blend-mode:multiply"></canvas>`);
      const tg = tooth.getContext('2d'), r = E.rng(77);
      for (let k = 0; k < 2600; k++) { tg.fillStyle = `rgba(${C.inkRGB},${.03 + r() * .05})`; const s = 1 + r() * 2.2; tg.fillRect(r() * 1080, r() * 1350, s, s) }
      layer.appendChild(tooth);
      cv = E.el(`<canvas class="abs" data-asset="syrup-price-line" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px;z-index:3"></canvas>`);
      gx = cv.getContext('2d');
      kick = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;font:600 26px Satoshi,Inter,sans-serif;letter-spacing:.12em;color:${C.sub};z-index:5;opacity:0">${E.esc(p.kicker)}</div>`);
      l1 = E.el(`<div class="abs" style="left:72px;top:${sy(214)}px;font-family:${DISP};font-weight:600;font-size:88px;line-height:1;color:${C.ink};z-index:5;white-space:nowrap;opacity:0">The stock is up</div>`);
      hero = E.el(`<div class="abs" data-hero="1" style="left:72px;top:${sy(300)}px;font-family:${DISP};font-weight:600;font-size:250px;line-height:.82;letter-spacing:-.02em;z-index:4;white-space:nowrap;opacity:0;
        background:linear-gradient(180deg,#EEAD45 0%,#DD912A 26%,#C77615 52%,#AD5F0B 78%,#924C08 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 10px 26px rgba(${C.amberRGB},.35))">${E.esc(big)}</div>`);
      rest = E.el(`<div class="abs" style="left:72px;top:${sy(517)}px;font-family:${DISP};font-weight:600;font-size:88px;line-height:1;color:${C.ink};z-index:5;white-space:nowrap;opacity:0">in a year.</div>`);
      leg1 = E.el(`<div class="abs" style="left:72px;top:${sy(648)}px;display:flex;align-items:center;gap:12px;font:600 24px Satoshi,Inter,sans-serif;color:${C.ink};z-index:5;opacity:0">
        <span style="width:30px;height:6px;border-radius:3px;background:${C.caramel}"></span>${E.esc(S.symbol)}</div>`);
      chip = E.el(`<div class="abs" style="left:380px;top:${sy(648)}px;display:flex;align-items:center;gap:12px;font:600 24px Satoshi,Inter,sans-serif;color:${C.ink};z-index:5;opacity:0">
        <span style="width:30px;height:0;border-top:4px dashed ${C.slate}"></span>${E.esc(p.benchLabel)} <b style="color:${C.slate}">${E.esc(benchTxt)}</b></div>`);
      tagL = E.el(`<div class="abs" style="left:72px;top:${sy(990)}px;font:500 24px 'Clash Display',sans-serif;color:${C.sub};z-index:5;opacity:0">${fmtD(S.firstDate)} · ${rs(S.first)}</div>`);
      tagR = E.el(`<div class="abs" style="right:72px;top:${sy(990)}px;font:500 24px 'Clash Display',sans-serif;color:${C.sub};z-index:5;opacity:0;text-align:right">${fmtD(S.lastDate)} · ${rs(S.last)}</div>`);
      plant = E.el(`<svg class="abs" data-asset="cold-plant" width="104" height="90" viewBox="0 0 96 84" style="z-index:5;opacity:0;overflow:visible">
        <path d="M6 82 V44 L28 56 V44 L50 56 V44 L72 56 V30 H80 V8 H88 V82 Z" fill="rgba(${C.slateRGB},.16)" stroke="${C.slate}" stroke-width="3" stroke-linejoin="round"/>
        <rect x="16" y="64" width="10" height="10" fill="${C.slate}" opacity=".7"/><rect x="38" y="64" width="10" height="10" fill="${C.slate}" opacity=".7"/><rect x="60" y="64" width="10" height="10" fill="${C.slate}" opacity=".7"/></svg>`);
      last = E.el(`<div class="abs" style="left:72px;width:800px;top:${sy(1056)}px;font:650 46px Satoshi,Inter,sans-serif;line-height:1.15;color:${C.ink};z-index:5;text-wrap:balance"></div>`);
      words = p.last.split(' ').map((w, i, all) => { const s = E.el(`<span style="opacity:0">${E.esc(w)}</span>`); last.appendChild(s); if (i < all.length - 1) last.appendChild(document.createTextNode(' ')); return s });
      [cv, kick, l1, hero, rest, leg1, chip, tagL, tagR, plant, last].forEach(el => layer.appendChild(el));
    },
    render(t) {
      const tt = t - T0;
      if (!aligned && document.fonts.check(`600 250px "Clash Display"`)) {               // optical alignment: the ink of "+39%" starts on x = 72
        const c = document.createElement('canvas').getContext('2d');
        c.font = `600 250px "Clash Display"`; c.letterSpacing = '-5px';
        hero.style.left = (72 + c.measureText(big).actualBoundingBoxLeft) + 'px';   // bbLeft < 0 when the ink starts right of the origin
        aligned = true;
      }
      E.css(leg1, { opacity: String(out(E.P(t, D0, D0 + .35))) });
      E.css(kick, { opacity: String(out(E.P(t, T0, T0 + .3))) });
      const k1 = out(E.P(t, T0 + .05, T0 + .45));
      E.css(l1, { opacity: String(k1), transform: `translateX(${(1 - k1) * -40}px)` });
      const kh = out(E.P(t, at.pct, at.pct + .32));
      E.css(hero, { opacity: String(kh), filter: `blur(${(1 - kh) * 14}px) drop-shadow(0 10px 26px rgba(${C.amberRGB},.35))`, transform: `scale(${1.06 - .06 * kh})`, transformOrigin: '0 60%' });
      const kr = out(E.P(t, at.pct + .2, at.pct + .5));
      E.css(rest, { opacity: String(kr), transform: `translateX(${(1 - kr) * -40}px)` });
      E.css(tagL, { opacity: String(out(E.P(t, D0, D0 + .4))) });
      E.css(tagR, { opacity: String(out(E.P(t, at.pct, at.pct + .4))) });
      const kc = out(E.P(t, at.bench + .1, at.bench + .45));
      E.css(chip, { opacity: String(kc), transform: `translateX(${(1 - kc) * -24}px)` });
      words.forEach((w, i) => { const k = out(E.P(t, at.last + i * .08, at.last + i * .08 + .22)); E.css(w, { opacity: String(k) }) });

      const g = gx; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920);
      g.strokeStyle = `rgba(${C.inkRGB},.16)`; g.lineWidth = 2; g.setLineDash([6, 10]); g.beginPath(); g.moveTo(X0, yAt(0)); g.lineTo(X1, yAt(0)); g.stroke(); g.setLineDash([]);
      // the Nifty ghost
      const kb = draw(E.P(t, at.bench - .05, at.bench + .7));
      if (kb > 0) { trace(g, pctB, kb); g.strokeStyle = C.slate; g.lineWidth = 4; g.setLineDash([12, 10]); g.lineJoin = 'round'; g.stroke(); g.setLineDash([]) }
      const hk = draw(E.P(t, D0, D1));
      // the syrup pool under the line: a glossy amber fill, rising with the line
      if (hk > 0) {
        const h = at01(pctS, Math.min(hk, .9999));
        trace(g, pctS, hk); g.lineTo(h[0], Y0 + 40); g.lineTo(xAt(0), Y0 + 40); g.closePath();
        const gr = g.createLinearGradient(0, Y1, 0, Y0 + 40); gr.addColorStop(0, `rgba(${C.amberRGB},.34)`); gr.addColorStop(1, `rgba(${C.amberRGB},0)`);
        g.fillStyle = gr; g.fill();
        // the line itself: caramel body + a moving highlight
        trace(g, pctS, hk); g.lineJoin = 'round'; g.lineCap = 'round';
        g.strokeStyle = C.caramel; g.lineWidth = 11; g.shadowColor = `rgba(${C.caramelRGB},.35)`; g.shadowBlur = 10; g.shadowOffsetY = 4; g.stroke();
        g.shadowBlur = 0; g.shadowOffsetY = 0;
        g.save(); g.translate(-1.5, -2.5); trace(g, pctS, hk); g.strokeStyle = `rgba(${C.amberRGB},.95)`; g.lineWidth = 3.5; g.stroke(); g.restore();
        // the pour: a thin stream from above onto the line's head, wobbling; it lifts when the line arrives
        const kl = lift(E.P(t, at.pct - .05, at.pct + .25));
        const kin = out(E.P(t, T0 + .15, D0 + .05));
        if (kl < 1) {
          const bottom = POUR_TOP + (h[1] - POUR_TOP) * kin, top = POUR_TOP + (h[1] - POUR_TOP) * kl;
          if (bottom > top + 2) {
            g.beginPath();
            for (let y = top; y <= bottom; y += 8) { const wob = Math.sin(y * .045 + tt * 9) * 1.6 * (1 - (y - top) / Math.max(1, bottom - top)); g.lineTo(h[0] + wob, y) }
            g.strokeStyle = C.caramel; g.lineWidth = 5; g.stroke();
            g.strokeStyle = `rgba(${C.amberRGB},.9)`; g.lineWidth = 1.6; g.stroke();
            if (kin >= 1 && kl === 0) { g.fillStyle = C.caramel; g.beginPath(); g.ellipse(h[0], h[1] - 2, 10, 6, 0, 0, 6.283); g.fill() }   // the splash bead
          }
        }
        // the endpoint: pulse on arrival, then cools into the plant
        if (hk >= .999) {
          const e = [xAt(n - 1), yAt(pctS[n - 1])], kp = E.P(t, at.pct, at.pct + .55), kcool = out(E.P(t, at.cold, at.cold + .45));
          g.fillStyle = `rgba(${C.caramelRGB},${1 - kcool})`; g.beginPath(); g.arc(e[0], e[1], (12 + 14 * Math.sin(Math.PI * kp) * (kp < 1 ? 1 : 0)) * (1 - .6 * kcool), 0, 6.283); g.fill();
          if (kp > 0 && kp < 1) { g.strokeStyle = `rgba(${C.amberRGB},${.8 * (1 - kp)})`; g.lineWidth = 3; g.beginPath(); g.arc(e[0], e[1], 16 + 50 * kp, 0, 6.283); g.stroke() }
          E.css(plant, { left: (e[0] - 52) + 'px', top: (e[1] - 100) + 'px', opacity: String(kcool), transform: `scale(${.7 + .3 * kcool})`, transformOrigin: '50% 100%' });
        }
      }
    },
  };
});
