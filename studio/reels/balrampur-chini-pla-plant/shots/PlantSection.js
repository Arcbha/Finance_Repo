// @shot {"props": ["revenue", "base", "share", "label"], "optional": ["kinetic", "aroll", "explain"], "anchors": ["in", "plastic", "called", "p", "l", "made", "from", "makes", "at", "full", "capacity", "expects", "figEnd", "year", "third", "more", "last", "baseEnd"]}
// PlantSection — S3 INDUSTRY SET PIECE. The print bed tips edge-on into a line (viewpoint: top view -> side section) and
// that line drops to become the floor slab of an orthographic cutaway of the integrated mill at night: the company's own
// sugar comes in along a feed pipe, ferments in a tank, the reactor window shows lactide rings opening into the PLA chain
// (one link per spoken letter, P-L-A), the strand die pushes molten pink strands through a water bath into a pelletiser,
// and a pneumatic line blows the pellets into the silo. The silo is the year: cream sugar = last year's revenue
// (figures:fy26_revenue_cr), the pink pellets pile on top at the plant's full-capacity rate until the pink layer is the
// company's estimate (figures:pla_revenue_full_cr); its height against the cream comes from figures:pla_rev_vs_fy26_pct.
// On "third" the cream is ticked into thirds and its top third lifts onto the pink: a third more.
// Palette: color.json "setpiece" tokens only (all from the colorist's existing tokens).
'use strict';
E.shot('PlantSection', ctx => {
  const { props: p, at, cam } = ctx;
  const X = { room0: '#141A22', room1: '#080403', steel: '#3A4D5E', cold: '#6F8FA8', lit: '#DDE9F0', hair: '#8CA7BA', sugar: '#F7EFE3', pink: '#FF3D8B', ink: '#141A22',
    roomRGB: '20,26,34', blackRGB: '8,4,3', steelRGB: '58,77,94', coldRGB: '111,143,168', litRGB: '221,233,240', sugarRGB: '247,239,227', pinkRGB: '255,61,139', hairRGB: '140,167,186' };
  const T = at.in, NX = ctx.next ? ctx.next.at.in : T + 13.8;
  // curves (studio/easing-library.json): glide-settle, snap-land, heavy-stop, quick-standard, line-slide, impact-pop,
  // gather-exit, launch-arc; the focus-pull land (12 px -> sharp in ~0.2 s) from ig-DfSrDF-Riau
  const glide = E.bez(.2, 0, 0, 1), land = E.bez(.08, .55, .2, 1), heavy = E.bez(.65, 0, .3, 1), quick = E.bez(.4, 0, .2, 1);
  const line = E.bez(.25, .8, .25, 1), pop = E.bez(.34, 1.3, .64, 1), gather = E.bez(.625, .2, .775, .675), launch = E.bez(.87, 0, .13, 1);
  const H = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const mixRGB = (a, b, m) => a.split(',').map((v, i) => Math.round(E.lerp(+v, +b.split(',')[i], m))).join(',');
  const ARC = 'Archivo, Inter, sans-serif';
  const tA = at.l + (at.l - at.p);                                  // the spoken "A" (P, L, A are evenly spaced)

  // ---- geometry (world px; everything inside x 120-840, y 318-1185 so the phrase ratchet never crops it)
  const FLOOR = 1185, LINE0 = 900;
  const FEED = [[-20, 392], [214, 392], [214, 452]];
  const FER = { x0: 128, x1: 300, top: 452, bot: 640, apex: 420, out: [214, 682] };
  const REA = { x0: 140, x1: 420, y0: 722, y1: 812, wx0: 166, wx1: 396, wy0: 738, wy1: 796 };
  const DIE = { x0: 126, x1: 166, y0: 848, y1: 912 };
  const SY = [862, 874, 886, 898], ROT = [394, 886], ROTR = 30, GAU = [394, 952], GAUR = 26;
  const BATH = { x0: 184, x1: 352, y0: 880, y1: 934 };
  const RISER = [[424, 886], [454, 886], [454, 322], [665, 322], [665, 384]];
  const S = { x0: 490, x1: 840, eave: 378, apex: 344, bot: 1160, ix0: 503, ix1: 827, floor: 1156, top: 404 };
  const rev = +p.revenue.value, base = +p.base.value, share = +p.share.value / 100;
  const creamH = (S.floor - S.top) * base / (base + rev), pinkH = creamH * share;   // the pink is share x the cream
  const CREAM_TOP = S.floor - creamH, PINK_TOP = CREAM_TOP - pinkH;

  // ---- timing
  const tRev = [0, .09, .21, .36, .5, .7, .78].map(o => T + 0.2 + o);  // lead + reactions, uneven
  const tPel0 = at.capacity + 0.36, tFill0 = tPel0 + 0.42, tFill1 = at.figEnd;
  const poly = pts => { const seg = []; let L = 0; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); L += l } return { pts, seg, L } };
  const ptAt = (P, s) => { let a = 0; for (let i = 0; i < P.seg.length; i++) { if (a + P.seg[i] >= s) { const f = (s - a) / P.seg[i]; return [E.lerp(P.pts[i][0], P.pts[i + 1][0], f), E.lerp(P.pts[i][1], P.pts[i + 1][1], f)] } a += P.seg[i] } return P.pts[P.pts.length - 1] };
  const FP = poly(FEED), RP = poly(RISER);
  const rotAng = t => { if (t < at.capacity) return 0; const u = t - at.capacity, tau = 0.45; return 24 * (u - tau * (1 - Math.exp(-u / tau))) };

  let root, cBack, cSteel, cBrew, cChain, cStrand, cPel, cSilo, cGauge, cGhost, logo, pla, f1, f2, texCream, texPink;
  const cv = a => E.el(`<canvas class="abs" data-asset="${a}" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
  const ctx2 = c => { const g = c.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920); return g };
  return {
    z: 6,
    win: [T - 0.02, NX + 0.3],
    keys: [[T, 478, 860, 1.05], [NX, 478, 860, 1.06]],              // matches PrintBed's last zoom (no scale snap), drifts in
    fast: [],
    events: [T, T + 0.35, at.plastic, at.called, at.p, at.l, tA, at.made, at.from, at.makes, at.makes + 0.4, at.at, at.full, at.full + 0.25,
      at.capacity, tPel0, tFill0, at.expects, at.figEnd, at.year, at.third, at.more, at.more + 0.5, at.last, at.baseEnd, NX - 0.1],
    build() {
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 860px"></div>`);
      cBack = cv('plant-hall'); cSteel = cv('plant-section'); cBrew = cv('fermenter-brew'); cChain = cv('pla-chain');
      cStrand = cv('pla-strands'); cPel = cv('pellet-line'); cSilo = cv('revenue-silo'); cGauge = cv('capacity-gauge'); cGhost = cv('third-ghost');
      logo = E.el(`<div class="abs" data-asset="company-mark" style="left:120px;top:318px;padding:6px 10px;border-radius:8px;background:${X.sugar};box-shadow:0 6px 20px rgba(${X.blackRGB},.5);opacity:0;transform-origin:0 50%"><img src="${E.asset('assets/logo-balrampur.png')}" style="display:block;width:184px;height:auto"></div>`);
      pla = E.el(`<div class="abs" data-asset="pla-label" style="left:128px;top:1000px;font-family:${ARC};font-weight:900;font-stretch:62%;font-size:200px;line-height:1;white-space:nowrap;color:${X.pink};text-shadow:0 0 34px rgba(${X.pinkRGB},.45)">${String(p.label).split('').map(c => `<span style="display:inline-block;opacity:0">${E.esc(c)}</span>`).join('')}</div>`);
      const figEl = (a, v) => E.el(`<div class="abs" data-asset="${a}" style="left:0;top:0;font-family:${ARC};font-weight:800;font-stretch:62%;font-size:96px;line-height:1;white-space:nowrap;font-feature-settings:normal;font-variant-numeric:normal;transform-origin:0 0;color:${X.ink};opacity:0">${E.esc(String(v.display || E.figAny(v, 1)))}</div>`);
      f1 = figEl('fig-plastic-year', p.revenue); f2 = figEl('fig-sugar-year', p.base);
      root.append(cBack, cSilo, cSteel, cBrew, cChain, cStrand, cGauge, cPel, cGhost, logo, pla, f1, f2);
      cam.append(root);
      // textures, drawn once (deterministic): sugar crystals and moulded pellets
      const tex = (fn) => { const c = document.createElement('canvas'); c.width = 340; c.height = 800; fn(c.getContext('2d')); return c };
      texCream = tex(g => {
        g.fillStyle = X.sugar; g.fillRect(0, 0, 340, 800);
        for (let i = 0; i < 5200; i++) { const x = H(i) * 340, y = H(i + 9e3) * 800, s = 1.2 + H(i + 4e3) * 2.6, a = H(i + 7e3);
          g.save(); g.translate(x, y); g.rotate(a * 3.14); g.fillStyle = a < 0.55 ? `rgba(${X.roomRGB},${0.05 + 0.08 * H(i + 3)})` : `rgba(255,255,255,${0.5 + 0.4 * H(i + 5)})`; g.fillRect(-s / 2, -s / 2, s, s); g.restore() }
      });
      texPink = tex(g => {
        g.fillStyle = X.pink; g.fillRect(0, 0, 340, 800);
        for (let r = 0; r < 115; r++) for (let q = 0; q < 34; q++) { const i = r * 40 + q, x = q * 10 + (r % 2) * 5 + (H(i) - 0.5) * 3, y = r * 7 + (H(i + 1) - 0.5) * 2;
          g.save(); g.translate(x, y); g.rotate((H(i + 2) - 0.5) * 1.2);
          g.fillStyle = `rgba(${X.roomRGB},${0.16 + 0.12 * H(i + 3)})`; g.beginPath(); g.ellipse(0.8, 1.2, 4.6, 3.2, 0, 0, 6.283); g.fill();
          g.fillStyle = X.pink; g.beginPath(); g.ellipse(0, 0, 4.4, 3, 0, 0, 6.283); g.fill();
          g.fillStyle = `rgba(${X.sugarRGB},${0.25 + 0.2 * H(i + 4)})`; g.beginPath(); g.ellipse(-1.4, -1, 1.6, 0.9, 0, 0, 6.283); g.fill(); g.restore() }
      });
    },
    render(t) {
      const fontsIn = document.fonts.check(`800 96px ${ARC}`);
      if (fontsIn && !f1._w) { [f1, f2].forEach(f => { f._w = f.offsetWidth; f._s = Math.min(1, 292 / f._w) }) }
      const rv = i => glide(E.P(t, tRev[i], tRev[i] + 0.34));               // focus-pull reveal per group
      const lit = y => glide(E.P(t, at.at + (y - 320) / 900 * 0.42, at.at + (y - 320) / 900 * 0.42 + 0.34));   // lights sweep down the plant
      const steelCol = (y, a = 1) => `rgba(${mixRGB(X.coldRGB, X.litRGB, 0.7 * lit(y))},${a})`;
      const run = glide(E.P(t, at.at, at.capacity + 0.4));
      const floorY = E.lerp(LINE0, FLOOR, heavy(E.P(t, T + 0.1, T + 0.72)));
      const out = gather(E.P(t, NX - 0.1, NX + 0.26));
      E.css(root, { opacity: 1 - out, transform: `scale(${1 - 0.03 * out})`, filter: out > 0 ? `blur(${out * 10}px)` : 'none' });

      // ---------------- the hall: cold room light, two depths of structural steel, the floor slab (S2's line)
      let g = ctx2(cBack);
      const bg = g.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, X.room0); bg.addColorStop(0.75, X.room1); bg.addColorStop(1, X.room1);
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      const key = g.createRadialGradient(860, 260, 40, 820, 420, 900); key.addColorStop(0, `rgba(${X.litRGB},.10)`); key.addColorStop(1, `rgba(${X.litRGB},0)`);
      g.fillStyle = key; g.fillRect(0, 0, 1080, 1920);
      if (run > 0) { const hot = g.createRadialGradient(280, 880, 10, 280, 880, 330); hot.addColorStop(0, `rgba(${X.pinkRGB},${0.22 * run})`); hot.addColorStop(1, `rgba(${X.pinkRGB},0)`); g.fillStyle = hot; g.fillRect(0, 0, 1080, 1920) }
      const r0 = rv(0), dr = (t - T) * 3 + Math.sin(t * 0.4) * 4;
      g.globalAlpha = r0;
      g.strokeStyle = `rgba(${X.steelRGB},.55)`; g.lineWidth = 2;                                       // far bay: columns + X-bracing
      for (let k = 0; k < 6; k++) { const x = 40 + k * 230 - dr * 0.5; g.beginPath(); g.moveTo(x, 120); g.lineTo(x, FLOOR); g.stroke();
        if (k < 5) for (let b = 0; b < 3; b++) { const y0 = 200 + b * 330, x2 = x + 230; g.beginPath(); g.moveTo(x, y0); g.lineTo(x2, y0 + 330); g.moveTo(x2, y0); g.lineTo(x, y0 + 330); g.stroke() } }
      g.strokeStyle = `rgba(${X.steelRGB},.35)`; g.lineWidth = 1;
      for (let y = 200; y < FLOOR; y += 330) { g.beginPath(); g.moveTo(0, y); g.lineTo(1080, y); g.stroke() }
      const near = (x) => { g.fillStyle = X.room0; g.fillRect(x - 22, 0, 44, 1920); g.fillStyle = `rgba(${X.steelRGB},.9)`; g.fillRect(x - 22, 0, 6, 1920); g.fillRect(x + 16, 0, 6, 1920);
        g.fillStyle = `rgba(${X.litRGB},.12)`; g.fillRect(x + 20, 0, 2, 1920) };
      near(28 - dr * 1.4); near(1050 - dr * 1.4);                                                         // near columns at the frame edges (parallax)
      g.globalAlpha = 1;
      // floor slab: the line the print bed tipped into, now the section's ground, hatched below
      g.save(); g.shadowColor = `rgba(${X.pinkRGB},${0.8 * (1 - glide(E.P(t, T + 0.6, T + 1.4))) + 0.15})`; g.shadowBlur = 16;
      g.fillStyle = X.lit; g.fillRect(0, floorY - 2, 1080, 4); g.restore();
      g.save(); g.beginPath(); g.rect(0, floorY + 2, 1080, 54); g.clip(); g.strokeStyle = `rgba(${X.steelRGB},.7)`; g.lineWidth = 2;
      for (let x = -60; x < 1140; x += 16) { g.beginPath(); g.moveTo(x, floorY + 56); g.lineTo(x + 54, floorY + 2); g.stroke() } g.restore();
      const fade = g.createLinearGradient(0, floorY, 0, floorY + 60); fade.addColorStop(0, `rgba(${X.blackRGB},0)`); fade.addColorStop(1, X.room1); g.fillStyle = fade; g.fillRect(0, floorY, 1080, 64);

      // ---------------- the process steel (outlined in section, cold slate until the lights sweep on)
      g = ctx2(cSteel); g.lineJoin = 'round'; g.lineCap = 'round';
      const grp = (i, fn) => { const k = rv(i); if (k <= 0) return; g.save(); g.globalAlpha = k; g.filter = k < 0.99 ? `blur(${(1 - k) * 12}px)` : 'none'; g.translate(0, (1 - k) * -10); fn(); g.restore() };
      const tube = (pts, w, y) => { g.strokeStyle = steelCol(y); g.lineWidth = w + 6; g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke();
        g.strokeStyle = X.room1; g.lineWidth = w; g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke() };
      grp(1, () => tube(FEED, 16, 392));
      grp(2, () => {                                                                                       // fermenter: dome, body, cone, agitator
        g.fillStyle = `rgba(${X.blackRGB},.55)`; g.strokeStyle = steelCol(520); g.lineWidth = 4;
        g.beginPath(); g.moveTo(FER.x0, FER.bot); g.lineTo(FER.x0, FER.top); g.quadraticCurveTo((FER.x0 + FER.x1) / 2, FER.apex - 28, FER.x1, FER.top); g.lineTo(FER.x1, FER.bot);
        g.lineTo(FER.out[0] + 14, FER.out[1] - 6); g.lineTo(FER.out[0] - 14, FER.out[1] - 6); g.closePath(); g.fill(); g.stroke();
        g.strokeStyle = steelCol(520, 0.35); g.lineWidth = 2; for (let y = FER.top + 40; y < FER.bot; y += 48) { g.beginPath(); g.moveTo(FER.x0, y); g.lineTo(FER.x0 + 10, y); g.moveTo(FER.x1 - 10, y); g.lineTo(FER.x1, y); g.stroke() }
        tube([[FER.out[0], FER.out[1] - 6], [FER.out[0], 702], [404, 702], [404, REA.y0]], 12, 700);
      });
      grp(3, () => {                                                                                       // reactor: a horizontal capsule with a sight window
        g.fillStyle = `rgba(${X.blackRGB},.6)`; g.strokeStyle = steelCol(767); g.lineWidth = 4; g.beginPath(); g.roundRect(REA.x0, REA.y0, REA.x1 - REA.x0, REA.y1 - REA.y0, 45); g.fill(); g.stroke();
        g.strokeStyle = steelCol(767, 0.8); g.lineWidth = 2; g.beginPath(); g.roundRect(REA.wx0 - 4, REA.wy0 - 4, REA.wx1 - REA.wx0 + 8, REA.wy1 - REA.wy0 + 8, 10); g.stroke();
        tube([[152, REA.y1], [152, DIE.y0]], 12, 830);
      });
      grp(4, () => {                                                                                       // strand die, water bath, pelletiser
        g.fillStyle = X.room0; g.strokeStyle = steelCol(880); g.lineWidth = 4; g.beginPath(); g.roundRect(DIE.x0, DIE.y0, DIE.x1 - DIE.x0, DIE.y1 - DIE.y0, 6); g.fill(); g.stroke();
        SY.forEach(y => { g.fillStyle = steelCol(880); g.beginPath(); g.arc(DIE.x1, y, 3, 0, 6.283); g.fill() });
        const wt = g.createLinearGradient(0, BATH.y0, 0, BATH.y1); wt.addColorStop(0, `rgba(${X.hairRGB},.28)`); wt.addColorStop(1, `rgba(${X.hairRGB},.08)`);
        g.fillStyle = wt; g.fillRect(BATH.x0, BATH.y0, BATH.x1 - BATH.x0, BATH.y1 - BATH.y0);
        g.strokeStyle = steelCol(900); g.lineWidth = 3; g.beginPath(); g.moveTo(BATH.x0, BATH.y0 - 6); g.lineTo(BATH.x0, BATH.y1); g.lineTo(BATH.x1, BATH.y1); g.lineTo(BATH.x1, BATH.y0 - 6); g.stroke();
        g.strokeStyle = `rgba(${X.litRGB},.45)`; g.lineWidth = 1.5; g.beginPath();                        // the water's surface, rippling
        for (let x = BATH.x0; x <= BATH.x1; x += 4) { const y = BATH.y0 + Math.sin(x * 0.09 + t * (2 + 5 * run)) * (0.8 + 1.6 * run); x === BATH.x0 ? g.moveTo(x, y) : g.lineTo(x, y) } g.stroke();
        g.fillStyle = X.room0; g.strokeStyle = steelCol(886); g.lineWidth = 4; g.beginPath(); g.arc(ROT[0], ROT[1], ROTR, 0, 6.283); g.fill(); g.stroke();
        const a0 = rotAng(t); g.strokeStyle = steelCol(886, 0.9); g.lineWidth = 3;
        for (let k = 0; k < 6; k++) { const a = a0 + k * 1.047; g.beginPath(); g.moveTo(ROT[0], ROT[1]); g.lineTo(ROT[0] + Math.cos(a) * (ROTR - 6), ROT[1] + Math.sin(a) * (ROTR - 6)); g.stroke() }
        g.fillStyle = steelCol(886); g.beginPath(); g.arc(ROT[0], ROT[1], 5, 0, 6.283); g.fill();
      });
      grp(6, () => {                                                                                       // pneumatic line to the silo (a glass tube: pellets show)
        g.strokeStyle = steelCol(600); g.lineWidth = 20; g.beginPath(); RISER.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke();
        g.strokeStyle = X.room1; g.lineWidth = 14; g.beginPath(); RISER.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke();
        g.strokeStyle = `rgba(${X.litRGB},.10)`; g.lineWidth = 3; g.beginPath(); RISER.forEach((q, i) => i ? g.lineTo(q[0] - 3, q[1] - 3) : g.moveTo(q[0] - 3, q[1] - 3)); g.stroke();
      });

      // ---------------- fermenter brew: the company's sugar pours in on "made", ferments (bubbles), boils at full capacity
      g = ctx2(cBrew);
      const lvl = 0.1 + 0.55 * glide(E.P(t, at.made + 0.3, at.makes + 0.5)) + 0.08 * run;
      const surf = FER.bot - (FER.bot - FER.top) * lvl;
      if (rv(2) > 0.5) {
        g.save(); g.beginPath(); g.rect(FER.x0 + 3, FER.top, FER.x1 - FER.x0 - 6, FER.bot - FER.top); g.clip();
        const br = g.createLinearGradient(0, surf, 0, FER.bot); br.addColorStop(0, `rgba(${X.sugarRGB},.62)`); br.addColorStop(1, `rgba(${X.sugarRGB},.22)`);
        g.fillStyle = br; g.beginPath(); g.moveTo(FER.x0, FER.bot);
        for (let x = FER.x0; x <= FER.x1; x += 6) g.lineTo(x, surf + Math.sin(x * 0.07 + t * (2.4 + 6 * run)) * (1 + 3 * run)); g.lineTo(FER.x1, FER.bot); g.closePath(); g.fill();
        const brew = 0.35 * glide(E.P(t, at.makes - 0.4, at.makes + 0.6)) + 0.65 * run;
        for (let i = 0; i < 40; i++) { if (H(i + 77) > brew) continue; const pd = 1.0 + H(i) * 1.3 - 0.5 * run, ph = H(i + 50) * pd, u = ((t + ph) % pd) / pd;
          const y = FER.bot - 6 - u * (FER.bot - 6 - surf), x = FER.x0 + 12 + H(i + 9) * (FER.x1 - FER.x0 - 24) + Math.sin(t * 3 + i) * 3;
          g.strokeStyle = `rgba(${X.sugarRGB},${0.7 * (1 - u * 0.6)})`; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, 2 + H(i + 3) * 3, 0, 6.283); g.stroke() }
        // agitator: the shaft and an impeller that turns (its blade width breathes with the angle)
        const ia = t * (1.6 + 7 * run); g.strokeStyle = steelCol(560, 0.85); g.lineWidth = 3; g.beginPath(); g.moveTo(214, FER.apex - 10); g.lineTo(214, 612); g.stroke();
        const bw = 44 * Math.cos(ia); g.lineWidth = 6; g.beginPath(); g.moveTo(214 - bw, 612); g.lineTo(214 + bw, 612); g.stroke();
        g.restore();
      }
      // sugar crystals running along the feed pipe and falling into the tank
      if (t > at.made) { const dt = 0.028, v = 640, life = (FP.L + 260) / v, i0 = Math.max(0, Math.floor((t - at.made - life) / dt)), i1 = Math.floor((t - at.made) / dt);
        g.fillStyle = X.sugar;
        for (let i = i0; i <= i1; i++) { const age = t - at.made - i * dt; let s = age * v, x, y;
          if (s < FP.L) { [x, y] = ptAt(FP, s); x += (H(i) - 0.5) * 6 } else { const ft = (s - FP.L) / v; x = 214 + (H(i) - 0.5) * 8; y = 452 + 120 * ft + 900 * ft * ft; if (y > surf) continue }
          g.save(); g.translate(x, y); g.rotate(H(i + 1) * 3 + age * 4); g.fillRect(-2.5, -2.5, 5, 5); g.restore() } }

      // ---------------- the reactor window: lactide rings open and link into the PLA chain (P, L, A, then the stream)
      g = ctx2(cChain);
      if (rv(3) > 0.3) {
        g.save(); g.globalAlpha = rv(3); g.beginPath(); g.roundRect(REA.wx0, REA.wy0, REA.wx1 - REA.wx0, REA.wy1 - REA.wy0, 8); g.clip();
        g.fillStyle = `rgba(${X.blackRGB},.75)`; g.fillRect(REA.wx0, REA.wy0, 240, 70);
        const glow = g.createRadialGradient(330, 767, 4, 330, 767, 120); glow.addColorStop(0, `rgba(${X.pinkRGB},${0.12 + 0.3 * run})`); glow.addColorStop(1, `rgba(${X.pinkRGB},0)`); g.fillStyle = glow; g.fillRect(REA.wx0, REA.wy0, 240, 70);
        const adds = [at.p, at.l, tA]; if (t > at.full) for (let k = 0; at.full + k * 0.085 <= t + 0.4 && k < 160; k++) adds.push(at.full + 0.05 + k * 0.085);
        const X0 = 316, YC = 767, U = 15;
        const shiftAfter = k => { let s = 0; for (let j = k + 1; j < adds.length; j++) s += land(E.P(t, adds[j], adds[j] + 0.14)); return s };
        adds.forEach((ta, k) => {
          if (t < ta - 0.42) return;
          if (t < ta) {                                                                                  // a lactide ring drifts in from the right
            const u = E.P(t, ta - 0.42, ta), x = E.lerp(REA.wx1 + 10, X0 + 12, glide(u));
            g.strokeStyle = `rgba(${X.sugarRGB},.9)`; g.lineWidth = 2; g.beginPath();
            for (let v = 0; v <= 6; v++) { const a = v * 1.047 + t * 2; g.lineTo(x + Math.cos(a) * 8, YC + Math.sin(a) * 8) } g.stroke(); return }
          const x = X0 - shiftAfter(k) * U; if (x < REA.wx0 - 20) return;                             // opened: a zig-zag link of the chain
          const o = pop(E.P(t, ta, ta + 0.16));
          g.strokeStyle = X.pink; g.lineWidth = 3; g.beginPath(); g.moveTo(x - U, YC + 5); g.lineTo(x - U / 2, YC - 5 * o); g.lineTo(x, YC + 5); g.stroke();
          g.fillStyle = X.sugar; g.beginPath(); g.arc(x - U / 2, YC - 5 * o - 4, 2.2, 0, 6.283); g.fill();
        });
        g.restore();
      }

      // ---------------- the strands: one cold bead hangs at the die on "plastic"; at full capacity four strands extrude
      g = ctx2(cStrand);
      const bead = glide(E.P(t, at.plastic, at.plastic + 0.3)) * (1 - glide(E.P(t, at.full + 0.15, at.full + 0.3)));
      if (bead > 0) { const sw = Math.sin((t - at.plastic) * 2.6) * 2; g.fillStyle = X.pink; g.beginPath(); g.ellipse(DIE.x1 + 4 + sw * 0.3, SY[1] + 6 * bead, 5 * bead, 7 * bead, 0, 0, 6.283); g.fill();
        g.strokeStyle = X.pink; g.lineWidth = 2; g.beginPath(); g.moveTo(DIE.x1, SY[1]); g.lineTo(DIE.x1 + 4 + sw * 0.3, SY[1] + 6 * bead); g.stroke() }
      SY.forEach((y, j) => {
        const e = heavy(E.P(t, at.full + 0.17 + [0, .05, .11, .14][j], at.full + 0.6 + [0, .05, .11, .14][j])); if (e <= 0) return;
        const pt = u => { const a = 1 - u; return [a * a * DIE.x1 + 2 * a * u * 270 + u * u * (ROT[0] - ROTR + 4), a * a * y + 2 * a * u * (y + 30) + u * u * (ROT[1] - 6 + j * 4)] };
        g.save(); g.lineCap = 'round'; g.shadowColor = `rgba(${X.pinkRGB},.9)`; g.shadowBlur = 14; g.strokeStyle = X.pink; g.lineWidth = 5; g.beginPath();
        for (let s = 0; s <= 24; s++) { const q = pt(e * s / 24); s ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]) } g.stroke(); g.restore();
        g.strokeStyle = `rgba(${X.sugarRGB},.55)`; g.lineWidth = 1.5; g.setLineDash([6, 14]); g.lineDashOffset = -t * 160; g.beginPath();   // flow highlights
        for (let s = 0; s <= 24; s++) { const q = pt(e * s / 24); s ? g.lineTo(q[0], q[1] - 1.5) : g.moveTo(q[0], q[1] - 1.5) } g.stroke(); g.setLineDash([]);
      });

      // ---------------- capacity gauge on the pelletiser: the needle sweeps to the red line on "capacity"
      g = ctx2(cGauge);
      const kg = rv(4);
      if (kg > 0) { g.globalAlpha = kg; const A0 = Math.PI * 0.8, A1 = Math.PI * 2.2;
        g.fillStyle = X.room0; g.strokeStyle = steelCol(984); g.lineWidth = 3; g.beginPath(); g.arc(GAU[0], GAU[1], GAUR, 0, 6.283); g.fill(); g.stroke();
        for (let k = 0; k <= 8; k++) { const a = E.lerp(A0, A1, k / 8), r1 = GAUR - 6, r2 = GAUR - (k % 4 ? 11 : 15); g.strokeStyle = k >= 7 ? X.pink : steelCol(984, 0.8); g.lineWidth = 2;
          g.beginPath(); g.moveTo(GAU[0] + Math.cos(a) * r1, GAU[1] + Math.sin(a) * r1); g.lineTo(GAU[0] + Math.cos(a) * r2, GAU[1] + Math.sin(a) * r2); g.stroke() }
        const nk = pop(E.P(t, at.capacity, at.capacity + 0.62)), na = E.lerp(A0 + 0.05, A1 - 0.06, nk) + Math.sin(t * 9) * 0.015 * nk;
        g.strokeStyle = X.sugar; g.lineWidth = 3; g.beginPath(); g.moveTo(GAU[0], GAU[1]); g.lineTo(GAU[0] + Math.cos(na) * (GAUR - 8), GAU[1] + Math.sin(na) * (GAUR - 8)); g.stroke();
        g.fillStyle = nk > 0.9 ? X.pink : X.sugar; g.beginPath(); g.arc(GAU[0], GAU[1], 4, 0, 6.283); g.fill(); g.globalAlpha = 1 }

      // ---------------- the silo: last year's sugar (cream) with the plant's pellets piling on top
      g = ctx2(cSilo);
      const ks = rv(5);
      const fillK = quick(E.P(t, tFill0, tFill1)), pinkNow = pinkH * fillK, surfY = CREAM_TOP - pinkNow;
      const mound = 16 * Math.min(1, fillK * 3);
      if (ks > 0) { g.save(); g.globalAlpha = ks; g.filter = ks < 0.99 ? `blur(${(1 - ks) * 12}px)` : 'none';
        g.fillStyle = `rgba(${X.blackRGB},.6)`; g.beginPath(); g.moveTo(S.x0, S.bot); g.lineTo(S.x0, S.eave); g.lineTo((S.x0 + S.x1) / 2, S.apex); g.lineTo(S.x1, S.eave); g.lineTo(S.x1, S.bot); g.closePath(); g.fill();
        g.save(); g.beginPath(); g.rect(S.ix0, S.eave, S.ix1 - S.ix0, S.floor - S.eave); g.clip();
        g.drawImage(texCream, 0, 0, 340, creamH + 4, S.ix0 - 4, CREAM_TOP, 340, creamH + 4);
        if (pinkNow > 0.5) { g.beginPath(); g.moveTo(S.ix0, CREAM_TOP + 1); g.lineTo(S.ix0, surfY + mound * 0.2); g.quadraticCurveTo(665, surfY - mound * 1.6, S.ix1, surfY + mound * 0.2); g.lineTo(S.ix1, CREAM_TOP + 1); g.closePath();
          g.save(); g.clip(); g.drawImage(texPink, 0, 0, 340, 260, S.ix0 - 4, CREAM_TOP - 250, 340, 260); g.restore() }
        const shade = g.createLinearGradient(S.ix0, 0, S.ix1, 0); shade.addColorStop(0, `rgba(${X.blackRGB},.42)`); shade.addColorStop(0.32, `rgba(${X.blackRGB},0)`); shade.addColorStop(0.7, `rgba(${X.blackRGB},0)`); shade.addColorStop(1, `rgba(${X.blackRGB},.5)`);
        g.fillStyle = shade; g.fillRect(S.ix0, S.eave, S.ix1 - S.ix0, S.floor - S.eave);
        // "last": a glint runs across the cream (the business the company already has)
        const gl = E.P(t, at.last - 0.1, at.last + 0.6); if (gl > 0 && gl < 1) { const gx = E.lerp(S.ix0 - 120, S.ix1 + 120, quick(gl)), sh = g.createLinearGradient(gx - 70, 0, gx + 70, 0);
          sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(0.5, 'rgba(255,255,255,.35)'); sh.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = sh; g.fillRect(S.ix0, CREAM_TOP, S.ix1 - S.ix0, creamH) }
        g.restore();
        // the expected level, dashed, on "expects"; solid once the pile reaches it
        const ex = quick(E.P(t, at.expects, at.expects + 0.3)), reached = fillK > 0.995;
        if (ex > 0) { g.strokeStyle = `rgba(${X.pinkRGB},${reached ? 1 : 0.9})`; g.lineWidth = reached ? 4 : 3; g.setLineDash(reached ? [] : [10, 8]); g.lineDashOffset = -t * 20;
          g.beginPath(); g.moveTo(S.ix0, PINK_TOP); g.lineTo(E.lerp(S.ix0, S.ix1, ex), PINK_TOP); g.stroke(); g.setLineDash([]) }
        // the shell in section: walls with hatched thickness, roof, ribs
        const wall = (x0) => { g.save(); g.beginPath(); g.rect(x0, S.eave, 13, S.bot - S.eave); g.clip(); g.fillStyle = X.room0; g.fillRect(x0, S.eave, 13, S.bot - S.eave);
          g.strokeStyle = steelCol(700, 0.6); g.lineWidth = 1.5; for (let y = S.eave - 20; y < S.bot; y += 9) { g.beginPath(); g.moveTo(x0, y + 13); g.lineTo(x0 + 13, y); g.stroke() } g.restore() };
        wall(S.x0); wall(S.ix1);
        g.strokeStyle = steelCol(500); g.lineWidth = 4; g.lineJoin = 'round';
        g.beginPath(); g.moveTo(S.x0, S.bot); g.lineTo(S.x0, S.eave); g.lineTo((S.x0 + S.x1) / 2, S.apex); g.lineTo(S.x1, S.eave); g.lineTo(S.x1, S.bot); g.stroke();
        g.beginPath(); g.moveTo(S.ix0, S.floor); g.lineTo(S.ix0, S.eave + 6); g.moveTo(S.ix1, S.floor); g.lineTo(S.ix1, S.eave + 6); g.stroke();
        g.strokeStyle = steelCol(500, 0.5); g.lineWidth = 2; g.beginPath(); g.moveTo(S.x0 - 8, S.bot); g.lineTo(S.x1 + 8, S.bot); g.stroke();
        g.restore() }
      // ---------------- pellets: chopped at the rotor, blown up the line, rained onto the pile
      g = ctx2(cPel);
      if (t > tPel0) { const dt = 0.026, v = 980, i0 = Math.max(0, Math.floor((t - tPel0 - 1.9) / dt)), i1 = Math.floor((t - tPel0) / dt);
        for (let i = i0; i <= i1; i++) { const age = t - tPel0 - i * dt; let s = age * v, x, y;
          if (s < RP.L) { [x, y] = ptAt(RP, s); x += (H(i) - 0.5) * 7; y += (H(i + 2) - 0.5) * 7 }
          else { const ft = (s - RP.L) / v; x = 665 + (H(i) - 0.5) * 40 * (1 + ft * 3); y = 384 + 260 * ft + 1400 * ft * ft;
            const top = surfY - mound * 1.6 * (1 - Math.min(1, Math.abs(x - 665) / 162)); if (y > top) continue }
          g.fillStyle = X.pink; g.beginPath(); g.ellipse(x, y, 4.4, 3, H(i + 5) * 3, 0, 6.283); g.fill() } }

      // ---------------- "a third more": the cream is ticked into thirds, its top third lifts onto the pink
      g = ctx2(cGhost);
      const tk = quick(E.P(t, at.third, at.third + 0.24));
      if (tk > 0) { g.strokeStyle = `rgba(${X.roomRGB},.55)`; g.lineWidth = 2.5; g.setLineDash([8, 7]);
        [1, 2].forEach((n, j) => { const y = CREAM_TOP + creamH * n / 3, k = quick(E.P(t, at.third + j * 0.07, at.third + j * 0.07 + 0.24)); g.beginPath(); g.moveTo(S.ix0, y); g.lineTo(E.lerp(S.ix0, S.ix1, k), y); g.stroke() });
        g.setLineDash([]);
        const lift = heavy(E.P(t, at.more, at.more + 0.5)), gy = E.lerp(CREAM_TOP, CREAM_TOP - creamH / 3, lift), gh = creamH / 3;
        const ga = quick(E.P(t, at.third + 0.12, at.third + 0.3));
        if (ga > 0) { g.fillStyle = `rgba(${X.sugarRGB},${0.18 + 0.12 * (1 - lift)})`; g.fillRect(S.ix0 + 4, gy + 2, S.ix1 - S.ix0 - 8, gh - 4);
          g.strokeStyle = lift > 0.5 ? `rgba(${X.sugarRGB},${ga})` : `rgba(${X.roomRGB},${0.8 * ga})`; g.lineWidth = 3; g.setLineDash([12, 8]); g.lineDashOffset = -t * 24;
          g.strokeRect(S.ix0 + 4, gy + 2, S.ix1 - S.ix0 - 8, gh - 4); g.setLineDash([]) } }

      // ---------------- type: PLA one letter per spoken letter; the two years land on their spoken figures
      const plaOut = gather(E.P(t, at.at - 0.05, at.at + 0.22));
      [...pla.children].forEach((s, i) => { const t0 = [at.p, at.l, tA][i] - 0.04, k = glide(E.P(t, t0, t0 + 0.22));
        E.css(s, { opacity: k * (1 - plaOut), transform: `translateY(${(1 - k) * -16 + plaOut * 10}px)`, filter: `blur(${(1 - k) * 12 + plaOut * 10}px)` }) });
      const figAt = (f, tEnd, cy) => { const k = land(E.P(t, tEnd - 0.06, tEnd + 0.2)), s = f._s || 0.7, w = (f._w || 400) * s;
        E.css(f, { opacity: fontsIn ? Math.min(1, k * 1.6) : 0, transform: `translate(${S.ix0 + (S.ix1 - S.ix0 - w) / 2}px, ${cy - 48 * s + (1 - k) * -14}px) scale(${s * (1.04 - 0.04 * pop(E.P(t, tEnd - 0.02, tEnd + 0.16)))})`, filter: `blur(${(1 - k) * 12}px)` }) };
      figAt(f1, at.figEnd, PINK_TOP + pinkH / 2 - 4);
      figAt(f2, at.baseEnd, CREAM_TOP + creamH / 2 + 2);
      const lk = land(E.P(t, at.makes + 0.05, at.makes + 0.35));
      E.css(logo, { opacity: lk, transform: `translateX(${(1 - lk) * -22}px) scale(${0.96 + 0.04 * lk})`, filter: `blur(${(1 - lk) * 8}px)` });
    },
  };
});
