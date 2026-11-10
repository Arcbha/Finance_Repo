// @shot {"props": ["stock", "bench", "benchLabel", "span", "verdict"], "optional": ["kinetic", "aroll", "explain", "logo"], "anchors": ["in", "up", "percent", "year", "bench", "but", "plant", "running"]}
// LevelRise — second frames. The hook's pink level is caught by a vessel: the walls rise out of it and the spill outside
// drains away. On "up" +52.2% lands whole and the level surges by the stock's own ratio (last/first close, prices.json);
// a thin slate Nifty tube beside it barely moves. On "but" the surface freezes and the pink drains to slate; the set block
// re-forms as the PLA plant (tank, saw-tooth hall, cold chimney) with the company's nameplate; on "running" NOT RUNNING YET.
// The A-roll spine starts here: chapter chips down the left edge and a sugar cube host that drops to each new chapter.
'use strict';
E.shot('LevelRise', ctx => {
  const { props: p, at, cam } = ctx, SW = E.SW, C = SW.C, hash = SW.hash;
  const T = at.in, NX = ctx.next ? ctx.next.at.in : T + 6;
  const glide = E.bez(.2, 0, 0, 1), land = E.bez(.08, .55, .2, 1), line = E.bez(.25, .8, .25, 1), quick = E.bez(.4, 0, .2, 1);
  const heavy = E.bez(.65, 0, .3, 1), gather = E.bez(.5, 0, .8, .4);
  const beadDrop = E.bez(.5, 1, .89, 1), scroll = E.bez(.25, .1, .25, 1);   // ig-DfKFK7RJdjl chapter hand-off (motion/spec.md)
  const UNB = 'Unbounded, Inter, sans-serif', SG = "'Space Grotesk', Inter, sans-serif";
  const V = { x0: 190, x1: 720, top: 560, bot: 1200, y0: 806 };              // the vessel; y0 = the hook's level
  const h0 = V.bot - V.y0, y1 = V.bot - h0 * (p.stock.last / p.stock.first); // level after the run, by the closes' ratio
  const NT = { x0: 772, x1: 856, top: 560 }, yN1 = V.bot - h0 * (p.bench.last / p.bench.first);
  const figTxt = E.fig(p.stock, 1), benchTxt = `${p.benchLabel} ${E.fig(p.bench, 1)}`;
  const SPX = 120, CHIP = n => 600 + (n - 1) * 95;   // loop-1: spine inside the 70 px safe edge, chips readable                            // spine x, chapter rows (beside the vessel, under the type)
  const plantTop = x => {                                                     // the plant's roofline
    if (x < 300) { const u = (x - 225) / 75; return 770 + (1 - Math.sqrt(Math.max(0, 1 - u * u))) * 46 }
    if (x < 620) { const u = ((x - 300) % 80) / 80; return 712 - 62 * u }
    if (x < 680) return 452;
    return 836;
  };
  const frost = Array.from({ length: 64 }, (_, i) => ({ x: V.x0 + hash(i * 3.1) * (V.x1 - V.x0), h: hash(i + 91), t: at.plant + 0.3 + hash(i * 1.7) * (NX - at.plant - 0.5) }));
  let cv, fig, yr, nchip, nrun, plate, spine, cube, chips = [], wins = [];
  const tagEl = (txt, col, extra = '') => E.el(`<div class="abs" style="overflow:hidden;height:42px;${extra}"><div style="font-family:${SG};font-weight:600;font-size:28px;letter-spacing:.14em;color:${col};white-space:nowrap">${E.esc(txt)}</div></div>`);
  return {
    z: 5,
    win: [T, NX + 0.45],
    keys: [[T, 478, 860, 1.0], [at.but, 478, 860, 1.025], [at.running - 0.1, 478, 860, 1.035], [NX, 478, 860, 1.075]],   // loop-1 (pacer): slow push through the tail
    fast: [],
    events: [T, T + 0.25, T + 0.5, at.up, at.up + 0.5, at.percent, at.year, at.bench, at.but, at.but + 0.3, at.plant - 0.3, at.plant, at.plant + 0.2, at.running, at.running + 0.6, NX - 0.4],
    build() {
      cv = E.el(`<canvas class="abs" data-asset="stock-vessel" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
      fig = E.el(`<div class="abs" data-asset="gain-figure" style="left:84px;top:300px;font-family:${UNB};font-weight:800;font-size:200px;line-height:1;white-space:nowrap;font-feature-settings:normal;font-variant-numeric:normal;transform-origin:0 0;color:${C.type};opacity:0">${E.esc(figTxt)}</div>`);
      yr = tagEl(p.span, `rgba(${C.typeRGB},.8)`, 'left:90px;top:0'); yr.dataset.asset = 'span-tag';
      nchip = E.el(`<div class="abs" data-asset="nifty-chip" style="right:${1080 - NT.x1}px;top:440px;text-align:right;font-family:${SG};font-weight:700;font-size:40px;line-height:1.05;letter-spacing:.02em;color:${C.counter};white-space:nowrap;opacity:0">${E.esc(p.benchLabel)}<br>${E.esc(E.fig(p.bench, 1))}</div>`);
      nrun = E.el(`<div class="abs" data-asset="verdict-cold" style="left:84px;top:270px;font-family:${UNB};font-weight:800;font-size:96px;line-height:1.1;color:${C.type};white-space:nowrap;transform-origin:0 0">${p.verdict.split(' ').map((w, i) => `<span style="display:inline-block;overflow:hidden;vertical-align:top;margin-right:${i === 0 ? 22 : 0}px"><span style="display:inline-block;transform:translateY(110%)">${E.esc(w)}</span></span>${i === 1 ? '<br>' : ''}`).join('')}</div>`);
      plate = E.el(`<div class="abs" data-asset="logo-plate" style="left:338px;top:1000px;width:300px;height:70px;display:flex;align-items:center;justify-content:center;opacity:0"><img src="${E.asset(p.logo || 'assets/logo-balrampur.png')}" style="width:250px;height:auto;filter:brightness(0) invert(.94) sepia(.18)"></div>`);
      spine = E.el(`<div class="abs" data-asset="chapter-spine" style="left:${SPX - 1}px;top:560px;width:2px;height:640px;background:rgba(${C.typeRGB},.16);transform-origin:50% 0;transform:scaleY(0)"></div>`);
      for (let n = 1; n <= 7; n++) {
        const c = E.el(`<div class="abs" data-asset="chapter-${n}" style="left:${SPX - 42}px;top:${CHIP(n) - 28}px;width:84px;height:56px;border-radius:28px;display:flex;align-items:center;justify-content:center;font-family:${SG};font-weight:700;font-size:40px;color:${C.g1};opacity:0"></div>`);
        chips.push(c);
      }
      cube = E.el(`<div class="abs" data-asset="sugar-cube" style="left:${SPX + 48}px;top:0;width:26px;height:26px;border-radius:5px;transform:rotate(12deg);box-shadow:inset -6px -6px 0 rgba(${C.g1RGB},.25), 0 6px 14px rgba(${C.g2RGB},.6)"></div>`);
      for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) wins.push(E.el(`<div class="abs" data-asset="${r || i ? 'plant-window' : 'plant-windows'}" style="left:${326 + i * 72}px;top:${790 + r * 92}px;width:38px;height:52px;border-radius:4px;background:rgba(${C.g2RGB},.75);border:2px solid rgba(${C.counterRGB},.95);opacity:0"></div>`));
      cam.append(cv, ...wins, plate, spine, ...chips, cube, fig, yr, nchip, nrun);
    },
    render(t) {
      const g = cv.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920);
      // the figure fits 720 px wide once the font is in (scale, never a new type size)
      if (!fig._s && document.fonts.check(`800 200px ${UNB}`)) fig._s = 720 / fig.offsetWidth;
      const fs = fig._s || 0.6;
      if (!nrun._s && document.fonts.check(`800 96px ${UNB}`)) { nrun._s = Math.min(1, 790 / nrun.offsetWidth); nrun.style.transform = `scale(${nrun._s})` }
      const butK = E.P(t, at.but, at.but + 0.22);                              // "but": everything warm leaves, the level freezes
      const outK = gather(butK);

      // --- the level: full width at the hook's height, then the vessel catches it and the spill outside drains
      const walls = glide(E.P(t, T, T + 0.42)), spill = heavy(E.P(t, T + 0.06, T + 0.56));
      const surge = glide(E.P(t, at.up, at.up + 0.85));
      const amp = (10 + 18 * Math.sin(Math.PI * Math.min(1, E.P(t, at.up, at.up + 0.9)))) * (1 - glide(butK));
      const freezeT = t < at.but ? t : at.but;                                  // the surface stops dead on "but"
      const lvl = E.lerp(V.y0, y1, surge);
      const morph = heavy(E.P(t, at.but + 0.46, at.plant + 0.42));
      if (spill < 1) SW.pool(g, E.lerp(V.y0, 1560, spill), t, 10, -20, 1100, C.accent);
      // inside the vessel
      g.save(); g.beginPath(); g.rect(V.x0, 0, V.x1 - V.x0, V.bot); g.clip();
      if (t < at.but + 0.46) {
        SW.pool(g, lvl, freezeT, amp, V.x0, V.x1, C.accent, V.bot);
        // the drain: slate fills down from the surface, the one hue swap of the reel
        const dr = heavy(E.P(t, at.but, at.but + 0.46));
        if (dr > 0) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
          g.beginPath(); g.moveTo(V.x0, lvl - 40); for (let x = V.x0; x <= V.x1; x += 12) g.lineTo(x, lvl + SW.poolTop(x, freezeT, amp)); g.lineTo(V.x1, E.lerp(lvl, V.bot, dr)); g.lineTo(V.x0, E.lerp(lvl, V.bot, dr)); g.closePath();
          g.fillStyle = C.g1; g.fill(); g.fillStyle = `rgba(${C.counterRGB},.3)`; g.fill() }        // cold: dark molasses under a slate film
      }
      g.restore();
      // the set block re-forms as the plant: the roofline morphs from the level to tank / hall / chimney
      if (t >= at.but + 0.46) {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
        g.beginPath(); g.moveTo(V.x0, V.bot);
        for (let x = V.x0; x <= V.x1; x += 4) g.lineTo(x, E.lerp(lvl, plantTop(x), morph));
        g.lineTo(V.x1, V.bot); g.closePath();
        g.fillStyle = C.g1; g.fill(); g.fillStyle = `rgba(${C.counterRGB},${E.lerp(0.3, 0.42, morph)})`; g.fill();   // loop-1: the plant reads (slate body, bright edge)
        g.strokeStyle = `rgba(${C.typeRGB},.55)`; g.lineWidth = 7; g.globalAlpha = morph * 0.35; g.stroke();
        g.strokeStyle = C.counter; g.lineWidth = 4; g.globalAlpha = Math.max(0.6, morph); g.stroke(); g.globalAlpha = 1;
        // a dead ember at the chimney mouth: the heat that isn't there yet, guttering
        const em = glide(E.P(t, at.plant + 0.3, at.plant + 0.7)) * (0.55 + 0.25 * Math.sin(t * 9.1) * Math.sin(t * 3.7)) * (1 - 0.5 * E.P(t, at.running, NX));
        if (em > 0.01) { const er = g.createRadialGradient(650, 446, 0, 650, 446, 54); er.addColorStop(0, `rgba(${C.accentRGB},${0.8 * em})`); er.addColorStop(0.35, `rgba(${C.accentRGB},${0.25 * em})`); er.addColorStop(1, `rgba(${C.accentRGB},0)`);
          g.fillStyle = er; g.fillRect(596, 392, 108, 108); }
      }
      // vessel walls rise out of the pool (cream hairlines + two level ticks); they become the plant's walls
      g.setTransform(1, 0, 0, 1, 0, 0);
      const wy = E.lerp(V.bot, V.top, walls);
      g.strokeStyle = `rgba(${C.typeRGB},${0.5 * (1 - morph)})`; g.lineWidth = 3;
      g.beginPath(); g.moveTo(V.x0, V.bot); g.lineTo(V.x0, wy); g.moveTo(V.x1, V.bot); g.lineTo(V.x1, wy); g.moveTo(V.x0, V.bot); g.lineTo(V.x0 + (V.x1 - V.x0) * walls, V.bot); g.stroke();
      const tk = quick(E.P(t, at.up + 0.5, at.up + 0.75)) * (1 - outK);
      g.strokeStyle = `rgba(${C.typeRGB},${0.6 * tk})`; g.lineWidth = 2;
      g.beginPath(); g.moveTo(V.x1 + 8, V.y0); g.lineTo(V.x1 + 8 + 26 * tk, V.y0); g.moveTo(V.x1 + 8, y1); g.lineTo(V.x1 + 8 + 26 * tk, y1); g.stroke();
      // the benchmark: a thin slate tube that barely moves
      const nt = quick(E.P(t, at.percent, at.percent + 0.3)) * (1 - outK);
      if (nt > 0) {
        const ny = E.lerp(V.y0, yN1, glide(E.P(t, at.year, at.year + 0.6)));
        g.globalAlpha = nt; g.fillStyle = `rgba(${C.counterRGB},.55)`; g.fillRect(NT.x0, ny, NT.x1 - NT.x0, V.bot - ny);
        g.strokeStyle = C.counter; g.lineWidth = 2; g.beginPath();
        g.moveTo(NT.x0, V.bot); g.lineTo(NT.x0, E.lerp(V.bot, NT.top, nt)); g.moveTo(NT.x1, V.bot); g.lineTo(NT.x1, E.lerp(V.bot, NT.top, nt)); g.moveTo(NT.x0, V.bot); g.lineTo(NT.x1, V.bot); g.stroke();
        g.globalAlpha = 1;
      }
      // frost: the sugar comes back as cold crystals along the dead roofline (the hold's live element)
      for (const f of frost) {
        const a = glide(E.P(t, f.t, f.t + 0.25)); if (a <= 0) continue;
        SW.grain(g, f.x, plantTop(f.x) - 4 - f.h * 10, 4 + f.h * 4, f.h * 6.28, a * 0.85, `rgba(${C.typeRGB},.75)`);
      }

      // --- type
      const fK = land(E.P(t, at.up - 0.04, at.up + 0.26));
      E.css(fig, { opacity: fK * (1 - outK), transform: `translateX(${(1 - fK) * -28 - outK * 30}px) scale(${fs})`, filter: `blur(${(1 - fK) * 10 + outK * 12}px)` });
      E.css(yr, { top: (300 + 200 * fs * 0.98 + 8) + 'px', opacity: (p.span && t >= at.year - 0.04 ? 1 : 0) * (1 - outK) });
      E.css(yr.firstChild, { transform: `translateY(${(1 - line(E.P(t, at.year - 0.04, at.year + 0.2))) * 42}px)` });
      const nc = line(E.P(t, at.bench, at.bench + 0.24));
      E.css(nchip, { opacity: Math.min(1, nc * 2) * (1 - outK), transform: `translateX(${(1 - nc) * 24}px)` });
      [...nrun.querySelectorAll('span > span')].forEach((s, i) => {
        const k = line(E.P(t, at.running + [0, 0.07, 0.19][i], at.running + [0, 0.07, 0.19][i] + 0.24));
        s.style.transform = `translateY(${(1 - k) * 110}%)`;
      });
      const pl = land(E.P(t, at.plant, at.plant + 0.3));
      E.css(plate, { opacity: pl, transform: `translateX(${(1 - pl) * -36}px)` });
      wins.forEach((w, i) => { const k = glide(E.P(t, at.plant + 0.18 + [0, .06, .13, .17, .24, .29, .38, .41][i], at.plant + 0.42 + [0, .06, .13, .17, .24, .29, .38, .41][i])); w.style.opacity = k });

      // --- the spine: 01 already done, the host cube drops to 02 on "Its", to 03 on "but" (0.27 s drop + 0.40 s settle)
      E.css(spine, { transform: `scaleY(${glide(E.P(t, T, T + 0.4))})` });
      const cur = t < at.but + 0.05 ? 2 : 3;
      chips.forEach((c, i) => {
        const n = i + 1, appear = glide(E.P(t, T + 0.08 + i * 0.05, T + 0.4 + i * 0.05));
        const active = n === cur, done = n < cur;
        const pillK = active ? line(E.P(t, n === 2 ? T + 0.35 : at.but + 0.3, (n === 2 ? T + 0.35 : at.but + 0.3) + 0.24)) : 0;
        c.style.opacity = appear;
        c.style.background = done ? C.type : active ? C.type : 'transparent';
        c.style.border = done || active ? 'none' : `2px solid rgba(${C.typeRGB},.3)`;
        c.style.color = C.g1; const lab = active ? String(n).padStart(2, '0') : ''; if (c.textContent !== lab) c.textContent = lab;
        c.style.transform = `scale(${active ? E.lerp(0.25, 1, pillK) : 0.25})`;
      });
      const drop = (a, b, t0) => { const d = beadDrop(E.P(t, t0, t0 + 0.27)), s = scroll(E.P(t, t0 + 0.2, t0 + 0.6)); return E.lerp(CHIP(a), CHIP(b), 0.7 * d + 0.3 * s) };
      const cy = t < at.but ? drop(1, 2, T + 0.1) : drop(2, 3, at.but + 0.05);
      const cubeCol = t < at.but + 0.2 ? C.accent : C.counter;               // cream sugar (hook) -> pink -> slate: the repeatable asset
      E.css(cube, { top: (cy - 13) + 'px', background: cubeCol, opacity: glide(E.P(t, T, T + 0.2)) });
    },
  };
});
