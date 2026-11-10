// @shot {"props": ["fig"], "anchors": ["in", "amd", "your", "nasdaq", "fund", "it", "jumped", "thirteen", "percent"]}
// FoldoutHook — rows 1–2, the kinetic-type hook of variant B. Concept "POP-UP FACTSHEET": your Nasdaq 100 fund is a heavy
// bone-paper factsheet; the rally is AMD's page turning into a pop-up — the news stands up off the sheet.
//   frame 0  AMD (61 % of the frame) is half folded: the sheet's lower half bends away round a crease through the word and
//            flattens by 0.30 s (expo-out, moving from the first frame); a crease line stays across the sheet
//   "AMD"    the ink presses to full density (0.78 → 1) with a 2.5 % kick; cobalt registration crosses tick in at uneven
//            gaps, the hairline spec grid draws out of the crease
//   "your"   YOUR opens from a vertical crease (a flap swings over, 0.18 s)
//   "Nasdaq / fund"  NASDAQ | 100 | FUND opens as an ink-navy accordion strip; the registration crosses become the corners
//            of a box round AMD (the box = the fund; the repeatable asset `spec-box`)
//   "It just" BUILD: the camera drops toward the desk on an accelerating curve: the sheet tilts into a pop-up spread with a
//            standing back page and a gutter; the box tightens round AMD in steps at shrinking gaps (.11 → .04 s); the
//            die-cut lines of JUMPED show on the page
//   "jumped" PEAK: the die-cut JUMPED stands up off the page (the reel's one overshoot), leaving its letter-shaped hole and
//            casting a real shadow; cobalt ink wicks up its paper letters through the fibres; the box gives way
//   "13"     +13.3% stands up nearer the lens, WHOLE, never counting, and takes the cobalt (JUMPED dries to ink);
//            MONDAY CLOSE stands as a tent card; a cobalt rule is drawn under the figure on "percent"
//   release  shadows drift with the light, ink dries, the camera creeps lower
//   exit     TornPick: navy ink soaks through the sheet from the figure's foot (light → dark) and GOOGLE opens on it.
// The figure comes from prices.json (449.04 → 508.58) via props.fig. Every frame is a pure function of t.
'use strict';
E.shot('FoldoutHook', ctx => {
  const { props: p, at, cam } = ctx, { P, lerp, css } = E, BN = E.bone, C = BN.C, c = BN.c;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.6;
  const fig = E.fig({ pct: p.fig.value });
  const H = BN.H, bump = (t, a, d) => (t < a || t > a + d) ? 0 : Math.sin(Math.PI * (t - a) / d);

  // ---- timing on the spoken words
  const tA = at.amd, tY = at.your, tNQ = at.nasdaq, tF = at.fund, tIt = at.it, tJ = at.jumped, tTh = at.thirteen, tPc = at.percent;
  const SH = Math.round((tJ - .03) * 30) / 30, FIG = tTh - .06, TENT = tTh + .21;
  const RC = [.42, .70, .76, .80];                                    // registration crosses (a short run after a breath)
  const T100 = tNQ + .34, BOX = tF + .015;
  const CT = [.22, .31, .38, .43].map(x => tIt + x);                  // the box tightens: gaps .09 .07 .05, then the peak

  // ---- the 3D set (design px = the frontal sheet; the page tilts about y = YA)
  const PERS = 1700, OX = 540, OY = 820, YA = 1150, GUT = -400, CREASE = 658, PL = -1000, PW = 3080;
  const PX = x => x - PL, QY = y => y - CREASE;                       // panel-local coordinates
  const AF = 380, AX = 100, AY = 470;                                  // AMD: 655 px wide (61 %)
  const YF = 150, YX = 100, YY = 330, YC = 141;                        // YOUR, crease at its middle
  const BX0 = 76, BX1 = 772, BY0 = 472, BY1 = 845;                     // the box round AMD
  const SP = [['NASDAQ', 274], ['100', 152], ['FUND', 194]], SF = 76, SY = 845, SHT = 100;
  const JF = 236, JX = 100, JB = 1240;                                 // JUMPED baseline
  const GF = 200, GX = 205, GB = 1560;                                 // +13.3% baseline
  const TX = 180, TB = 1640;                                           // MONDAY CLOSE tent card
  const BL = k => .9235 * k;                                           // Anton baseline from the top of a line-height:1 box
  const PHI = 66;                                                      // the pop-ups' standing angle off the page

  // the desk camera: the sheet is seen at a slight angle from frame 0 (paper, never a flat slide), then drops to a
  // low three-quarter view on "It just" (accelerating into the peak), recoils on "jumped", creeps lower on the read
  const theta = t => {
    let th = 17 + 3 * c.ease(P(t, 0, tIt)) + 30 * c.accel(P(t, tIt, tJ));
    if (t > tJ) th += 3.2 * Math.sin(Math.PI * P(t, tJ, tJ + .34)) * (1 - P(t, tJ, tJ + .34));
    return th + 2.2 * c.ease(P(t, 3.6, 4.95));
  };
  const shiftY = t => -130 + 6 * c.ease(P(t, 0, tIt)) + 264 * c.accel(P(t, tIt, tJ)) + 16 * c.ease(P(t, 3.6, 4.95));
  const psi = t => -4 - 1.5 * c.ease(P(t, 0, tIt)) - 5.5 * c.accel(P(t, tIt, tJ)) - 1.5 * c.ease(P(t, 3.6, 4.95));
  const zoom = t => 1 + .016 * c.ease(P(t, 0, tIt)) + .02 * c.ease(P(t, 3.6, 4.95));

  let root, shift, world, back, page, panel, fshade, farshade, gutter, amdT, amdB, yL, yFlap, strip = [], boxSvg, edges, handles, crosses,
    gridLines = [], jcut, jhole, jshadow, jpop, jink, jinkIn, gcut, ghole, gshadow, gpop, gink, ginkIn, tent, tshadow, rule, crease;

  const anton = (s, fs, extra = '') => `font-family:Anton,Inter,sans-serif;font-size:${fs}px;line-height:1;white-space:pre;${extra}`;
  const cross = i => `<div class="abs" data-asset="reg-cross" style="left:${PX(i % 2 ? BX1 : BX0) - 30}px;top:${QY(i < 2 ? BY0 : BY1) - 30}px;width:60px;height:60px;opacity:0">
      <svg width="60" height="60" style="position:absolute;left:0;top:0;overflow:visible"><circle cx="30" cy="30" r="13" fill="none" stroke="${C.cobalt}" stroke-width="2.2"/>
      <line x1="0" y1="30" x2="60" y2="30" stroke="${C.cobalt}" stroke-width="2.2"/><line x1="30" y1="0" x2="30" y2="60" stroke="${C.cobalt}" stroke-width="2.2"/></svg></div>`;

  return {
    win: [T, N + .55],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],                     // the stage holds; the paper set has its own camera
    fast: [[T, T + .16], [SH, SH + .14]],
    events: [T, .07, .30, tA, ...RC, tY, tY + .076, tNQ, tNQ + .08, T100, tF, BOX + .07, BOX + .24, tIt, ...CT, SH, tJ, tJ + .12,
      FIG, tTh, TENT, tPc],                                             // breaths after +13.3% (.38, .55 s) are the read
    build() {
      document.fonts.load(`400 ${AF}px Anton`);
      root = E.el(`<div class="abs" data-asset="desk" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden;background:radial-gradient(ellipse 80% 60% at 40% 40%,#D2BC93,#A88E62 100%)"></div>`);
      shift = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:540px 900px"></div>`);
      const view = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;perspective:${PERS}px;perspective-origin:${OX}px ${OY}px"></div>`);
      world = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-style:preserve-3d"></div>`);
      // the standing back page (comes into view as the camera drops) + its gutter shade
      back = E.el(`<div class="abs" data-asset="back-page" style="left:-800px;top:-3000px;width:4680px;height:3000px;transform-origin:50% 100%;background:linear-gradient(180deg,rgba(160,104,40,.20),rgba(150,96,36,.24) 92%,rgba(90,56,18,.40) 100%),repeating-linear-gradient(90deg,rgba(31,75,255,.075) 0 1.5px,rgba(0,0,0,0) 1.5px 116px) ${(1000 + 76) % 116}px 0,${BN.paperBg('bone')}"></div>`);
      // the sheet: the part above the crease (AMD's top half) …
      page = E.el(`<div class="abs" data-asset="paper-sheet" style="left:${PL}px;top:${GUT}px;width:${PW}px;height:${CREASE - GUT}px;transform-style:preserve-3d;transform-origin:${OX - PL}px ${YA - GUT}px;background:${BN.paperBg('bone')}"></div>`);
      amdT = E.el(`<div class="abs" data-asset="amd-type" style="left:${PX(AX)}px;top:${AY - GUT}px;${anton('AMD', AF)};color:${C.ink};filter:url(#bn-ink);clip-path:inset(0 0 ${AF - (CREASE - AY)}px 0);transform-origin:328px ${CREASE - AY}px">AMD</div>`);
      farshade = E.el(`<div class="abs" style="left:0;top:0;width:${PW}px;height:${CREASE - GUT}px;background:linear-gradient(180deg,rgba(150,96,34,.30) 0,rgba(150,96,34,.12) 420px,rgba(150,96,34,0) 900px);opacity:0"></div>`);
      gutter = E.el(`<div class="abs" data-asset="gutter" style="left:0;top:0;width:${PW}px;height:90px;background:linear-gradient(180deg,rgba(44,32,14,.42),rgba(44,32,14,0));opacity:0"></div>`);
      page.append(back, amdT, farshade, gutter);
      // … and the panel below it (folds at frame 0; everything after the opening lives on it)
      panel = E.el(`<div class="abs" style="left:0;top:${CREASE - GUT}px;width:${PW}px;height:2300px;transform-style:preserve-3d;transform-origin:${PW / 2}px 0px;background:${BN.paperBg('bone', 0, -(CREASE - GUT))}"></div>`);
      fshade = E.el(`<div class="abs" style="left:0;top:0;width:${PW}px;height:2300px;background:linear-gradient(180deg,rgba(60,44,20,.55),rgba(60,44,20,.25) 40%,rgba(60,44,20,.12))"></div>`);
      // hairline spec grid (draws out of the crease)
      let gsvg = `<svg class="abs" data-asset="spec-grid" width="${PW}" height="3400" style="left:0;top:${QY(GUT)}px;overflow:visible">`;
      for (let k = -9; k <= 13; k++) { const x = PX(BX0 + 116 * k); gsvg += `<line class="gv" x1="${x}" y1="${CREASE - GUT}" x2="${x}" y2="0"/><line class="gv" x1="${x}" y1="${CREASE - GUT}" x2="${x}" y2="3400"/>` }
      for (let k = -7; k <= 22; k++) { const y = BY0 + 116 * k - GUT; gsvg += `<line class="gh" x1="0" y1="${y}" x2="${PW}" y2="${y}"/>` }
      gsvg += `</svg>`;
      const grid = E.el(gsvg);
      gridLines = [...grid.querySelectorAll('line')].map((l, i) => {
        const len = Math.hypot(l.x2.baseVal.value - l.x1.baseVal.value, l.y2.baseVal.value - l.y1.baseVal.value);
        css(l, { stroke: 'rgba(31,75,255,.14)', strokeWidth: '1.5px', strokeDasharray: `${len}`, strokeDashoffset: `${len}` });
        return { l, len, t0: l.classList.contains('gv') ? .56 + .26 * H(i * 3.3) : .64 + .3 * H(i * 1.9), d: .3 + .2 * H(i * 7.1) };
      });
      crease = E.el(`<div class="abs" data-asset="crease" style="left:0;top:-3px;width:${PW}px;height:7px;background:linear-gradient(180deg,rgba(255,255,250,.0),rgba(255,255,250,.75) 40%,rgba(70,52,24,.22) 62%,rgba(70,52,24,0));opacity:0"></div>`);
      amdB = E.el(`<div class="abs" data-asset="amd-type" style="left:${PX(AX)}px;top:${QY(AY)}px;${anton('AMD', AF)};color:${C.ink};filter:url(#bn-ink);clip-path:inset(${CREASE - AY}px 0 0 0);transform-origin:328px ${CREASE - AY}px">AMD</div>`);
      // YOUR: left half on the sheet, right half on a flap
      yL = E.el(`<div class="abs" data-asset="your-type" style="left:${PX(YX)}px;top:${QY(YY)}px;width:300px;${anton('YOUR', YF)};color:${C.ink};filter:url(#bn-ink);clip-path:inset(0 ${300 - YC}px 0 0);opacity:0">YOUR</div>`);
      yFlap = E.el(`<div class="abs" style="left:${PX(YX) + YC}px;top:${QY(YY)}px;width:${300 - YC}px;height:${YF}px;transform-style:preserve-3d;transform-origin:0 50%;opacity:0">
          <div class="abs" style="left:${-YC}px;top:0;width:300px;${anton('YOUR', YF)};color:${C.ink};filter:url(#bn-ink);clip-path:inset(0 0 0 ${YC}px);backface-visibility:hidden">YOUR</div>
          <div class="abs" style="left:0;top:-6px;width:${300 - YC}px;height:${YF + 12}px;background:${BN.paperBg('bone')};box-shadow:0 0 0 1px rgba(90,70,40,.12);transform:rotateY(180deg);backface-visibility:hidden"></div></div>`);
      // the accordion strip NASDAQ | 100 | FUND (ink-navy stock, bone type)
      let sx = BX0;
      strip = SP.map(([w, wd], i) => {
        const el = E.el(`<div class="abs" data-asset="strip-${w.toLowerCase()}" style="left:${PX(sx)}px;top:${QY(SY)}px;width:${wd}px;height:${SHT}px;transform-origin:0 50%;background:linear-gradient(180deg,#1A2140,${C.ink});box-shadow:inset ${i ? '1px' : '0'} 0 0 rgba(239,232,216,.18);opacity:0">
            <div style="position:absolute;left:0;top:0;width:${wd}px;text-align:center;${anton(w, SF)};line-height:${SHT}px;color:${C.g1}">${w}</div>
            <div class="sh" style="position:absolute;left:0;top:0;width:100%;height:100%;background:rgba(0,0,0,.5)"></div></div>`);
        sx += wd; return { el, sh: el.querySelector('.sh'), t0: [tNQ, T100, tF][i] };
      });
      // the box (spec-box) + handles
      boxSvg = E.el(`<svg class="abs" data-asset="spec-box" width="${PW}" height="1200" style="left:0;top:${QY(0)}px;overflow:visible">
          <line/><line/><line/><line/></svg>`);
      edges = [...boxSvg.querySelectorAll('line')];
      edges.forEach(l => css(l, { stroke: C.cobalt, strokeWidth: '2.6px' }));
      handles = [0, 1, 2, 3].map(() => E.el(`<div class="abs" style="width:16px;height:16px;background:${C.cobalt};opacity:0"></div>`));
      crosses = [0, 1, 2, 3].map(i => E.el(cross(i)));
      // the pop-ups: die-cut line, hole, shadow (flat on the sheet) + the standing word
      const pop = (txt, fs, x, base, id, asset) => {
        const top = QY(base) - BL(fs), org = `0 ${BL(fs).toFixed(1)}px`, at = `left:${PX(x)}px;top:${top.toFixed(1)}px;${anton(txt, fs)}`;
        const cut = E.el(`<div class="abs" data-asset="diecut-${asset}" style="${at};color:rgba(0,0,0,0);-webkit-text-stroke:1.6px rgba(16,22,43,.45);opacity:0">${txt}</div>`);
        const hole = E.el(`<div class="abs" data-asset="${asset}-hole" style="${at};color:#C9BB9E;text-shadow:0 -3px 2px rgba(70,52,24,.35);opacity:0">${txt}</div>`);
        const sh = E.el(`<div class="abs" data-asset="popup-shadow" style="${at};color:rgba(46,32,12,.32);filter:blur(7px);transform-origin:${org};opacity:0">${txt}</div>`);
        const pp = E.el(`<div class="abs" data-asset="${asset}-popup" style="${at};transform-origin:${org};opacity:0">
            <div style="position:relative;color:#F7F2E8;text-shadow:0 2px 0 #CBBD9F,0 4px 0 #B9A985">${txt}</div>
            <div class="ink" style="position:absolute;left:0;top:0;filter:url(#${id})"><div class="in" style="color:${C.cobalt}">${txt}</div></div></div>`);
        return { cut, hole, sh, pp, ink: pp.querySelector('.ink'), inkIn: pp.querySelector('.in') };
      };
      const J = pop('JUMPED', JF, JX, JB, 'bn-wick1', 'jumped'), G = pop(fig, GF, GX, GB, 'bn-wick2', 'gain');
      ({ cut: jcut, hole: jhole, sh: jshadow, pp: jpop, ink: jink, inkIn: jinkIn } = J);
      ({ cut: gcut, hole: ghole, sh: gshadow, pp: gpop, ink: gink, inkIn: ginkIn } = G);
      tent = E.el(`<div class="abs" data-asset="monday-tent" style="left:${PX(TX)}px;top:${QY(TB) - 58}px;height:58px;padding:0 22px;box-sizing:border-box;font-family:Inter,sans-serif;font-size:28px;line-height:58px;font-weight:650;letter-spacing:.16em;color:${C.ink};white-space:pre;background:linear-gradient(180deg,#FBF8F1,#EDE5D3);box-shadow:inset 0 0 0 1.5px rgba(16,22,43,.55),0 3px 0 #C9BB9E;transform-origin:50% 100%;opacity:0">MONDAY CLOSE</div>`);
      tshadow = E.el(`<div class="abs" style="left:${PX(TX)}px;top:${QY(TB) - 58}px;width:290px;height:58px;background:rgba(46,32,12,.30);filter:blur(6px);transform-origin:50% 100%;opacity:0"></div>`);
      rule = E.el(`<div class="abs" data-asset="gain-rule" style="left:${PX(GX)}px;top:${QY(GB) + 26}px;width:${(2.9595 * GF).toFixed(0)}px;height:6px;background:${C.cobalt};transform-origin:0 50%;transform:scaleX(0)"></div>`);
      panel.append(fshade, grid, crease, amdB, yL, yFlap, ...strip.map(s => s.el), boxSvg, ...handles, ...crosses,
        jcut, jhole, jshadow, gcut, ghole, gshadow, tshadow, rule, jpop, gpop, tent);
      page.append(panel);
      world.append(page);
      view.append(world); shift.append(view); root.append(shift);
      cam.append(root);
    },
    render(t) {
      const th = theta(t), S = shiftY(t), z = zoom(t);
      const sx = 10 + 36 * c.accel(P(t, tIt, tJ)) + 8 * c.ease(P(t, 3.6, 4.95));
      css(shift, { transform: `translate(${sx.toFixed(2)}px,${(-S).toFixed(2)}px) scale(${z.toFixed(4)})` });
      page.style.transform = `rotateX(${th.toFixed(3)}deg) rotateZ(${psi(t).toFixed(3)}deg)`;
      css(back, { transform: `rotateX(${(-th).toFixed(3)}deg)` });
      css(farshade, { opacity: P(th, 12, 50).toFixed(3) }); css(gutter, { opacity: P(th, 17, 40).toFixed(3) });

      // frame 0: the lower half of the sheet bends away round the crease and flattens (expo-out from the first frame)
      const op = E.bez(.3, .7, .3, 1)(P(t, T, T + .38)), fp = -76 * (1 - op);
      panel.style.transform = fp < -.01 ? `rotateX(${fp.toFixed(2)}deg)` : 'none';
      fshade.style.opacity = (Math.sin(-fp * Math.PI / 180) * .95).toFixed(3);
      crease.style.opacity = (c.fade(P(t, T + .2, T + .42)) * (1 - .5 * P(th, 0, 50))).toFixed(3);
      // "AMD": the ink presses to full density with a small kick
      const dens = lerp(.8, 1, c.quint(P(t, tA, tA + .12))), kick = 1 + .025 * bump(t, tA, .3);
      [amdT, amdB].forEach(e => css(e, { color: `rgba(16,22,43,${dens.toFixed(3)})`, transform: `scale(${kick.toFixed(4)})` }));
      // hairline grid out of the crease
      gridLines.forEach(g => { g.l.style.strokeDashoffset = (g.len * (1 - c.quint(P(t, g.t0, g.t0 + g.d)))).toFixed(1) });
      // registration crosses tick in, then become the box corners
      const ins = CT.reduce((s, ct) => s + 5 * c.land(P(t, ct, ct + .05)), 0);
      const rel = t < SH ? 0 : -30 * c.expo(P(t, SH, SH + .2)) + 22 * c.ease(P(t, SH + .2, SH + .7));
      const b = ins + rel, bx0 = BX0 + b, bx1 = BX1 - b, by0 = BY0 + b, by1 = BY1 - b, cr = [[bx0, by0], [bx1, by0], [bx0, by1], [bx1, by1]];
      crosses.forEach((el, i) => {
        const k = c.land(P(t, RC[i], RC[i] + .2)), o = c.fade(P(t, RC[i], RC[i] + .1)), gone = c.exitE(P(t, BOX + .1, BOX + .26));
        css(el, { opacity: (o * (1 - gone)).toFixed(3), transform: `rotate(${(45 * (1 - k)).toFixed(2)}deg) scale(${(lerp(1.6, 1, k) * lerp(1, .3, gone)).toFixed(3)})` });
      });
      const dk = c.quint(P(t, BOX, BOX + .17)), boxO = t < SH ? 1 : lerp(1, .5, c.fade(P(t, SH + .3, SH + .8)));
      const seg = [[0, 1], [1, 3], [3, 2], [2, 0]];
      edges.forEach((l, i) => {
        const [a, bb] = seg[i], A = cr[a], Bp = cr[bb];
        l.setAttribute('x1', PX(A[0])); l.setAttribute('y1', A[1]); l.setAttribute('x2', PX(lerp(A[0], Bp[0], dk))); l.setAttribute('y2', lerp(A[1], Bp[1], dk));
        l.style.opacity = dk > 0 ? boxO : 0;
      });
      boxSvg.style.top = `${QY(0)}px`;
      handles.forEach((h, i) => { const k = c.land(P(t, BOX + .24, BOX + .42)); css(h, { left: `${PX(cr[i][0]) - 8}px`, top: `${QY(cr[i][1]) - 8}px`, opacity: (k * boxO).toFixed(3), transform: `scale(${lerp(.2, 1, k).toFixed(3)})` }) });
      // YOUR opens from a vertical crease
      const yk = c.expo(P(t, tY - .02, tY + .16)), yo = t >= tY - .03 ? 1 : 0;
      css(yL, { opacity: yo }); css(yFlap, { opacity: yo, transform: `rotateY(${(-178 * (1 - yk)).toFixed(2)}deg)` });
      // the accordion strip
      strip.forEach((s, i) => {
        const k = c.expo(P(t, s.t0 - .02, s.t0 + .2)), ang = (i % 2 ? -1 : 1) * 96 * (1 - k);
        css(s.el, { opacity: t >= s.t0 - .02 ? 1 : 0, transform: `rotateY(${ang.toFixed(2)}deg)` }); s.sh.style.opacity = (.6 * Math.sin(Math.abs(ang) * Math.PI / 180)).toFixed(3);
      });
      // JUMPED: die-cut lines on "just", stands up on "jumped", cobalt wicks up, dries to ink on "thirteen"
      const phJ = PHI * E.eBack(P(t, SH, SH + .26)), riseJ = Math.sin(phJ * Math.PI / 180);
      css(jcut, { opacity: (c.fade(P(t, tIt + .22, tIt + .32)) * (1 - P(phJ, 0, 12))).toFixed(3) });
      css(jhole, { opacity: P(phJ, 0, 14).toFixed(3) });
      const skew = -18 + 7 * c.ease(P(t, 3.3, 4.9));
      css(jshadow, { opacity: (riseJ > .01 ? 1 : 0), transform: `skewX(${skew.toFixed(2)}deg) scaleY(${(.58 * riseJ).toFixed(4)})` });
      css(jpop, { opacity: phJ > .3 ? 1 : 0, transform: `rotateX(${(-phJ).toFixed(3)}deg)` });
      const mJ = 112 * c.quint(P(t, SH + .04, SH + .3));
      jinkIn.style.webkitMaskImage = jinkIn.style.maskImage = `linear-gradient(0deg,#000 ${(mJ - 12).toFixed(1)}%,rgba(0,0,0,0) ${mJ.toFixed(1)}%)`;
      BN.wick('bn-wick1', lerp(9, 2, c.ease(P(t, SH + .1, SH + .8))));
      const dry = c.fade(P(t, tTh, tTh + .34));
      jinkIn.style.color = `rgb(${Math.round(lerp(31, 16, dry))},${Math.round(lerp(75, 22, dry))},${Math.round(lerp(255, 43, dry))})`;
      // +13.3%: stands up nearer, whole; takes the cobalt
      const phG = PHI * c.quint(P(t, FIG, FIG + .24)), riseG = Math.sin(phG * Math.PI / 180);
      css(gcut, { opacity: (c.fade(P(t, FIG - .2, FIG - .1)) * (1 - P(phG, 0, 12))).toFixed(3) });
      css(ghole, { opacity: P(phG, 0, 14).toFixed(3) });
      css(gshadow, { opacity: (riseG > .01 ? 1 : 0), transform: `skewX(${(skew + 3).toFixed(2)}deg) scaleY(${(.6 * riseG).toFixed(4)})` });
      css(gpop, { opacity: phG > .3 ? 1 : 0, transform: `rotateX(${(-phG).toFixed(3)}deg)` });
      const mG = 112 * c.quint(P(t, FIG + .02, FIG + .22));
      ginkIn.style.webkitMaskImage = ginkIn.style.maskImage = `linear-gradient(0deg,#000 ${(mG - 12).toFixed(1)}%,rgba(0,0,0,0) ${mG.toFixed(1)}%)`;
      BN.wick('bn-wick2', lerp(5, 1.4, c.ease(P(t, FIG + .06, FIG + .5))));   // the figure stays legible (T7)
      // MONDAY CLOSE tent card + the rule on "percent"
      const phT = 72 * c.quint(P(t, TENT, TENT + .22)), riseT = Math.sin(phT * Math.PI / 180);
      css(tent, { opacity: phT > .3 ? 1 : 0, transform: `rotateX(${(-phT).toFixed(2)}deg)` });
      css(tshadow, { opacity: riseT > .01 ? 1 : 0, transform: `skewX(${(skew + 5).toFixed(2)}deg) scaleY(${(.7 * riseT).toFixed(4)})` });
      rule.style.transform = `scaleX(${c.land(P(t, tPc, tPc + .3)).toFixed(4)})`;
    },
  };
});
