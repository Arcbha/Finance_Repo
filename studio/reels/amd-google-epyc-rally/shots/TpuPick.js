// @shot {"props": [], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd"]}
// TpuPick — rows 3–4, the second frames (T45/T46): still kinetic type on the same circuit board, now becoming the story's
// world (Google's AI chip → AMD's slot beside it). The hook's trace-whip lands here; the signal pulse stays the leader/host.
//   whip     the board whips 1500 px (board.js); a 1-frame discharge flash at its peak; GOOGLE rides in with the world and
//            settles in 3 frames (1.07→1, E.bez(.2,0,0,1)); "Google": the pulse draws a lit trace under it
//   "makes"  the pulse runs down to an empty board slot and draws Google's AI chip round it (outline, corners, pins as it
//            passes); a 6×6 compute array fades in on the die
//   "own"…   OWN · AI · CHIPS drop into a line mask on their words (E.bez(.25,.8,.25,1), 0.2 s), the pulse riding under them;
//            on "chips" it dives into the die and the array lights in a diagonal wave
//   "but"    the pulse streaks across the line as a green strike (0.12 s whip curve) and BUT stamps over it (1.5→1, 0.1 s)
//   "still"  GOOGLE folds into the chip's tag (heavy, 0.32 s) — GOOGLE CLOUD TPU 8tx opens under the chip; the struck line
//            leaves (ease-in, uneven offsets); BUT moves up to line one; the chip slides left, a socket appears beside it
//   "picked" PICKED lands under BUT; the pulse runs a pick line down to the socket
//   "AMD"    the AMD package from the hook drops into the socket (the same asset, now the logo on its lid); the bus between
//            the two chips lights. Hold: pins blink, array shimmers, the pulse waits on the bus — row 5 labels this chip CPU.
'use strict';
E.shot('TpuPick', ctx => {
  const { at, cam } = ctx, { P, lerp, css } = E, B = E.bez;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const land = B(.08, .55, .2, 1), heavy = B(.65, 0, .3, 1), whipE = B(.8, 0, .2, 1), soft = B(.2, 0, 0, 1), fade = B(.4, 0, .2, 1),
    blurE = B(.5, 1, .89, 1), exitE = B(.5, 0, .8, .4), ease = B(.25, .1, .25, 1), travel = B(.35, 0, .25, 1), lineIn = B(.25, .8, .25, 1),
    dash = B(.45, 0, .2, 1), out8 = B(.2, .8, .3, 1);
  const F = 1 / 30, fr = x => Math.ceil(x * 30 - 1e-6) / 30, frameOf = (t, f0) => t >= f0 - .001 && t < f0 + .02;
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const G = E.T.gainRGB, MINT = '214,255,232', [gr, gg, gb] = G.split(',').map(Number);

  const tG = at.google, tMK = at.makes, tOWN = at.own, tAI = at.ai, tCH = at.chips, tBUT = at.but, tST = at.still, tPK = at.picked, tAMD = at.amd;
  const WL = T + .32, FL = fr(T + .16);
  const GC0 = tST - .10, GC1 = tST + .22, BUTM0 = tST + .12, BUTM1 = tST + .50, CHM0 = tST, CHM1 = tST + .40, TAG0 = tST + .20;
  const SOCK = tPK - .04, DROP = tAMD, DROPL = tAMD + .2;
  const OUT = { own: tST - .05, ai: tST - .02, chips: tST + .02, strike: tST - .04 };

  // ---- layout (screen px after the whip)
  const FSG = 280, GCY = 600, YG = GCY - .859 * FSG / 2 - .0642 * FSG;
  const FSL = 96, LCY = 835, YL = LCY - .859 * FSL / 2 - .0642 * FSL;
  const wW = [166.7, 70.3, 212.5], wX = []; wW.reduce((x, w, i) => (wX[i] = x, x + w + 30), 478 - (wW[0] + wW[1] + wW[2] + 60) / 2);
  const FSJ = 210, BUTY0 = 835, BUTY1 = 480, PKCY = 700, YJ = c => c - .859 * FSJ / 2 - .0642 * FSJ;
  const CY = 1170, CS = 380, CX0 = 478, CX1 = 268, SKX = 702, SKS = 340, AS = 320;
  const chipX = t => lerp(CX0, CX1, heavy(P(t, CHM0, CHM1)));
  const TAGX = 84, TAGY = 1392, TAGWC = TAGX + 16 + 62, TAGHC = TAGY + 22;   // where GOOGLE folds to (the tag's first word)

  // chip perimeter (local, from the top-right corner clockwise)
  const h = CS / 2, CPER = 4 * CS;
  const cPer = s => { s = ((s % CPER) + CPER) % CPER; if (s < CS) return [h, -h + s]; if (s < 2 * CS) return [h - (s - CS), h]; if (s < 3 * CS) return [-h, h - (s - 2 * CS)]; return [-h + (s - 3 * CS), -h] };
  const CO0 = tMK + .04, CO1 = tMK + .44;
  const inv = (e, y) => { let a = 0, b = 1; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; e(m) < y ? a = m : b = m } return (a + b) / 2 };
  const cArr = s => CO0 + (CO1 - CO0) * inv(travel, s / CPER);

  // routes (screen)
  const R0 = [[478, 1750], [478, 1460], [438, 1420], [126, 1420], [86, 1380], [86, 748]];
  const RU = [[86, 748], [870, 748]];
  const RV = [[870, 748], [870, 940], [830, 980], [CX0 + h, CY - h]];
  const RX1 = [[CX0 + h, CY - h], [CX0 + h, 940], [CX0 + h - 40, 900], [205, 900]];
  const RIDE = [[tOWN, 205], [tOWN + .1, wX[0] + wW[0] + 14], [tAI, wX[0] + wW[0] + 14], [tAI + .08, wX[1] + wW[1] + 14], [tCH, wX[1] + wW[1] + 14], [tCH + .1, wX[2] + wW[2] + 14]];
  const RX2 = [[wX[2] + wW[2] + 14, 900], [778, 931], [778, CY], [CX0 + h, CY]];
  const ST0 = tBUT - .14, ST1 = tBUT - .02, SX0 = 200, SX1 = 760;
  const RZ = [[760, 760], [860, 760], [860, 955], [820, 995], [SKX, 995]];
  const r0a = FL, r0b = tG - .04, ua = tG - .04, ub = tG + .30, va = tMK - .12, vb = CO0, x1a = CO1 + .03, x1b = tOWN - .03, x2a = tCH + .12, x2b = tCH + .30, za = tPK + .08, zb = tAMD - .04;
  const rideX = t => { if (t <= RIDE[0][0]) return RIDE[0][1]; for (let i = 1; i < RIDE.length; i++) if (t < RIDE[i][0]) return lerp(RIDE[i - 1][1], RIDE[i][1], dash(P(t, RIDE[i - 1][0], RIDE[i][0]))); return RIDE[RIDE.length - 1][1] };
  const BUS = [CY - 90, CY - 30, CY + 30, CY + 90];

  const pulseAt = t => {
    if (t < r0a) return null;
    if (t < r0b) return E.amdAlong(R0, dash(P(t, r0a, r0b)));
    if (t < ub) return E.amdAlong(RU, dash(P(t, ua, ub)));
    if (t < va) return [870 + 2 * Math.sin(t * 6), 748 + 3 * Math.sin(t * 4.3)];
    if (t < vb) return E.amdAlong(RV, travel(P(t, va, vb)));
    if (t < CO1) { const s = CPER * travel(P(t, CO0, CO1)), [x, y] = cPer(s); return [CX0 + x, CY + y] }
    if (t < x1a) return [CX0 + h, CY - h];
    if (t < x1b) return E.amdAlong(RX1, dash(P(t, x1a, x1b)));
    if (t < x2a) return [rideX(t), 900];
    if (t < x2b) return E.amdAlong(RX2, dash(P(t, x2a, x2b)));
    if (t < ST0) return null;
    if (t < tST) return [lerp(SX0, SX1, whipE(P(t, ST0, ST1))), LCY];
    if (t < za) return null;
    if (t < zb) return E.amdAlong(RZ, travel(P(t, za, zb)));
    if (t < DROPL + .12) return null;
    const bx = (chipX(t) + h + SKX - AS / 2) / 2;
    return [bx + 3 * Math.sin(t * 4.1), CY + 4 * Math.sin(t * 5.3)];
  };

  let root, wd, wc, wg, flash, gEl, words = [], strike, butEl, pkEl, chip, cc, cg, sock, sg, pkg, pkC, pkCtx, logo, tagEl, dot, trC, tr;

  return {
    win: [T, N + .45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],
    fast: [[T + .04, T + .30], [ST0, ST1]],
    events: [T, FL, WL, tG, ub, va, CO0, CO0 + .2, CO1, x1a, tOWN, tAI, tCH, x2b, tCH + .45, ST0, tBUT, GC0, OUT.own, BUTM0, TAG0, SOCK, tPK, za, DROP, DROPL, DROPL + .2, N - .35],
    build() {
      document.fonts.load(`400 ${FSG}px Anton`);
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden"></div>`);
      wd = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 900px"></div>`);
      wc = E.el(`<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`); wg = wc.getContext('2d');
      const anton = (fs, extra) => `font-family:Anton,Inter,sans-serif;font-size:${fs}px;line-height:${fs}px;font-weight:400;white-space:pre;${extra}`;
      gEl = E.el(`<div class="abs" data-asset="google-type" style="left:478px;top:${YG.toFixed(1)}px;${anton(FSG, 'letter-spacing:.01em;color:#fff')};transform-origin:50% ${(GCY - YG).toFixed(1)}px">GOOGLE</div>`);
      const line = E.el(`<div class="abs" data-asset="own-ai-chips" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      ['OWN', 'AI', 'CHIPS'].forEach((wd_, i) => {
        const m = E.el(`<div class="abs" style="left:${(wX[i] - 4).toFixed(1)}px;top:${(YL - 6).toFixed(1)}px;width:${(wW[i] + 12).toFixed(1)}px;height:${FSL + 12}px;overflow:hidden"><div class="abs" style="left:4px;top:6px;${anton(FSL, 'letter-spacing:.02em;color:#fff')}">${wd_}</div></div>`);
        line.append(m); words.push({ m, g: m.firstElementChild });
      });
      strike = E.el(`<div class="abs" data-asset="strike-bar" style="left:${SX0}px;top:${LCY - 6}px;width:0;height:12px;border-radius:6px;background:linear-gradient(90deg,rgba(${G},.85),rgb(${MINT}));box-shadow:0 0 18px rgba(${G},.8)"></div>`);
      butEl = E.el(`<div class="abs" data-asset="but-type" style="left:478px;top:0;${anton(FSJ, 'letter-spacing:.02em;color:#fff;text-shadow:0 0 30px rgba(0,0,0,.9),0 0 60px rgba(0,0,0,.6)')};transform-origin:50% ${(.0642 + .43) * FSJ}px;opacity:0">BUT</div>`);
      pkEl = E.el(`<div class="abs" data-asset="picked-type" style="left:478px;top:${YJ(PKCY).toFixed(1)}px;${anton(FSJ, 'letter-spacing:.02em;color:#fff')};opacity:0">PICKED</div>`);
      // Google's AI chip: outline, pins, compute array (canvas, local coords centred)
      chip = E.el(`<div class="abs" data-asset="tpu-chip" style="left:0;top:${CY - 240}px;width:480px;height:480px;margin-left:-240px"></div>`);
      cc = E.el(`<canvas width="480" height="480" style="position:absolute;left:0;top:0;width:480px;height:480px"></canvas>`); cg = cc.getContext('2d'); chip.append(cc);
      sock = E.el(`<div class="abs" data-asset="cpu-socket" style="left:${SKX - 200}px;top:${CY - 200}px;width:400px;height:400px;opacity:0"><canvas width="400" height="400" style="position:absolute;left:0;top:0;width:400px;height:400px"></canvas></div>`);
      sg = sock.firstElementChild.getContext('2d');
      pkg = E.el(`<div class="abs" data-asset="amd-package" style="left:${SKX - 200}px;top:${CY - 200}px;width:400px;height:400px;opacity:0;transform-origin:200px 200px"></div>`);
      pkC = E.el(`<canvas width="400" height="400" style="position:absolute;left:0;top:0;width:400px;height:400px"></canvas>`); pkCtx = pkC.getContext('2d');
      logo = E.el(`<img src="${E.asset('assets/logo-amd.png')}" style="position:absolute;left:${200 - 118}px;top:${200 - 28}px;width:236px;height:auto;filter:brightness(0) invert(1) drop-shadow(0 0 10px rgba(${G},.0))">`);
      pkg.append(pkC, logo);
      tagEl = E.el(`<div class="abs" data-asset="tpu-tag" style="left:${TAGX}px;top:${TAGY}px;height:44px;padding:0 16px;border-radius:10px;display:flex;align-items:center;background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1px rgba(255,255,255,.3);font-size:26px;font-weight:600;letter-spacing:.12em;color:#fff;white-space:nowrap;opacity:0">GOOGLE CLOUD TPU 8tx</div>`);
      trC = E.el(`<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`); tr = trC.getContext('2d');
      dot = E.el(`<div class="abs" data-asset="signal-pulse" style="width:110px;height:110px;margin:-55px 0 0 -55px;border-radius:50%;background:radial-gradient(circle,#fff 0 6px,rgba(${MINT},1) 8px,rgba(${G},.85) 11px,rgba(${G},.32) 20px,rgba(${G},0) 55px);opacity:0"></div>`);
      flash = E.el(`<div class="abs" data-asset="discharge-flash" style="left:0;top:0;width:1080px;height:1920px;background:rgb(${MINT});display:none"></div>`);
      wd.append(wc, sock, chip, pkg, gEl, line, strike, butEl, pkEl, tagEl, trC, dot);
      root.append(wd, flash); cam.append(root);
    },
    render(t) {
      const g0 = E.amdGeo(), S = E.amdS(t), push = 1 + .015 * ease(P(t, DROPL, N + .4));
      css(wd, { transform: `translateY(${(g0.off - S).toFixed(2)}px) scale(${push.toFixed(4)})` });
      E.show(flash, frameOf(t, FL)); flash.style.opacity = .85;

      // ---- GOOGLE: rides in with the whip, 3-frame settle, bloom on the word, folds into the tag on "still"
      { const st = lerp(1.04, 1, soft(P(t, WL, WL + .13))), bl = t >= tG ? 1 - ease(P(t, tG, tG + .35)) : 0;
        const c = heavy(P(t, GC0, GC1)), s = lerp(1, .093, c), dx = (TAGWC - 478) * c, dy = (TAGHC - GCY) * c;
        css(gEl, { transform: `translate(${dx.toFixed(1)}px,${dy.toFixed(1)}px) translateX(-50%) scale(${(st * s).toFixed(4)})`, opacity: (1 - P(t, GC0 + .14, GC1 + .06)).toFixed(3),
          textShadow: `0 0 ${Math.round(20 + 50 * bl)}px rgba(255,255,255,${(.12 + .35 * bl).toFixed(3)})` }); }

      // ---- OWN AI CHIPS: line-mask drops on the words, dim under BUT, leave on "still"
      [tOWN, tAI, tCH].forEach((t0, i) => {
        const { m, g } = words[i], k = lineIn(P(t, t0, t0 + .2)), o = [OUT.own, OUT.ai, OUT.chips][i], x = exitE(P(t, o, o + .13));
        g.style.transform = `translateY(${((1 - k) * -(FSL + 12) - 22 * x).toFixed(1)}px)`;
        g.style.color = t < t0 + .2 ? `rgb(${MINT})` : '#fff';
        m.style.opacity = ((t >= t0 ? 1 : 0) * lerp(1, .38, fade(P(t, tBUT + .03, tBUT + .15))) * (1 - x)).toFixed(3);
      });
      { const k = whipE(P(t, ST0, ST1)), x = exitE(P(t, OUT.strike, OUT.strike + .12));
        css(strike, { width: ((SX1 - SX0) * k).toFixed(1) + 'px', opacity: (t >= ST0 ? 1 - x : 0).toFixed(3) }); }
      // ---- BUT: stamp over the struck line, then up to line one
      { const k = land(P(t, tBUT + .03, tBUT + .13)), b = 1 - blurE(P(t, tBUT + .03, tBUT + .13)), m = heavy(P(t, BUTM0, BUTM1));
        const cy = lerp(BUTY0, BUTY1, m), rot = lerp(-4, 0, m);
        css(butEl, { top: YJ(cy).toFixed(1) + 'px', opacity: t >= tBUT + .03 ? 1 : 0, transform: `translateX(-50%) rotate(${rot.toFixed(2)}deg) scale(${lerp(1.5, 1, k).toFixed(4)})`, filter: b > .01 ? `blur(${(8 * b).toFixed(1)}px)` : 'none' }); }
      // ---- PICKED
      { const k = land(P(t, tPK, tPK + .14)), b = 1 - blurE(P(t, tPK, tPK + .14));
        css(pkEl, { opacity: fade(P(t, tPK, tPK + .07)).toFixed(3), transform: `translateX(-50%) translateX(${((1 - k) * -80).toFixed(1)}px)`, filter: b > .01 ? `blur(${(10 * b).toFixed(1)}px)` : 'none' }); }
      // ---- tag (GOOGLE folds into it)
      { const k = land(P(t, TAG0, TAG0 + .22));
        css(tagEl, { opacity: (t >= TAG0 ? 1 : 0), clipPath: `inset(0 ${((1 - k) * 100).toFixed(1)}% 0 0 round 10px)` }); }

      // ---- the chip
      const cx = chipX(t);
      chip.style.left = cx.toFixed(1) + 'px';
      cg.clearRect(0, 0, 480, 480);
      cg.save(); cg.translate(240, 240);
      if (t >= CO0) {
        const reach = CPER * travel(P(t, CO0, CO1)), cool = ease(P(t, CO1, CO1 + .4));
        cg.strokeStyle = `rgba(${Math.round(lerp(214, 243, cool))},${Math.round(lerp(255, 243, cool))},${Math.round(lerp(232, 239, cool))},${lerp(1, .7, cool).toFixed(3)})`;
        cg.lineWidth = 4; cg.lineJoin = 'miter'; cg.beginPath();
        for (let s = 0; s <= reach; s += 8) { const [x, y] = cPer(s); s ? cg.lineTo(x, y) : cg.moveTo(x, y) }
        { const [x, y] = cPer(reach); cg.lineTo(x, y) }
        cg.stroke();
        // corner brackets as the pulse turns each corner
        [[0, 1, -1], [CS, 1, 1], [2 * CS, -1, 1], [3 * CS, -1, -1]].forEach(([s, sx, sy], i) => {
          const a0 = cArr(s); if (t < a0) return;
          const k = land(P(t, a0, a0 + .1)), L = 34 * lerp(1.5, 1, k);
          cg.strokeStyle = 'rgba(255,255,255,.92)'; cg.lineWidth = 7; cg.lineCap = 'square';
          cg.beginPath(); cg.moveTo(sx * h - sx * L, sy * h); cg.lineTo(sx * h, sy * h); cg.lineTo(sx * h, sy * h - sy * L); cg.stroke();
        });
        // pins: 6 per side, appear as the outline passes them
        for (let side = 0; side < 4; side++) for (let j = 0; j < 6; j++) {
          const s = side * CS + 40 + j * (CS - 80) / 5; if (s > reach) continue;
          const [x, y] = cPer(s), led = t > tAMD ? .4 + .45 * Math.pow(Math.max(0, Math.sin(t * 4.7 + (side * 6 + j) * 1.3)), 6) : .62;
          cg.fillStyle = `rgba(${led > .6 && t > tAMD ? G : '230,236,250'},${led.toFixed(3)})`;
          if (side === 0) cg.fillRect(h + 4, y - 3, 16, 6); else if (side === 1) cg.fillRect(x - 3, h + 4, 6, 16); else if (side === 2) cg.fillRect(-h - 20, y - 3, 16, 6); else cg.fillRect(x - 3, -h - 20, 6, 16);
        }
      }
      // compute array 6×6: fades in, lights in a diagonal wave on "chips" (from where the pulse dives in), shimmers after
      if (t >= CO1 - .05) {
        const cs = 42, gap = 8, n = 6, w0 = -(n * cs + (n - 1) * gap) / 2;
        for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) {
          const d = (n - 1 - c) + r, base = .1 * fade(P(t, CO1 - .05 + d * .02, CO1 + .15 + d * .02));
          const w1 = x2b + d * .035, wave = t >= w1 ? (1 - ease(P(t, w1 + .05, w1 + .5))) : 0, w2 = x2b + .45 + d * .03, wave2 = t >= w2 ? .5 * (1 - ease(P(t, w2 + .04, w2 + .4))) : 0;
          const lit = Math.max(wave, wave2) * (t >= w1 ? 1 : 0), tw = t > x2b + .9 ? .18 * Math.pow(Math.max(0, Math.sin(t * 3.1 + H(r * 7 + c) * 9)), 8) : 0;
          const a = base + .15 * (t > x2b ? 1 : 0) * fade(P(t, x2b, x2b + .3)) + .7 * lit + tw;
          cg.fillStyle = lit > .3 ? `rgba(${Math.round(lerp(gr, 214, lit - .3))},${Math.round(lerp(gg, 255, lit - .3))},${Math.round(lerp(gb, 232, lit - .3))},${a.toFixed(3)})` : `rgba(${t > x2b ? G : '200,210,240'},${a.toFixed(3)})`;
          cg.fillRect(w0 + c * (cs + gap), w0 + r * (cs + gap), cs, cs);
        }
      }
      cg.restore();

      // ---- socket (dashed slot) and the AMD package dropping in
      { const k = land(P(t, SOCK, SOCK + .2)), cover = P(t, DROPL - .05, DROPL + .1);
        css(sock, { opacity: (fade(P(t, SOCK, SOCK + .1)) * (1 - .7 * cover)).toFixed(3), transform: `scale(${lerp(.94, 1, k).toFixed(4)})` });
        sg.clearRect(0, 0, 400, 400);
        if (t >= SOCK) {
          sg.save(); sg.translate(200, 200); sg.setLineDash([14, 10]); sg.lineDashOffset = -t * 40;   // ambient: marching dashes
          sg.strokeStyle = 'rgba(220,228,250,.45)'; sg.lineWidth = 3; sg.strokeRect(-SKS / 2, -SKS / 2, SKS, SKS); sg.restore();
        } }
      { const k = land(P(t, DROP, DROPL)), on = t >= DROP, hit = t >= DROPL ? 1 - P(t, DROPL, DROPL + .3) : 0;
        css(pkg, { opacity: on ? fade(P(t, DROP, DROP + .08)).toFixed(3) : 0, transform: `translateY(${((1 - k) * -150).toFixed(1)}px) scale(${lerp(1.08, 1, k).toFixed(4)})` });
        logo.style.filter = `brightness(0) invert(1) drop-shadow(0 0 ${Math.round(6 + 16 * hit)}px rgba(${G},${(.25 + .6 * hit).toFixed(3)}))`;
        pkCtx.clearRect(0, 0, 400, 400);
        if (on) {
          const a2 = AS / 2; pkCtx.save(); pkCtx.translate(200, 200);
          pkCtx.fillStyle = 'rgba(14,16,24,.92)'; pkCtx.fillRect(-a2, -a2, AS, AS);
          pkCtx.strokeStyle = hit > .05 ? `rgba(${Math.round(lerp(243, gr, hit))},${Math.round(lerp(243, gg, hit))},${Math.round(lerp(239, gb, hit))},.95)` : 'rgba(243,243,239,.85)';
          pkCtx.lineWidth = 4 + 3 * hit; pkCtx.strokeRect(-a2, -a2, AS, AS);
          for (let side = 0; side < 4; side++) for (let j = 0; j < 5; j++) {
            const o = -a2 + 40 + j * (AS - 80) / 4, led = t > DROPL ? .4 + .45 * Math.pow(Math.max(0, Math.sin(t * 5.9 + (side * 5 + j) * 1.9)), 6) : .62;
            pkCtx.fillStyle = `rgba(${led > .6 ? G : '230,236,250'},${led.toFixed(3)})`;
            if (side === 0) pkCtx.fillRect(o - 3, -a2 - 20, 6, 16); else if (side === 1) pkCtx.fillRect(a2 + 4, o - 3, 16, 6); else if (side === 2) pkCtx.fillRect(o - 3, a2 + 4, 6, 16); else pkCtx.fillRect(-a2 - 20, o - 3, 16, 6);
          }
          pkCtx.fillStyle = `rgba(${G},.95)`; pkCtx.beginPath(); pkCtx.arc(-a2 + 20, -a2 + 20, 6, 0, 6.2832); pkCtx.fill();   // pin-1, like the hook's package
          pkCtx.restore();
        } }

      // ---- world canvas: lit routes, the bus, rings
      wg.clearRect(0, 0, 1080, 1920);
      const route = (pts, a, b, e) => { if (t < a) return; const k = e(P(t, a, b)), cool = ease(P(t, b, b + .5));
        E.amdTrace(wg, pts, k, { a: lerp(.95, .28, cool), w: 3, rgb: cool > .5 ? G : MINT, glow: 12 * (1 - cool) }) };
      route(R0, r0a, r0b, dash); route(RU, ua, ub, dash); route(RV, va, vb, travel);
      if (t >= x1a) { const cut = Math.max(0, exitE(P(t, OUT.own, OUT.own + .2)));
        if (cut < 1) { wg.globalAlpha = 1 - cut; route(RX1, x1a, x1b, dash); if (t >= tOWN) { const cool = ease(P(t, tCH + .1, tCH + .6)); E.amdTrace(wg, [[205, 900], [rideX(t), 900]], 1, { a: lerp(.95, .3, cool), w: 3, rgb: cool > .5 ? G : MINT, glow: 10 * (1 - cool) }) } route(RX2, x2a, x2b, dash); wg.globalAlpha = 1 } }
      route(RZ, za, zb, travel);
      if (t >= DROPL) BUS.forEach((y, i) => {
        const x0 = cx + h + 20, x1 = SKX - AS / 2 - 20, k = land(P(t, DROPL + i * .05, DROPL + .18 + i * .05));
        E.amdTrace(wg, [[x0, y], [x1, y]], k, { a: .6, w: 3, rgb: G, glow: 6 });
        const u = ((t - DROPL) * 1.6 + i * .37) % 1;                    // a packet on each bus line (alive hold)
        if (k >= 1) { wg.fillStyle = `rgba(${MINT},.9)`; wg.beginPath(); wg.arc(lerp(x1, x0, u), y, 4, 0, 6.2832); wg.fill() }
      });
      const ring = (t0, x, y, R, dur, a) => { const u = P(t, t0, t0 + dur); if (u <= 0 || u >= 1) return; const r = R * out8(u);
        wg.strokeStyle = `rgba(${G},${(a * (1 - u)).toFixed(3)})`; wg.lineWidth = 3 + 5 * (1 - u); wg.beginPath(); wg.arc(x, y, r, 0, 6.2832); wg.stroke() };
      ring(DROPL, SKX, CY, 460, .4, .5); ring(x2b, CX0 + h, CY, 300, .35, .4);

      // ---- the pulse + trail
      const pp = pulseAt(t);
      tr.clearRect(0, 0, 1080, 1920);
      if (pp) {
        let prev = null;
        for (let s = t - .1; s <= t + 1e-6; s += 1 / 150) {
          const q = pulseAt(s); if (!q) { prev = null; continue }
          const u = 1 - (t - s) / .1;
          if (prev && Math.hypot(q[0] - prev[0], q[1] - prev[1]) < 300) { tr.strokeStyle = `rgba(${G},${(.85 * u).toFixed(3)})`; tr.lineWidth = 2 + 7 * u; tr.lineCap = 'round'; tr.beginPath(); tr.moveTo(prev[0], prev[1]); tr.lineTo(q[0], q[1]); tr.stroke() }
          prev = q;
        }
        css(dot, { opacity: 1, left: pp[0].toFixed(1) + 'px', top: pp[1].toFixed(1) + 'px', transform: `scale(${(1 + .1 * Math.sin(t * 9)).toFixed(3)})` });
      } else dot.style.opacity = 0;
    },
  };
});
