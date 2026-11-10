// @shot {"props": [], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd"]}
// TornPick — rows 3–4, the second frames of variant B (kinetic A-roll on paper stock).
//   4.62 s   ink soak: navy ink spreads through the bone sheet from the foot of +13.3% (fibrous front, a cobalt fringe like
//            ink separating on wet paper): light → dark; it leaves navy stock
//   "Google" GOOGLE opens toward the lens like a card (two halves round a crease, expo-out)
//   "makes"  bone hairline grid + registration crosses tick in at uneven gaps
//   "own / AI / chips"  the OWN | AI | CHIPS accordion (bone stock, ink type); a hairline TPU package drawing draws in
//            (package, die, pins, 16 cores) and the spec-box (state 2) snaps round Google's own chip
//   "but"    the navy sheet TEARS (a white fibre core shows along both torn edges): the GOOGLE half leaves up, the chip half
//            drops away; the bone sheet beneath shows BUT in cobalt and the same chip, now in ink
//   "still"  the cobalt spec-box closes round the inked chip
//   "picked" PICKED opens like a page from its left edge
//   "AMD"    the AMD mark (AMD red: the reel's one proof-mark) folds down beside the chip; the spec-box jumps onto it
//            (state 3, "picked"); tag GOOGLE CLOUD TPU 8tx; a hairline leader runs from the AMD mark to the chip (row 5's
//            CPU-feeds-chip idea, handed on)
'use strict';
E.shot('TornPick', ctx => {
  const { at, cam } = ctx, { P, lerp, css } = E, BN = E.bone, C = BN.C, c = BN.c, H = BN.H;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5.2;
  const tG = at.google, tMk = at.makes, tOwn = at.own, tAi = at.ai, tCh = at.chips, tBut = at.but, tSt = at.still, tPk = at.picked, tAm = at.amd;
  const FL0 = T, FL1 = T + .46, NAVY = FL1 - .02;                     // the ink soak
  const TEAR = tBut - .095, PART = tBut;                               // the tear opens, then the halves part
  const anton = (fs, extra = '') => `font-family:Anton,Inter,sans-serif;font-size:${fs}px;line-height:1;white-space:pre;${extra}`;
  // geometry (screen px)
  const GF = 290, GXL = 79, GTOP = 341, GCR = GTOP + .494 * GF;       // GOOGLE 798 px wide, crease at its cap middle
  const SPN = [['OWN', 211], ['AI', 116], ['CHIPS', 253]], SF = 96, SX = 79, SY = 660, SHT = 116;
  const K = { x0: 110, y0: 870, w: 320 }, DIE = 64;                    // the TPU package
  const BF = 200, BXL = 79, BTOP = 330, BCR = BTOP + .494 * BF;        // BUT
  const PF = 220, PXL = 79, PTOP = 548;                                // PICKED
  const LG = { x: 90, y: 806, w: 370 }; LG.h = LG.w * 190.803 / 800;  // AMD mark
  // the tear: a jagged line across the sheet between the strip (ends 776) and the chip (pins from 848)
  const tear = []; for (let i = 0; i <= 44; i++) { const x = -40 + i * 1160 / 44; tear.push([x, 838 - 36 * (x + 40) / 1160 + (H(i * 2.7) - .5) * 18 + (i % 3 ? 0 : (H(i * 9.1) - .5) * 14)]) }
  const poly = pts => `polygon(${pts.map(q => `${q[0].toFixed(1)}px ${q[1].toFixed(1)}px`).join(',')})`;
  const topPoly = poly([[-40, -400], [1120, -400], ...tear.slice().reverse()]);
  const botPoly = poly([...tear, [1120, 2400], [-40, 2400]]);
  const edgeT = poly([[-40, -400], [1120, -400], ...tear.slice().reverse().map(([x, y], i) => [x, y + 7 + 9 * H(i * 4.3)])]);
  const edgeB = poly([...tear.map(([x, y], i) => [x, y - 7 - 9 * H(i * 5.9)]), [1120, 2400], [-40, 2400]]);

  const chipSvg = (col, coreCol, id) => {
    let s = `<svg class="abs" data-asset="${id}" width="1080" height="1920" style="left:0;top:0;overflow:visible">`;
    s += `<rect class="pk" x="${K.x0}" y="${K.y0}" width="${K.w}" height="${K.w}" rx="12" fill="none" stroke="${col}" stroke-width="3"/>`;
    s += `<rect class="die" x="${K.x0 + DIE}" y="${K.y0 + DIE}" width="${K.w - 2 * DIE}" height="${K.w - 2 * DIE}" rx="4" fill="none" stroke="${col}" stroke-width="2"/>`;
    for (let sd = 0; sd < 4; sd++) for (let i = 0; i < 10; i++) {
      const u = K.x0 + 34 + i * (K.w - 68) / 9, a = [[u, K.y0, u, K.y0 - 22], [K.x0 + K.w, u - K.x0 + K.y0, K.x0 + K.w + 22, u - K.x0 + K.y0], [u, K.y0 + K.w, u, K.y0 + K.w + 22], [K.x0, u - K.x0 + K.y0, K.x0 - 22, u - K.x0 + K.y0]][sd];
      s += `<line class="pin" data-sd="${sd}" data-i="${i}" x1="${a[0]}" y1="${a[1]}" x2="${a[2]}" y2="${a[3]}" stroke="${col}" stroke-width="3"/>`;
    }
    const d0 = K.x0 + DIE + 5, d1 = K.y0 + DIE + 5;
    for (let r = 0; r < 4; r++) for (let q = 0; q < 4; q++) s += `<rect class="core" x="${d0 + q * 48}" y="${d1 + r * 48}" width="38" height="38" rx="3" fill="${coreCol}"/>`;
    return s + `</svg>`;
  };
  const MV = { x: 400, y: 130 };                                       // on "still" the inked chip travels to the lower right
  const boxRect = (x0, y0, x1, y1) => ({ x0, y0, x1, y1 });
  const CHIPBOX = boxRect(K.x0 - 46, K.y0 - 46, K.x0 + K.w + 46, K.y0 + K.w + 46), LOGOBOX = boxRect(LG.x - 22, LG.y - 22, LG.x + LG.w + 22, LG.y + LG.h + 22);

  let under, root, flood, fg, navyW, topW, botW, topE, botE, topS, botS, gTop, gBot, strip = [], ngrid = [], ncross = [], nchip, nbox, bone, but0, but1, picked, logo, bbox, bhandles, tag, lead, ichip;
  const svgBox = (col, id) => `<div class="abs" data-asset="${id}" style="left:0;top:0;width:1080px;height:1920px;opacity:0"><div class="r abs" style="box-shadow:inset 0 0 0 2.6px ${col}"></div>${[0, 1, 2, 3].map(() => `<div class="h abs" style="width:16px;height:16px;background:${col}"></div>`).join('')}</div>`;
  const placeBox = (el, b, s = 1) => {
    const cx = (b.x0 + b.x1) / 2, cy = (b.y0 + b.y1) / 2, w = (b.x1 - b.x0) * s, h = (b.y1 - b.y0) * s, x0 = cx - w / 2, y0 = cy - h / 2;
    css(el.querySelector('.r'), { left: `${x0}px`, top: `${y0}px`, width: `${w}px`, height: `${h}px` });
    [...el.querySelectorAll('.h')].forEach((hh, i) => css(hh, { left: `${(i % 2 ? x0 + w : x0) - 8}px`, top: `${(i < 2 ? y0 : y0 + h) - 8}px` }));
  };
  const drawChip = (svg, t, t0) => {                                   // package → die → pins → cores, uneven offsets
    const pk = svg.querySelector('.pk'), die = svg.querySelector('.die');
    pk.style.strokeDasharray = 1320; pk.style.strokeDashoffset = (1320 * (1 - c.quint(P(t, t0, t0 + .32)))).toFixed(1);
    die.style.strokeDasharray = 820; die.style.strokeDashoffset = (820 * (1 - c.quint(P(t, t0 + .1, t0 + .36)))).toFixed(1);
    svg.querySelectorAll('.pin').forEach(l => { const k = c.land(P(t, t0 + .12 + [0, .07, .03, .1][+l.dataset.sd] + .012 * l.dataset.i, t0 + .3 + .012 * l.dataset.i)); l.style.opacity = k.toFixed(3) });
    svg.querySelectorAll('.core').forEach((r, i) => { const s0 = t0 + .2 + .26 * H(i * 3.7); r.style.opacity = c.fade(P(t, s0, s0 + .1)).toFixed(3) });
  };

  return {
    win: [T, N + .45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],
    fast: [[PART, PART + .3]],
    events: [T, T + .08, NAVY, tG, tG + .07, 5.50, tMk, tMk + .06, tMk + .33, tOwn, tAi, tCh, tCh + .08, tCh + .42, TEAR, tBut, tBut + .07,
      tBut + .36, tSt, tSt + .24, tPk, tPk + .07, tAm, tAm + .07, tAm + .30, tAm + .36, tAm + .62],   // a breath after PICKED (.39 s)
    build() {
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden"></div>`);
      // ---- the bone sheet beneath (AMD's sheet)
      bone = E.el(`<div class="abs" data-asset="bone-sheet" style="left:0;top:0;width:1080px;height:1920px;background:repeating-linear-gradient(90deg,rgba(31,75,255,.09) 0 1.5px,rgba(0,0,0,0) 1.5px 116px) 76px 0,repeating-linear-gradient(0deg,rgba(31,75,255,.07) 0 1.5px,rgba(0,0,0,0) 1.5px 116px) 0 ${1920 - 472 % 116}px,${BN.paperBg('bone')};opacity:0;perspective:1400px;perspective-origin:478px 760px"></div>`);
      ichip = E.el(chipSvg(C.ink, 'rgba(16,22,43,.16)', 'tpu-drawing'));
      but0 = E.el(`<div class="abs" data-asset="but-type" style="left:${BXL}px;top:${BTOP}px;${anton(BF)};color:${C.cobalt};filter:url(#bn-ink);clip-path:inset(0 0 ${BF - .494 * BF}px 0);transform-origin:0 ${.494 * BF}px">BUT</div>`);
      but1 = E.el(`<div class="abs" style="left:${BXL}px;top:${BTOP}px;${anton(BF)};color:${C.cobalt};filter:url(#bn-ink);clip-path:inset(${.494 * BF}px 0 0 0);transform-origin:0 ${.494 * BF}px">BUT</div>`);
      picked = E.el(`<div class="abs" data-asset="picked-type" style="left:${PXL}px;top:${PTOP}px;${anton(PF)};color:${C.ink};filter:url(#bn-ink);transform-origin:0 50%;opacity:0">PICKED</div>`);
      logo = E.el(`<div class="abs" data-asset="logo-amd" style="left:${LG.x}px;top:${LG.y}px;width:${LG.w}px;height:${LG.h.toFixed(1)}px;transform-origin:50% 100%;opacity:0"><svg viewBox="0 0 800 190.803" width="${LG.w}" height="${LG.h.toFixed(1)}"><path fill="${C.red}" d="M187.888 178.122H143.52l-13.573-32.738H56.003l-12.366 32.738H0L66.667 12.776h47.761zM91.155 52.286L66.912 116.53h50.913zm257.901-39.51h35.88v165.346h-41.219V74.842l-44.608 51.877h-6.301l-44.605-51.877V178.12h-41.219V12.776h35.88l53.092 61.336zm140.319 0c60.364 0 91.391 37.573 91.391 82.909 0 47.517-30.058 82.437-96 82.437h-68.369V12.776zm-31.762 135.041h26.906c41.457 0 53.823-28.129 53.823-52.377 0-28.368-15.276-52.363-54.308-52.363h-26.422v104.74zm205.156-95.836L610.797 0H800v189.21l-51.972-51.975V51.981zm-.061 10.416L609.2 115.903v74.899h74.889l53.505-53.506h-74.886z"/></svg></div>`);
      bbox = E.el(svgBox(C.cobalt, 'spec-box'));
      tag = E.el(`<div class="abs" data-asset="tpu-tag" style="left:${K.x0 + MV.x - 22}px;top:${K.y0 + MV.y + K.w + 40}px;height:40px;overflow:hidden"><div class="in" style="font-family:Inter,sans-serif;font-size:28px;line-height:40px;font-weight:650;letter-spacing:.12em;color:${C.ink};white-space:pre">GOOGLE CLOUD TPU 8tx</div></div>`);
      const LX = K.x0 + MV.x + K.w / 2, LY0 = LG.y + LG.h / 2, LTOP = K.y0 + MV.y - 36;   // leader: AMD mark → right → down to the chip
      lead = E.el(`<svg class="abs" data-asset="dim-line" width="1080" height="1920" style="left:0;top:0;overflow:visible"><path d="M ${LG.x + LG.w + 26} ${LY0} H ${LX} V ${LTOP}" fill="none" stroke="${C.ink}" stroke-width="2.2" stroke-dasharray="320" stroke-dashoffset="320"/>
          <path class="ah" d="M ${LX - 9} ${LTOP - 16} L ${LX} ${LTOP} L ${LX + 9} ${LTOP - 16}" fill="none" stroke="${C.ink}" stroke-width="2.2" opacity="0"/></svg>`);
      bone.append(ichip, but0, but1, picked, logo, bbox, tag, lead);
      // ---- the navy sheet: two halves that will tear apart
      const navyBg = BN.paperBg('navy');
      navyW = E.el(`<div class="abs" data-asset="navy-sheet" style="left:0;top:0;width:1080px;height:1920px;opacity:0"></div>`);
      topW = E.el(`<div class="abs" data-asset="tear-top" style="left:0;top:0;width:1080px;height:1920px;transform-origin:540px 820px"></div>`);
      botW = E.el(`<div class="abs" data-asset="tear-bottom" style="left:0;top:0;width:1080px;height:1920px;transform-origin:540px 820px"></div>`);
      topE = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:#F3EDE1;clip-path:${edgeT};filter:url(#bn-fibre);opacity:0"></div>`);
      botE = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:#EEE7D9;clip-path:${edgeB};filter:url(#bn-fibre);opacity:0"></div>`);
      topS = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:${navyBg};clip-path:${topPoly};perspective:1400px;perspective-origin:478px ${GCR}px"></div>`);
      botS = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:${navyBg};clip-path:${botPoly}"></div>`);
      // GOOGLE in two halves round a crease
      gTop = E.el(`<div class="abs" data-asset="google-type" style="left:${GXL}px;top:${GTOP}px;${anton(GF)};color:${C.g1};clip-path:inset(0 0 ${GF - .494 * GF}px 0);transform-origin:50% ${.494 * GF}px">GOOGLE</div>`);
      gBot = E.el(`<div class="abs" style="left:${GXL}px;top:${GTOP}px;${anton(GF)};color:${C.g1};clip-path:inset(${.494 * GF}px 0 0 0);transform-origin:50% ${.494 * GF}px">GOOGLE</div>`);
      let sx = SX;
      strip = SPN.map(([w, wd], i) => {
        const el = E.el(`<div class="abs" data-asset="${w.toLowerCase()}-panel" style="left:${sx}px;top:${SY}px;width:${wd}px;height:${SHT}px;transform-origin:0 50%;background:linear-gradient(180deg,#F6F1E6,#E6DDC9);box-shadow:inset ${i ? '1.5px' : '0'} 0 0 rgba(16,22,43,.16);opacity:0">
            <div style="position:absolute;left:0;top:0;width:${wd}px;text-align:center;${anton(SF)};line-height:${SHT}px;color:${C.ink}">${w}</div>
            <div class="sh" style="position:absolute;left:0;top:0;width:100%;height:100%;background:rgba(10,14,30,.55)"></div></div>`);
        sx += wd; return { el, sh: el.querySelector('.sh'), t0: [tOwn, tAi, tCh][i] };
      });
      // bone hairline grid on the navy sheet (one copy per half, clipped with it)
      const gridHtml = (id) => { let s = `<svg class="abs" ${id ? `data-asset="${id}"` : ''} width="1080" height="1920" style="left:0;top:0">`; for (let k = 0; k < 10; k++) s += `<line x1="${76 + 116 * k}" y1="0" x2="${76 + 116 * k}" y2="1920"/>`; for (let k = -4; k < 13; k++) s += `<line x1="0" y1="${472 + 116 * k}" x2="1080" y2="${472 + 116 * k}"/>`; return E.el(s + `</svg>`) };
      const g1 = gridHtml('spec-grid'), g2 = gridHtml('');
      ngrid = [g1, g2].flatMap(g => [...g.querySelectorAll('line')]).map((l, i) => { css(l, { stroke: 'rgba(239,232,216,.085)', strokeWidth: '1.5px', strokeDasharray: '1920', strokeDashoffset: '1920' }); return { l, t0: 5.50 + .3 * H(i * 2.3) } });
      ncross = [[K.x0, K.y0], [K.x0 + K.w, K.y0 + K.w], [K.x0 + K.w, K.y0]].map(([x, y], i) => ({
        el: E.el(`<svg class="abs" data-asset="reg-cross" width="60" height="60" style="left:${x - 30}px;top:${y - 30}px;overflow:visible;opacity:0"><circle cx="30" cy="30" r="13" fill="none" stroke="${C.g1}" stroke-width="2.2"/><line x1="0" y1="30" x2="60" y2="30" stroke="${C.g1}" stroke-width="2.2"/><line x1="30" y1="0" x2="30" y2="60" stroke="${C.g1}" stroke-width="2.2"/></svg>`),
        t0: tMk + [0, .06, .33][i] }));
      nchip = E.el(chipSvg(C.g1, 'rgba(239,232,216,.30)', 'tpu-cores'));
      nbox = E.el(svgBox(C.g1, 'spec-box'));
      topS.append(g1, gTop, gBot, ...strip.map(s => s.el));
      botS.append(g2, nchip, ...ncross.map(o => o.el), nbox);
      topW.append(topE, topS); botW.append(botE, botS);
      under = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:${navyBg}"></div>`);
      navyW.append(under, topW, botW);
      // ---- the ink soak (canvas, half resolution)
      flood = E.el(`<canvas class="abs" data-asset="ink-soak" width="540" height="960" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
      fg = flood.getContext('2d');
      root.append(bone, navyW, flood);
      cam.append(root);
    },
    render(t) {
      // ---- the ink soak: a fibrous navy front with a cobalt fringe, from the figure's foot
      if (t < FL1 + .08) {
        fg.clearRect(0, 0, 540, 960);
        const k = E.bez(.3, .55, .4, 1)(P(t, FL0, FL1)), R = 1800 * k / 2, ox = BN.FLOOD.x / 2, oy = BN.FLOOD.y / 2;
        if (R > .5) {
          const rr = a => R * (1 + .07 * Math.sin(5 * a + 1) + .05 * Math.sin(11 * a + 2.3) + .03 * Math.sin(23 * a + .7) + .02 * Math.sin(41 * a + 3.1));
          const path = (grow) => { fg.beginPath(); for (let i = 0; i <= 240; i++) { const a = i / 240 * Math.PI * 2, r = rr(a) + grow; i ? fg.lineTo(ox + r * Math.cos(a), oy + r * Math.sin(a)) : fg.moveTo(ox + r * Math.cos(a), oy + r * Math.sin(a)) } fg.closePath() };
          fg.fillStyle = 'rgba(31,75,255,.30)'; path(6 + 10 * (1 - k)); fg.fill();          // the cobalt fringe runs ahead
          fg.fillStyle = 'rgba(21,28,53,.55)'; path(2); fg.fill();
          fg.fillStyle = C.navy; path(-2); fg.fill();
          fg.strokeStyle = 'rgba(21,28,53,.5)'; fg.lineWidth = .8;                         // fibres the ink runs along
          for (let i = 0; i < 70; i++) { const a = H(i * 1.7) * Math.PI * 2, r0 = rr(a), L = Math.min(26, R * (.015 + .03 * H(i * 5.3)) + 2); fg.beginPath(); fg.moveTo(ox + r0 * Math.cos(a), oy + r0 * Math.sin(a)); fg.lineTo(ox + (r0 + L) * Math.cos(a + .02 * (H(i) - .5)), oy + (r0 + L) * Math.sin(a + .02 * (H(i) - .5))); fg.stroke() }
        }
      }
      flood.style.opacity = t < FL1 + .06 ? 1 : 0;
      navyW.style.opacity = t >= NAVY ? 1 : 0;
      bone.style.opacity = t >= NAVY ? 1 : 0;

      // ---- GOOGLE opens toward the lens (both halves fold down flat round the crease)
      const gk = c.expo(P(t, tG - .07, tG + .17));
      css(gTop, { opacity: t >= tG - .07 ? 1 : 0, transform: `rotateX(${(-82 * (1 - gk)).toFixed(2)}deg)` });
      css(gBot, { opacity: t >= tG - .07 ? 1 : 0, transform: `rotateX(${(82 * (1 - gk)).toFixed(2)}deg)` });
      ngrid.forEach(g => { g.l.style.strokeDashoffset = (1920 * (1 - c.quint(P(t, g.t0, g.t0 + .4)))).toFixed(1) });
      ncross.forEach(o => { const k = c.land(P(t, o.t0, o.t0 + .2)); css(o.el, { opacity: (c.fade(P(t, o.t0, o.t0 + .1)) * (1 - c.exitE(P(t, tCh + .3, tCh + .44)))).toFixed(3), transform: `rotate(${(45 * (1 - k)).toFixed(2)}deg) scale(${lerp(1.6, 1, k).toFixed(3)})` }) });
      strip.forEach((s, i) => {
        const k = c.expo(P(t, s.t0 - .02, s.t0 + .2)), ang = (i % 2 ? -1 : 1) * 96 * (1 - k);
        css(s.el, { opacity: t >= s.t0 - .02 ? 1 : 0, transform: `rotateY(${ang.toFixed(2)}deg)` }); s.sh.style.opacity = (.6 * Math.sin(Math.abs(ang) * Math.PI / 180)).toFixed(3);
      });
      drawChip(nchip, t, tCh + .02);
      const nb = c.land(P(t, tCh + .42, tCh + .62)); nbox.style.opacity = (c.fade(P(t, tCh + .42, tCh + .52))).toFixed(3); placeBox(nbox, CHIPBOX, lerp(1.1, 1, nb));

      // ---- the tear: a hairline of fibre shows, then the halves part (ease-in exits, the top half leaves up)
      const gap = 10 * c.soft(P(t, TEAR, PART)), ku = c.exitE(P(t, PART, PART + .34)), kd = c.exitE(P(t, PART + .03, PART + .41));
      [topE, botE].forEach(e => e.style.opacity = t >= TEAR ? 1 : 0);
      under.style.opacity = t >= TEAR ? 0 : 1;
      css(topW, { transform: `translate(${(-40 * ku).toFixed(1)}px,${(-gap - 1150 * ku).toFixed(1)}px) rotate(${(-5 * ku - .4 * gap / 10).toFixed(3)}deg)` });
      css(botW, { transform: `translate(${(30 * kd).toFixed(1)}px,${(gap + 1250 * kd).toFixed(1)}px) rotate(${(4 * kd + .3 * gap / 10).toFixed(3)}deg)` });
      navyW.style.display = kd >= 1 ? 'none' : '';

      // ---- the bone sheet: BUT, the inked chip, PICKED, the AMD mark, the box jump, tag, leader
      const bk = c.expo(P(t, tBut + .02, tBut + .22));
      css(but0, { opacity: t >= tBut ? 1 : 0, transform: `rotateX(${(-80 * (1 - bk)).toFixed(2)}deg)` });
      css(but1, { opacity: t >= tBut ? 1 : 0, transform: `rotateX(${(80 * (1 - bk)).toFixed(2)}deg)` });
      const pk = c.expo(P(t, tPk - .02, tPk + .2));
      css(picked, { opacity: t >= tPk - .02 ? 1 : 0, transform: `rotateY(${(96 * (1 - pk)).toFixed(2)}deg)` });
      const lk = c.expo(P(t, tAm - .02, tAm + .22));
      css(logo, { opacity: t >= tAm - .02 ? 1 : 0, transform: `rotateX(${(-84 * (1 - lk)).toFixed(2)}deg)` });
      // spec-box: closes round the inked chip on "still", then jumps onto the AMD mark
      const b0 = c.land(P(t, tSt, tSt + .24)), mv = c.heavy(P(t, tSt, tSt + .46)), jump = c.land(P(t, tAm + .30, tAm + .62));
      ichip.style.transform = `translate(${(MV.x * mv).toFixed(1)}px,${(MV.y * mv).toFixed(1)}px)`;
      const ox = MV.x * mv, oy = MV.y * mv;
      const B0 = { x0: lerp(CHIPBOX.x0 - 40, CHIPBOX.x0, b0) + ox, y0: lerp(CHIPBOX.y0 - 40, CHIPBOX.y0, b0) + oy, x1: lerp(CHIPBOX.x1 + 40, CHIPBOX.x1, b0) + ox, y1: lerp(CHIPBOX.y1 + 40, CHIPBOX.y1, b0) + oy };
      const BB = { x0: lerp(B0.x0, LOGOBOX.x0, jump), y0: lerp(B0.y0, LOGOBOX.y0, jump), x1: lerp(B0.x1, LOGOBOX.x1, jump), y1: lerp(B0.y1, LOGOBOX.y1, jump) };
      bbox.style.opacity = c.fade(P(t, tSt, tSt + .12)).toFixed(3); placeBox(bbox, BB);
      const tk = c.slide(P(t, tAm + .36, tAm + .58));
      tag.querySelector('.in').style.transform = `translateY(${(40 * (1 - tk)).toFixed(1)}px)`;
      const dl = c.quint(P(t, tAm + .62, tAm + .95));
      lead.querySelector('path').style.strokeDashoffset = (320 * (1 - dl)).toFixed(1);
      lead.querySelector('.ah').style.opacity = c.fade(P(t, tAm + .9, tAm + 1.0)).toFixed(3);
    },
  };
});
