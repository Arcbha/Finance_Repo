// @shot {"props": ["fig"], "anchors": ["in", "amd", "your", "nasdaq", "fund", "it", "jumped", "thirteen", "percent"]}
// LithoHook — rows 1–2, the kinetic-type hook (T43, ref ig-DfEBI1SFOQS spec timing; T44 a new move set: the rally is told
// INSIDE THE MACHINE). One world: a dark circuit board (board.js); ONE neon, the gain green; heavy condensed type (Anton).
//   frame 0  AMD is already being exposed onto the board like a lithography print: a hot scan edge runs DOWN each letter
//            (0.045–0.05 s/letter stagger, 0.12 s per letter, E.bez(.25,.1,.25,1)), a full-width exposure line rides the lead
//            letter, letters cool mint → white; the die energises: six traces fire out of it (E.bez(.87,0,.13,1), 0.22 s)
//   "AMD"    a 3 % kick on the spoken name
//   leader   a green SIGNAL PULSE spawns on the A and runs routed traces (orthogonal, 45° chamfers) — it delivers every hit
//   "your"   YOUR stamps on the top edge of a chip package being drawn round AMD (scale 1.35→1, 0.13 s land)
//   "Nasdaq" the pulse rides one letter ahead along the top edge as NASDAQ drops in letter by letter (0.04–0.045 s/letter),
//            sprints the corner, "100" spins into the right edge, FUND slides into the bottom edge on "fund", and the pulse
//            closes the loop: the words ARE the box — AMD is a die inside your fund's package (pins snap out as it passes)
//   "It"     the pulse leaves through the bottom pin; the camera tilts down the board after it (heavy, 0.42 s, board.js)
//   "jumped" POWER-SURGE STAMP: JUMPED lands as a green outline (1.42→1, 0.1 s), voltage floods up through the letters with a
//            white-hot edge (0.14 s, E.bez(.2,.8,.3,1)), bloom; a shock ring runs the board, the package shakes, and the label
//            words short out letter by letter as the ring reaches them
//   "13"     the pulse drops to the figure: +13.3% lands WHOLE by rack focus (blur 18→0, 1.10→1, 0.13 s land) — the green
//            passes from JUMPED (cools to white) to the number; MONDAY CLOSE tag; ▲
//   read     the pulse runs back up into the package and the AMD die glows (the move is AMD's), then charges below the figure
//   exit     TRACE-WHIP: the pulse shoots down the board and the world whips 1500 px after it (E.bez(.8,0,.2,1), 0.32 s) —
//            a 1-frame discharge flash (TpuPick) — and GOOGLE arrives in the same world (TpuPick).
// The figure comes from prices.json figures (close 449.04 → 508.58) and never counts (T7). Pure function of t throughout.
'use strict';
E.shot('LithoHook', ctx => {
  const { props: p, at, cam } = ctx, { P, lerp, css } = E, B = E.bez;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.8;
  // curves (studio/TRANSITIONS.md + ref spec)
  const land = B(.08, .55, .2, 1), letterE = B(.25, .1, .25, 1), expo = B(.87, 0, .13, 1), out8 = B(.2, .8, .3, 1), soft = B(.2, 0, 0, 1),
    fade = B(.4, 0, .2, 1), blurE = B(.5, 1, .89, 1), exitE = B(.5, 0, .8, .4), ease = B(.25, .1, .25, 1), travel = B(.35, 0, .25, 1),
    lineIn = B(.25, .8, .25, 1), shoot = B(.6, 0, .4, 1), dash = B(.45, 0, .2, 1);
  const F = 1 / 30, fr = x => Math.ceil(x * 30 - 1e-6) / 30, frameOf = (t, f0) => t >= f0 - .001 && t < f0 + .02;
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const G = E.T.gainRGB, MINT = '214,255,232', [gr0, gg0, gb0] = G.split(',').map(Number);
  const fig = E.fig({ pct: p.fig.value });

  // ---- timing (spoken words)
  const tA = at.amd, tY = at.your, tNQ = at.nasdaq, tF = at.fund, tIt = at.it, tJ = at.jumped, tTh = at.thirteen, tPc = at.percent;
  const LT = [-.04, .005, .055], LD = .12;                              // AMD letters: frame 0 is mid-exposure
  const NQOFF = [0, .04, .085, .125, .165, .205], NQD = .07;
  const SPAWN = tA + .12, ATL = tY - .06, CLOSE = tF + .30;
  const J0 = fr(tJ), FIG = fr(tTh), TAG = FIG + .10, CHEV = FIG + .26, GLOW = tPc + .26;
  const W0 = N, CH0 = W0 - .16;
  const KN = { fund: J0 + .20, h100: J0 + .27, nq: [.30, .33, .29, .35, .31, .34].map(x => J0 + x), your: J0 + .33 };

  // ---- layout (world px; package-local = world). Anton advances per 1000 em (engine/runtime/fonts/Anton-Regular.ttf)
  const PCX = 458, PCY = 900, PX0 = 100, PX1 = 816, PY0 = 680, PY1 = 1120, DY = 80;
  const BW = PX1 - PX0, BH = PY1 - PY0, C1 = BW, C2 = BW + BH, C3 = 2 * BW + BH, PER = 2 * (BW + BH);   // perimeter corners
  const FSA = 300, LSA = 12, aw = [485.4, 746.1, 493.2].map(a => a * FSA / 1000);
  const ax = []; aw.reduce((x, w, i) => (ax[i] = x, x + w + LSA), PCX - (aw[0] + aw[1] + aw[2] + 2 * LSA) / 2);
  const YA = PCY - .859 * FSA / 2 - .0642 * FSA, CAPA = YA + .0642 * FSA, CHA = .859 * FSA;
  const FSL = 96, LSL = .02 * FSL, labY = e => e - .0642 * FSL - .859 * FSL / 2;
  const nqW = [498, 485.4, 461.4, 493.2, 485.4, 493.7].map(a => a * FSL / 1000), nqX = [];
  nqW.reduce((x, w, i) => (nqX[i] = x, x + w + LSL), 362);
  const YOURX = 150, FUNDR = 766;
  const FSJ = 210, JCY = 1300, YJ = JCY - .859 * FSJ / 2 - .0642 * FSJ, FCY = 1540, YF = FCY - .859 * FSJ / 2 - .0642 * FSJ;
  const FIGR = 478 + (355.5 + 330.6 + 494.1 + 228.5 + 494.1 + 1056.6) * FSJ / 2000;

  // ---- the pulse on the package perimeter: (t, s) keys, s clockwise from the top-left corner
  const nqR = nqX.map((x, i) => x + nqW[i] + 14 - PX0);
  const SK = [[ATL, 0], [tY, 0], [tY + .14, 250], [tNQ, 262], ...NQOFF.map((o, i) => [tNQ + o + .04, nqR[i]]),
    [tNQ + .30, C1], [tNQ + .335, C1 + (PCY - PY0)], [tF - .01, C2], [tF + .21, C3], [CLOSE, PER],
    [tIt, PER], [tIt + .12, C3], [tIt + .22, C2 + (PX1 - 468)]];
  const sAt = t => {
    if (t <= SK[0][0]) return SK[0][1];
    for (let i = 1; i < SK.length; i++) if (t < SK[i][0]) { const [a, sa] = SK[i - 1], [b, sb] = SK[i]; return lerp(sa, sb, travel(P(t, a, b))) }
    return SK[SK.length - 1][1];
  };
  const perXY = s => { s = ((s % PER) + PER) % PER; if (s < C1) return [PX0 + s, PY0]; if (s < C2) return [PX1, PY0 + s - C1]; if (s < C3) return [PX1 - (s - C2), PY1]; return [PX0, PY1 - (s - C3)] };
  // arrival time of the first pass at each 4 px of perimeter (precomputed, deterministic)
  const ARR = new Float32Array(Math.ceil(PER / 4) + 2).fill(1e9);
  { let reach = -1; for (let t = ATL; t <= CLOSE + .002; t += 1 / 600) { const s = Math.min(PER, sAt(t)); while (reach + 1 <= s / 4) { reach++; ARR[reach] = t } } ARR[Math.floor(PER / 4)] = Math.min(ARR[Math.floor(PER / 4)], CLOSE) }
  const arr = s => ARR[Math.max(0, Math.min(Math.floor(PER / 4), Math.round(s / 4)))];
  const GAPS = [[38, 566, 'top'], [C1 + (PCY - PY0) - 77, C1 + (PCY - PY0) + 77, 'h100'], [C2 + (PX1 - FUNDR) - 12, C2 + (PX1 - FUNDR) + 197, 'fund']];

  // ---- world routes (package-local) for the pulse outside the perimeter
  const R1 = [[197, 770], [197, 720], [157, 680], [100, 680]];
  const R2 = [[468, 1120], [468, 1160], [478, 1170], [478, JCY]];
  const R3 = [[812, 1260], [846, 1260], [846, 1500], [816, FCY - 4]];
  const R4 = [[842, 1452], [866, 1428], [866, 1160], [PX1, 1124]];
  const R5 = [[PX1, 1124], [866, 1158], [866, 1684], [834, 1720], [478, 1720]];
  const STUBS = [[[190, 840], [140, 840], [120, 860], [120, 920]], [[730, 780], [770, 780], [788, 762], [788, 720]],
    [[300, 1040], [300, 1065], [320, 1085], [390, 1085]], [[640, 760], [640, 730], [660, 710], [730, 710]],
    [[730, 980], [774, 980], [790, 996], [790, 1070]], [[230, 770], [230, 720]]];
  const STT = [.20, .24, .29, .33, .40, .47];
  const r2a = tIt + .22, r2b = J0 - F, r3a = J0 + .40, r3b = FIG - F, r4a = tPc, r4b = tPc + .26, r5a = W0 - .42, r5b = CH0;

  // package transform: push + close click + the JUMPED shake (world point → screen-before-scroll)
  const shake = t => { if (t < J0 || t > J0 + .4) return [0, 0]; const d = Math.exp(-(t - J0) / .09); return [9 * Math.sin((t - J0) * 92) * d, 13 * Math.sin((t - J0) * 71 + 1) * d] };
  const pkS = t => (1 + .04 * ease(P(t, 0, tIt + .4))) * (1 + .025 * (1 - soft(P(t, CLOSE, CLOSE + .14))) * (t >= CLOSE ? 1 : 0));
  const pk = (t, x, y) => { const s = pkS(t), [dx, dy] = shake(t); return [PCX + (x - PCX) * s + dx, PCY + (y - PCY) * s + dy] };

  const pulseAt = t => {
    if (t < SPAWN) return null;
    if (t < ATL) return pk(t, ...E.amdAlong(R1, dash(P(t, SPAWN, ATL))));
    if (t < r2a) return pk(t, ...perXY(sAt(t)));
    if (t < r2b) return E.amdAlong(R2, travel(P(t, r2a, r2b)));
    if (t < r3a) return null;                                           // absorbed into JUMPED
    if (t < r3b) return E.amdAlong(R3, dash(P(t, r3a, r3b)));
    if (t < r4a) return [842 + 3 * Math.sin((t - r3b) * 5.1), 1452 + 5 * Math.sin((t - r3b) * 3.7)];   // idle bob
    if (t < r4b) return E.amdAlong(R4, dash(P(t, r4a, r4b)));
    if (t < r5a) return pk(t, PX1 + 2 * Math.sin((t - r4b) * 6), 1124 + 3 * Math.sin((t - r4b) * 4.4));
    if (t < r5b) return E.amdAlong(R5, travel(P(t, r5a, r5b)));
    if (t < W0) return [478, 1720];
    if (t < W0 + .16) return [478, 1720 + 1900 * shoot(P(t, W0, W0 + .16))];
    return null;
  };

  let root, wd, pkg, pc, pg, wc, wg, amdG, amdT, letters = [], bar, yourEl, nqT, h100, fundW, fundEl, jg, jT, figEl, tagEl, chev, dot, trailC, tr;

  return {
    win: [T, N + .34],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],                    // stage camera holds; the world moves itself (board.js)
    fast: [[J0, J0 + .08], [W0 + .04, W0 + .30]],
    events: [T, LT[1] + LD, .2, .29, tA, SPAWN, ATL, tY, tY + .17, ...NQOFF.map(o => tNQ + o), tNQ + .30, tNQ + .335, tF, tF + .21, CLOSE,
      tIt, tIt + .1, r2a, J0, J0 + .17, KN.fund, KN.your, r3a, FIG, TAG, CHEV, r4a, GLOW, r5a, CH0, W0],
    build() {
      document.fonts.load(`400 ${FSA}px Anton`);
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden"></div>`);
      wd = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      wc = E.el(`<canvas class="abs" width="1080" height="2400" style="left:0;top:0;width:1080px;height:2400px"></canvas>`); wg = wc.getContext('2d');
      // the package (box, pins, stubs on canvas; type in DOM)
      pkg = E.el(`<div class="abs" data-asset="amd-package" style="left:0;top:0;width:1080px;height:1920px;transform-origin:${PCX}px ${PCY}px"></div>`);
      pc = E.el(`<canvas class="abs" width="1080" height="1400" style="left:0;top:0;width:1080px;height:1400px"></canvas>`); pg = pc.getContext('2d');
      amdG = E.el(`<div class="abs" data-asset="amd-type" style="left:0;top:0;width:1080px;height:1200px;transform-origin:${PCX}px ${PCY}px"></div>`);
      // AMD is ONE word on screen (one text node); the per-letter exposure is a stepped clip polygon, one column per letter
      amdT = E.el(`<div class="abs" style="left:${(ax[0] - 4).toFixed(1)}px;top:${YA.toFixed(1)}px;padding-left:4px;font-family:Anton,Inter,sans-serif;font-size:${FSA}px;line-height:${FSA}px;font-weight:400;letter-spacing:${LSA}px;color:#fff;white-space:pre">AMD</div>`);
      amdG.append(amdT);
      [...'AMD'].forEach((c, i) => {
        const edge = E.el(`<div class="abs" style="left:${(ax[i] - 10).toFixed(1)}px;width:${(aw[i] + 20).toFixed(1)}px;height:6px;margin-top:-3px;border-radius:3px;background:#fff;box-shadow:0 0 14px 4px rgba(${G},.85),0 0 40px 10px rgba(${G},.35);opacity:0"></div>`);
        amdG.append(edge); letters.push({ edge });
      });
      bar = E.el(`<div class="abs" data-asset="litho-bar" style="left:0;width:1080px;height:4px;margin-top:-2px;background:linear-gradient(90deg,rgba(${G},0),rgba(${MINT},.9) 30%,#fff 50%,rgba(${MINT},.9) 70%,rgba(${G},0));box-shadow:0 0 22px 6px rgba(${G},.45);opacity:0"></div>`);
      amdG.append(bar);
      const lab = (txt, x, y, extra = '') => E.el(`<div class="abs" style="left:${x.toFixed(1)}px;top:${y.toFixed(1)}px;font-family:Anton,Inter,sans-serif;font-size:${FSL}px;line-height:${FSL}px;font-weight:400;letter-spacing:.02em;color:#fff;white-space:pre;opacity:0;${extra}">${txt}</div>`);
      yourEl = lab('YOUR', YOURX, labY(PY0), `transform-origin:93px ${FSL / 2}px`); yourEl.dataset.asset = 'your-type';
      const nq = E.el(`<div class="abs" data-asset="nasdaq-type" style="left:0;top:0;width:1080px;height:1200px"></div>`);
      nqT = lab('NASDAQ', nqX[0], labY(PY0)); nqT.style.letterSpacing = LSL + 'px'; nq.append(nqT);   // one word; letters reveal by column clip
      h100 = lab('100', PX1 - 65, labY(PCY), `width:130px;text-align:center;transform-origin:65px ${(.0642 + .43) * FSL}px`); h100.dataset.asset = 'hundred-type';
      fundW = E.el(`<div class="abs" style="left:${(FUNDR - 190).toFixed(1)}px;top:${(labY(PY1) - 4).toFixed(1)}px;width:196px;height:${FSL + 8}px;overflow:hidden"></div>`);
      fundEl = lab('FUND', 6, 4); fundW.dataset.asset = 'fund-type'; fundW.append(fundEl);
      pkg.append(pc, amdG, yourEl, nq, h100, fundW);
      // JUMPED: outline · rising fill · hot edge
      const jt = (extra) => `<div class="abs" style="left:478px;top:${YJ.toFixed(1)}px;transform:translateX(-50%);font-family:Anton,Inter,sans-serif;font-size:${FSJ}px;line-height:${FSJ}px;font-weight:400;letter-spacing:.02em;white-space:pre;${extra}">JUMPED</div>`;
      jg = E.el(`<div class="abs" data-asset="jumped-type" style="left:0;top:0;width:1080px;height:2000px;transform-origin:478px ${JCY}px;opacity:0"></div>`);
      jT = E.el(jt(`color:transparent;-webkit-text-stroke:5px rgb(${G});-webkit-background-clip:text;background-clip:text`)); jg.append(jT);
      figEl = E.el(`<div class="abs" data-asset="gain-figure" style="left:478px;top:${YF.toFixed(1)}px;font-family:Anton,Inter,sans-serif;font-size:${FSJ}px;line-height:${FSJ}px;font-weight:400;letter-spacing:.02em;white-space:pre;color:rgb(${G});opacity:0;transform-origin:50% ${FCY - YF}px">${E.esc(fig)}</div>`);
      tagEl = E.el(`<div class="abs" data-asset="monday-tag" style="left:${FIGR.toFixed(1)}px;top:${FCY + 112}px;height:44px;padding:0 16px;border-radius:10px;display:flex;align-items:center;background:rgba(${G},.14);box-shadow:inset 0 0 0 1px rgba(${G},.8);font-size:26px;font-weight:600;letter-spacing:.12em;color:#fff;white-space:nowrap;opacity:0">MONDAY CLOSE</div>`);
      chev = E.el(`<div class="abs" style="left:0;top:${FCY + 124}px;width:0;height:0;border-left:13px solid transparent;border-right:13px solid transparent;border-bottom:21px solid rgb(${G});filter:drop-shadow(0 0 8px rgba(${G},.8));opacity:0"></div>`);
      trailC = E.el(`<canvas class="abs" width="1080" height="2400" style="left:0;top:0;width:1080px;height:2400px"></canvas>`); tr = trailC.getContext('2d');
      dot = E.el(`<div class="abs" data-asset="signal-pulse" style="width:110px;height:110px;margin:-55px 0 0 -55px;border-radius:50%;background:radial-gradient(circle,#fff 0 6px,rgba(${MINT},1) 8px,rgba(${G},.85) 11px,rgba(${G},.32) 20px,rgba(${G},0) 55px);opacity:0"></div>`);
      wd.append(wc, pkg, jg, figEl, tagEl, chev, trailC, dot);
      root.append(wd); cam.append(root);
    },
    render(t) {
      const S = E.amdS(t);
      css(wd, { transform: `translateY(${(-S).toFixed(2)}px)` });
      root.style.display = t < N + .34 ? 'block' : 'none';
      const sc = pkS(t), [sx, sy] = shake(t);
      css(pkg, { transform: `translate(${sx.toFixed(2)}px,${sy.toFixed(2)}px) scale(${sc.toFixed(4)})` });

      // ---- AMD: lithography exposure, top-down per letter; kick on the word; glow when the pulse returns on "percent"
      const kick = 1 + .03 * (t >= tA ? land(P(t, tA, tA + .06)) * (1 - ease(P(t, tA + .06, tA + .32))) : 0);
      const glow = t >= GLOW ? fade(P(t, GLOW, GLOW + .08)) * (1 - ease(P(t, GLOW + .12, GLOW + .5))) : 0;
      amdG.style.transform = `scale(${kick.toFixed(4)})`;
      let lead = null, hotMax = 0;
      const cols = [0, aw[0] + LSA / 2 + 4, aw[0] + LSA + aw[1] + LSA / 2 + 4, aw[0] + aw[1] + aw[2] + 2 * LSA + 12], bot = [];
      letters.forEach(({ edge }, i) => {
        const k = letterE(P(t, LT[i], LT[i] + LD)), hot = 1 - fade(P(t, LT[i] + LD, LT[i] + LD + .16));
        const yEdge = CAPA + k * CHA;
        bot.push(yEdge - YA + (k >= 1 ? 40 : 0));
        css(edge, { top: yEdge.toFixed(1) + 'px', opacity: (k > 0 && k < 1 ? 1 : 0) });
        if (k > 0 && k < 1) lead = Math.max(lead || 0, yEdge);
        if (k > 0) hotMax = Math.max(hotMax, hot);
      });
      const f1 = v => v.toFixed(1) + 'px';
      amdT.style.clipPath = `polygon(0 -20px,${f1(cols[3])} -20px,${f1(cols[3])} ${f1(bot[2])},${f1(cols[2])} ${f1(bot[2])},${f1(cols[2])} ${f1(bot[1])},${f1(cols[1])} ${f1(bot[1])},${f1(cols[1])} ${f1(bot[0])},0 ${f1(bot[0])})`;
      { const gr = Math.max(hotMax, glow);
        amdT.style.color = `rgb(${Math.round(lerp(255, 214, gr))},255,${Math.round(lerp(255, 232, gr))})`;
        amdT.style.textShadow = `0 0 ${Math.round(8 + 46 * gr)}px rgba(${G},${(.12 + .6 * gr).toFixed(3)})`; }
      css(bar, { top: (lead ?? CAPA + CHA).toFixed(1) + 'px', opacity: (lead !== null ? .9 : 0) * (1 - P(t, .16, .24)) });

      // ---- labels: YOUR stamp · NASDAQ letters (pulse leads) · 100 spins in · FUND slides in · all short out on the shock
      const knock = (el, kt, i = 0) => {
        const u = t - kt;
        if (u < 0) return 1;
        el.style.transform = (el.style.transform || '').replace(/ ?translate\([^)]*\)/, '') + ` translate(${((H(i * 3.1) - .5) * 16 * (1 - P(u, 0, .16))).toFixed(1)}px,${(-4 * P(u, 0, .16)).toFixed(1)}px)`;
        return u < F ? .25 : u < 2 * F ? .85 : 1 - exitE(P(u, 2 * F, .16));
      };
      { const k = land(P(t, tY, tY + .13)), b = 1 - blurE(P(t, tY, tY + .13));
        yourEl.style.transform = `scale(${lerp(1.35, 1, k).toFixed(4)})`;
        yourEl.style.filter = b > .01 ? `blur(${(10 * b).toFixed(1)}px)` : 'none';
        yourEl.style.opacity = (fade(P(t, tY, tY + .07)) * knock(yourEl, KN.your, 1)).toFixed(3); }
      { const colX = [0, ...nqX.slice(1).map((x, i) => x - nqX[0] - LSL / 2), nqX[5] + nqW[5] - nqX[0] + 10], pts = [];
        let live = 0, allIn = true;
        nqX.forEach((_, i) => {
          const t0 = tNQ + NQOFF[i], k = out8(P(t, t0, t0 + NQD)), u = t - KN.nq[i];
          const on = u < 0 ? 1 : u < F ? 0 : u < 2 * F ? 1 : 0;          // shorts out: off · on · gone (one frame each)
          const b = (-20 + (FSL + 40) * k) * on;
          if (k < 1) allIn = false; if (b > 0) live++;
          pts.push(`${colX[i].toFixed(1)}px ${b.toFixed(1)}px`, `${colX[i + 1].toFixed(1)}px ${b.toFixed(1)}px`);
        });
        nqT.style.clipPath = `polygon(0 -20px,${colX[6].toFixed(1)}px -20px,${pts.reverse().join(',')})`;
        nqT.style.opacity = live ? 1 : 0;
        nqT.style.color = allIn ? '#fff' : `rgb(${MINT})`; }
      { const t0 = tNQ + .335, k = land(P(t, t0, t0 + .13));
        h100.style.transform = `rotate(${lerp(0, 90, k).toFixed(2)}deg) scale(${lerp(1.4, 1, k).toFixed(4)})`;
        h100.style.opacity = ((t >= t0 ? fade(P(t, t0, t0 + .06)) : 0) * knock(h100, KN.h100, 2)).toFixed(3); }
      { const k = lineIn(P(t, tF, tF + .16));
        fundEl.style.transform = `translateX(${((1 - k) * 70).toFixed(1)}px)`;
        fundEl.style.opacity = ((t >= tF ? 1 : 0) * knock(fundEl, KN.fund, 3)).toFixed(3); }

      // ---- package canvas: stubs, edges (first pass), corners, pins, die frame
      pg.clearRect(0, 0, 1080, 1400);
      STUBS.forEach((pts, i) => {
        const k = expo(P(t, STT[i], STT[i] + .22)); if (k <= 0) return;
        const cool = ease(P(t, STT[i] + .22, STT[i] + .7));
        E.amdTrace(pg, pts, k, { a: lerp(.95, .28, cool), w: 3, rgb: cool > .5 ? G : MINT, glow: 10 * (1 - cool) });
      });
      const closeFl = t >= CLOSE ? 1 - P(t, CLOSE, CLOSE + .2) : 0;
      const gapA = name => name === 'top' ? P(t, KN.your + .06, KN.your + .22) : name === 'h100' ? P(t, KN.h100 + .06, KN.h100 + .22) : P(t, KN.fund + .06, KN.fund + .22);
      pg.lineCap = 'butt';
      for (let s = 0; s < PER; s += 4) {
        const a0 = arr(s); if (t < a0) continue;
        const gap = GAPS.find(g => s >= g[0] && s < g[1]); const ga = gap ? gapA(gap[2]) : 1; if (ga <= 0) continue;
        const cool = P(t, a0, a0 + .35), [x0, y0] = perXY(s), [x1, y1] = perXY(Math.min(PER, s + 4.5));
        const rr = Math.round(lerp(lerp(214, 243, cool), +G.split(',')[0], closeFl)), gg = Math.round(lerp(255, +G.split(',')[1], closeFl * .6)), bb = Math.round(lerp(lerp(232, 239, cool), +G.split(',')[2], closeFl));
        pg.strokeStyle = `rgba(${rr},${gg},${bb},${(ga * lerp(1, .86, cool) + .3 * closeFl).toFixed(3)})`; pg.lineWidth = 5 + 2 * closeFl;
        pg.beginPath(); pg.moveTo(x0, y0); pg.lineTo(x1, y1); pg.stroke();
      }
      [[0, PX0, PY0, 1, 1], [C1, PX1, PY0, -1, 1], [C2, PX1, PY1, -1, -1], [C3, PX0, PY1, 1, -1]].forEach(([s, x, y, dx, dy]) => {
        const a0 = arr(s); if (t < a0) return;
        const k = land(P(t, a0, a0 + .1)), L = 44 * lerp(1.5, 1, k);
        pg.strokeStyle = `rgba(255,255,255,${(.92).toFixed(2)})`; pg.lineWidth = 7; pg.lineCap = 'square';
        pg.beginPath(); pg.moveTo(x + dx * L, y); pg.lineTo(x, y); pg.lineTo(x, y + dy * L); pg.stroke();
      });
      const pins = [...[640, 700, 760, 820, 880, 940, 1000].map(y => y + DY).map(y => [C3 + (PY1 - y), PX0, y, -1, 0]), ...[676, 716, 750].map(x => [x - PX0, x, PY0, 0, -1]),
        ...[640, 700, 920, 980].map(y => y + DY).map(y => [C1 + (y - PY0), PX1, y, 1, 0]), ...[140, 195, 250, 305, 360, 415, 470, 525, 560].map(x => [C2 + (PX1 - x), x, PY1, 0, 1])];
      pins.forEach(([s, x, y, dx, dy], i) => {
        const a0 = arr(s) + .02; if (t < a0) return;
        const k = land(P(t, a0, a0 + .08)), L = 18 * k, led = t > CLOSE ? .45 + .4 * Math.pow(Math.max(0, Math.sin(t * 5.3 + i * 1.7)), 6) : .7;
        pg.fillStyle = `rgba(${t > CLOSE && led > .6 ? G : '230,236,250'},${led.toFixed(3)})`;
        if (dx) pg.fillRect(dx < 0 ? x - L - 4 : x + 4, y - 3, L, 6); else pg.fillRect(x - 3, dy < 0 ? y - L - 4 : y + 4, 6, L);
      });
      if (t >= CLOSE + .03) {
        const k = land(P(t, CLOSE + .03, CLOSE + .2)), e = lerp(1.03, 1, k);
        pg.save(); pg.translate(PCX, PCY); pg.scale(e, e); pg.translate(-PCX, -PCY);
        pg.strokeStyle = `rgba(255,255,255,${(.26 * k).toFixed(3)})`; pg.lineWidth = 2; pg.strokeRect(PCX - 292, 668 + DY, 584, 304);
        pg.fillStyle = `rgba(${G},${(.9 * k).toFixed(3)})`; pg.beginPath(); pg.arc(PCX - 272, 688 + DY, 6, 0, 6.2832); pg.fill();   // pin-1 mark
        pg.restore();
      }

      // ---- JUMPED: power-surge stamp
      if (t >= J0 - .001) {
        const k = land(P(t, J0, J0 + .1)), b = 1 - blurE(P(t, J0, J0 + .1)), f = out8(P(t, J0 + .03, J0 + .17));
        const push = 1 + .025 * ease(P(t, J0 + .1, W0));
        css(jg, { opacity: 1, transform: `scale(${(lerp(1.42, 1, k) * push).toFixed(4)})`, filter: b > .01 ? `blur(${(8 * b).toFixed(1)}px)` : 'none' });
        const lvl = lerp(7.6, 98, f), cool = soft(P(t, FIG, FIG + .25)), flash = t >= J0 + .17 ? 1 - P(t, J0 + .17, J0 + .4) : 0;
        const fc = `rgb(${Math.round(lerp(gr0, 243, cool))},${Math.round(lerp(gg0, 243, cool))},${Math.round(lerp(gb0, 239, cool))})`;
        // the fill rises with a white-hot edge; afterwards a faint current band loops up the letters until the figure lands
        let bg;
        if (f < 1) bg = `linear-gradient(to top,${fc} 0%,${fc} ${lvl.toFixed(2)}%,#fff ${lvl.toFixed(2)}%,#fff ${(lvl + 4).toFixed(2)}%,rgba(0,0,0,0) ${(lvl + 4).toFixed(2)}%)`;
        else if (t > J0 + .3 && t < FIG) { const b0 = lerp(4, 102, ((t - J0 - .3) / .45) % 1); bg = `linear-gradient(to top,${fc} 0%,${fc} ${b0.toFixed(2)}%,rgba(214,255,232,.95) ${b0.toFixed(2)}%,rgba(214,255,232,.95) ${(b0 + 4).toFixed(2)}%,${fc} ${(b0 + 4).toFixed(2)}%,${fc} 100%)` }
        else bg = `linear-gradient(${fc},${fc})`;
        jT.style.backgroundImage = bg;
        jT.style.textShadow = `0 0 ${Math.round(24 + 50 * flash)}px rgba(${G},${(f * (.35 + .45 * flash - .2 * cool)).toFixed(3)})`;
      } else jg.style.opacity = 0;

      // ---- +13.3%: lands whole by rack focus
      if (t >= FIG - .001) {
        const k = land(P(t, FIG, FIG + .13)), b = 1 - blurE(P(t, FIG, FIG + .13)), push = 1 + .03 * ease(P(t, FIG + .13, W0));
        const pulse = .5 + .5 * Math.sin((t - FIG) * 7.5), burst = 1 - P(t, FIG, FIG + .45);
        css(figEl, { opacity: 1, transform: `translateX(-50%) scale(${(lerp(1.10, 1, k) * push).toFixed(4)})`, filter: b > .01 ? `blur(${(18 * b).toFixed(1)}px)` : 'none',
          color: t < FIG + F - .002 ? `rgb(${MINT})` : `rgb(${G})`,
          textShadow: `0 0 ${Math.round(30 + 40 * burst + 10 * pulse)}px rgba(${G},${(.5 + .3 * burst + .08 * pulse).toFixed(3)})` });
      } else figEl.style.opacity = 0;
      { const k = land(P(t, TAG, TAG + .22));
        css(tagEl, { opacity: fade(P(t, TAG, TAG + .11)), transform: `translateX(-100%) translateX(${((1 - k) * 22).toFixed(1)}px)` }); }
      { const k = land(P(t, CHEV, CHEV + .2)), tw = tagEl.offsetWidth || 230;
        css(chev, { left: (FIGR - tw - 40).toFixed(1) + 'px', opacity: fade(P(t, CHEV, CHEV + .1)), transform: `translateY(${((1 - k) * -12).toFixed(1)}px)` }); }

      // ---- world canvas: routes lit by the pulse, shock rings, charge rings
      wg.clearRect(0, 0, 1080, 2400);
      const route = (pts, a, b, e, mapPk) => {
        if (t < a) return;
        const k = e(P(t, a, b)), cool = ease(P(t, b, b + .5));
        const q = mapPk ? pts.map(([x, y]) => pk(t, x, y)) : pts;
        E.amdTrace(wg, q, k, { a: lerp(.95, .3, cool), w: 3, rgb: cool > .5 ? G : MINT, glow: 12 * (1 - cool) });
      };
      route(R1, SPAWN, ATL, dash, true); route(R2, r2a, r2b, travel); route(R3, r3a, r3b, dash); route(R4, r4a, r4b, dash); route(R5, r5a, r5b, travel);
      const ring = (t0, cx, cy, R, dur, a) => { const u = P(t, t0, t0 + dur); if (u <= 0 || u >= 1) return; const r = R * out8(u);
        wg.strokeStyle = `rgba(${G},${(a * (1 - u)).toFixed(3)})`; wg.lineWidth = 3 + 6 * (1 - u); wg.beginPath(); wg.ellipse(cx, cy, r, r * .82, 0, 0, 6.2832); wg.stroke() };
      ring(J0, 478, JCY, 1150, .5, .7); ring(J0 + .05, 478, JCY, 760, .42, .35); ring(FIG, 478, FCY, 620, .4, .45); ring(GLOW, PCX, PCY, 520, .36, .4);
      if (t >= CH0 && t < W0) for (let i = 0; i < 2; i++) { const u = ((t - CH0) / .1 + i * .5) % 1; wg.strokeStyle = `rgba(${G},${(.7 * u).toFixed(3)})`; wg.lineWidth = 3; wg.beginPath(); wg.arc(478, 1720, 90 * (1 - u) + 12, 0, 6.2832); wg.stroke() }

      // ---- the pulse + its trail
      const pp = pulseAt(t);
      tr.clearRect(0, 0, 1080, 2400);
      if (pp) {
        let prev = null;
        for (let s = Math.max(SPAWN, t - .1); s <= t + 1e-6; s += 1 / 150) {
          const q = pulseAt(s); if (!q) { prev = null; continue }
          const u = 1 - (t - s) / .1;
          if (prev && Math.hypot(q[0] - prev[0], q[1] - prev[1]) < 400) { tr.strokeStyle = `rgba(${G},${(.85 * u).toFixed(3)})`; tr.lineWidth = 2 + 7 * u; tr.lineCap = 'round'; tr.beginPath(); tr.moveTo(prev[0], prev[1]); tr.lineTo(q[0], q[1]); tr.stroke() }
          prev = q;
        }
        const charge = t >= CH0 && t < W0 ? 1 + .5 * P(t, CH0, W0) : 1, born = lerp(1.8, 1, land(P(t, SPAWN, SPAWN + .15)));
        css(dot, { opacity: 1, left: pp[0].toFixed(1) + 'px', top: pp[1].toFixed(1) + 'px', transform: `scale(${(born * charge * (1 + .1 * Math.sin(t * 9))).toFixed(3)})` });
      } else dot.style.opacity = 0;
    },
  };
});
