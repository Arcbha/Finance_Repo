// @shot {"props": ["fig"], "anchors": ["in", "amd", "your", "nasdaq", "fund", "it", "jumped", "thirteen", "percent"]}
// VitrineHook — rows 1–2, the kinetic-type hook. Concept "THE VITRINE": your Nasdaq 100 fund is a museum glass case in a
// dark gallery and AMD is the piece on show inside it. The rally is the case failing to hold it.
//   frame 0  AMD (≥ 60 % of frame width) is being lit into being: the key lamp swings across the gallery and each letter
//            exists only once its light reaches it (dark metal with a faint rim → cool-white gradient + bloom); dolly in
//   "AMD"    a 3 % kick and the bloom rises on the spoken name
//   0.30 s   the vitrine lowers over AMD (heavy curve, 0.32 s): front pane + 3D back face in perspective, frosted bands;
//            YOUR is already etched in the top band, NASDAQ 100 etches in on "Nasdaq" (0.04–0.045 s per glyph), FUND in
//            the base band on "fund"; the case's base light switches on — AMD is now inside your fund
//   "It just" PRESSURE: AMD swells against the glass on an accelerating curve, the camera pushes with it, the case trembles,
//            stress cracks run from every contact point at shrinking gaps (0.11 → 0.03 s) — the build
//   "jumped" PEAK: the vitrine bursts toward the lens in 26 glass pieces (true 3D: depth, spin, depth-of-field blur), light
//            pours out of the case (core + rays), AMD leaps up out of it with a stretch and lands as the subject line;
//            JUMPED arrives from in front of the lens (1.45 → 1) in emissive jade with a 4-frame chromatic split and a
//            heat-shimmer displacement that dies out
//   "13"     +13.3% condenses out of the light by rack focus (blur 16 → 0), WHOLE, never counting; JUMPED cools to white
//            and racks back; MONDAY CLOSE tag on a glass plate; the figure stands on the floor (reflection)
//   release  the glass keeps drifting through depth and glinting, the rays turn, a specular pass on "percent", slow push
//   exit     GlassPick's foreground shard wipe crosses the lens and the scene behind it is GOOGLE.
// The figure comes from prices.json figures (449.04 → 508.58) via props.fig. Every frame is a pure function of t.
'use strict';
E.shot('VitrineHook', ctx => {
  const { props: p, at, cam } = ctx, { P, lerp, css } = E, B = E.bez;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.8;
  // curves (studio/TRANSITIONS.md): a curve per property
  const land = B(.08, .55, .2, 1), heavy = B(.65, 0, .3, 1), ease = B(.25, .1, .25, 1), fade = B(.4, 0, .2, 1), soft = B(.2, 0, 0, 1),
    blurE = B(.5, 1, .89, 1), exitE = B(.5, 0, .8, .4), accel = B(.6, 0, 1, .5), expo = B(.16, 1, .3, 1), letterE = B(.2, .8, .3, 1),
    leap = B(.2, .8, .3, 1), crackE = B(.4, 0, .2, 1), glide = B(.21, .99, .39, .86), zoomIn = B(.6, 0, 1, .5);
  const fr = x => Math.round(x * 30) / 30, bump = (t, a, d) => (t < a || t > a + d) ? 0 : Math.sin(Math.PI * (t - a) / d);
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const fig = E.fig({ pct: p.fig.value });
  const F = 1400, VPX = 478, VPY = 860;

  // ---- timing on the spoken words
  const tA = at.amd, tY = at.your, tNQ = at.nasdaq, tF = at.fund, tIt = at.it, tJ = at.jumped, tTh = at.thirteen, tPc = at.percent;
  const SH = fr(tJ - .034), JIN = SH + 2 / 30, FIG = Math.ceil(tTh * 30 - 1e-6) / 30, TAG = FIG + .14;
  const LOW0 = .30, LOW1 = .62, SEAL = tF + .16;
  const CT = [.12, .225, .31, .38, .43, .462].map(x => tIt + x);       // crack onsets: gaps .105/.085/.07/.05/.032 (the build)

  // ---- geometry (world px at z = 0; camera z 0 → 1:1)
  const CX0 = 98, CY0 = 520, CW = 760, CHh = 580, DEP = 170, AZ = 60;   // case front, depth, AMD's depth inside the case
  const AWX = 478, AWY = 815, ASC = 1.338, FS = 300, AWD = 1.7246 * FS; // AMD 664 px wide on screen at rest (61 %)
  const capMid = .494 * FS;
  const NQ = [...'NASDAQ 100'], ADV = { N: .498, A: .4854, S: .4614, D: .4932, Q: .4937, ' ': .2344, 1: .3306, 0: .4941, F: .3989, U: .4736 };
  const FSL = 104, YOURX = 37.45, NQX = 257.6, NQW = 4.4702 * FSL, FUNDX = 283.1, FUW = 1.8638 * FSL, B1Y = 60 - .494 * FSL, B2Y = 530 - .494 * FSL;
  const NQOFF = [0, .04, .085, .13, .17, .215, .25, .25, .295, .335], FUOFF = [0, .045, .085, .13];
  const cum = (str, k) => { let x = 0; for (let i = 0; i < k; i++) x += ADV[str[i]] * FSL; return x };
  const revealW = (str, offs, t0, t) => {                               // revealed width of an etched word at t
    let w = 0; for (let i = 0; i < str.length; i++) { const k = letterE(P(t, t0 + offs[i], t0 + offs[i] + .06)); if (k <= 0) break; w = cum(str, i) + ADV[str[i]] * FSL * k }
    return w;
  };
  // post-peak layout (screen)
  const AMD2 = { x: 180, y: 730, sc: .85, rot: -90 }, JX = 594, JY = 610, JSC = .64, FX = 478, FY = 1130, FSC = .90, TAGX = 302, TAGY = 910;

  // ---- the fracture: 13 rays from the burst point → 13 inner + 13 outer pieces (pane-local px)
  const CC = [380, 295], NR = 13;
  const rays = [...Array(NR)].map((_, i) => (i + .55 * (H(i * 1.7) - .5)) * 2 * Math.PI / NR - Math.PI / 2);
  const ring = rays.map((a, i) => { const r = 120 + 115 * H(i * 7.7); return [CC[0] + r * Math.cos(a), CC[1] + r * Math.sin(a)] });
  const hit = a => { const dx = Math.cos(a), dy = Math.sin(a); let tt = 1e9;
    if (dx > 1e-6) tt = Math.min(tt, (CW - CC[0]) / dx); if (dx < -1e-6) tt = Math.min(tt, -CC[0] / dx);
    if (dy > 1e-6) tt = Math.min(tt, (CHh - CC[1]) / dy); if (dy < -1e-6) tt = Math.min(tt, -CC[1] / dy);
    return [CC[0] + dx * tt, CC[1] + dy * tt] };
  const corners = [[0, 0], [CW, 0], [CW, CHh], [0, CHh]].map(c => ({ c, a: Math.atan2(c[1] - CC[1], c[0] - CC[0]) }));
  const norm = a => { while (a < rays[0]) a += 2 * Math.PI; while (a >= rays[0] + 2 * Math.PI) a -= 2 * Math.PI; return a };
  const polys = [];
  for (let i = 0; i < NR; i++) {
    const j = (i + 1) % NR, a0 = rays[i], a1 = j ? rays[j] : rays[0] + 2 * Math.PI;
    polys.push([CC, ring[i], ring[j]]);
    const mid = corners.filter(o => { const a = norm(o.a); return a > a0 && a < a1 }).sort((u, v) => norm(u.a) - norm(v.a)).map(o => o.c);
    polys.push([ring[i], hit(a0), ...mid, hit(rays[j]), ring[j]]);
  }
  const shards = polys.map((pl, i) => {
    const xs = pl.map(q => q[0]), ys = pl.map(q => q[1]);
    const bx = Math.floor(Math.min(...xs)) - 3, by = Math.floor(Math.min(...ys)) - 3, bw = Math.ceil(Math.max(...xs)) + 3 - bx, bh = Math.ceil(Math.max(...ys)) + 3 - by;
    let cx = 0, cy = 0; pl.forEach(q => { cx += q[0]; cy += q[1] }); cx /= pl.length; cy /= pl.length;
    const dx = cx - CC[0], dy = cy - CC[1], dl = Math.hypot(dx, dy) || 1;
    const back = H(i * 5.7) < .24;
    return { pl, bx, by, bw, bh, cx, cy, dir: [dx / dl, dy / dl - .18], vxy: 240 + 520 * H(i * 3.1), vz: back ? 260 + 520 * H(i * 9.1) : -(260 + 1150 * H(i * 5.7 + 1)),
      rx: (H(i * 1.3) - .5) * 300, ry: (H(i * 2.9) - .5) * 300, rz: (H(i * 4.1) - .5) * 140, g: .4 + H(i * 6.3), back };
  });
  // stress cracks from the six points AMD touches (pane-local), deterministic branching polylines
  const CS = [[0, 300, 0], [CW, 292, Math.PI], [215, 120, Math.PI / 2], [528, 120, Math.PI / 2], [300, 480, -Math.PI / 2], [566, 480, -Math.PI / 2]];
  const cracks = CS.map(([x, y, a0], j) => {
    const paths = []; const walk = (x, y, a, n, seed) => { const pts = [[x, y]]; for (let k = 0; k < n; k++) { a += (H(seed + k * 3.3) - .5) * 1.1; const L = 28 + 46 * H(seed + k * 7.1); x += L * Math.cos(a); y += L * Math.sin(a); pts.push([x, y]) } return pts };
    const main = walk(x, y, a0, 5, j * 11.3); paths.push(main);
    paths.push(walk(...main[2], a0 + .9 * (H(j) > .5 ? 1 : -1), 3, j * 5.1 + 2));
    paths.push(walk(...main[1], a0 - .8 * (H(j * 2) > .5 ? 1 : -1), 2, j * 3.7 + 9));
    return paths.map(pp => ({ d: 'M' + pp.map(q => q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join(' L'), len: pp.reduce((s, q, k) => k ? s + Math.hypot(q[0] - pp[k - 1][0], q[1] - pp[k - 1][1]) : 0, 0) }));
  });

  let root, caseB, caseF, backSvg, pane, glint, yourEl, nqEl, fundEl, crackSvg, crackEls = [], baseLight, amdEl, burst, rays2, shB, shF, jEl, figEl, tagEl, shim, turb, master, drawn = false;
  const shardEls = [];

  const word = (txt, extra = '') => E.el(`<div class="abs" style="left:0;top:0;width:1200px;text-align:center;font-family:Anton,Inter,sans-serif;font-size:${FS}px;line-height:${FS}px;font-weight:400;white-space:pre;color:transparent;-webkit-background-clip:text;background-clip:text;transform-origin:600px ${capMid}px;will-change:transform,filter;${extra}">${E.esc(txt)}</div>`);
  const place = (el, cx, cy, sc, sx = 1, sy = 1, rot = 0) => { el.style.transform = `translate(${(cx - 600).toFixed(2)}px,${(cy - capMid).toFixed(2)}px) rotate(${rot.toFixed(2)}deg) scale(${(sc * sx).toFixed(4)},${(sc * sy).toFixed(4)})` };
  const local = (x, cx, sc) => 600 + (x - cx) / sc;                    // screen x → element px

  const drawMaster = () => {                                           // the pane as a texture for its pieces
    master = document.createElement('canvas'); master.width = CW; master.height = CHh;
    const g = master.getContext('2d');
    const gl = g.createLinearGradient(0, 0, CW, CHh); gl.addColorStop(0, 'rgba(214,204,246,.13)'); gl.addColorStop(.45, 'rgba(214,204,246,.04)'); gl.addColorStop(1, 'rgba(214,204,246,.10)');
    g.fillStyle = gl; g.fillRect(0, 0, CW, CHh);
    g.fillStyle = 'rgba(222,214,250,.17)'; g.fillRect(0, 0, CW, 120); g.fillRect(0, 480, CW, 100);
    g.font = `400 ${FSL}px Anton`; g.textBaseline = 'alphabetic'; g.fillStyle = 'rgba(245,234,220,.95)';
    const bl1 = B1Y + .9236 * FSL, bl2 = B2Y + .9236 * FSL;
    g.fillText('YOUR', YOURX, bl1); g.fillText('NASDAQ 100', NQX, bl1); g.fillText('FUND', FUNDX, bl2);
    g.strokeStyle = 'rgba(240,236,252,.55)'; g.lineWidth = 2; g.strokeRect(1, 1, CW - 2, CHh - 2);
    g.strokeStyle = 'rgba(240,236,252,.3)'; g.lineWidth = 1; g.beginPath(); g.moveTo(0, 120); g.lineTo(CW, 120); g.moveTo(0, 480); g.lineTo(CW, 480); g.stroke();
    shards.forEach((s, i) => {
      const c = shardEls[i].cv, q = c.getContext('2d');
      q.clearRect(0, 0, c.width, c.height); q.save(); q.beginPath(); s.pl.forEach((pt, k) => q[k ? 'lineTo' : 'moveTo'](pt[0] - s.bx, pt[1] - s.by)); q.closePath();
      q.clip(); q.drawImage(master, -s.bx, -s.by);
      const sg = q.createLinearGradient(0, 0, s.bw, s.bh); sg.addColorStop(0, 'rgba(255,255,255,.10)'); sg.addColorStop(1, 'rgba(255,255,255,0)'); q.fillStyle = sg; q.fillRect(0, 0, s.bw, s.bh);
      q.restore();
      q.beginPath(); s.pl.forEach((pt, k) => q[k ? 'lineTo' : 'moveTo'](pt[0] - s.bx, pt[1] - s.by)); q.closePath();
      q.strokeStyle = 'rgba(244,238,255,.85)'; q.lineWidth = 1.6; q.stroke();
    });
    drawn = true;
  };

  return {
    win: [T, N + .34],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],                    // the stage holds; the room's own dolly camera moves
    fast: [[SH, SH + .16]],
    events: [T, .12, .22, tA, LOW0, .46, LOW1, .8, tY, tY + .14, ...NQOFF.filter((o, i) => i !== 6).map(o => tNQ + o), tF, tF + .085, SEAL, SEAL + .18,
      tIt, ...CT, SH, JIN, SH + .15, SH + .45, FIG, TAG, FIG + .5, tPc, tPc + .3, 4.35, N - .2],
    build() {
      document.fonts.load(`400 ${FS}px Anton`);
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden"></div>`);
      root.innerHTML = `<svg width="0" height="0" style="position:absolute"><filter id="vh-shim" x="-10%" y="-30%" width="120%" height="160%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.06" numOctaves="2" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="0" xChannelSelector="R" yChannelSelector="G"/></filter></svg>`;
      shim = root.querySelector('feDisplacementMap'); turb = root.querySelector('feTurbulence');
      const box = `left:${CX0}px;top:${CY0}px;width:${CW}px;height:${CHh}px;transform-origin:${VPX - CX0}px ${VPY - CY0}px`;
      // the case: back face + side edges (behind AMD)
      caseB = E.el(`<div class="abs" data-asset="glass-case" style="${box};-webkit-box-reflect:below 0 linear-gradient(transparent 70%,rgba(255,255,255,.16))"></div>`);
      backSvg = E.el(`<svg class="abs" width="${CW}" height="${CHh}" style="left:0;top:0;overflow:visible"></svg>`);
      baseLight = E.el(`<div class="abs" style="left:60px;top:400px;width:640px;height:220px;border-radius:50%;background:radial-gradient(ellipse at 50% 70%,rgba(222,210,252,.34),rgba(222,210,252,0) 70%);filter:blur(10px);opacity:0"></div>`);
      caseB.append(backSvg, baseLight);
      // light burst (behind AMD and the type)
      burst = E.el(`<div class="abs" data-asset="light-burst" style="left:${478 - 750}px;top:${780 - 750}px;width:1500px;height:1500px;border-radius:50%;background:radial-gradient(circle,rgba(248,244,255,1) 0%,rgba(205,170,255,.6) 10%,rgba(176,124,255,.28) 24%,rgba(90,43,214,.10) 42%,rgba(90,43,214,0) 64%);mix-blend-mode:screen;opacity:0"></div>`);
      rays2 = E.el(`<div class="abs" style="left:${478 - 900}px;top:${780 - 900}px;width:1800px;height:1800px;border-radius:50%;background:repeating-conic-gradient(from 3deg,rgba(239,228,255,0) 0deg,rgba(239,228,255,.26) 3deg,rgba(239,228,255,0) 7deg,rgba(239,228,255,0) 13deg),repeating-conic-gradient(from 0deg,rgba(239,228,255,0) 0deg,rgba(239,228,255,.14) 5deg,rgba(239,228,255,0) 11deg,rgba(239,228,255,0) 23deg);-webkit-mask-image:radial-gradient(circle,#000 0%,rgba(0,0,0,.55) 22%,rgba(0,0,0,0) 58%);mask-image:radial-gradient(circle,#000 0%,rgba(0,0,0,.55) 22%,rgba(0,0,0,0) 58%);mix-blend-mode:screen;filter:blur(3px);opacity:0"></div>`);
      shB = E.el(`<div class="abs" data-asset="glass-shards" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      amdEl = word('AMD', `-webkit-text-stroke:1.5px rgba(220,210,248,.26)`); amdEl.dataset.asset = 'amd-type';
      // the case front: pane, bands, etched words, cracks
      caseF = E.el(`<div class="abs" style="${box};-webkit-box-reflect:below 0 linear-gradient(transparent 76%,rgba(255,255,255,.13))"></div>`);
      pane = E.el(`<div class="abs" style="left:0;top:0;width:${CW}px;height:${CHh}px;background:linear-gradient(135deg,rgba(214,204,246,.11),rgba(214,204,246,.03) 45%,rgba(214,204,246,.08));box-shadow:inset 0 0 0 2px rgba(240,236,252,.5),inset 0 2px 0 rgba(255,255,255,.55),0 30px 80px rgba(0,0,0,.35)"></div>`);
      const band = (y, h) => `<div class="abs" style="left:0;top:${y}px;width:${CW}px;height:${h}px;background:linear-gradient(180deg,rgba(222,214,250,.20),rgba(222,214,250,.12));-webkit-backdrop-filter:blur(7px);backdrop-filter:blur(7px);box-shadow:inset 0 ${y ? 1 : -1}px 0 rgba(240,236,252,.35)"></div>`;
      pane.insertAdjacentHTML('beforeend', band(0, 120) + band(480, 100));
      glint = E.el(`<div class="abs" style="left:0;top:0;width:${CW}px;height:${CHh}px;overflow:hidden"><div style="position:absolute;left:-200px;top:-200px;width:240px;height:1000px;transform:rotate(18deg);background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.16),rgba(255,255,255,0))"></div></div>`);
      const etch = (txt, x, y, w) => E.el(`<div class="abs" style="left:${x}px;top:${y.toFixed(1)}px;${w ? `width:${w.toFixed(1)}px;` : ''}font-family:Anton,Inter,sans-serif;font-size:${FSL}px;line-height:${FSL}px;font-weight:400;white-space:pre;color:#F5EADC">${txt}</div>`);
      yourEl = etch('YOUR', YOURX, B1Y); yourEl.dataset.asset = 'your-type';
      nqEl = etch('NASDAQ 100', NQX, B1Y); nqEl.dataset.asset = 'nasdaq-type';
      fundEl = etch('FUND', FUNDX, B2Y); fundEl.dataset.asset = 'fund-type';
      crackSvg = E.el(`<svg class="abs" data-asset="fracture-lines" width="${CW}" height="${CHh}" style="left:0;top:0;overflow:visible;filter:drop-shadow(0 0 4px rgba(232,222,255,.95)) drop-shadow(0 0 12px rgba(190,160,255,.5))"></svg>`);
      cracks.forEach(cp => cp.forEach(c => { const pe = document.createElementNS('http://www.w3.org/2000/svg', 'path'); pe.setAttribute('d', c.d); pe.setAttribute('fill', 'none'); pe.setAttribute('stroke', 'rgba(248,244,255,.98)'); pe.setAttribute('stroke-width', '3'); pe.setAttribute('stroke-dasharray', c.len.toFixed(1)); pe.setAttribute('stroke-dashoffset', c.len.toFixed(1)); crackSvg.append(pe); crackEls.push({ pe, len: c.len }) }));
      caseF.append(pane, glint, yourEl, nqEl, fundEl, crackSvg);
      shF = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      shards.forEach((s, i) => {
        const cv = E.el(`<canvas class="abs" width="${s.bw}" height="${s.bh}" style="left:0;top:0;width:${s.bw}px;height:${s.bh}px;transform-origin:${(s.cx - s.bx).toFixed(1)}px ${(s.cy - s.by).toFixed(1)}px;opacity:0"></canvas>`);
        shardEls.push({ cv }); (s.back ? shB : shF).append(cv);
      });
      jEl = word('JUMPED'); jEl.dataset.asset = 'jumped-type'; jEl.style.opacity = 0;
      figEl = word(fig, `-webkit-box-reflect:below -46px linear-gradient(transparent 74%,rgba(255,255,255,.2))`); figEl.dataset.asset = 'gain-figure'; figEl.style.opacity = 0;
      tagEl = E.el(`<div class="abs" data-asset="monday-tag" style="left:${TAGX}px;top:${TAGY}px;transform:translate(0,-50%);padding:10px 20px 10px 24px;border-radius:12px;font-family:Inter,sans-serif;font-size:28px;line-height:32px;font-weight:600;letter-spacing:.16em;color:#F5EADC;white-space:pre;background:linear-gradient(180deg,rgba(245,234,220,.10),rgba(245,234,220,.04));box-shadow:inset 0 1px 0 rgba(255,255,255,.28),inset 0 0 0 1px rgba(245,234,220,.22);opacity:0">MONDAY CLOSE</div>`);
      root.append(caseB, burst, rays2, shB, amdEl, caseF, jEl, figEl, tagEl, shF);
      cam.append(root);
    },
    render(t) {
      const R = E.room, c = R.cam(t), L = R.lamp(t);
      const s0 = F / (F - c.z), sA = F / (F + AZ - c.z), sD = F / (F + DEP - c.z);
      const exitK = zoomIn(P(t, N - .05, N + .3));
      const wp = R.wipe(t);
      css(root, { transform: `scale(${(1 + .07 * exitK).toFixed(4)})`, transformOrigin: '478px 860px', filter: exitK > .01 ? `blur(${(6 * exitK).toFixed(2)}px)` : 'none',
        clipPath: wp.done ? 'polygon(0 0,0 0,0 0)' : wp.on ? `polygon(-400px 0px,${(wp.Lx + 160).toFixed(1)}px 0px,${(wp.Lx - 120).toFixed(1)}px 1920px,-400px 1920px)` : 'none' });

      // ---- the case (lowers 0.30–0.62 s, trembles under pressure, bursts at SH)
      const drop = -760 * (1 - heavy(P(t, LOW0, LOW1))), caseOn = t >= LOW0 - .01 && t < SH;
      const tf = `translate(${c.x.toFixed(2)}px,${c.y.toFixed(2)}px) scale(${s0.toFixed(4)}) translate(0px,${drop.toFixed(1)}px)`;
      const caseBackOp = t < SH ? (caseOn ? 1 : 0) : 1 - exitE(P(t, SH, SH + .12));
      css(caseB, { transform: tf, opacity: caseBackOp.toFixed(3), display: (t >= LOW0 - .01 && caseBackOp > .005) ? 'block' : 'none' });
      css(caseF, { transform: tf, display: caseOn ? 'block' : 'none' });
      if (caseB.style.display !== 'none') {
        const r = sD / s0, bk = (x, y) => [VPX - CX0 + (x + CX0 - VPX) * r, VPY - CY0 + (y + CY0 - VPY) * r];
        const fc = [[0, 0], [CW, 0], [CW, CHh], [0, CHh]], bc = fc.map(q => bk(...q));
        const seal = fade(P(t, SEAL, SEAL + .2)), lampK = .6 + .4 * Math.max(0, 1 - Math.abs(L.x - 478) / 700);
        const ln = (a, b2, o) => `<line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${b2[0].toFixed(1)}" y2="${b2[1].toFixed(1)}" stroke="rgba(238,232,252,${o.toFixed(3)})" stroke-width="2"/>`;
        backSvg.innerHTML = `<polygon points="${[fc[3], fc[2], bc[2], bc[3]].map(q => q.join(',')).join(' ')}" fill="rgba(220,210,248,${(.05 + .07 * seal).toFixed(3)})"/>` +
          `<polygon points="${bc.map(q => q.join(',')).join(' ')}" fill="rgba(10,16,20,.25)" stroke="rgba(238,232,252,${(.16 * lampK).toFixed(3)})" stroke-width="2"/>` +
          fc.map((q, i) => ln(q, bc[i], .34 * lampK)).join('');
        baseLight.style.opacity = (seal * (t < SH ? 1 : 1 - P(t, SH, SH + .1))).toFixed(3);
      }
      if (caseOn) {
        // lamp glint across the glass, etched words
        const gx = (L.x - (VPX + (CX0 - VPX) * s0)) / s0;
        glint.firstChild.style.transform = `translateX(${(gx + 40).toFixed(1)}px) rotate(18deg)`;
        const ign = fade(P(t, tY, tY + .12)), ignHot = 1 - fade(P(t, tY + .12, tY + .5));
        css(yourEl, { opacity: (.42 + .58 * ign).toFixed(3), textShadow: `0 1px 0 rgba(0,0,0,.4),0 0 ${(4 + 16 * ign * (.5 + ignHot)).toFixed(1)}px rgba(245,214,170,${(.2 + .45 * ign * (.4 + ignHot)).toFixed(3)})` });
        const nw = revealW(NQ, NQOFF, tNQ, t), fw = revealW([...'FUND'], FUOFF, tF, t);
        const nqHot = 1 - fade(P(t, tNQ + .4, tNQ + .8)), fuHot = 1 - fade(P(t, tF + .2, tF + .6));
        css(nqEl, { clipPath: `inset(-20% ${Math.max(0, NQW - nw + 2).toFixed(1)}px -20% -4px)`, textShadow: `0 1px 0 rgba(0,0,0,.4),0 0 ${(6 + 14 * nqHot).toFixed(1)}px rgba(245,214,170,${(.25 + .4 * nqHot).toFixed(3)})` });
        css(fundEl, { clipPath: `inset(-20% ${Math.max(0, FUW - fw + 2).toFixed(1)}px -20% -4px)`, textShadow: `0 1px 0 rgba(0,0,0,.4),0 0 ${(6 + 14 * fuHot).toFixed(1)}px rgba(245,214,170,${(.25 + .4 * fuHot).toFixed(3)})` });
        let ci = 0; cracks.forEach((cp, j) => cp.forEach((cc, m) => { const k = crackE(P(t, CT[j] + m * .03, CT[j] + m * .03 + .07)); crackEls[ci].pe.setAttribute('stroke-dashoffset', (crackEls[ci].len * (1 - k)).toFixed(1)); ci++ }));
      }

      // ---- AMD: lit into being, kick on the name, swell under pressure, leap at SH, then the subject line
      const swell = 1 + .13 * accel(P(t, tIt + .05, SH));
      let ax, ay, asc, sx = 1, sy = 1, rot = 0;
      const restX = VPX + (AWX - VPX) * sA + c.x, restY = VPY + (AWY - VPY) * sA + c.y, restSc = ASC * sA * swell * (1 + .03 * bump(t, tA, .3));
      const postS = 1 + .03 * ease(P(t, FIG, N + .3)), post = (x, y) => [478 + (x - 478) * postS, 760 + (y - 760) * postS];
      if (t < SH) { ax = restX; ay = restY; asc = restSc }
      else {
        const sh = F / (F + AZ - R.cam(SH - .001).z), hx0 = VPX + (AWX - VPX) * sh, hy0 = VPY + (AWY - VPY) * sh, hs0 = ASC * sh * 1.13;
        const k1 = leap(P(t, SH, SH + .15)), k2 = land(P(t, SH + .15, SH + .45)), m1 = Math.pow(Math.sin(Math.PI * P(t, SH, SH + .15)), .7), m2 = Math.sin(Math.PI * P(t, SH + .15, SH + .45));
        ax = lerp(lerp(hx0, 300, k1), AMD2.x, k2); ay = lerp(lerp(hy0, 470, k1), AMD2.y, k2); asc = lerp(lerp(hs0, .80, k1), AMD2.sc, k2);
        rot = lerp(lerp(0, -40, k1), AMD2.rot, k2) + 4 * Math.sin(Math.PI * P(t, SH + .45, SH + .75)) * (1 - P(t, SH + .45, SH + .75));   // a hung banner: swings past and settles
        sy = (1 + .42 * m1) * (1 - .07 * m2); sx = (1 - .12 * m1) * (1 + .04 * m2);
        [ax, ay] = post(ax, ay); asc *= postS;
      }
      place(amdEl, ax, ay, asc, sx, sy, rot);
      const lit = t < .5 ? local(L.x, ax, asc) : 1e5;
      const amdSpec = .38 + .3 * bump(t, tA, .35);
      amdEl.style.backgroundImage = R.litBg({ edge: lit, lx: local(L.x, ax, asc), spec: amdSpec, pal: R.pal.NEUT });
      const amdBloom = soft(P(t, 0, .4)) * (1 + .6 * bump(t, tA, .4) + .5 * P(t, tIt, SH) * (t < SH ? 1 : 0));
      amdEl.style.filter = R.bloomCool(amdBloom);
      if (t < SH) { const fy = VPY + (CY0 + CHh - VPY) * s0 + c.y, bottom = ay + (FS - capMid) * asc; amdEl.style.webkitBoxReflect = `below ${(2 * (fy - bottom) / asc).toFixed(1)}px linear-gradient(transparent 72%,rgba(255,255,255,.14))` }
      else amdEl.style.webkitBoxReflect = 'none';

      // ---- the burst: light pours out of the broken case
      if (t >= SH) {
        const u = t - SH, kb = expo(P(u, 0, .35));
        css(burst, { opacity: (lerp(1, .2, fade(P(u, .05, 1.5))) + .03 * Math.sin(u * 5)).toFixed(3), transform: `scale(${lerp(.12, 1.08, kb).toFixed(4)})` });
        css(rays2, { opacity: lerp(.95, .22, fade(P(u, .1, 1.6))).toFixed(3), transform: `rotate(${(u * 7).toFixed(2)}deg) scale(${lerp(.3, 1, expo(P(u, 0, .45))).toFixed(4)})` });
      } else { burst.style.opacity = 0; rays2.style.opacity = 0 }

      // ---- the pieces: true 3D (depth, spin, depth-of-field), drawn once the type is loaded
      if (t >= SH && !drawn) drawMaster();
      shards.forEach((s, i) => {
        const el = shardEls[i].cv;
        if (t < SH || t > N + .35) { el.style.opacity = 0; return }
        const u = t - SH, k = expo(P(u, 0, .8)), dt = Math.max(0, u - .8);
        const wx = CX0 + s.cx + s.dir[0] * (s.vxy * k + 40 * dt), wy = CY0 + s.cy + s.dir[1] * (s.vxy * k + 40 * dt) + 60 * s.g * dt * dt;
        const z = s.vz * k + s.vz * .12 * dt, den = F + z - c.z;
        if (den < 240) { el.style.opacity = 0; return }
        const ss = F / den, sxp = VPX + (wx - VPX) * ss + c.x, syp = VPY + (wy - VPY) * ss + c.y;
        const rx = s.rx * k + 22 * dt * Math.sign(s.rx), ry = s.ry * k + 18 * dt * Math.sign(s.ry), rz = s.rz * k + 9 * dt * Math.sign(s.rz);
        const glintK = Math.pow(Math.max(0, Math.cos((rx + ry) * Math.PI / 180 + i)), 14);
        const op = (1 - P(ss, 2.3, 3.4)) * (1 - fade(P(t, N + .1, N + .35)));
        const bl = Math.min(22, Math.abs(z) * .015);
        css(el, { opacity: op.toFixed(3), transform: `translate(${(sxp - CX0 - s.cx).toFixed(1)}px,${(syp - CY0 - s.cy).toFixed(1)}px) scale(${ss.toFixed(4)}) perspective(900px) rotateX(${rx.toFixed(1)}deg) rotateY(${ry.toFixed(1)}deg) rotateZ(${rz.toFixed(1)}deg)`,
          left: `${(CX0 + s.bx).toFixed(0)}px`, top: `${(CY0 + s.by).toFixed(0)}px`, filter: `blur(${bl.toFixed(1)}px) brightness(${(1 + 1.8 * glintK).toFixed(3)})` });
      });

      // ---- JUMPED: arrives from in front of the lens, emissive jade, chromatic split + heat shimmer; cools on the figure
      if (t >= JIN) {
        const u = t - JIN, kin = land(P(u, 0, .13)), cool = soft(P(t, FIG, FIG + .3));
        const [jx, jy] = post(JX, JY), jsc = JSC * postS * lerp(1.45, 1, kin) * (1 - .05 * cool);
        place(jEl, jx, jy, jsc);
        jEl.style.opacity = fade(P(u, 0, .05)).toFixed(3);
        jEl.style.backgroundImage = R.litBg({ lx: local(L.x, jx, jsc), spec: .3, pal: R.pal.JADE, pal2: R.pal.NEUT, k2: cool });
        const ch = 9 * (1 - P(u, 0, .13)), shm = u < .45 ? 16 * Math.pow(1 - u / .45, 2) : 0;
        if (shm > .05) { shim.setAttribute('scale', shm.toFixed(2)); turb.setAttribute('seed', String(3 + Math.floor(u * 30))) }
        jEl.style.filter = `${shm > .05 ? 'url(#vh-shim) ' : ''}${ch > .2 ? `drop-shadow(${(-ch).toFixed(1)}px 0 0 rgba(255,90,60,.7)) drop-shadow(${ch.toFixed(1)}px 0 0 rgba(60,140,255,.6)) ` : ''}${R.bloomJade((1 - cool) * (1 + .5 * Math.exp(-u / .2)))} ${R.bloomCool(cool)}${cool > .01 ? ` blur(${(1.4 * cool).toFixed(2)}px)` : ''}`;
      } else jEl.style.opacity = 0;

      // ---- +13.3%: condenses out of the light by rack focus, whole; MONDAY CLOSE
      if (t >= FIG) {
        const u = t - FIG, [fx, fy] = post(FX, FY), fsc = FSC * postS * lerp(1.12, 1, soft(P(u, 0, .22)));
        place(figEl, fx, fy, fsc);
        figEl.style.opacity = fade(P(u, 0, .07)).toFixed(3);
        const sweep = lerp(-300, 1500, ease(P(t, tPc, tPc + .42)));
        figEl.style.backgroundImage = R.litBg({ lx: t > tPc ? sweep : local(L.x, fx, fsc), spec: t > tPc && t < tPc + .42 ? .7 : .25, pal: R.pal.JADE });
        figEl.style.filter = `blur(${(16 * (1 - blurE(P(u, 0, .14)))).toFixed(2)}px) ${R.bloomJade(1)}`;
      } else figEl.style.opacity = 0;
      if (t >= TAG) {
        const u = t - TAG, k = soft(P(u, 0, .27));
        css(tagEl, { opacity: fade(P(u, 0, .13)).toFixed(3), transform: `translate(${((postS - 1) * (TAGX - 478)).toFixed(1)}px,-50%) translateY(${((postS - 1) * (TAGY - 760)).toFixed(1)}px) scale(${(lerp(.92, 1, k) * postS).toFixed(4)})`, filter: `blur(${(10 * (1 - blurE(P(u, 0, .13)))).toFixed(2)}px)` });
      } else tagEl.style.opacity = 0;
    },
  };
});
