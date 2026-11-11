// @shot {"props": ["company", "ticker", "context", "figure", "unit", "stake"], "optional": ["kinetic", "aroll"], "anchors": ["in", "name", "chini", "sugar", "bet", "figure", "unit", "heat", "stake"]}
// MeltHook — generative-data hook (design language: the material itself resolves into the words).
// Sugar grains pour from above and settle into the company's letterforms, lowest grains first (BALRAMPUR, then CHINI,
// which means sugar); on "sugar" a pour builds a heap and SUGAR settles beside it; on "betting" the heap gives its grains
// to ₹3,080, which lands whole; on "plastic" the heap liquefies and flows up into one glossy hot-pink PLASTIC (the one
// whole-word impact); v2 (T47 turn): on "crore" a print head descends into the dark, the heap liquefies pink and the
// molten sugar-plastic is drawn up into its nozzle; on "plastic" the explainer's lab-white bed opens out of the nozzle line
// (PrintBed) and prints PLASTIC there. The hook keeps its own language to the end; it no longer drains into a level.
'use strict';
E.shot('MeltHook', ctx => {
  const { props: p, at, cam } = ctx, SW = E.SW, C = SW.C, hash = SW.hash;
  const N = ctx.next ? ctx.next.at.in : at.stake;                  // the print bed opens on "plastic"
  const NZ = { x: 850, y: 900 };                                    // the nozzle tip = the line the bed opens from (PrintBed LINE_Y, HX)
  // curves (studio/easing-library.json): gravity fall = accel-push, landings = snap-land / whip-land / glide-settle,
  // one impact-pop on PLASTIC, line-slide for tags, quick-standard for the rule, heavy-stop for the level, gather-exit out
  const fall = E.bez(.32, 0, .67, 0), land = E.bez(.08, .55, .2, 1), whipLand = E.bez(.16, 1, .3, 1), glide = E.bez(.2, 0, 0, 1);
  const pop = E.bez(.34, 1.3, .64, 1), line = E.bez(.25, .8, .25, 1), quick = E.bez(.4, 0, .2, 1), heavy = E.bez(.65, 0, .3, 1), gather = E.bez(.5, 0, .8, .4);
  const UNB = 'Unbounded, Inter, sans-serif';
  const L = 84;                                                     // flush-left column (asymmetric: never the centred stack)
  const fig = String(p.figure.display).replace(/\s*Cr$/i, '');      // ₹3,080 from figures:pla_capex_cr (never typed); CRORE is its tag
  const T_NAME = at.name - 0.9, T_CHINI = -0.32, T_SUGAR = 1.0;           // loop-1 (critic): the name is whole at frame 0, grains still pouring onto it
  const HEAP = { xc: 745, base: 1228, H: 300, W: 250 };
  let gc, lc, name, chini, tag, sugar, figEl, unit, rule, plastic, ready = false, G = {};
  const heap = [];
  const prof = u => Math.max(0, 1.06 - Math.sqrt(u * u + 0.012) - 0.06 * u * u);   // angle-of-repose slope, rounded crest
  for (let y = HEAP.base - HEAP.H; y <= HEAP.base; y += 9) for (let x = HEAP.xc - HEAP.W - 40; x <= HEAP.xc + HEAP.W + 40; x += 9) {
    const xx = x + (hash(x * 3 + y) - 0.5) * 9, yy = y + (hash(x + y * 5) - 0.5) * 9;
    const u = (xx - HEAP.xc) / (HEAP.W + 30), hgt = HEAP.H * prof(Math.abs(u)) * (0.94 + 0.12 * hash(Math.round(xx / 23)));
    const v = (HEAP.base - yy) / Math.max(1, hgt);
    if (v <= 1 && yy <= HEAP.base) heap.push({ x: xx, y: yy, v: Math.min(1, 0.55 * v + 0.45 * Math.abs(u) + 0.05), h: hash(heap.length + 7) });
  }
  const H0 = 0.62, H1 = at.sugar + 0.88;                             // loop-1 (critic): the heap pour starts at 0.3 s (first grains land 0.62 s)
  const heapLand = g => H0 + (H1 - H0) * g.v + g.h * 0.05;
  const word = (txt, fs, w, extra = '') => E.el(`<div class="abs" style="left:${L}px;top:0;font-family:${UNB};font-weight:${w};font-size:${fs}px;line-height:1;white-space:nowrap;transform-origin:0 0;opacity:0;font-feature-settings:normal;font-variant-numeric:normal;${extra}">${E.esc(txt)}</div>`);
  const sugarSkin = `color:${C.type};background:repeating-linear-gradient(118deg, ${C.type} 0 5px, rgba(${C.typeRGB},.74) 5px 7px, ${C.type} 7px 13px);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 8px 20px rgba(${C.g2RGB},.7))`;

  function init() {                                                  // needs the web font: sample once it is loaded
    const nm = SW.glyphs('mh-name', 'BALRAMPUR', { fs: 200, weight: 800, family: UNB, width: 800, left: L, top: 300, step: 8 });
    if (!nm) return false;
    const ch = SW.glyphs('mh-chini', 'CHINI', { fs: 200, weight: 800, family: UNB, width: 800, left: L, top: 300 + nm.h * 0.98, step: 9 });
    const su = SW.glyphs('mh-sugar', 'SUGAR', { fs: 84, weight: 800, family: UNB, scale: 1, left: L, top: 1128, step: 7 });
    const fg = SW.glyphs('mh-fig', fig, { fs: 200, weight: 800, family: UNB, width: 700, left: L, top: 0, step: 9 });
    const figTop = 300 + nm.h * 0.98 + ch.h + 70;
    fg.pts.forEach(q => { q.y += figTop }); fg.top = figTop;
    const pl = SW.glyphs('mh-plastic', p.stake, { fs: 200, weight: 900, family: UNB, width: 812, left: L, top: 1010, step: 18 });
    G = { nm, ch, su, fg, pl };
    const place = (el, gl, top) => E.css(el, { top: top + 'px', transform: `scale(${gl.s})` });
    place(name, nm, 300); place(chini, ch, 300 + nm.h * 0.98); place(figEl, fg, figTop); place(plastic, pl, 1010);
    E.css(sugar, { top: '1128px' });
    E.css(tag, { top: (300 + nm.h * 0.98 + ch.h + 4) + 'px' });
    E.css(unit, { top: (figTop + fg.h + 6) + 'px' });
    E.css(rule, { top: (figTop + fg.h - 6) + 'px', width: fg.w + 'px' });
    return (ready = true);
  }

  // grains of a word: lowest first, a slight left-to-right lean; each falls under gravity and settles
  function rainWord(g, gl, t0, dur, t, out) {
    for (const q of gl.pts) {
      const tl = t0 + dur * (0.68 * (1 - q.uy) + 0.32 * q.ux) + q.h * 0.06, fd = 0.28 + q.h * 0.1;
      if (t < tl - fd) continue;
      const k = E.P(t, tl - fd, tl), fh = 260 + q.h * 300;
      const y = q.y - fh * (1 - fall(k)), x = q.x + (1 - k) * (q.h - 0.5) * 40;
      const a = Math.min(1, k * 3) * (1 - out);
      if (a <= 0.01) continue;
      SW.grain(g, x, y, 7 + q.h * 3.5, q.h * 6.28 + (1 - k) * 3, a);
    }
  }

  return {
    z: 6,
    win: [-1e9, N + 0.36],
    keys: [[0, 478, 860, 1.0], [N - 0.02, 478, 860, 1.07]],         // a push from frame 0, one direction, held to the cut
    fast: [],
    events: [0, 0.3, at.name, 0.55, 1.0, at.chini, at.sugar, at.sugar + 0.45, at.bet, at.figure, at.unit, at.unit + 0.3, at.heat, at.heat + 0.1, N],
    build() {
      cam.append(E.el(`<svg width="0" height="0" style="position:absolute"><filter id="mh-goo" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 24 -10"/></filter></svg>`));
      gc = E.el(`<canvas class="abs" data-asset="sugar-grains" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
      lc = E.el(`<canvas class="abs" data-asset="molten-plastic" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px;filter:url(#mh-goo) drop-shadow(0 0 26px rgba(${C.accentRGB},.55))"></canvas>`);
      name = word('BALRAMPUR', 200, 800, sugarSkin); name.dataset.asset = 'name-crystal';
      chini = word('CHINI', 200, 800, sugarSkin); chini.dataset.asset = 'chini-crystal';
      tag = E.el(`<div class="abs" style="left:${L + 4}px;top:620px;overflow:hidden;height:46px"><div style="font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:34px;letter-spacing:.14em;color:rgba(${C.typeRGB},.72);white-space:nowrap">${E.esc(p.ticker)}</div></div>`);
      sugar = word(p.context, 84, 800, sugarSkin); sugar.dataset.asset = 'sugar-word';
      figEl = word(fig, 200, 800, sugarSkin); figEl.dataset.asset = 'figure-crystal';
      unit = E.el(`<div class="abs" style="left:${L + 4}px;top:900px;overflow:hidden;height:46px"><div style="font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:34px;letter-spacing:.16em;color:rgba(${C.typeRGB},.8);white-space:nowrap">${E.esc(p.unit)}</div></div>`);
      rule = E.el(`<div class="abs" data-asset="bet-rule" style="left:${L}px;top:900px;height:7px;border-radius:4px;background:${C.accent};transform-origin:0 50%;transform:scaleX(0);box-shadow:0 0 18px rgba(${C.accentRGB},.6)"></div>`);
      plastic = word(p.stake, 200, 900, `color:${C.accent};background:linear-gradient(180deg, rgba(${C.typeRGB},0) 8%, rgba(${C.typeRGB},.62) 22%, rgba(${C.typeRGB},0) 40%), linear-gradient(180deg, ${C.accent} 0%, ${C.accent} 62%, ${C.g1} 150%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 0 30px rgba(${C.accentRGB},.6)) drop-shadow(0 10px 24px rgba(${C.g2RGB},.8))`);
      plastic.dataset.asset = 'plastic-word';
      cam.append(gc, name, chini, tag, sugar, figEl, unit, lc);
    },
    render(t) {
      if (!ready && !init()) return;
      const g = gc.getContext('2d'), l = lc.getContext('2d');
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920);
      l.setTransform(1, 0, 0, 1, 0, 0); l.clearRect(0, 0, 1080, 1920);
      const exitK = 0;                                                  // nothing leaves: the print bed splits the frame open over it
      const exitCss = { opacity: 1 - exitK, filter: `blur(${exitK * 14}px) drop-shadow(0 8px 20px rgba(${C.g2RGB},.7))` };

      // --- loop-1 (critic): a molasses pool along the foot balances 0–2.5 s; the grains' run-off; it melts into the pink pool
      const cara = 1 - glide(E.P(t, at.heat - 0.05, at.stake + 0.12));
      if (cara > 0.01) {
        const cy = E.lerp(1452, 1318, glide(E.P(t, 0, 2.6)));
        g.globalAlpha = cara; g.beginPath(); g.moveTo(-20, 1920); g.lineTo(-20, cy);
        for (let x = -20; x <= 1100; x += 12) g.lineTo(x, cy + SW.poolTop(x, t, 7));
        g.lineTo(1100, 1920); g.closePath();
        const gr = g.createLinearGradient(0, cy - 10, 0, 1920);
        gr.addColorStop(0, 'rgba(168,92,42,.95)'); gr.addColorStop(0.07, 'rgba(116,58,26,.92)'); gr.addColorStop(0.45, `rgba(${C.g0RGB},.95)`); gr.addColorStop(1, C.g1);
        g.fillStyle = gr; g.fill();
        g.beginPath(); for (let x = -20; x <= 1100; x += 12) { const yy = cy + SW.poolTop(x, t, 7); x === -20 ? g.moveTo(x, yy) : g.lineTo(x, yy) }
        g.strokeStyle = `rgba(${C.typeRGB},.32)`; g.lineWidth = 3; g.stroke(); g.globalAlpha = 1;
      }

      // --- the company: grains settle into BALRAMPUR (already mostly built at frame 0), then CHINI on its word
      rainWord(g, G.nm, T_NAME, 0.78, t, glide(E.P(t, 0.42, 0.7)));
      rainWord(g, G.ch, T_CHINI, 0.5, t, glide(E.P(t, 0.45, 0.75)));
      const nK = 1, cK = 1;                                              // whole from frame 0 (thumbnail test)
      const glint = glide(E.P(t, at.chini - 0.06, at.chini + 0.34));      // "chini" (sugar): a light sweep through the crystal skin on its word
      E.css(chini, { backgroundPosition: `${glint * 120}px 0` });
      E.css(name, { opacity: nK * (1 - exitK), filter: `blur(${(1 - nK) * 8 + exitK * 14}px) drop-shadow(0 8px 20px rgba(${C.g2RGB},.7))`, transform: `translateY(${-exitK * 40}px) scale(${G.nm.s})` });
      E.css(chini, { opacity: cK * (1 - exitK), filter: `blur(${(1 - cK) * 8 + exitK * 14}px) drop-shadow(0 8px 20px rgba(${C.g2RGB},.7))`, transform: `translateY(${-exitK * 40}px) scale(${G.ch.s})` });
      const tk = line(E.P(t, 0.55, 0.79));                               // loop-1: ticker up by ~0.6 s
      E.css(tag.firstChild, { transform: `translateY(${(1 - tk) * 40}px)` }); E.css(tag, { opacity: (tk > 0 ? 1 : 0) * (1 - exitK) });

      // --- SUGAR: the pour builds a heap; the word settles beside it, then crumbles on "betting"
      const crumble = E.P(t, at.bet, at.bet + 0.34);
      if (t < at.bet) rainWord(g, G.su, T_SUGAR, at.sugar - T_SUGAR - 0.08, t, glide(E.P(t, at.sugar + 0.2, at.sugar + 0.42)));   // SUGAR builds from 1.0 s, whole on its word
      else if (crumble < 1) for (const q of G.su.pts) {
        const k = fall(E.P(t, at.bet + q.h * 0.08, at.bet + 0.26 + q.h * 0.08));
        SW.grain(g, q.x + k * (q.h - 0.3) * 60, q.y + k * (HEAP.base - q.y), 6 + q.h * 2, q.h * 6.28 + k * 2, 1 - crumble);
      }
      const sK = glide(E.P(t, at.sugar - 0.2, at.sugar + 0.06)) * (1 - glide(E.P(t, at.bet - 0.02, at.bet + 0.08)));
      E.css(sugar, { opacity: sK, filter: `blur(${(1 - sK) * 6}px) drop-shadow(0 8px 20px rgba(${C.g2RGB},.7))` });

      // heap grains: pour from above the right edge, cone grows self-similarly; some leave for the figure, the rest melt
      const heat = E.P(t, at.unit, at.heat + 0.06), melt0 = at.heat - 0.02, meltA = 1 - glide(E.P(t, melt0, melt0 + 0.09));
      const nf = G.fg.pts.length, used = new Set();
      for (let i = 0; i < nf; i++) used.add((i * 7) % heap.length);
      if (t < melt0 + 0.1) heap.forEach((q, j) => {
        const tl = heapLand(q), fd = 0.36;
        if (t < tl - fd) return;
        if (used.has(j) && t > at.figure - 0.24) return;               // this grain flew into the figure
        const k = E.P(t, tl - fd, tl), sx = 958 + (q.h - 0.5) * 18;
        const x = E.lerp(sx, q.x, land(k)), y = E.lerp(-40, q.y, fall(k));
        const sh = heat * Math.sin(t * 47 + j) * 1.2;
        const tint = heat > 0.45 ? `rgb(${C.typeRGB.split(',').map((v, i2) => Math.round(E.lerp(+v, +C.accentRGB.split(',')[i2], (heat - 0.45) * 0.6))).join(',')})` : null;
        SW.grain(g, x + sh, y, 6 + q.h * 3, q.h * 6.28 + (1 - k) * 4, Math.min(1, k * 4) * meltA, tint);
      });
      // heat: pink rises from under the heap (the accent arrives last)
      if (heat > 0 && t < N) {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = heavy(heat) * 0.55 * (1 - E.P(t, at.stake + 0.2, at.stake + 0.8));
        const r = g.createRadialGradient(HEAP.xc, HEAP.base + 30, 0, HEAP.xc, HEAP.base + 30, 430);
        r.addColorStop(0, `rgba(${C.accentRGB},.9)`); r.addColorStop(1, `rgba(${C.accentRGB},0)`);
        g.fillStyle = r; g.fillRect(HEAP.xc - 430, HEAP.base - 400, 860, 860);
      }

      // --- ₹3,080: the heap gives its grains, which land whole on the spoken figure
      for (let i = 0; i < nf; i++) {
        const q = G.fg.pts[i], src = heap[(i * 7) % heap.length];
        const td = at.figure - 0.23 + q.h * 0.05, ta = at.figure - 0.07 + hash(i + 3) * 0.06;
        if (t < td || t > at.figure + 0.24) continue;
        const k = whipLand(E.P(t, td, ta));
        const x = E.lerp(src.x, q.x, k), y = E.lerp(src.y, q.y, k) - Math.sin(Math.PI * k) * 90;
        SW.grain(g, x, y, 6 + q.h * 3, q.h * 6.28 + (1 - k) * 5, 1 - E.P(t, at.figure + 0.06, at.figure + 0.24));
      }
      const fK = glide(E.P(t, at.figure - 0.05, at.figure + 0.04));
      E.css(figEl, { opacity: fK * (1 - exitK), filter: `blur(${(1 - fK) * 6 + exitK * 14}px) drop-shadow(0 8px 20px rgba(${C.g2RGB},.7))`, transform: `translateY(${-exitK * 40}px) scale(${G.fg.s})` });
      const uK = line(E.P(t, at.unit, at.unit + 0.24));
      E.css(unit.firstChild, { transform: `translateY(${(1 - uK) * 40}px)` }); E.css(unit, { opacity: (uK > 0 ? 1 : 0) * (1 - exitK) });
      
      // --- the turn: a print head travels in on "crore"; the heap liquefies pink and is drawn up into its nozzle
      const nzK = heavy(E.P(t, at.unit + 0.02, at.heat - 0.04));
      if (nzK > 0) {
        const hx = E.lerp(1240, NZ.x, nzK), hy = NZ.y,                   // X-axis travel in from the right edge (never crosses the name)
          glow = heavy(heat) * (0.8 + 0.2 * Math.sin(t * 31));
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
        const r = g.createRadialGradient(hx, hy, 0, hx, hy, 90); r.addColorStop(0, `rgba(${C.accentRGB},${0.8 * glow})`); r.addColorStop(1, `rgba(${C.accentRGB},0)`);
        g.fillStyle = r; g.fillRect(hx - 90, hy - 90, 180, 180);
        g.strokeStyle = `rgba(${C.typeRGB},.85)`; g.lineWidth = 2.5; g.lineJoin = 'round';
        g.beginPath(); g.moveTo(hx - 6, hy - 3); g.lineTo(hx + 6, hy - 3); g.lineTo(hx + 15, hy - 26); g.lineTo(hx - 15, hy - 26); g.closePath(); g.stroke();
        g.strokeRect(hx - 36, hy - 76, 72, 50);
        for (let f = 0; f < 5; f++) g.strokeRect(hx - 28, hy - 88 - f * 12, 56, 6);
        g.strokeRect(hx - 40, hy - 160, 80, 14);
        g.beginPath(); g.moveTo(hx, hy - 160); g.lineTo(hx, hy - 230); g.stroke();
        g.fillStyle = `rgba(${C.accentRGB},${0.5 + 0.5 * glow})`; g.fillRect(hx - 36, hy - 40, 72, 5);
      }
      const liqA = glide(E.P(t, melt0 - 0.03, melt0 + 0.05));
      if (liqA > 0.01 && t < N + 0.36) {
        l.fillStyle = C.accent;
        const suck0 = melt0 + 0.05, suck1 = N - 0.01;                // the stream runs from the crest first, the foot last
        for (let j = 0, b = 0; j < heap.length; j += 2, b++) {
          const q = heap[j];
          if (used.has(j)) continue;
          const sl = heavy(E.P(t, melt0, melt0 + 0.1));
          const sx = q.x, sy = q.y + (HEAP.base - q.y) * 0.55 * sl;
          const ts = E.lerp(suck0, suck1 - 0.07, 0.7 * (1 - (HEAP.base - q.y) / HEAP.H) + 0.3 * q.h);
          const fk = fall(E.P(t, ts, ts + 0.07));
          if (fk >= 1) continue;                                      // drawn into the nozzle
          const x = E.lerp(sx, NZ.x + (q.h - 0.5) * 6, fk), y = E.lerp(sy, NZ.y + 4, fk) - Math.sin(Math.PI * fk) * 30;
          const grow = glide(E.P(t, melt0 - 0.03, melt0 + 0.1));       // crystals swell and merge into liquid
          l.globalAlpha = liqA; l.beginPath(); l.arc(x, y, ((5 + 10 * grow) + q.h * 5 * grow) * (1 - 0.7 * fk), 0, 6.283); l.fill();
        }
        // the filament stream: a thick pink thread from the heap into the tip while it drinks
        const th = glide(E.P(t, suck0, suck0 + 0.04)) * (1 - E.P(t, suck1 - 0.03, suck1 + 0.02));
        if (th > 0) { l.globalAlpha = 1; l.strokeStyle = C.accent; l.lineWidth = 6 + 14 * th; l.lineCap = 'round';
          l.beginPath(); l.moveTo(HEAP.xc + 20, HEAP.base - HEAP.H * 0.4 * (1 - E.P(t, suck0, suck1))); l.quadraticCurveTo(NZ.x - 20, NZ.y + 120, NZ.x, NZ.y + 4); l.stroke() }
      }
    },
  };
});
