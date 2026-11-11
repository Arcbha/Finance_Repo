// @shot {"props": ["revenue", "base", "share", "label"], "optional": ["kinetic", "aroll", "explain"], "anchors": ["in", "plastic", "called", "p", "l", "made", "from", "makes", "at", "full", "capacity", "expects", "figEnd", "year", "third", "more", "last", "baseEnd"]}
// PlantSection — S3 INDUSTRY SET PIECE (loop 2). The print bed tips edge-on into a line; the line glows and the plant's
// steel is extruded out of it in outline before the floor drops away (viewpoint: top view -> orthographic night section).
// The integrated mill, big: a basement belt brings the company's own sugar to a bucket elevator, it pours into the
// fermenter, the reactor window shows lactide rings opening into the PLA chain (one link per spoken letter), strands are
// chopped into pellets and blown up a glass riser into the SILO, which fills the frame's centre-right. The silo is the
// year: cream sugar = last year's revenue (figures:fy26_revenue_cr); the pink pellets pile on top at the plant's rate
// until the pink layer is the company's estimate (figures:pla_revenue_full_cr), its height = cream x
// figures:pla_rev_vs_fy26_pct. The readout counts with the pile (value = estimate x fill). The silo is alive while it
// waits: a radar level sensor pings the surface, a work-light beam with dust, a level gauge on the wall, and on "full" a
// reactor pulse runs the pipes into the silo and lifts the dashed full-capacity line. On "third" the cream is ticked
// into thirds and its top third lifts onto the pink.
// Palette: color.json "setpiece" tokens only (colorist's tokens; steel_cold = X.cold).
'use strict';
E.shot('PlantSection', ctx => {
  const { props: p, at, cam } = ctx;
  const X = { room0: '#141A22', room1: '#080403', steel: '#3A4D5E', cold: '#5F8FB5', lit: '#DDE9F0', hair: '#8CA7BA', sugar: '#F7EFE3', pink: '#FF3D8B', ink: '#141A22',
    roomRGB: '20,26,34', blackRGB: '8,4,3', steelRGB: '58,77,94', coldRGB: '95,143,181', litRGB: '221,233,240', sugarRGB: '247,239,227', pinkRGB: '255,61,139', hairRGB: '140,167,186' };
  const T = at.in, NX = ctx.next ? ctx.next.at.in : T + 13.8;
  // curves (studio/easing-library.json): glide-settle, snap-land, heavy-stop, quick-standard, line-slide, impact-pop,
  // gather-exit; the focus-pull land (12 px -> sharp in ~0.2 s) from ig-DfSrDF-Riau
  const glide = E.bez(.2, 0, 0, 1), land = E.bez(.08, .55, .2, 1), heavy = E.bez(.65, 0, .3, 1), quick = E.bez(.4, 0, .2, 1);
  const line = E.bez(.25, .8, .25, 1), pop = E.bez(.34, 1.3, .64, 1), gather = E.bez(.625, .2, .775, .675);
  const H = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const mixRGB = (a, b, m) => a.split(',').map((v, i) => Math.round(E.lerp(+v, +b.split(',')[i], m))).join(',');
  const ARC = 'Archivo, Inter, sans-serif';
  const tA = at.l + (at.l - at.p);                                  // the spoken "A" (P, L, A are evenly spaced)

  // ---- process cluster: drawn in its own space (the v1 geometry) and placed 1.22x larger in the world
  const PS = 1.22, DX = -80, DY = -98, pw = (x, y) => [x * PS + DX, y * PS + DY];
  const procT = g => g.setTransform(PS, 0, 0, PS, DX, DY);
  const FEED = [[98, 392], [214, 392], [214, 452]];
  const FER = { x0: 128, x1: 300, top: 452, bot: 640, apex: 420, out: [214, 682] };
  const REA = { x0: 140, x1: 420, y0: 722, y1: 812, wx0: 166, wx1: 396, wy0: 738, wy1: 796 };
  const DIE = { x0: 126, x1: 166, y0: 848, y1: 912 };
  const SY = [862, 874, 886, 898], ROT = [394, 886], ROTR = 30, GAU = [394, 952], GAUR = 26;
  const BATH = { x0: 184, x1: 352, y0: 880, y1: 934 };
  // ---- world geometry (screen px at rest; the silo fills centre-right, the basement fills the lower band)
  const FLOOR = 1290, LINE0 = 902;
  const ELV = { x0: 22, x1: 58, top: 352, bot: 1660 };              // bucket elevator: basement belt -> feed head
  const RISER = [[437, 983], [458, 983], [458, 312], [675, 312], [675, 352]];
  const S = { x0: 478, x1: 872, eave: 384, apex: 340, bot: 1290, ix0: 492, ix1: 858, floor: 1284, top: 412, inlet: 675 };
  const RADAR = [800, 368], LAMP = [566, 400];
  const rev = +p.revenue.value, base = +p.base.value, share = +p.share.value / 100;
  const creamH = (S.floor - S.top) * base / (base + rev), pinkH = creamH * share;   // the pink is share x the cream
  const CREAM_TOP = S.floor - creamH, PINK_TOP = CREAM_TOP - pinkH;
  const count = (f, k) => String(f.display).replace(/[\d,]+/, (k >= 1 ? +f.value : Math.round(+f.value * k / 10) * 10).toLocaleString('en-IN'));

  // ---- timing (every time hangs off a spoken word)
  const tRev = [0, .09, .21, .36, .5, .7, .78].map(o => T + 0.2 + o);  // lead + reactions, uneven
  const tLift = at.made + 0.05, tFeed = at.made + 0.85;              // sugar: 0.8 s up the elevator, then the feed
  const TRAVEL = 1.0, V = 1250;                                       // a pellet: rotor -> riser -> silo surface
  const tTrickle = at.makes, tPulse = at.full, tBurst = at.full + 0.9, tSurge = at.expects + 0.35, tLand = at.figEnd;
  const tStrand1 = at.makes - TRAVEL - 0.6, tRot0 = at.makes - TRAVEL;
  // arrival rate at the silo: a trickle from "makes", the reactor pulse's burst, a steady pour, the surge into the figure
  const rateArr = t => {
    if (t < tTrickle) return 0;
    if (t < tBurst) return 0.15;
    if (t < tBurst + 0.47) return E.lerp(1, 0.35, quick(E.P(t, tBurst, tBurst + 0.47)));
    if (t < tSurge) return E.lerp(0.35, 0.5, E.P(t, tBurst + 0.47, tSurge));
    if (t < tLand) return E.lerp(0.5, 1, Math.pow(E.P(t, tSurge, tLand), 0.7));
    return E.lerp(1, 0.06, quick(E.P(t, tLand, tLand + 0.3)));
  };
  const cum = []; { let a = 0; for (let t = tTrickle; t <= tLand + 0.0001; t += 0.005) { cum.push(a); a += rateArr(t) * 0.005 } cum.total = a }
  const fillK = t => { if (t <= tTrickle) return 0; if (t >= tLand) return 1; const f = (t - tTrickle) / 0.005, i = Math.floor(f);
    return E.lerp(cum[i], cum[Math.min(cum.length - 1, i + 1)], f - i) / cum.total };
  // the camera: one slow push (shotlist move, 3 %) and here the drop that follows the pellets down at the surge
  const KEYS = [[T, 478, 860, 1], [at.expects + 0.3, 478, 860, 1], [tLand - 0.17, 478, 905, 1], [NX, 478, 911, 1]];
  const poly = pts => { const seg = []; let L = 0; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); L += l } return { pts, seg, L } };
  const ptAt = (P, s) => { let a = 0; for (let i = 0; i < P.seg.length; i++) { if (a + P.seg[i] >= s) { const f = (s - a) / P.seg[i]; return [E.lerp(P.pts[i][0], P.pts[i + 1][0], f), E.lerp(P.pts[i][1], P.pts[i + 1][1], f)] } a += P.seg[i] } return P.pts[P.pts.length - 1] };
  const FP = poly(FEED), RP = poly(RISER);
  const PULSE = poly([pw(330, 767), pw(160, 767), pw(152, 812), pw(152, 860), pw(166, 874), pw(270, 902), pw(364, 890), ...RISER]);
  const rotAng = t => { if (t < tRot0) return 0; let a = 4 * (t - tRot0); if (t > at.capacity) { const u = t - at.capacity, tau = 0.45; a += 20 * (u - tau * (1 - Math.exp(-u / tau))) } return a };

  let root, cBack, cSteel, cBrew, cChain, cStrand, cPel, cSilo, cGauge, cGhost, cFore, logo, pla, f1, f2, texCream, texPink;
  const cv = a => E.el(`<canvas class="abs" data-asset="${a}" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
  const ctx2 = c => { const g = c.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920); g.globalAlpha = 1; g.filter = 'none'; return g };
  return {
    z: 6,
    win: [T - 0.02, NX + 0.3],
    keys: KEYS,
    fast: [[tBurst - 0.02, tBurst + 0.12], [tLand - 0.02, tLand + 0.14]],
    events: [T, T + 0.25, at.plastic, at.called, at.p, at.l, tA, at.made, tFeed, at.makes, at.at, at.full, at.capacity, tBurst, at.expects, tSurge,
      tLand, at.third, at.third + 0.35, at.more + 0.56, at.baseEnd - 0.66, at.baseEnd, NX - 0.1],
    build() {
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 860px"></div>`);
      cBack = cv('plant-hall'); cSteel = cv('plant-section'); cBrew = cv('fermenter-brew'); cChain = cv('pla-chain');
      cStrand = cv('pla-strands'); cPel = cv('pellet-line'); cSilo = cv('revenue-silo'); cGauge = cv('capacity-gauge'); cGhost = cv('third-ghost'); cFore = cv('sugar-belt');
      // the company mark: the B roundel + "Balrampur" only (two crops of the presentation logo; legal-name line dropped)
      const s = 0.42, img = (l, tp) => `<img src="${E.asset('assets/logo-balrampur.png')}" style="position:absolute;left:${l}px;top:${tp}px;width:${816 * s}px;height:auto;max-width:none">`;
      logo = E.el(`<div class="abs" data-asset="company-mark" style="left:86px;top:272px;display:flex;align-items:center;gap:12px;padding:10px 18px 10px 12px;border-radius:12px;background:${X.sugar};box-shadow:0 10px 28px rgba(${X.blackRGB},.55);opacity:0;transform-origin:0 50%">
        <div style="position:relative;overflow:hidden;width:${Math.round(154 * s)}px;height:${Math.round(189 * s)}px">${img(0, 0)}</div>
        <div style="position:relative;overflow:hidden;width:${Math.round((816 - 226) * s)}px;height:${Math.round(104 * s)}px">${img(-226 * s, 0)}</div></div>`);
      pla = E.el(`<div class="abs" data-asset="pla-label" style="left:76px;top:1080px;font-family:${ARC};font-weight:900;font-stretch:62%;font-size:200px;line-height:1;white-space:nowrap;color:${X.pink};text-shadow:0 0 34px rgba(${X.pinkRGB},.45)">${String(p.label).split('').map(c => `<span style="display:inline-block;opacity:0;transform-origin:50% 100%">${E.esc(c)}</span>`).join('')}</div>`);
      const figEl = (a) => E.el(`<div class="abs" data-asset="${a}" style="left:${S.ix0}px;top:0;width:${S.ix1 - S.ix0}px;text-align:center;font-family:${ARC};font-weight:800;font-stretch:62%;font-size:104px;line-height:1;white-space:nowrap;font-variant-numeric:tabular-nums;transform-origin:50% 50%;color:${X.ink};opacity:0"></div>`);
      f1 = figEl('fig-plastic-year'); f2 = figEl('fig-sugar-year');
      f1.textContent = p.revenue.display; f2.textContent = p.base.display;
      root.append(cBack, cSilo, cSteel, cBrew, cChain, cStrand, cGauge, cPel, cGhost, cFore, pla, f1, f2);
      cam.append(root);
      ctx.layer.appendChild(logo);                                    // a plate, held still while the camera drops
      const tex = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d')); return c };
      texCream = tex(380, 900, g => {                                 // sugar crystals (deterministic)
        g.fillStyle = X.sugar; g.fillRect(0, 0, 380, 900);
        for (let i = 0; i < 6600; i++) { const x = H(i) * 380, y = H(i + 9e3) * 900, s = 1.2 + H(i + 4e3) * 2.6, a = H(i + 7e3);
          g.save(); g.translate(x, y); g.rotate(a * 3.14); g.fillStyle = a < 0.55 ? `rgba(${X.roomRGB},${0.05 + 0.08 * H(i + 3)})` : `rgba(255,255,255,${0.5 + 0.4 * H(i + 5)})`; g.fillRect(-s / 2, -s / 2, s, s); g.restore() }
      });
      texPink = tex(380, 320, g => {                                  // moulded pellets
        g.fillStyle = X.pink; g.fillRect(0, 0, 380, 320);
        for (let r = 0; r < 47; r++) for (let q = 0; q < 39; q++) { const i = r * 40 + q, x = q * 10 + (r % 2) * 5 + (H(i) - 0.5) * 3, y = r * 7 + (H(i + 1) - 0.5) * 2;
          g.save(); g.translate(x, y); g.rotate((H(i + 2) - 0.5) * 1.2);
          g.fillStyle = `rgba(${X.roomRGB},${0.16 + 0.12 * H(i + 3)})`; g.beginPath(); g.ellipse(0.8, 1.2, 4.6, 3.2, 0, 0, 6.283); g.fill();
          g.fillStyle = X.pink; g.beginPath(); g.ellipse(0, 0, 4.4, 3, 0, 0, 6.283); g.fill();
          g.fillStyle = `rgba(${X.sugarRGB},${0.25 + 0.2 * H(i + 4)})`; g.beginPath(); g.ellipse(-1.4, -1, 1.6, 0.9, 0, 0, 6.283); g.fill(); g.restore() }
      });
    },
    render(t) {
      const fontsIn = document.fonts.check(`800 104px ${ARC}`);
      if (fontsIn && !f1._fit) { [f1, f2].forEach(f => { const m = document.createElement('span'); m.style.cssText = `font:800 104px ${ARC};font-stretch:62%;white-space:nowrap;position:absolute;visibility:hidden`; m.textContent = f.textContent; f.appendChild(m);
        const w = m.offsetWidth; f.removeChild(m); f.style.fontSize = `${Math.round(104 * Math.min(1, 326 / Math.max(1, w)))}px`; f._fit = true }) }
      const rv = i => glide(E.P(t, tRev[i], tRev[i] + 0.34));               // focus-pull reveal per group
      const lit = y => glide(E.P(t, at.at + (y - 320) / 1000 * 0.42, at.at + (y - 320) / 1000 * 0.42 + 0.34));   // lights sweep down the plant
      const steelCol = (y, a = 1) => `rgba(${mixRGB(X.coldRGB, X.litRGB, 0.7 * lit(y))},${a})`;
      const run = glide(E.P(t, at.at, at.capacity + 0.4));
      const lights = lit(500);
      const camY = E.cam(KEYS, t)[1] - 860;                                  // the drop, for parallax depth
      const floorY = E.lerp(LINE0, FLOOR, heavy(E.P(t, T + 0.22, T + 0.8)));
      const out = gather(E.P(t, NX - 0.1, NX + 0.26));
      E.css(root, { opacity: 1 - out, transform: `scale(${1 - 0.03 * out})`, filter: out > 0 ? `blur(${out * 10}px)` : 'none' });
      const fk = fillK(t), pinkNow = pinkH * fk, surfY = CREAM_TOP - pinkNow, mound = 22 * Math.min(1, fk * 3) * (1 - 0.35 * quick(E.P(t, tLand, tLand + 0.5)));
      const topAt = x => surfY - mound * 1.6 * (1 - Math.min(1, Math.abs(x - S.inlet) / 183));

      // ---------------- the hall: cold room light, far bracing (parallax), the floor slab (S2's line) and the basement
      let g = ctx2(cBack);
      const bg = g.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, X.room0); bg.addColorStop(0.7, X.room1); bg.addColorStop(1, X.room1);
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      const key = g.createRadialGradient(860, 260, 40, 820, 420, 900); key.addColorStop(0, `rgba(${X.litRGB},${0.08 + 0.05 * lights})`); key.addColorStop(1, `rgba(${X.litRGB},0)`);
      g.fillStyle = key; g.fillRect(0, 0, 1080, 1920);
      if (run > 0) { const hot = g.createRadialGradient(...pw(280, 880), 10, ...pw(280, 880), 420); hot.addColorStop(0, `rgba(${X.pinkRGB},${0.22 * run})`); hot.addColorStop(1, `rgba(${X.pinkRGB},0)`); g.fillStyle = hot; g.fillRect(0, 0, 1080, 1920) }
      const r0 = rv(0), dr = (t - T) * 3 + Math.sin(t * 0.4) * 4, far = camY * 0.45;
      g.globalAlpha = r0 * 0.9;
      g.strokeStyle = `rgba(${X.steelRGB},.55)`; g.lineWidth = 2;
      for (let k = 0; k < 6; k++) { const x = 40 + k * 230 - dr * 0.5; g.beginPath(); g.moveTo(x, 120 + far); g.lineTo(x, FLOOR + far); g.stroke();
        if (k < 5) for (let b = 0; b < 3; b++) { const y0 = 200 + b * 360 + far, x2 = x + 230; g.beginPath(); g.moveTo(x, y0); g.lineTo(x2, y0 + 360); g.moveTo(x2, y0); g.lineTo(x, y0 + 360); g.stroke() } }
      g.strokeStyle = `rgba(${X.steelRGB},.35)`; g.lineWidth = 1;
      for (let y = 200; y < FLOOR; y += 360) { g.beginPath(); g.moveTo(0, y + far); g.lineTo(1080, y + far); g.stroke() }
      const near = (x) => { g.fillStyle = X.room0; g.fillRect(x - 22, 0, 44, 1920); g.fillStyle = `rgba(${X.steelRGB},.9)`; g.fillRect(x - 22, 0, 6, 1920); g.fillRect(x + 16, 0, 6, 1920);
        g.fillStyle = `rgba(${X.litRGB},.12)`; g.fillRect(x + 20, 0, 2, 1920) };
      near(1052 - dr * 1.4);
      g.globalAlpha = 1;
      // the basement under the slab: a dark trench (the captions' ground), its back wall faintly ribbed
      const tr0 = floorY + 46;
      const tg = g.createLinearGradient(0, tr0, 0, 1920); tg.addColorStop(0, '#0B0A0B'); tg.addColorStop(1, X.room1); g.fillStyle = tg; g.fillRect(0, tr0, 1080, 1920 - tr0);
      g.strokeStyle = `rgba(${X.steelRGB},.22)`; g.lineWidth = 1.5;
      for (let x = 30 - dr * 0.8; x < 1100; x += 150) { g.beginPath(); g.moveTo(x, tr0); g.lineTo(x, 1920); g.stroke() }
      // floor slab: the line the print bed tipped into — bright, glowing pink as it arrives — hatched below
      const arrive = 1 - glide(E.P(t, T + 0.7, T + 1.5));
      g.save(); g.shadowColor = `rgba(${X.pinkRGB},${0.95 * arrive + 0.15})`; g.shadowBlur = 16 + 18 * arrive;
      g.fillStyle = arrive > 0.2 ? `rgba(${mixRGB(X.litRGB, X.pinkRGB, 0.55 * arrive)},1)` : X.lit; g.fillRect(0, floorY - 2 - 1.5 * arrive, 1080, 4 + 3 * arrive); g.restore();
      g.save(); g.beginPath(); g.rect(0, floorY + 2, 1080, 44); g.clip(); g.fillStyle = X.room0; g.fillRect(0, floorY + 2, 1080, 44); g.strokeStyle = `rgba(${X.steelRGB},.75)`; g.lineWidth = 2;
      for (let x = -60; x < 1140; x += 16) { g.beginPath(); g.moveTo(x, floorY + 46); g.lineTo(x + 44, floorY + 2); g.stroke() } g.restore();

      // ---------------- entry: the plant's outline is extruded out of the line, up and down, before the steel arrives
      g = ctx2(cSteel); g.lineJoin = 'round'; g.lineCap = 'round';
      const trK = line(E.P(t, T, T + 0.5)), trA = 1 - glide(E.P(t, T + 0.8, T + 1.35));
      if (trA > 0 && trK > 0) {
        const yA = LINE0 - trK * (LINE0 - 290), yB = LINE0 + trK * (FLOOR + 6 - LINE0);
        g.save(); g.beginPath(); g.rect(0, yA, 1080, yB - yA); g.clip(); g.globalAlpha = trA;
        g.shadowColor = `rgba(${X.pinkRGB},.85)`; g.shadowBlur = 12; g.strokeStyle = X.lit; g.lineWidth = 2.5;
        g.beginPath(); g.moveTo(S.x0, S.bot); g.lineTo(S.x0, S.eave); g.lineTo(S.inlet, S.apex); g.lineTo(S.x1, S.eave); g.lineTo(S.x1, S.bot); g.stroke();
        g.beginPath(); RISER.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke();
        g.strokeRect(ELV.x0, ELV.top, ELV.x1 - ELV.x0, ELV.bot - ELV.top);
        procT(g); g.lineWidth = 2.5 / PS;
        g.beginPath(); g.moveTo(FER.x0, FER.bot); g.lineTo(FER.x0, FER.top); g.quadraticCurveTo((FER.x0 + FER.x1) / 2, FER.apex - 28, FER.x1, FER.top); g.lineTo(FER.x1, FER.bot); g.lineTo(FER.out[0], FER.out[1]); g.closePath(); g.stroke();
        g.beginPath(); g.roundRect(REA.x0, REA.y0, REA.x1 - REA.x0, REA.y1 - REA.y0, 45); g.stroke();
        g.strokeRect(DIE.x0, DIE.y0, DIE.x1 - DIE.x0, DIE.y1 - DIE.y0); g.strokeRect(BATH.x0, BATH.y0, BATH.x1 - BATH.x0, BATH.y1 - BATH.y0);
        g.beginPath(); g.arc(ROT[0], ROT[1], ROTR, 0, 6.283); g.stroke();
        g.restore();
      }

      // ---------------- world steel: the bucket elevator and the glass riser to the silo
      const grp = (i, fn, proc) => { const k = rv(i); if (k <= 0) return; g.save(); if (proc) procT(g); g.globalAlpha = k; g.filter = k < 0.99 ? `blur(${(1 - k) * 12}px)` : 'none'; g.translate(0, (1 - k) * -10); fn(); g.restore() };
      const tube = (pts, w, y) => { g.strokeStyle = steelCol(y); g.lineWidth = w + 6; g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke();
        g.strokeStyle = X.room1; g.lineWidth = w; g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke() };
      grp(1, () => {
        g.fillStyle = X.room0; g.strokeStyle = steelCol(900); g.lineWidth = 4; g.fillRect(ELV.x0, ELV.top, ELV.x1 - ELV.x0, ELV.bot - ELV.top); g.strokeRect(ELV.x0, ELV.top, ELV.x1 - ELV.x0, ELV.bot - ELV.top);
        g.fillRect(ELV.x0 - 6, ELV.top - 16, ELV.x1 - ELV.x0 + 22, 40); g.strokeRect(ELV.x0 - 6, ELV.top - 16, ELV.x1 - ELV.x0 + 22, 40);     // the head
        // inside: the sugar column rises to the head on "made" (0.8 s travel), then buckets keep climbing
        const lift = quick(E.P(t, tLift, tFeed - 0.05)), yTop = E.lerp(ELV.bot, ELV.top + 10, lift);
        if (lift > 0) { g.fillStyle = `rgba(${X.sugarRGB},.22)`; g.fillRect(ELV.x0 + 8, yTop, ELV.x1 - ELV.x0 - 16, ELV.bot - yTop);
          g.save(); g.beginPath(); g.rect(ELV.x0 + 6, yTop, ELV.x1 - ELV.x0 - 12, ELV.bot - yTop); g.clip();
          for (let y = ELV.bot - ((t - tLift) * 260) % 44; y > ELV.top - 44; y -= 44) { g.fillStyle = X.sugar; g.fillRect(ELV.x0 + 9, y, ELV.x1 - ELV.x0 - 18, 9); g.fillStyle = steelCol(900, 0.9); g.fillRect(ELV.x0 + 8, y + 9, ELV.x1 - ELV.x0 - 16, 3) }
          g.restore();
          if (lift < 1) { const hg = g.createRadialGradient(40, yTop, 0, 40, yTop, 40); hg.addColorStop(0, `rgba(${X.sugarRGB},.75)`); hg.addColorStop(1, `rgba(${X.sugarRGB},0)`); g.fillStyle = hg; g.fillRect(0, yTop - 40, 90, 80) } }
        else { g.strokeStyle = steelCol(900, 0.35); g.lineWidth = 2; for (let y = ELV.bot - ((t - T) * 30) % 44; y > ELV.top; y -= 44) { g.beginPath(); g.moveTo(ELV.x0 + 9, y); g.lineTo(ELV.x1 - 9, y); g.stroke() } }
      });
      grp(6, () => {                                                  // pneumatic line (a glass tube: the pellets show)
        g.strokeStyle = steelCol(600); g.lineWidth = 22; g.beginPath(); RISER.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke();
        g.strokeStyle = X.room1; g.lineWidth = 15; g.beginPath(); RISER.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke();
        g.strokeStyle = `rgba(${X.litRGB},.12)`; g.lineWidth = 3; g.beginPath(); RISER.forEach((q, i) => i ? g.lineTo(q[0] - 4, q[1] - 4) : g.moveTo(q[0] - 4, q[1] - 4)); g.stroke();
      });

      // ---------------- the process steel (process space, 1.22x), cold slate until the lights sweep on
      grp(1, () => tube(FEED, 16, 392), true);
      grp(2, () => {                                                  // fermenter: dome, body, cone, agitator
        g.fillStyle = `rgba(${X.blackRGB},.55)`; g.strokeStyle = steelCol(560); g.lineWidth = 4;
        g.beginPath(); g.moveTo(FER.x0, FER.bot); g.lineTo(FER.x0, FER.top); g.quadraticCurveTo((FER.x0 + FER.x1) / 2, FER.apex - 28, FER.x1, FER.top); g.lineTo(FER.x1, FER.bot);
        g.lineTo(FER.out[0] + 14, FER.out[1] - 6); g.lineTo(FER.out[0] - 14, FER.out[1] - 6); g.closePath(); g.fill(); g.stroke();
        g.strokeStyle = steelCol(560, 0.35); g.lineWidth = 2; for (let y = FER.top + 40; y < FER.bot; y += 48) { g.beginPath(); g.moveTo(FER.x0, y); g.lineTo(FER.x0 + 10, y); g.moveTo(FER.x1 - 10, y); g.lineTo(FER.x1, y); g.stroke() }
        tube([[FER.out[0], FER.out[1] - 6], [FER.out[0], 702], [404, 702], [404, REA.y0]], 12, 760);
      }, true);
      grp(3, () => {                                                  // reactor: a horizontal capsule with a sight window
        g.fillStyle = `rgba(${X.blackRGB},.6)`; g.strokeStyle = steelCol(840); g.lineWidth = 4; g.beginPath(); g.roundRect(REA.x0, REA.y0, REA.x1 - REA.x0, REA.y1 - REA.y0, 45); g.fill(); g.stroke();
        g.strokeStyle = steelCol(840, 0.8); g.lineWidth = 2; g.beginPath(); g.roundRect(REA.wx0 - 4, REA.wy0 - 4, REA.wx1 - REA.wx0 + 8, REA.wy1 - REA.wy0 + 8, 10); g.stroke();
        tube([[152, REA.y1], [152, DIE.y0]], 12, 900);
      }, true);
      grp(4, () => {                                                  // strand die, water bath, pelletiser
        g.fillStyle = X.room0; g.strokeStyle = steelCol(960); g.lineWidth = 4; g.beginPath(); g.roundRect(DIE.x0, DIE.y0, DIE.x1 - DIE.x0, DIE.y1 - DIE.y0, 6); g.fill(); g.stroke();
        SY.forEach(y => { g.fillStyle = steelCol(960); g.beginPath(); g.arc(DIE.x1, y, 3, 0, 6.283); g.fill() });
        const wt = g.createLinearGradient(0, BATH.y0, 0, BATH.y1); wt.addColorStop(0, `rgba(${X.hairRGB},.28)`); wt.addColorStop(1, `rgba(${X.hairRGB},.08)`);
        g.fillStyle = wt; g.fillRect(BATH.x0, BATH.y0, BATH.x1 - BATH.x0, BATH.y1 - BATH.y0);
        g.strokeStyle = steelCol(990); g.lineWidth = 3; g.beginPath(); g.moveTo(BATH.x0, BATH.y0 - 6); g.lineTo(BATH.x0, BATH.y1); g.lineTo(BATH.x1, BATH.y1); g.lineTo(BATH.x1, BATH.y0 - 6); g.stroke();
        g.strokeStyle = `rgba(${X.litRGB},.45)`; g.lineWidth = 1.5; g.beginPath();
        for (let x = BATH.x0; x <= BATH.x1; x += 4) { const y = BATH.y0 + Math.sin(x * 0.09 + t * (2 + 5 * run)) * (0.8 + 1.6 * run); x === BATH.x0 ? g.moveTo(x, y) : g.lineTo(x, y) } g.stroke();
        g.fillStyle = X.room0; g.strokeStyle = steelCol(980); g.lineWidth = 4; g.beginPath(); g.arc(ROT[0], ROT[1], ROTR, 0, 6.283); g.fill(); g.stroke();
        const a0 = rotAng(t); g.strokeStyle = steelCol(980, 0.9); g.lineWidth = 3;
        for (let k = 0; k < 6; k++) { const a = a0 + k * 1.047; g.beginPath(); g.moveTo(ROT[0], ROT[1]); g.lineTo(ROT[0] + Math.cos(a) * (ROTR - 6), ROT[1] + Math.sin(a) * (ROTR - 6)); g.stroke() }
        g.fillStyle = steelCol(980); g.beginPath(); g.arc(ROT[0], ROT[1], 5, 0, 6.283); g.fill();
      }, true);

      // ---------------- fermenter brew: the company's sugar pours in after its trip up the elevator, ferments, boils
      g = ctx2(cBrew); procT(g);
      const lvl = 0.1 + 0.55 * glide(E.P(t, tFeed + 0.1, at.makes + 0.3)) + 0.08 * run;
      const surf = FER.bot - (FER.bot - FER.top) * lvl;
      if (rv(2) > 0.5) {
        g.save(); g.beginPath(); g.rect(FER.x0 + 3, FER.top, FER.x1 - FER.x0 - 6, FER.bot - FER.top); g.clip();
        const br = g.createLinearGradient(0, surf, 0, FER.bot); br.addColorStop(0, `rgba(${X.sugarRGB},.62)`); br.addColorStop(1, `rgba(${X.sugarRGB},.22)`);
        g.fillStyle = br; g.beginPath(); g.moveTo(FER.x0, FER.bot);
        for (let x = FER.x0; x <= FER.x1; x += 6) g.lineTo(x, surf + Math.sin(x * 0.07 + t * (2.4 + 6 * run)) * (1 + 3 * run)); g.lineTo(FER.x1, FER.bot); g.closePath(); g.fill();
        const brew = 0.35 * glide(E.P(t, at.makes - 0.3, at.makes + 0.5)) + 0.65 * run;
        for (let i = 0; i < 40; i++) { if (H(i + 77) > brew) continue; const pd = 1.0 + H(i) * 1.3 - 0.5 * run, ph = H(i + 50) * pd, u = ((t + ph) % pd) / pd;
          const y = FER.bot - 6 - u * (FER.bot - 6 - surf), x = FER.x0 + 12 + H(i + 9) * (FER.x1 - FER.x0 - 24) + Math.sin(t * 3 + i) * 3;
          g.strokeStyle = `rgba(${X.sugarRGB},${0.7 * (1 - u * 0.6)})`; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, 2 + H(i + 3) * 3, 0, 6.283); g.stroke() }
        // agitator: never idle — turning from the start, faster once the sugar is in, fastest at full capacity
        const ia = 1.6 * (t - T) + 2.4 * Math.max(0, t - tFeed) + 6 * Math.max(0, t - at.at) * run; g.strokeStyle = steelCol(560, 0.85); g.lineWidth = 3; g.beginPath(); g.moveTo(214, FER.apex - 10); g.lineTo(214, 612); g.stroke();
        const bw = 44 * Math.cos(ia); g.lineWidth = 6; g.beginPath(); g.moveTo(214 - bw, 612); g.lineTo(214 + bw, 612); g.stroke();
        g.restore();
      }
      if (t > tFeed) { const dt = 0.028, v = 640, life = (FP.L + 260) / v, i0 = Math.max(0, Math.floor((t - tFeed - life) / dt)), i1 = Math.floor((t - tFeed) / dt);
        g.fillStyle = X.sugar;
        for (let i = i0; i <= i1; i++) { const age = t - tFeed - i * dt; let s = age * v, x, y;
          if (s < FP.L) { [x, y] = ptAt(FP, s); x += (H(i) - 0.5) * 6 } else { const ft = (s - FP.L) / v; x = 214 + (H(i) - 0.5) * 8; y = 452 + 120 * ft + 900 * ft * ft; if (y > surf) continue }
          g.save(); g.translate(x, y); g.rotate(H(i + 1) * 3 + age * 4); g.fillRect(-2.5, -2.5, 5, 5); g.restore() } }

      // ---------------- the reactor window: lactide rings open and link into the PLA chain (P, L, A, then the stream)
      g = ctx2(cChain); procT(g);
      if (rv(3) > 0.3) {
        g.save(); g.globalAlpha = rv(3); g.beginPath(); g.roundRect(REA.wx0, REA.wy0, REA.wx1 - REA.wx0, REA.wy1 - REA.wy0, 8); g.clip();
        g.fillStyle = `rgba(${X.blackRGB},.75)`; g.fillRect(REA.wx0, REA.wy0, 240, 70);
        const flash = Math.max(1 - E.P(t, at.called, at.called + 0.3), 0) * (t >= at.called ? 1 : 0);   // "called": the window flares
        const glow = g.createRadialGradient(330, 767, 4, 330, 767, 120); glow.addColorStop(0, `rgba(${X.pinkRGB},${0.12 + 0.3 * run + 0.4 * flash})`); glow.addColorStop(1, `rgba(${X.pinkRGB},0)`); g.fillStyle = glow; g.fillRect(REA.wx0, REA.wy0, 240, 70);
        const adds = [at.called, at.p, at.l, tA]; if (t > at.full) for (let k = 0; at.full + k * 0.085 <= t + 0.4 && k < 160; k++) adds.push(at.full + 0.05 + k * 0.085);
        const X0 = 316, YC = 767, U = 15;
        const shiftAfter = k => { let s = 0; for (let j = k + 1; j < adds.length; j++) s += land(E.P(t, adds[j], adds[j] + 0.12)); return s };
        adds.forEach((ta, k) => {
          if (t < ta - 0.42) return;
          if (t < ta) {
            const u = E.P(t, ta - 0.42, ta), x = E.lerp(REA.wx1 + 10, X0 + 12, glide(u));
            g.strokeStyle = `rgba(${X.sugarRGB},.9)`; g.lineWidth = 2; g.beginPath();
            for (let v = 0; v <= 6; v++) { const a = v * 1.047 + t * 2; g.lineTo(x + Math.cos(a) * 8, YC + Math.sin(a) * 8) } g.stroke(); return }
          const x = X0 - shiftAfter(k) * U; if (x < REA.wx0 - 20) return;
          const o = pop(E.P(t, ta, ta + 0.14));
          g.strokeStyle = X.pink; g.lineWidth = 3; g.beginPath(); g.moveTo(x - U, YC + 5); g.lineTo(x - U / 2, YC - 5 * o); g.lineTo(x, YC + 5); g.stroke();
          g.fillStyle = X.sugar; g.beginPath(); g.arc(x - U / 2, YC - 5 * o - 4, 2.2, 0, 6.283); g.fill();
        });
        g.restore();
      }

      // ---------------- strands: a cold bead on "plastic"; one slow strand once the sugar is in; four at full capacity
      g = ctx2(cStrand); procT(g);
      const bead = glide(E.P(t, at.plastic, at.plastic + 0.3)) * (1 - glide(E.P(t, tStrand1, tStrand1 + 0.15)));
      if (bead > 0) { const sw = Math.sin((t - at.plastic) * 2.6) * 2; g.fillStyle = X.pink; g.beginPath(); g.ellipse(DIE.x1 + 4 + sw * 0.3, SY[1] + 6 * bead, 5 * bead, 7 * bead, 0, 0, 6.283); g.fill();
        g.strokeStyle = X.pink; g.lineWidth = 2; g.beginPath(); g.moveTo(DIE.x1, SY[1]); g.lineTo(DIE.x1 + 4 + sw * 0.3, SY[1] + 6 * bead); g.stroke() }
      SY.forEach((y, j) => {
        const e = j === 1 ? heavy(E.P(t, tStrand1, tRot0)) : heavy(E.P(t, at.full + 0.17 + [0, 0, .07, .12][j], at.full + 0.6 + [0, 0, .07, .12][j])); if (e <= 0) return;
        const pt = u => { const a = 1 - u; return [a * a * DIE.x1 + 2 * a * u * 270 + u * u * (ROT[0] - ROTR + 4), a * a * y + 2 * a * u * (y + 30) + u * u * (ROT[1] - 6 + j * 4)] };
        g.save(); g.lineCap = 'round'; g.shadowColor = `rgba(${X.pinkRGB},.9)`; g.shadowBlur = 14; g.strokeStyle = X.pink; g.lineWidth = 5; g.beginPath();
        for (let s = 0; s <= 24; s++) { const q = pt(e * s / 24); s ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]) } g.stroke(); g.restore();
        g.strokeStyle = `rgba(${X.sugarRGB},.55)`; g.lineWidth = 1.5; g.setLineDash([6, 14]); g.lineDashOffset = -t * (j === 1 && t < at.full ? 60 : 160); g.beginPath();
        for (let s = 0; s <= 24; s++) { const q = pt(e * s / 24); s ? g.lineTo(q[0], q[1] - 1.5) : g.moveTo(q[0], q[1] - 1.5) } g.stroke(); g.setLineDash([]);
      });

      // ---------------- capacity gauge on the pelletiser: the needle creeps once the line runs, sweeps to red on "capacity"
      g = ctx2(cGauge); procT(g);
      const kg = rv(4);
      if (kg > 0) { g.globalAlpha = kg; const A0 = Math.PI * 0.8, A1 = Math.PI * 2.2;
        g.fillStyle = X.room0; g.strokeStyle = steelCol(1060); g.lineWidth = 3; g.beginPath(); g.arc(GAU[0], GAU[1], GAUR, 0, 6.283); g.fill(); g.stroke();
        for (let k = 0; k <= 8; k++) { const a = E.lerp(A0, A1, k / 8), r1 = GAUR - 6, r2 = GAUR - (k % 4 ? 11 : 15); g.strokeStyle = k >= 7 ? X.pink : steelCol(1060, 0.8); g.lineWidth = 2;
          g.beginPath(); g.moveTo(GAU[0] + Math.cos(a) * r1, GAU[1] + Math.sin(a) * r1); g.lineTo(GAU[0] + Math.cos(a) * r2, GAU[1] + Math.sin(a) * r2); g.stroke() }
        const nk = 0.18 * glide(E.P(t, tRot0, tRot0 + 0.6)) + 0.82 * pop(E.P(t, at.capacity, at.capacity + 0.62)), na = E.lerp(A0 + 0.05, A1 - 0.06, nk) + Math.sin(t * 9) * 0.015 * nk;
        g.strokeStyle = X.sugar; g.lineWidth = 3; g.beginPath(); g.moveTo(GAU[0], GAU[1]); g.lineTo(GAU[0] + Math.cos(na) * (GAUR - 8), GAU[1] + Math.sin(na) * (GAUR - 8)); g.stroke();
        g.fillStyle = nk > 0.9 ? X.pink : X.sugar; g.beginPath(); g.arc(GAU[0], GAU[1], 4, 0, 6.283); g.fill(); g.globalAlpha = 1 }

      // ---------------- THE SILO: a cylinder in section, last year's sugar with the plant's pellets piling on top
      g = ctx2(cSilo);
      const ks = rv(5);
      if (ks > 0) { g.save(); g.globalAlpha = ks; g.filter = ks < 0.99 ? `blur(${(1 - ks) * 12}px)` : 'none';
        const shell = () => { g.beginPath(); g.moveTo(S.x0, S.bot); g.lineTo(S.x0, S.eave); g.lineTo(S.inlet, S.apex); g.lineTo(S.x1, S.eave); g.lineTo(S.x1, S.bot); g.closePath() };
        shell(); g.fillStyle = X.room1; g.fill();
        // the back wall, curved: dark at the sides, a cold sheen down the middle; ring stiffeners as arcs
        const iw = S.ix1 - S.ix0, cx = (S.ix0 + S.ix1) / 2;
        const bw = g.createLinearGradient(S.ix0, 0, S.ix1, 0); bw.addColorStop(0, X.room1); bw.addColorStop(0.42, `rgba(${mixRGB(X.steelRGB, X.litRGB, 0.25 * lights)},.55)`); bw.addColorStop(1, X.room1);
        g.fillStyle = bw; g.fillRect(S.ix0, S.eave, iw, S.floor - S.eave);
        g.strokeStyle = steelCol(500, 0.32); g.lineWidth = 2;
        for (let y = S.eave + 64; y < S.floor; y += 88) { g.beginPath(); g.ellipse(cx, y, iw / 2, 14, 0, 0, Math.PI); g.stroke() }
        for (let k = 1; k < 6; k++) { const x = cx + Math.sin((k / 6 - 0.5) * Math.PI) * iw / 2; g.beginPath(); g.moveTo(x, S.eave + 30); g.lineTo(x, S.floor); g.stroke() }
        // the work light: a cone from the roof lamp down to the pile; dim and cold until the lights sweep on
        const beamA = 0.05 + 0.13 * lit(400);
        g.save(); g.beginPath(); g.rect(S.ix0, S.eave, iw, S.floor - S.eave); g.clip();
        const cone = g.createLinearGradient(0, LAMP[1], 0, CREAM_TOP); cone.addColorStop(0, `rgba(${X.litRGB},${beamA * 1.6})`); cone.addColorStop(1, `rgba(${X.litRGB},${beamA * 0.25})`);
        g.fillStyle = cone; g.beginPath(); g.moveTo(LAMP[0] - 8, LAMP[1]); g.lineTo(LAMP[0] + 8, LAMP[1]); g.lineTo(LAMP[0] + 150, CREAM_TOP); g.lineTo(LAMP[0] - 90, CREAM_TOP); g.closePath(); g.fill();
        for (let i = 0; i < 30; i++) { const y = S.eave + 30 + ((H(i + 3) + (t - T) * (0.018 + 0.02 * H(i + 8))) % 1) * (CREAM_TOP - S.eave - 30);   // dust in the beam
          if (y > topAt(cx) - 6) continue; const sp = (y - LAMP[1]) / (CREAM_TOP - LAMP[1]), x = LAMP[0] - 60 * sp + H(i) * 200 * sp + Math.sin(t * 0.6 + i) * 6;
          g.fillStyle = `rgba(${X.litRGB},${(0.18 + 0.3 * H(i + 1)) * (0.4 + lights)})`; g.fillRect(x, y, 2, 2) }
        // the contents: sugar below, the pellet pile on top (height from the data, fill from the plant's rate)
        g.drawImage(texCream, 0, 0, 380, creamH + 4, S.ix0 - 6, CREAM_TOP, 380, creamH + 4);
        if (pinkNow > 0.5 || mound > 0.5) { g.beginPath(); g.moveTo(S.ix0, CREAM_TOP + 1); g.lineTo(S.ix0, surfY + mound * 0.2);
          g.quadraticCurveTo(S.inlet, surfY - mound * 1.6, S.ix1, surfY + mound * 0.2); g.lineTo(S.ix1, CREAM_TOP + 1); g.closePath();
          g.save(); g.clip(); g.drawImage(texPink, 0, 0, 380, 300, S.ix0 - 6, CREAM_TOP - 290, 380, 300); g.restore();
          g.strokeStyle = `rgba(${X.sugarRGB},.5)`; g.lineWidth = 2; g.beginPath(); g.moveTo(S.ix0, surfY + mound * 0.2); g.quadraticCurveTo(S.inlet, surfY - mound * 1.6, S.ix1, surfY + mound * 0.2); g.stroke() }
        const shade = g.createLinearGradient(S.ix0, 0, S.ix1, 0); shade.addColorStop(0, `rgba(${X.blackRGB},.45)`); shade.addColorStop(0.3, `rgba(${X.blackRGB},0)`); shade.addColorStop(0.72, `rgba(${X.blackRGB},0)`); shade.addColorStop(1, `rgba(${X.blackRGB},.55)`);
        g.fillStyle = shade; g.fillRect(S.ix0, S.eave, iw, S.floor - S.eave);
        // light events: the pulse arriving (bloom at the inlet), the pile reaching the line (the pink layer flares)
        const bloom = t >= tBurst ? Math.pow(1 - E.P(t, tBurst, tBurst + 0.6), 2) : 0;
        if (bloom > 0) { const bl = g.createRadialGradient(S.inlet, S.eave + 30, 0, S.inlet, S.eave + 60, 300); bl.addColorStop(0, `rgba(${X.pinkRGB},${0.75 * bloom})`); bl.addColorStop(1, `rgba(${X.pinkRGB},0)`); g.fillStyle = bl; g.fillRect(S.ix0, S.eave, iw, CREAM_TOP - S.eave) }
        const flare = t >= tLand ? Math.pow(1 - E.P(t, tLand, tLand + 0.45), 2) : 0;
        if (flare > 0) { g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = `rgba(${X.sugarRGB},${0.55 * flare})`; g.fillRect(S.ix0, PINK_TOP - 6, iw, pinkH + 6); g.restore() }
        // the glint across the cream as last year's figure counts in
        const gl = E.P(t, at.baseEnd - 0.66, at.baseEnd + 0.1); if (gl > 0 && gl < 1) { const gx = E.lerp(S.ix0 - 120, S.ix1 + 120, quick(gl)), sh = g.createLinearGradient(gx - 70, 0, gx + 70, 0);
          sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(0.5, 'rgba(255,255,255,.38)'); sh.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = sh; g.fillRect(S.ix0, CREAM_TOP, iw, creamH) }
        g.restore();
        // the radar level sensor on the roof pings the surface (two echoes in flight), cold until the lights sweep on
        const rc = mixRGB(X.hairRGB, X.litRGB, lights);
        g.fillStyle = X.room0; g.strokeStyle = steelCol(360); g.lineWidth = 3; g.beginPath(); g.roundRect(RADAR[0] - 11, RADAR[1] - 26, 22, 24, 4); g.fill(); g.stroke();
        g.beginPath(); g.moveTo(RADAR[0] - 7, S.eave + 4); g.lineTo(RADAR[0] - 4, RADAR[1] - 2); g.lineTo(RADAR[0] + 4, RADAR[1] - 2); g.lineTo(RADAR[0] + 7, S.eave + 4); g.stroke();
        const per = 0.62, rt0 = T + 0.9;
        if (t > rt0) for (let j = 0; j < 2; j++) { const ph = (t - rt0) / per - j * 0.5; if (ph < 0) continue; const u = ph % 1, yS = topAt(RADAR[0]) - 4, y = E.lerp(S.eave + 8, yS, u), r = 10 + u * 70;
          g.strokeStyle = `rgba(${rc},${0.75 * (1 - u * 0.7)})`; g.lineWidth = 2; g.beginPath(); g.ellipse(RADAR[0], y, Math.min(r, S.ix1 - RADAR[0] - 4), r * 0.22, 0, 0.15, Math.PI - 0.15); g.stroke();
          if (u > 0.86) { g.fillStyle = `rgba(${rc},${(u - 0.86) * 4})`; g.beginPath(); g.ellipse(RADAR[0], yS + 2, 30, 4, 0, 0, 6.283); g.fill() } }
        // the full-capacity line: rises from the sugar to where the plant's year will reach on "full capacity"; solid once reached
        const rise = heavy(E.P(t, at.full, at.capacity + 0.62)), reached = t >= tLand;
        if (rise > 0) { const yL = E.lerp(CREAM_TOP, PINK_TOP, rise);
          g.save(); if (reached) { g.shadowColor = `rgba(${X.pinkRGB},.9)`; g.shadowBlur = 8 + 18 * flare }
          g.strokeStyle = reached ? X.pink : `rgba(${X.pinkRGB},.95)`; g.lineWidth = reached ? 5 : 3.5; g.setLineDash(reached ? [] : [14, 9]); g.lineDashOffset = -t * 26;
          g.beginPath(); g.moveTo(S.ix0, yL); g.lineTo(S.ix1, yL); g.stroke(); g.restore(); g.setLineDash([]);
          g.fillStyle = X.pink; g.beginPath(); g.moveTo(S.x1 + 2, yL); g.lineTo(S.x1 + 14, yL - 9); g.lineTo(S.x1 + 14, yL + 9); g.closePath(); g.fill() }
        // the shell in section: hatched walls (the left one carries a level gauge), roof, the cut edge of the front wall
        const wall = (x0) => { g.save(); g.beginPath(); g.rect(x0, S.eave, 14, S.bot - S.eave); g.clip(); g.fillStyle = X.room0; g.fillRect(x0, S.eave, 14, S.bot - S.eave);
          g.strokeStyle = steelCol(700, 0.6); g.lineWidth = 1.5; for (let y = S.eave - 20; y < S.bot; y += 9) { g.beginPath(); g.moveTo(x0, y + 14); g.lineTo(x0 + 14, y); g.stroke() } g.restore() };
        wall(S.x0); wall(S.ix1);
        for (let k = 0; k <= 40; k++) { const y = S.floor - (S.floor - S.top) * k / 40, maj = k % 5 === 0, on = y >= surfY - 1 && fk > 0;
          g.fillStyle = on ? X.pink : steelCol(y, maj ? 0.9 : 0.5); g.fillRect(S.ix0, y - 1, maj ? 16 : 9, 2) }
        if (fk > 0 || t > at.makes - 0.2) { const ym = topAt(S.ix0 + 20) + 2; g.fillStyle = X.lit; g.strokeStyle = X.ink; g.lineWidth = 2;
          g.beginPath(); g.moveTo(S.ix0 + 18, ym); g.lineTo(S.ix0 + 32, ym - 8); g.lineTo(S.ix0 + 32, ym + 8); g.closePath(); g.fill(); g.stroke() }
        g.strokeStyle = steelCol(500); g.lineWidth = 4; g.lineJoin = 'round';
        g.beginPath(); g.moveTo(S.x0, S.bot); g.lineTo(S.x0, S.eave); g.lineTo(S.inlet, S.apex); g.lineTo(S.x1, S.eave); g.lineTo(S.x1, S.bot); g.stroke();
        g.beginPath(); g.moveTo(S.ix0, S.floor); g.lineTo(S.ix0, S.eave + 6); g.moveTo(S.ix1, S.floor); g.lineTo(S.ix1, S.eave + 6); g.stroke();
        g.beginPath(); g.moveTo(S.ix0, S.eave); for (let k = 0; k <= 14; k++) { const x = E.lerp(S.ix0, S.ix1, k / 14); g.lineTo(x, S.eave + 14 + (k % 2 ? 9 : 0) + H(k + 40) * 7) } g.lineTo(S.ix1, S.eave); g.closePath();
        g.fillStyle = X.room0; g.fill(); g.strokeStyle = steelCol(400, 0.9); g.lineWidth = 2; g.stroke();
        g.fillStyle = X.room0; g.strokeStyle = steelCol(420); g.lineWidth = 2; g.beginPath(); g.arc(LAMP[0], LAMP[1] - 2, 7, 0, Math.PI); g.fill(); g.stroke();
        g.fillStyle = `rgba(${X.litRGB},${0.3 + 0.7 * lit(400)})`; g.beginPath(); g.arc(LAMP[0], LAMP[1] + 1, 3, 0, 6.283); g.fill();
        g.strokeStyle = steelCol(500, 0.5); g.lineWidth = 2; g.beginPath(); g.moveTo(S.x0 - 8, S.bot); g.lineTo(S.x1 + 8, S.bot); g.stroke();
        g.restore() }

      // ---------------- pellets: chopped at the rotor, blown up the riser, rained onto the pile with visible impacts;
      // the reactor pulse runs the pipes into the silo on "full"; a second pulse rides the surge
      g = ctx2(cPel);
      const tE0 = tTrickle - TRAVEL;
      if (t > tE0) { const dt = 0.011, i0 = Math.max(0, Math.floor((t - tE0 - 1.5) / dt)), i1 = Math.floor((t - tE0) / dt);
        for (let i = i0; i <= i1; i++) { const te = tE0 + i * dt; if (H(i * 1.37 + 5) >= rateArr(te + TRAVEL)) continue;
          const age = t - te, s = age * V; let x, y;
          if (s < RP.L) { [x, y] = ptAt(RP, s); x += (H(i) - 0.5) * 8; y += (H(i + 2) - 0.5) * 8 }
          else { const ft = (s - RP.L) / V, sp = (H(i) - 0.5) * 40; x = S.inlet + sp * (1 + ft * 3); y = S.apex + 12 + 260 * ft + 1400 * ft * ft;
            const top = topAt(x);
            if (y > top) {                                            // impact: a ring on the pile and two chips bouncing off
              const fh = (-260 + Math.sqrt(260 * 260 + 5600 * Math.max(0, top - S.apex - 12))) / 2800, dh = ft - fh; if (dh > 0.28 || H(i + 11) > 0.55) continue;
              const xh = S.inlet + sp * (1 + fh * 3), th = topAt(xh), q = dh / 0.28;
              g.strokeStyle = `rgba(${X.sugarRGB},${0.7 * (1 - q)})`; g.lineWidth = 1.5; g.beginPath(); g.ellipse(xh, th, 3 + q * 22, (3 + q * 22) * 0.28, 0, 0, 6.283); g.stroke();
              for (let c = 0; c < 2; c++) { const bx = xh + (c ? 1 : -1) * (6 + 22 * H(i + c)) * q, by = Math.min(th, th - (220 * dh - 900 * dh * dh) * (0.6 + 0.6 * H(i + c + 3)));
                g.fillStyle = X.pink; g.beginPath(); g.ellipse(bx, by, 3, 2.2, H(i + c) * 3, 0, 6.283); g.fill() }
              continue }
          }
          g.fillStyle = X.pink; g.beginPath(); g.ellipse(x, y, 4.6, 3.1, H(i + 5) * 3, 0, 6.283); g.fill() } }
      const pulse = (t0, t1, from, w) => { const u = E.P(t, t0, t1); if (u <= 0 || u >= 1) return; const sH = E.lerp(from, PULSE.L, quick(u));
        g.save(); g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
        for (let k = 0; k < 14; k++) { const s0 = sH - k * 16, s1 = s0 - 16; if (s1 < from) break; const a = ptAt(PULSE, s0), b = ptAt(PULSE, Math.max(from, s1));
          g.strokeStyle = `rgba(${X.pinkRGB},${0.9 * (1 - k / 14)})`; g.lineWidth = w * (1 - k / 20); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke() }
        const hd = ptAt(PULSE, sH), rg = g.createRadialGradient(hd[0], hd[1], 0, hd[0], hd[1], w * 6); rg.addColorStop(0, `rgba(${X.sugarRGB},.95)`); rg.addColorStop(0.25, `rgba(${X.pinkRGB},.8)`); rg.addColorStop(1, `rgba(${X.pinkRGB},0)`);
        g.fillStyle = rg; g.fillRect(hd[0] - w * 6, hd[1] - w * 6, w * 12, w * 12); g.restore() };
      pulse(tPulse, tBurst, 0, 12);
      pulse(tSurge - 0.62, tSurge + 0.05, PULSE.L - RP.L, 8);

      // ---------------- "a third more": the cream is ticked into thirds (0.35 s apart), its top third lifts onto the pink
      g = ctx2(cGhost);
      const tk = quick(E.P(t, at.third, at.third + 0.2));
      if (tk > 0) { g.strokeStyle = `rgba(${X.roomRGB},.6)`; g.lineWidth = 3; g.setLineDash([10, 7]);
        [1, 2].forEach((n, j) => { const y = CREAM_TOP + creamH * n / 3, k = quick(E.P(t, at.third + j * 0.35, at.third + j * 0.35 + 0.2)); if (k <= 0) return; g.beginPath(); g.moveTo(S.ix0, y); g.lineTo(E.lerp(S.ix0, S.ix1, k), y); g.stroke() });
        g.setLineDash([]);
        const lift = heavy(E.P(t, at.more, at.more + 0.56)), gy = E.lerp(CREAM_TOP, CREAM_TOP - creamH / 3, lift), gh = creamH / 3;
        const ga = quick(E.P(t, at.third + 0.35, at.third + 0.5));
        if (ga > 0) { g.fillStyle = `rgba(${X.sugarRGB},${0.16 + 0.12 * (1 - lift)})`; g.fillRect(S.ix0 + 4, gy + 2, S.ix1 - S.ix0 - 8, gh - 4);
          g.strokeStyle = lift > 0.5 ? `rgba(${X.sugarRGB},${ga})` : `rgba(${X.roomRGB},${0.8 * ga})`; g.lineWidth = 3; g.setLineDash([12, 8]); g.lineDashOffset = -t * 24;
          g.strokeRect(S.ix0 + 4, gy + 2, S.ix1 - S.ix0 - 8, gh - 4); g.setLineDash([]) } }

      // ---------------- the basement belt (foreground, nearer than the plant: soft focus, faster parallax): the
      // company's own sugar riding to the elevator; it never stops
      g = ctx2(cFore);
      const fa = glide(E.P(t, T + 0.55, T + 1.0));
      if (fa > 0) { const by = floorY + 316 - camY * 0.5, vb = 150, off = (t - T) * vb;
        g.globalAlpha = fa; g.filter = 'blur(1.6px)';
        g.fillStyle = `rgba(${X.steelRGB},.55)`; g.fillRect(-20, by + 36, 1120, 14);                               // the frame
        for (let x = ((-off) % 130 + 130) % 130 - 130; x < 1140; x += 130) {                                       // idlers, turning
          g.fillStyle = X.room0; g.strokeStyle = steelCol(1500, 0.95); g.lineWidth = 4; g.beginPath(); g.arc(x, by + 24, 22, 0, 6.283); g.fill(); g.stroke();
          const a = off / 22; g.lineWidth = 3; g.beginPath(); g.moveTo(x + Math.cos(a) * 16, by + 24 + Math.sin(a) * 16); g.lineTo(x - Math.cos(a) * 16, by + 24 - Math.sin(a) * 16); g.stroke();
          g.fillStyle = `rgba(${X.steelRGB},.7)`; g.fillRect(x - 4, by + 46, 8, 70) }
        g.fillStyle = steelCol(1500); g.fillRect(-20, by - 2, 1120, 8);                                              // the belt
        g.strokeStyle = `rgba(${X.blackRGB},.6)`; g.lineWidth = 2; for (let x = ((-off) % 36 + 36) % 36 - 36; x < 1120; x += 36) { g.beginPath(); g.moveTo(x, by - 2); g.lineTo(x, by + 6); g.stroke() }
        for (let k = -2; k < 18; k++) { const id = Math.floor(off / 72) + k, x = k * 72 - (off % 72) + 30, w = 26 + H(id) * 26, hgt = 12 + H(id + 5) * 14;   // sugar heaps (cream, crystalline)
          if (x < 70) continue;
          g.fillStyle = X.sugar; g.beginPath(); g.moveTo(x - w, by - 2); g.quadraticCurveTo(x, by - 2 - hgt * 2, x + w, by - 2); g.closePath(); g.fill();
          g.fillStyle = `rgba(${X.roomRGB},.18)`; g.beginPath(); g.moveTo(x, by - 2 - hgt * 0.9); g.quadraticCurveTo(x + w * 0.5, by - 2 - hgt * 0.6, x + w, by - 2); g.lineTo(x, by - 2); g.closePath(); g.fill() }
        g.fillStyle = steelCol(1500, 0.6); g.fillRect(-20, by + 108, 1120, 6);                                       // the return run
        g.filter = 'none';
        const lip = g.createLinearGradient(0, by - 90, 0, by + 160); lip.addColorStop(0, `rgba(${X.blackRGB},0)`); lip.addColorStop(1, `rgba(${X.blackRGB},.55)`); g.fillStyle = lip; g.fillRect(0, by - 90, 1080, 250);
        g.globalAlpha = 1 }

      // ---------------- type: PLA snaps letter by letter; the plant's year counts with the pile; last year's lands
      const plaOut = gather(E.P(t, at.at - 0.05, at.at + 0.22));
      [...pla.children].forEach((s, i) => { const t0 = [at.p, at.l, tA][i] - 0.03, k = land(E.P(t, t0, t0 + 0.12)), o = pop(E.P(t, t0, t0 + 0.2));
        E.css(s, { opacity: Math.min(1, k * 1.4) * (1 - plaOut), transform: `translateY(${(1 - k) * -22 + plaOut * 10}px) scale(${0.9 + 0.1 * o})`, filter: `blur(${(1 - k) * 10 + plaOut * 10}px)` }) });
      // ₹ estimate: appears with the surge, its value = estimate x fill, riding the rising pile; snaps home on "crore"
      const c1 = glide(E.P(t, tSurge, tSurge + 0.2)), done1 = t >= tLand, p1 = pop(E.P(t, tLand - 0.02, tLand + 0.18));
      f1.textContent = count(p.revenue, done1 ? 1 : fk);
      E.css(f1, { opacity: fontsIn ? c1 : 0, transform: `translateY(${surfY + pinkH / 2 - 52}px) scale(${done1 ? 1.06 - 0.06 * p1 : 0.94 + 0.06 * c1})`, filter: `blur(${(1 - c1) * 10}px)` });
      const k2 = land(E.P(t, at.baseEnd - 0.06, at.baseEnd + 0.16)), p2 = pop(E.P(t, at.baseEnd - 0.02, at.baseEnd + 0.16));
      E.css(f2, { opacity: fontsIn ? Math.min(1, k2 * 1.6) : 0, transform: `translateY(${CREAM_TOP + creamH / 2 - 50 + (1 - k2) * -16}px) scale(${1.05 - 0.05 * p2})`, filter: `blur(${(1 - k2) * 12}px)` });
      const lk = land(E.P(t, at.makes - 0.02, at.makes + 0.22));
      E.css(logo, { opacity: lk * (1 - out), transform: `translateX(${(1 - lk) * -26}px) scale(${0.95 + 0.05 * lk})`, filter: `blur(${(1 - lk) * 8 + out * 10}px)` });
    },
  };
});
