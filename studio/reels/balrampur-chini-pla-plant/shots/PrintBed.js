// @shot {"props": ["stock", "bench", "benchLabel", "verdict", "stake", "path", "benchPath"], "optional": ["kinetic", "aroll", "explain"], "anchors": ["in", "its", "up", "percent", "year", "but", "that", "plant", "running"]}
// PrintBed — the EXPLAINER, design language "fabrication" (T47 turn). The sugar became plastic; now the plastic prints
// the story. On "plastic" the cool lab-white print bed opens out of the hook's nozzle line (the dark molasses world is
// split along it) and PLASTIC is printed whole in pink filament: perimeter, infill, solid, layers stacking (the one
// whole-word impact). The bed slides like a bed-slinger printer; the print head draws the real one-year price line
// (prices.json closes, per-segment trapezoid head travel), +52.2% lands whole in ink, a thin slate Nifty line prints
// below. On "but" the head stalls mid-travel, its glow goes pink -> slate; the bed slides on and the head tries to print
// the plant (tank, saw-tooth hall, chimney) over its dashed toolpath and stops partway: NOT RUNNING YET.
// Palette: color.json "explainer" tokens only.
'use strict';
E.shot('PrintBed', ctx => {
  const { props: p, at, cam } = ctx;
  const X = { g0: '#DDE9F0', g1: '#C9DBE6', ink: '#141A22', pink: '#FF3D8B', slate: '#6F8FA8', slateT: '#3F5A70', grid: '#A7BFCF', hair: '#8CA7BA', ink2: '#3A4D5E',
    inkRGB: '20,26,34', pinkRGB: '255,61,139', slateRGB: '111,143,168', g0RGB: '221,233,240' };
  const T = at.in, NX = ctx.next ? ctx.next.at.in : T + 7;
  // curves (studio/easing-library.json): glide-settle, snap-land, line-slide, quick-standard, heavy-stop, whip-wipe,
  // launch-arc, impact-pop, gather-exit; chapter hand-off from ig-DfKFK7RJdjl motion/spec.md
  const glide = E.bez(.2, 0, 0, 1), land = E.bez(.08, .55, .2, 1), line = E.bez(.25, .8, .25, 1), quick = E.bez(.4, 0, .2, 1);
  const heavy = E.bez(.65, 0, .3, 1), wipe = E.bez(.8, 0, .2, 1), launch = E.bez(.87, 0, .13, 1), pop = E.bez(.34, 1.3, .64, 1), gather = E.bez(.5, 0, .8, .4);
  const beadDrop = E.bez(.5, 1, .89, 1), scroll = E.bez(.25, .1, .25, 1);
  // printer motion: accelerate, cruise, decelerate (trapezoid velocity profile) — how a real head travels
  const trap = (u, a = 0.26) => { u = E.clamp(u, 0, 1); const v = 1 / (1 - a); return u < a ? 0.5 * v * u * u / a : u < 1 - a ? 0.5 * v * a + v * (u - a) : 1 - 0.5 * v * (1 - u) * (1 - u) / a };
  const ARC = 'Archivo, Inter, sans-serif';
  const LINE_Y = 900, HX = 850, PGY = 1110;   // PGY: the purge line, clear of the word so the head never sits on it                                   // the hook's nozzle line: the bed opens from here
  const B1 = -940, B2 = -2120;                                    // bed travel: PLASTIC -> chart -> plant
  const tB1 = at.its, tB2 = at.but + 0.12;
  const by = t => E.lerp(E.lerp(0, B1, heavy(E.P(t, tB1, tB1 + 0.42))), B2, heavy(E.P(t, tB2, tB2 + 0.42)));

  // ---- the one-year line from prices.json closes (endpoints = prices:, mid points = two-source figures:)
  const dnum = s => { let y = +s.slice(0, 4); const m = +s.slice(5, 7), d = +s.slice(8, 10); y -= m <= 2 ? 1 : 0;
    const era = Math.floor(y / 400), yoe = y - era * 400, doy = Math.floor((153 * (m + (m > 2 ? -3 : 9)) + 2) / 5) + d - 1;
    return era * 146097 + yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy };
  const series = (s, mids) => [{ d: s.firstDate, v: s.first }, ...(mids || []).map(m => ({ d: m.date, v: m.value })), { d: s.lastDate, v: s.last }];
  const SP = series(p.stock, p.path), NP = series(p.bench, p.benchPath);
  const D0 = dnum(SP[0].d), D1 = dnum(SP[SP.length - 1].d);
  const CX0 = 120, CX1 = 790, CY0 = 1060 - B1, PPX = 8.6;         // bed coords (screen + 940 once the bed has slid)
  const xy = (q, s) => [CX0 + (CX1 - CX0) * (dnum(q.d) - D0) / (D1 - D0), CY0 - (q.v / s.first - 1) * 100 * PPX];
  const poly = pts => { const seg = []; let L = 0; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); L += l } return { pts, seg, L } };
  const ptAt = (P, s) => { let a = 0; for (let i = 0; i < P.seg.length; i++) { if (a + P.seg[i] >= s) { const f = (s - a) / P.seg[i]; return [E.lerp(P.pts[i][0], P.pts[i + 1][0], f), E.lerp(P.pts[i][1], P.pts[i + 1][1], f)] } a += P.seg[i] } return P.pts[P.pts.length - 1] };
  const STK = poly(SP.map(q => xy(q, p.stock))), NFT = poly(NP.map(q => xy(q, p.bench)));
  // per-segment trapezoid: a segment's time ~ sqrt(its length); the head slows into every corner
  const segTime = (P, t0, t1, t) => {
    const w = P.seg.map(Math.sqrt), W = w.reduce((a, b) => a + b, 0); let ts = t0, a = 0;
    if (t <= t0) return 0;
    for (let i = 0; i < P.seg.length; i++) { const d = (t1 - t0) * w[i] / W; if (t < ts + d) return a + P.seg[i] * trap((t - ts) / d, 0.3); ts += d; a += P.seg[i] }
    return P.L;
  };
  // the plant (bed coords = screen - B2): tank with a dome, saw-tooth hall, chimney
  const PO = -B2, pl = [[110, 1130], [130, 1130], [130, 905]];
  for (let k = 1; k <= 8; k++) { const u = k / 8; pl.push([130 + 130 * u, 905 - 46 * Math.sin(Math.PI * u)]) }
  pl.push([260, 1130], [290, 1130], [290, 800], [372, 880], [372, 800], [454, 880], [454, 800], [536, 880], [536, 800], [618, 880], [618, 1130], [650, 1130], [650, 640], [700, 640], [700, 1130], [800, 1130]);
  const PLT = poly(pl.map(q => [q[0], q[1] + PO])), STOP = 0.5;   // the head gets halfway along the hall and stops

  const tStk0 = at.its + 0.4, tStk1 = at.up - 0.03;              // the price line prints, the figure lands on "up"
  const tN0 = at.percent, tN1 = at.year - 0.1;                    // the Nifty line prints under it
  const tP0 = at.plant, tP1 = at.plant + 0.62;                    // the plant tries to print
  const tPurge0 = T + 0.36, tPurge1 = Math.min(at.its - 0.22, T + 0.9);

  // ---- the head's tip, in screen coords, as a function of t
  function headAt(t) {
    const oy = by(t);
    if (t < T + 0.3) return [HX, E.lerp(LINE_Y, 760, glide(E.P(t, T + 0.06, T + 0.3)))];                       // Z-lift out of the nozzle line
    if (t < tPurge0) { const k = E.P(t, T + 0.3, tPurge0); return [E.lerp(HX, 900, quick(k)) + 70 * Math.sin(Math.PI * k), E.lerp(760, PGY, heavy(k))] }   // bows round the word's end
    if (t < tPurge1 + 0.02) return [E.lerp(900, 84, trap(E.P(t, tPurge0, tPurge1))), PGY + oy];               // purge line under the word
    if (t < tStk0) { const k = heavy(E.P(t, tPurge1, tStk0)); return [E.lerp(84, STK.pts[0][0], k), E.lerp(PGY + oy, STK.pts[0][1] + B1, k)] }   // screen space: the head waits for the bed
    if (t < tStk1 + 0.2) { const q = ptAt(STK, segTime(STK, tStk0, tStk1, t)); return [q[0], q[1] + oy - 26 * glide(E.P(t, tStk1, tStk1 + 0.2))] }
    const e = STK.pts[STK.pts.length - 1];
    if (t < tN0) { const k = launch(E.P(t, tStk1 + 0.25, tN0 - 0.04)); return [E.lerp(e[0], NFT.pts[0][0], k), E.lerp(e[1] - 26, NFT.pts[0][1], k) + oy] }
    if (t < tN1 + 0.05) { const q = ptAt(NFT, segTime(NFT, tN0, tN1, t)); return [q[0], q[1] + oy] }
    const ne = NFT.pts[NFT.pts.length - 1], hover = [ne[0], ne[1] + B1 - 30 * glide(E.P(t, tN1, tN1 + 0.25))];   // screen space: the bed slides, the head stays
    // heading for the next job ... and stalling dead on "but"
    const stopK = trap(E.P(Math.min(t, at.but), at.year + 0.3, at.year + 1.1), 0.4);
    const sx = E.lerp(hover[0], PLT.pts[0][0], stopK * 0.62), sy = E.lerp(hover[1], hover[1] - 40, stopK);
    const jit = t > at.but ? Math.sin((t - at.but) * 70) * 7 * Math.exp(-(t - at.but) * 14) : 0;
    if (t < at.plant - 0.24) return [sx + jit, sy];
    const ps = PLT.pts[0];
    if (t < tP0) { const k = heavy(E.P(t, at.plant - 0.24, tP0)); return [E.lerp(sx, ps[0], k), E.lerp(sy, ps[1] + oy, k)] }
    const s = PLT.L * STOP * trap(E.P(t, tP0, tP1), 0.22), q = ptAt(PLT, s);
    const st = t > tP1 ? Math.sin((t - tP1) * 64) * 5 * Math.exp(-(t - tP1) * 9) : 0;                                 // the stall
    return [q[0] + st, q[1] + oy];
  }

  let root, gnd, cvC, cvN, cvP, cvH, flash, plW, plO, plI, plS, plK, fig, nlab, verd, rail, carriage, chips = [];
  const FIT = { pl: 700, fig: 700, verd: 690 };   // critic v2-1: PLASTIC ends ~60 px left of the chip column
  const txt = (s) => E.esc(s);
  return {
    z: 7,
    win: [T - 0.02, NX + 0.3],
    keys: [[T, 478, 860, 1.0], [at.but, 478, 860, 1.02], [NX, 478, 860, 1.05]],      // one slow push, held to the hand-off
    fast: [],
    events: [T, T + 0.1, T + 0.2, T + 0.3, tPurge0, at.its, at.its + 0.3, tStk0 + 0.2, at.up, at.up + 0.3, at.percent, at.year, at.year + 0.4, at.but, at.but + 0.25, tB2 + 0.3, at.plant, at.plant + 0.35, tP1, at.running, at.running + 0.2, at.running + 0.6, NX - 0.3],
    build() {
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;clip-path:inset(50% 0 50% 0)"></div>`);
      gnd = E.el(`<canvas class="abs" data-asset="print-bed" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px;transform:scale(1.12);transform-origin:478px 860px"></canvas>`);
      const cv = a => E.el(`<canvas class="abs" data-asset="${a}" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px;opacity:0"></canvas>`);
      cvC = cv('price-print'); cvN = cv('nifty-print'); cvP = cv('plant-print'); cvH = cv('print-head');
      const word = (extra) => E.el(`<div class="abs" style="left:84px;top:0;font-family:${ARC};font-weight:900;font-stretch:125%;font-size:200px;line-height:1;white-space:nowrap;transform-origin:0 0;${extra}">${txt(p.stake)}</div>`);
      plW = E.el(`<div class="abs" data-asset="plastic-print" style="left:0;top:0;width:1080px;height:1920px;opacity:0"></div>`);
      plK = word(`color:${X.pink};filter:brightness(.62) saturate(1.15)`);                                     // the stacked layers under the top face
      plO = word(`color:transparent;-webkit-text-stroke:4px ${X.pink}`);                                      // layer 1: the perimeter
      plI = word(`color:transparent;background:repeating-linear-gradient(45deg, ${X.pink} 0 4px, transparent 4px 13px);-webkit-background-clip:text;background-clip:text;-webkit-text-stroke:4px ${X.pink}`);   // infill
      plS = word(`color:transparent;background:repeating-linear-gradient(180deg, ${X.pink} 0 6px, rgba(${X.pinkRGB},.8) 6px 8px);-webkit-background-clip:text;background-clip:text;filter:drop-shadow(0 16px 22px rgba(${X.inkRGB},.16))`);   // solid, layer lines
      plW.append(plK, plO, plI, plS);
      fig = E.el(`<div class="abs" data-asset="gain-figure" style="left:84px;top:0;font-family:${ARC};font-weight:800;font-stretch:125%;font-size:200px;line-height:1;white-space:nowrap;font-feature-settings:normal;font-variant-numeric:normal;transform-origin:0 0;color:${X.ink};opacity:0">${txt(E.fig(p.stock, 1))}</div>`);
      nlab = E.el(`<div class="abs" data-asset="nifty-label" style="right:${1080 - CX1}px;top:0;overflow:hidden;height:56px"><div style="font-family:${ARC};font-weight:700;font-stretch:100%;font-size:46px;line-height:1.15;letter-spacing:.01em;color:${X.slateT};white-space:nowrap">${txt(p.benchLabel)} ${txt(E.fig(p.bench, 1))}</div></div>`);
      const vw = p.verdict.split(' ');
      verd = E.el(`<div class="abs" data-asset="verdict-cold" style="left:84px;top:292px;font-family:${ARC};font-weight:800;font-stretch:112%;font-size:96px;line-height:1.08;color:${X.ink};white-space:nowrap;transform-origin:0 0">${vw.map((w, i) => `<span style="display:inline-block;overflow:hidden;vertical-align:top;margin-right:${i === 0 ? 26 : 0}px"><span style="display:inline-block;transform:translateY(110%)">${txt(w)}</span></span>${i === 1 ? '<br>' : ''}`).join('')}</div>`);
      // the machine's Z-rail is the A-roll spine: chapter chips = layers, the carriage is the host
      rail = E.el(`<div class="abs" data-asset="chapter-spine" style="left:859px;top:300px;width:2px;height:880px;background:${X.hair};transform-origin:50% 0;transform:scaleY(0)"></div>`);
      for (let n = 1; n <= 3; n++) chips.push(E.el(`<div class="abs" data-asset="chapter-${n}" style="left:836px;top:${330 + (n - 1) * 84 - 20}px;width:48px;height:40px;border-radius:20px;display:flex;align-items:center;justify-content:center;font-family:${ARC};font-weight:700;font-size:28px;opacity:0">${String(n).padStart(2, '0')}</div>`));
      carriage = E.el(`<div class="abs" data-asset="z-carriage" style="left:822px;top:0;width:14px;height:30px;border-radius:3px;opacity:0"></div>`);
      flash = E.el(`<div class="abs" style="left:0;top:${LINE_Y - 2}px;width:1080px;height:4px;background:${X.g0};box-shadow:0 0 18px rgba(${X.pinkRGB},.9),0 0 4px rgba(${X.g0RGB},1);transform-origin:${HX}px 50%;transform:scaleX(0);opacity:0"></div>`);
      root.append(gnd, plW, cvC, cvN, cvP, fig, nlab, verd, rail, ...chips, carriage, cvH);
      cam.append(root, flash);
    },
    render(t) {
      // type fits its width once the font is in (scale, never a new size)
      if (!plS._s && document.fonts.check(`900 200px ${ARC}`)) { const s = FIT.pl / plS.offsetWidth; plS._s = s; fig._s = Math.min(1, FIT.fig / fig.offsetWidth); verd._s = Math.min(1, FIT.verd / verd.offsetWidth) }
      const sP = plS._s || 0.62, sF = fig._s || 0.6, sV = verd._s || 0.8;
      const oy = by(t);

      // ---- the turn: a light line splits the molasses world along the nozzle line, the bed opens out of it
      const fl = quick(E.P(t, T, T + 0.07)), open = glide(E.P(t, T + 0.03, T + 0.31)), close = wipe(E.P(t, NX - 0.06, NX + 0.22));
      const k = open, top = LINE_Y * (1 - k), bot = (1920 - LINE_Y) * (1 - k);
      root.style.clipPath = close > 0 ? 'inset(0px)' : k >= 0.999 ? 'none' : `inset(${top - 260 * k}px -200px ${bot - 260 * k}px -200px)`   // critic v2-1: no dark sliver at the edge as it opens;
      // exit (setpiece-director, S3 entry): the bed tips edge-on about the nozzle line (top view -> side section), into the line
      root.style.transformOrigin = `540px ${LINE_Y}px`;
      root.style.transform = close > 0 ? `perspective(1500px) rotateX(${89 * close}deg)` : 'none';
      root.style.opacity = 1 - E.P(t, NX + 0.14, NX + 0.22);
      const flA = (t >= T ? 1 : 0) * (1 - glide(E.P(t, T + 0.18, T + 0.34))) + E.P(t, NX - 0.06, NX - 0.02) * (1 - E.P(t, NX + 0.16, NX + 0.22));
      E.css(flash, { transform: `scaleX(${t < NX - 0.1 ? fl : 1})`, opacity: Math.min(1, flA) });

      // ---- the bed: cool lab-white with a soft top-left light and a grid that rides with the bed
      const g = gnd.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0);
      const lg = g.createLinearGradient(0, 0, 0, 1920); lg.addColorStop(0, X.g0); lg.addColorStop(1, X.g1); g.fillStyle = lg; g.fillRect(0, 0, 1080, 1920);
      const rg = g.createRadialGradient(300, 420, 60, 380, 700, 1500); rg.addColorStop(0, `rgba(${X.g0RGB},.9)`); rg.addColorStop(0.6, `rgba(${X.g0RGB},0)`); rg.addColorStop(1, `rgba(${X.inkRGB},.07)`);
      g.fillStyle = rg; g.fillRect(0, 0, 1080, 1920);
      const gy0 = ((oy % 60) + 60) % 60;
      g.lineWidth = 1;
      for (let y = gy0 - 60; y < 1920; y += 60) { const major = Math.round((y - oy) / 60) % 5 === 0; g.strokeStyle = major ? X.grid : `rgba(201,209,214,.45)`; g.beginPath(); g.moveTo(0, y + 0.5); g.lineTo(1080, y + 0.5); g.stroke() }
      for (let x = 0; x <= 1080; x += 60) { g.strokeStyle = (x / 60) % 5 === 0 ? X.grid : `rgba(201,209,214,.45)`; g.beginPath(); g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, 1920); g.stroke() }
      // plus marks at the bed's corners (bed coords) — the machine's datum
      g.strokeStyle = X.hair; g.lineWidth = 2;
      [[60, 240], [1020, 240], [60, 1180 - B1], [1020, 1180 - B1], [60, 1180 - B2], [1020, 1180 - B2]].forEach(([x, y]) => { const yy = y + oy; if (yy < -20 || yy > 1940) return; g.beginPath(); g.moveTo(x - 12, yy); g.lineTo(x + 12, yy); g.moveTo(x, yy - 12); g.lineTo(x, yy + 12); g.stroke() });

      // ---- PLASTIC: printed whole — perimeter, infill, solid with layer lines, then the layers stack (impact)
      const per = glide(E.P(t, T + 0.1, T + 0.15)), inf = glide(E.P(t, T + 0.15, T + 0.2)), sol = glide(E.P(t, T + 0.2, T + 0.25));
      const stack = pop(E.P(t, T + 0.22, T + 0.4)), pp = pop(E.P(t, T + 0.2, T + 0.36));
      const plTop = 820 + oy, sc = sP * (1.06 - 0.06 * pp);
      plW.style.opacity = t >= T + 0.1 ? 1 : 0;
      E.css(plO, { opacity: per * (1 - sol), transform: `translateY(${plTop}px) scale(${sc})` });
      E.css(plI, { opacity: inf * (1 - sol), transform: `translateY(${plTop}px) scale(${sc})` });
      E.css(plS, { opacity: sol, transform: `translateY(${plTop - 10 * stack}px) scale(${sc})` });
      E.css(plK, { opacity: sol, transform: `translateY(${plTop}px) scale(${sc})`, textShadow: [1, 2, 3, 4].map(n => `0 ${-2.5 * n * stack}px 0 ${X.pink}`).join(',') });

      // ---- the printed lines (pink bead with a round highlight and a soft shadow on the bed)
      const strokeTo = (c, P, s, dy) => { c.beginPath(); c.moveTo(P.pts[0][0], P.pts[0][1] + dy); let a = 0;
        for (let i = 0; i < P.seg.length; i++) { if (a + P.seg[i] >= s) { const f = (s - a) / P.seg[i]; c.lineTo(E.lerp(P.pts[i][0], P.pts[i + 1][0], f), E.lerp(P.pts[i][1], P.pts[i + 1][1], f) + dy); break } c.lineTo(P.pts[i + 1][0], P.pts[i + 1][1] + dy); a += P.seg[i] }
        c.stroke() };
      const bead = (c, P, s, dy, col, w) => { if (s <= 0) return; c.save(); c.lineCap = 'round'; c.lineJoin = 'round';
        c.shadowColor = `rgba(${X.inkRGB},.2)`; c.shadowBlur = 10; c.shadowOffsetY = 5; c.strokeStyle = col; c.lineWidth = w; strokeTo(c, P, s, dy); c.restore();
        c.save(); c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = `rgba(${X.g0RGB},.5)`; c.lineWidth = Math.max(1.5, w * 0.26); strokeTo(c, P, s, dy - w * 0.2); c.restore() };
      const c = cvC.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 1080, 1920);
      // the purge line under the word
      const PG = poly([[900, PGY], [84, PGY]]), pgS = PG.L * trap(E.P(t, tPurge0, tPurge1));
      c.globalAlpha = 1 - gather(E.P(t, tB1 + 0.16, tB1 + 0.4)); bead(c, PG, pgS, oy, X.pink, 7); c.globalAlpha = 1;   // the purge line is scraped off as the bed slides
      // hairline axes draw on as the bed arrives
      const ax = quick(E.P(t, at.its + 0.18, at.its + 0.46));
      if (ax > 0) { c.strokeStyle = X.hair; c.lineWidth = 2;
        c.beginPath(); c.moveTo(CX0 - 20, CY0 + oy); c.lineTo(E.lerp(CX0 - 20, CX1 + 30, ax), CY0 + oy); c.stroke();
        c.beginPath(); c.moveTo(CX0, CY0 + 60 + oy); c.lineTo(CX0, E.lerp(CY0 + 60, CY0 - 500, ax) + oy); c.stroke();
        c.setLineDash([6, 10]); c.strokeStyle = `rgba(174,185,192,.7)`;
        const ym = STK.pts[STK.pts.length - 1][1]; c.beginPath(); c.moveTo(CX0, ym + oy); c.lineTo(E.lerp(CX0, CX1 + 30, quick(E.P(t, at.up, at.up + 0.3))), ym + oy); c.stroke(); c.setLineDash([]) }
      const sS = segTime(STK, tStk0, tStk1, t);
      bead(c, STK, sS, oy, X.pink, 11);
      if (t > tStk1) { const e = STK.pts[STK.pts.length - 1], r = glide(E.P(t, tStk1, tStk1 + 0.5));
        c.fillStyle = X.pink; c.beginPath(); c.arc(e[0], e[1] + oy, 10, 0, 6.283); c.fill();
        c.strokeStyle = `rgba(${X.pinkRGB},${0.6 * (1 - r)})`; c.lineWidth = 3; c.beginPath(); c.arc(e[0], e[1] + oy, 10 + 40 * r, 0, 6.283); c.stroke() }
      cvC.style.opacity = t >= tPurge0 ? 1 : 0;
      const n = cvN.getContext('2d'); n.setTransform(1, 0, 0, 1, 0, 0); n.clearRect(0, 0, 1080, 1920);
      bead(n, NFT, segTime(NFT, tN0, tN1, t), oy, X.slate, 5);
      cvN.style.opacity = t >= tN0 ? 1 : 0;

      // ---- the plant: dashed toolpath first, then the head prints it in cold slate and stops halfway
      const q = cvP.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, 1080, 1920);
      const dash = quick(E.P(t, at.plant - 0.3, at.plant - 0.02));
      if (dash > 0) { q.save(); q.setLineDash([12, 10]); q.lineDashOffset = -(t - at.plant) * 14; q.strokeStyle = X.hair; q.lineWidth = 3; q.lineJoin = 'round'; strokeTo(q, PLT, PLT.L * dash, oy); q.restore() }
      const pS = PLT.L * STOP * trap(E.P(t, tP0, tP1), 0.22);
      bead(q, PLT, pS, oy, X.slate, 10);
      cvP.style.opacity = dash > 0 ? 1 : 0;

      // ---- the type
      const fK = land(E.P(t, at.up - 0.04, at.up + 0.24));
      E.css(fig, { opacity: Math.min(1, fK * 2), transform: `translate(${(1 - fK) * -30}px, ${300 - B1 + oy}px) scale(${sF})`, filter: `blur(${(1 - fK) * 10}px)` });
      const nl = line(E.P(t, at.year, at.year + 0.24));
      E.css(nlab, { top: (CY0 + 58 + oy) + 'px', opacity: nl > 0 ? 1 : 0 });
      E.css(nlab.firstChild, { transform: `translateY(${(1 - nl) * 56}px)` });
      verd.style.transform = `scale(${sV})`;
      [...verd.querySelectorAll('span > span')].forEach((s, i) => { const o = [0, 0.07, 0.19][i] || 0, kk = line(E.P(t, at.running + o, at.running + o + 0.24)); s.style.transform = `translateY(${(1 - kk) * 110}%)` });

      // ---- the Z-rail spine: chips 01 (the bet) -> 02 (the stock) -> 03 (the plant); the carriage drops on its word
      E.css(rail, { transform: `scaleY(${glide(E.P(t, T + 0.3, T + 0.75))})` });
      const cur = t < at.its + 0.05 ? 1 : t < at.but + 0.05 ? 2 : 3;
      chips.forEach((ch, i) => { const nn = i + 1, ap = glide(E.P(t, T + 0.38 + [0, .06, .13][i], T + 0.66 + [0, .06, .13][i]));
        const on = nn <= cur; ch.style.opacity = ap; ch.style.background = on ? X.ink : X.g0; ch.style.color = on ? X.g0 : X.ink2;
        ch.style.border = on ? `2px solid ${X.ink}` : `2px solid ${X.hair}`; ch.style.transform = `scale(${nn === cur ? 1 : 0.86})` });
      const CY = nn => 330 + (nn - 1) * 84;
      const drop = (a, b, t0) => { const d = beadDrop(E.P(t, t0, t0 + 0.27)), s = scroll(E.P(t, t0 + 0.2, t0 + 0.6)); return E.lerp(CY(a), CY(b), 0.7 * d + 0.3 * s) };
      const cy = t < at.but ? drop(1, 2, at.its + 0.05) : drop(2, 3, at.but + 0.05);
      const glowMix = glide(E.P(t, at.but, at.but + 0.22));
      E.css(carriage, { top: (cy - 15) + 'px', opacity: glide(E.P(t, T + 0.4, T + 0.6)), background: glowMix > 0.5 ? X.slate : X.pink });

      // ---- the print head (one object from the hook's nozzle to the stall), its glow pink -> slate -> cold
      const h = cvH.getContext('2d'); h.setTransform(1, 0, 0, 1, 0, 0); h.clearRect(0, 0, 1080, 1920);
      const [hx, hy] = headAt(t);
      const mix = (a, b, m) => a.split(',').map((v, i) => Math.round(E.lerp(+v, +b.split(',')[i], m))).join(',');
      const gcol = mix(X.pinkRGB, X.slateRGB, glowMix), gA = (0.85 + 0.15 * Math.sin(t * 7.3)) * (1 - 0.85 * glide(E.P(t, tP1 + 0.1, tP1 + 0.8)));
      h.strokeStyle = `rgba(${X.inkRGB},.22)`; h.lineWidth = 2; h.beginPath(); h.moveTo(40, hy - 153); h.lineTo(859, hy - 153); h.stroke();     // gantry beam into the Z-rail
      h.fillStyle = `rgba(${X.inkRGB},.08)`; h.beginPath(); h.ellipse(hx + 10, hy + 6, 30, 7, 0, 0, 6.283); h.fill();
      const rr = h.createRadialGradient(hx, hy, 0, hx, hy, 70); rr.addColorStop(0, `rgba(${gcol},${0.75 * gA})`); rr.addColorStop(1, `rgba(${gcol},0)`); h.fillStyle = rr; h.fillRect(hx - 70, hy - 70, 140, 140);
      h.fillStyle = X.ink;
      h.beginPath(); h.moveTo(hx - 6, hy - 3); h.lineTo(hx + 6, hy - 3); h.lineTo(hx + 15, hy - 26); h.lineTo(hx - 15, hy - 26); h.closePath(); h.fill();
      h.beginPath(); h.roundRect(hx - 36, hy - 76, 72, 50, 6); h.fill();
      h.fillStyle = `rgba(${gcol},${0.4 + 0.6 * gA})`; h.fillRect(hx - 36, hy - 40, 72, 5);
      h.fillStyle = X.ink; for (let f = 0; f < 5; f++) h.fillRect(hx - 28, hy - 88 - f * 12, 56, 6);
      h.beginPath(); h.roundRect(hx - 40, hy - 160, 80, 14, 4); h.fill();
      // after the stall: a dangling filament stub swings from the cold nozzle
      if (t > tP1) { const sw = Math.sin((t - tP1) * 3.1) * 0.35 * Math.exp(-(t - tP1) * 0.6), L = 26 * glide(E.P(t, tP1, tP1 + 0.3));
        h.strokeStyle = X.slate; h.lineWidth = 4; h.lineCap = 'round'; h.beginPath(); h.moveTo(hx, hy); h.quadraticCurveTo(hx + Math.sin(sw) * L * 0.6, hy + L * 0.6, hx + Math.sin(sw) * L, hy + L * Math.cos(sw)); h.stroke() }
      cvH.style.opacity = 1;
    },
  };
});
