// @shot {"props": ["kicker", "head", "accent", "meterTag", "rowA", "rowB", "priceA", "priceB", "buyers", "sub", "rehook"], "anchors": ["in", "one", "flood", "sub", "rehook"]}
// PlinkoBoard: carousel slide 3 (BODY 1 · the WILD slide, look `plinko-poster-print`). A flat screen-print poster in the
// editor's palette (royal navy · poster red · butter cream, 2026-11-18): a pin-board where first ONE chute (one maker)
// drops pills and a cream price card reads the generic's price with one maker (75–85% of the brand's); then all ten chutes
// open, the board floods, almost every pill lands in just THREE red cups (the buying groups, ~80%) and the card's big
// number drops to 20–30%. India's pills are butter yellow (61% of them). Paper grain + a slightly offset red print layer.
// Every ball's path is precomputed at build from a seeded random walk (pure function of t). Canvas at device pixel ratio.
'use strict';
E.shot('PlinkoBoard', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 6.6;
  const C = { navy: '#12318F', navyD: '#0C2470', navyL: '#1D40A6', red: '#DA3B37', redRGB: '218,59,55', cream: '#FBEBA6', creamRGB: '251,235,166', paper: '#F7F1E1', type: '#FBF1CC', typeRGB: '251,241,204', yel: '#FFD95C' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), snap = E.bez(.34, 1.45, .64, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 1", BODY = "Satoshi, Inter, sans-serif";
  // board geometry (slide px)
  const BX0 = 72, BX1 = 640, BY0 = 432, BY1 = 902, CX = (BX0 + BX1) / 2;
  const R = 11, DX = 40, ROW0 = 512, DY = 29, NC = 13, BR = 6.4;
  const CUPW = 142, CUP0 = CX - CUPW * 1.5, CUPY = 836, FLOOR = 892;
  const CH = Array.from({ length: 10 }, (_, k) => CX + (k - 4.5) * 50);  // chute x
  const HOP = .082, DROP = .13;
  let cv, cx2, dpr, balls = [], pegHits = new Map(), sprites = {}, binFill = {}, els = {};

  const pegX = (r, c) => CX + (c - (NC - 1) / 2 + (r % 2 ? .5 : 0)) * DX;
  const binOf = x => x < CUP0 ? 'L' : x >= CUP0 + 3 * CUPW ? 'R' : String(Math.floor((x - CUP0) / CUPW));

  function plan() {
    const rnd = E.rng(911), spawns = [];
    for (let i = 0; i < 7; i++) spawns.push([T0 + .95 + i * .3, 4, 'saf']);                     // one maker
    const NB = 150;
    for (let i = 0; i < NB; i++) { const c = (i * 7 + Math.floor(i / 10)) % 10; spawns.push([at.flood + i * (2.25 / NB) + rnd() * .01, c, rnd() < .61 ? 'saf' : rnd() < .55 ? 'peri' : 'white']) }
    for (const [ts, ch, col] of spawns) {
      const x0 = pegX(0, Math.round((CH[ch] - pegX(0, 0)) / DX));
      // target: a cup 80% of the time, a gutter otherwise (the share the three groups buy)
      let tx;
      if (rnd() < p.buyers.value / 100) tx = CUP0 + (Math.floor(rnd() * 3) + .15 + rnd() * .7) * CUPW;
      else tx = rnd() < .5 ? BX0 + 14 + rnd() * (CUP0 - BX0 - 24) : CUP0 + 3 * CUPW + 10 + rnd() * (BX1 - CUP0 - 3 * CUPW - 24);
      let m = Math.round((tx - x0) / (DX / 2)); if ((m + R) % 2) m += m < 0 ? 1 : -1; m = Math.max(-R, Math.min(R, m));
      let seq, xs, tries = 0;
      do {
        seq = Array(R).fill(-1); const nR = (R + m) / 2; for (let k = 0; k < nR; k++) seq[k] = 1;
        for (let k = R - 1; k > 0; k--) { const j = Math.floor(rnd() * (k + 1)); [seq[k], seq[j]] = [seq[j], seq[k]] }
        xs = [x0]; for (const d of seq) xs.push(xs[xs.length - 1] + d * DX / 2);
      } while (xs.some(x => x < BX0 + 16 || x > BX1 - 16) && ++tries < 30);
      const t1 = ts + DROP, tEnd = t1 + R * HOP, xf = xs[R], bin = binOf(xf);
      xs.slice(0, R).forEach((x, r) => { const key = r * 100 + Math.round((x - pegX(r, 0)) / DX); (pegHits.get(key) || pegHits.set(key, []).get(key)).push(t1 + r * HOP) });
      const idx = (binFill[bin] = (binFill[bin] || 0) + 1) - 1;
      const bx0 = bin === 'L' ? BX0 + 8 : bin === 'R' ? CUP0 + 3 * CUPW + 6 : CUP0 + (+bin) * CUPW + 10, bw = bin === 'L' ? CUP0 - BX0 - 14 : bin === 'R' ? BX1 - CUP0 - 3 * CUPW - 14 : CUPW - 20;
      const per = Math.max(1, Math.floor(bw / (BR * 2 + 1))), row = Math.floor(idx / per), colI = idx % per;
      const px = bx0 + BR + (colI + (row % 2 ? .5 : 0)) * (bw - 2 * BR) / Math.max(1, per - .5), py = FLOOR - BR - row * BR * 1.8;
      const fall = Math.sqrt(2 * Math.max(10, py - (ROW0 + (R - 1) * DY)) / 2600);
      balls.push({ ts, x0: CH[ch], xs, t1, tEnd, px, py, fall, col, bin });
    }
  }

  function sprite(fill, r, shade, ring) {                                 // a flat printed dot (pre-rendered at device scale), no glow
    const pad = 3, sz = Math.ceil((r + pad) * 2 * dpr), c = document.createElement('canvas'); c.width = c.height = sz; const x = c.getContext('2d'), h = sz / 2;
    x.fillStyle = 'rgba(8,22,80,.35)'; x.beginPath(); x.arc(h + 1.4 * dpr, h + 1.8 * dpr, r * dpr, 0, Math.PI * 2); x.fill();     // print shadow
    x.fillStyle = fill; x.beginPath(); x.arc(h, h, r * dpr, 0, Math.PI * 2); x.fill();
    if (shade) { x.fillStyle = shade; x.beginPath(); x.arc(h + r * .25 * dpr, h + r * .25 * dpr, r * .78 * dpr, 0, Math.PI * 2); x.globalCompositeOperation = 'source-atop'; x.fill(); x.globalCompositeOperation = 'source-over' }
    if (ring) { x.strokeStyle = ring; x.lineWidth = 1.2 * dpr; x.beginPath(); x.arc(h, h, r * dpr - .6 * dpr, 0, Math.PI * 2); x.stroke() }
    x.fillStyle = 'rgba(255,255,255,.55)'; x.beginPath(); x.arc(h - r * .35 * dpr, h - r * .38 * dpr, r * .28 * dpr, 0, Math.PI * 2); x.fill();
    return { c, half: sz / 2 / dpr };
  }

  let grain;
  function makeGrain() {                                                   // paper tooth: seeded speckle, drawn once
    const W = 540 * dpr, c = document.createElement('canvas'); c.width = c.height = W; const x = c.getContext('2d'), id = x.createImageData(W, W), rnd = E.rng(4242);
    for (let i = 0; i < id.data.length; i += 4) { const v = rnd(); const a = v > .985 ? 70 : v < .02 ? 40 : 0; id.data[i] = id.data[i + 1] = id.data[i + 2] = v > .5 ? 255 : 0; id.data[i + 3] = a }
    x.putImageData(id, 0, 0); return c;
  }

  function rr(x, y, w, h, r) { cx2.beginPath(); cx2.roundRect(x, y, w, h, r) }

  function drawStatic(t) {
    const X = cx2;
    // big flat poster circles behind everything (the screen-print backdrop), breathing very slowly: ambient
    X.save(); const br = 1 + .01 * Math.sin(t * .8);
    X.fillStyle = C.navyL; X.beginPath(); X.arc(930, 250, 300 * br, 0, Math.PI * 2); X.fill();
    X.fillStyle = 'rgba(218,59,55,.16)'; X.beginPath(); X.arc(-40, 1240, 330 * br, 0, Math.PI * 2); X.fill();
    X.restore();
    // the board: a cream-outlined panel, its red print layer offset 6 px (misregistration)
    X.save(); rr(BX0 + 7, BY0 + 7, BX1 - BX0, BY1 - BY0, 22); X.fillStyle = C.red; X.fill(); X.restore();
    X.save(); rr(BX0, BY0, BX1 - BX0, BY1 - BY0, 22); X.fillStyle = C.navyD; X.fill(); X.strokeStyle = C.cream; X.lineWidth = 3; X.stroke(); X.restore();
    // the price card: cream, flat, with the same offset red layer
    X.save(); rr(672 + 7, BY0 + 7, 1008 - 672, BY1 - BY0, 22); X.fillStyle = C.red; X.fill(); X.restore();
    X.save(); rr(672, BY0, 1008 - 672, BY1 - BY0, 22); X.fillStyle = C.cream; X.fill(); X.restore();
  }

  function drawCups(t, front) {
    const X = cx2;
    for (let k = 0; k < 3; k++) {
      const x = CUP0 + k * CUPW + 6, w = CUPW - 12;
      X.save();
      X.beginPath(); X.moveTo(x - 6, CUPY); X.lineTo(x + 6, FLOOR + 4); X.lineTo(x + w - 6, FLOOR + 4); X.lineTo(x + w + 6, CUPY);
      if (!front) { X.closePath(); X.fillStyle = C.red; X.fill() }
      else { X.strokeStyle = C.cream; X.lineWidth = 3; X.lineJoin = 'round'; X.stroke() }
      X.restore();
    }
  }

  function pos(b, t) {
    if (t < b.ts) return null;
    if (t < b.t1) { const u = (t - b.ts) / DROP; return [b.x0 + (b.xs[0] - b.x0) * u, 470 + (ROW0 - BR - 4 - 470) * u * u] }
    if (t < b.tEnd) {
      const f = (t - b.t1) / HOP, r = Math.floor(f), u = f - r, xa = b.xs[r], xb = b.xs[r + 1];
      const ya = ROW0 + r * DY - BR - 4, yb = ROW0 + (r + 1) * DY - BR - 4;
      return [xa + (xb - xa) * u, ya + (yb - ya) * u - Math.sin(u * Math.PI) * 9 * (1 - r / R * .5)];
    }
    const u = Math.min(1, (t - b.tEnd) / b.fall), x1 = b.xs[R], y1 = ROW0 + R * DY - BR - 4;
    const settleB = u >= 1 ? Math.exp(-(t - b.tEnd - b.fall) * 14) * Math.sin((t - b.tEnd - b.fall) * 40) * 2 : 0;
    return [x1 + (b.px - x1) * out(u), y1 + (b.py - y1) * u * u - settleB];
  }

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .4, at.one, at.one + 1, at.flood, at.flood + .8, at.flood + 1.6, at.sub, at.rehook, N - 1],
    build() {
      dpr = window.devicePixelRatio || 1;
      layer.appendChild(E.el(`<div class="abs" data-asset="navy-poster-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:linear-gradient(180deg, #1436A0, #12318F 35%, #112E88 70%, #0F2A80)"></div>`));
      cv = E.el(`<canvas class="abs" data-asset="plinko-board" width="${1080 * dpr}" height="${1350 * dpr}" style="left:0;top:${BAND}px;width:1080px;height:1350px;z-index:2"></canvas>`);
      layer.appendChild(cv); cx2 = cv.getContext('2d');
      sprites = { saf: sprite('#FFD95C', BR, '#F2C23A', null), peri: sprite('#F7F1E1', BR, '#E6DCC4', null), white: sprite('#F7F1E1', BR, '#E6DCC4', null),
        peg: sprite('#FBEBA6', 3.4, null, null), pegHot: sprite('#DA3B37', 4.6, null, '#FBEBA6'), chute: sprite('#FFD95C', 4.5, null, null) };
      grain = makeGrain();
      plan();
      // copy
      const add = (html, top, css, left = 72) => { const e = E.el(`<div class="abs" style="left:${left}px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;${css}">${html}</div>`); layer.appendChild(e); return e };
      els.kick = add(E.esc(p.kicker), 150, `font:600 28px ${BODY};color:rgba(${C.typeRGB},.8)`);
      els.h1 = add(E.esc(p.head[0]), 206, `font-family:${HEAD};${HVAR};font-weight:800;font-size:96px;line-height:1.02;color:${C.type}`);
      els.h2 = add(E.esc(p.head[1]).replace(E.esc(p.accent), `<span style="position:relative;display:inline-block">${E.esc(p.accent)}<svg data-swash viewBox="0 0 300 30" preserveAspectRatio="none" style="position:absolute;left:-4px;bottom:-10px;width:calc(100% + 8px);height:22px;overflow:visible"><path d="M4 18 C 70 4, 180 2, 296 14" fill="none" stroke="${C.red}" stroke-width="11" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg></span>`), 308, `font-family:${HEAD};${HVAR};font-weight:800;font-size:96px;line-height:1.02;color:${C.type}`);
      els.swash = els.h2.querySelector('[data-swash] path');
      const led = `font-family:${HEAD};${HVAR};font-weight:900;line-height:.95`;
      els.mtag = add(E.esc(p.meterTag), 458, `font:700 28px ${BODY};white-space:normal;width:280px;line-height:1.15;color:${C.navy}`, 700);
      els.aLab = add(E.esc(p.rowA), 540, `font:700 28px ${BODY};color:${C.navy}`, 700);
      els.aVal = add(E.esc(p.priceA.display), 576, `${led};font-size:44px;color:${C.navy};transform-origin:0 0`, 700);
      els.aBar = add('', 636, `width:272px;height:12px;border-radius:6px;background:rgba(18,49,143,.14);overflow:hidden`, 704);
      els.aBar.innerHTML = `<div style="position:absolute;left:${272 * .75}px;width:${272 * .10}px;top:0;height:12px;background:${C.navy}"></div>`;
      els.bLab = add(E.esc(p.rowB), 704, `font:700 28px ${BODY};color:${C.navy}`, 700);
      els.bVal = add(E.esc(p.priceB.display), 744, `${led};font-size:44px;color:${C.red}`, 700);
      els.bVal.dataset.hero = '1';
      els.bBar = add('', 836, `width:272px;height:12px;border-radius:6px;background:rgba(18,49,143,.14);overflow:hidden`, 704);
      els.bBar.innerHTML = `<div style="position:absolute;left:${272 * .20}px;width:${272 * .10}px;top:0;height:12px;background:${C.red}"></div>`;
      els.scale = add('', 852, `width:272px;display:flex;justify-content:space-between;font:600 28px ${BODY};color:rgba(18,49,143,.6)`, 704);
      els.scale.innerHTML = `<span>0</span><span>brand price</span>`;
      const fig = `<span style="font-family:${HEAD};${HVAR};font-weight:800;color:${C.yel}">${E.esc(p.buyers.display)}</span>`;
      const words = p.sub.split(' ').map(w => w === '{buyers}' ? fig : E.esc(w));
      els.sub = add(words.map(w => `<span style="opacity:0">${w}</span>`).join(' '), 928, `font:700 44px ${BODY};line-height:1.15;color:${C.type};white-space:normal;width:880px;text-wrap:balance`);
      els.subW = [...els.sub.children].filter(x => x.parentElement === els.sub);
      els.r1 = add(E.esc(p.rehook[0]), 1068, `font:700 44px ${BODY};color:rgba(${C.typeRGB},.7)`);
      els.r2 = add(E.esc(p.rehook[1]), 1120, `font:700 44px ${BODY};color:${C.yel}`);
    },
    render(t) {
      const enter = (el, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };
      enter(els.kick, T0); enter(els.h1, T0 + .2); enter(els.h2, T0 + .4);
      els.swash.setAttribute('stroke-dashoffset', String(1 - out(E.P(t, T0 + .75, T0 + 1.25))));
      enter(els.mtag, at.one - .2); enter(els.aLab, at.one); enter(els.aVal, at.one + .1); enter(els.aBar, at.one + .2);
      enter(els.bLab, at.flood + 1.1); enter(els.bBar, at.flood + 1.3); enter(els.scale, at.one + .3);
      const kb = snap(E.P(t, at.flood + 1.2, at.flood + 1.6));               // the big readout lands whole, one impact
      E.css(els.bVal, { opacity: String(Math.min(1, kb * 1.4)), transform: `scale(${(.86 + .14 * kb).toFixed(4)})`, transformOrigin: '0 50%' });
      const dim = out(E.P(t, at.flood + 1.1, at.flood + 1.6));               // the one-maker price dims once the flood lands
      els.aVal.style.opacity = String(Math.min(+els.aVal.style.opacity, 1 - .55 * dim));
      els.sub.style.opacity = t >= at.sub ? '1' : '0';
      els.subW.forEach((w, i) => { w.style.opacity = String(out(E.P(t, at.sub + i * .085, at.sub + i * .085 + .3))) });
      enter(els.r1, at.rehook); enter(els.r2, at.rehook + .35);
      // canvas
      const X = cx2; X.setTransform(dpr, 0, 0, dpr, 0, 0); X.clearRect(0, 0, 1080, 1350);
      drawStatic(t);
      X.save(); rr(BX0, BY0, BX1 - BX0, BY1 - BY0, 26); X.clip();
      for (let r = 0; r < R; r++) for (let c = 0; c < NC - (r % 2); c++) {   // pegs, flashing when struck
        const x = pegX(r, c), y = ROW0 + r * DY, hits = pegHits.get(r * 100 + c) || [];
        let f = 0; for (const h of hits) if (t >= h && t - h < .35) f = Math.max(f, Math.exp(-(t - h) * 9));
        X.drawImage(sprites.peg.c, x - sprites.peg.half, y - sprites.peg.half, sprites.peg.half * 2, sprites.peg.half * 2);
        if (f > .02) { X.globalAlpha = f; X.drawImage(sprites.pegHot.c, x - sprites.pegHot.half, y - sprites.pegHot.half, sprites.pegHot.half * 2, sprites.pegHot.half * 2); X.globalAlpha = 1 }
      }
      CH.forEach((x, k) => {                                                // ten chutes: one opens first, then all ten
        const open = k === 4 ? out(E.P(t, at.one - .3, at.one)) : out(E.P(t, at.flood - .25 + k * .02, at.flood + k * .02));
        X.save(); X.strokeStyle = open > .5 ? C.yel : `rgba(${C.creamRGB},.6)`; X.lineWidth = 4; X.lineCap = 'round';
        X.beginPath(); X.moveTo(x - 17, 448); X.lineTo(x - 7, 474); X.moveTo(x + 17, 448); X.lineTo(x + 7, 474); X.stroke(); X.restore();
        if (open > 0) { X.globalAlpha = open; X.drawImage(sprites.chute.c, x - sprites.chute.half, 466 - sprites.chute.half, sprites.chute.half * 2, sprites.chute.half * 2); X.globalAlpha = 1 }
      });
      drawCups(t, false);
      for (const b of balls) { const q = pos(b, t); if (!q) continue; const s = sprites[b.col]; X.drawImage(s.c, q[0] - s.half, q[1] - s.half, s.half * 2, s.half * 2) }
      drawCups(t, true);
      X.restore();
      X.save(); X.globalAlpha = .5; const gs = 540, ox = (Math.floor(t * 12) % 4) * 3; for (let gy = 0; gy < 1350; gy += gs) for (let gx2 = -ox; gx2 < 1080; gx2 += gs) X.drawImage(grain, gx2, gy, gs, gs); X.restore();
    },
  };
});
