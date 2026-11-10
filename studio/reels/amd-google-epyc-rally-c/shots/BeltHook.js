// @shot {"props": ["fig"], "anchors": ["in", "amd", "your", "nasdaq", "fund", "it", "jumped", "thirteen", "percent"]}
// BeltHook — rows 1–2, the kinetic-type hook of variant C, "THE FUND BELT". Your Nasdaq 100 fund is a conveyor belt of
// chip packages running through a fogged server hall; AMD is one package on it.
//   frame 0  the belt is already running (holdings sliding left), giant AMD (817 px, 76 % of the frame) stands behind
//            the belt line — its foot is hidden by the belt surface
//   "AMD"    the belt brakes (cubic, speed-continuous) and the AMD package glides into place in front of the word
//   "your"   a die-cut YOUR sticker lands on the package (word on object)
//   "Nasdaq" / "fund"  NASDAQ · 100 · FUND slide along the belt's front rail inside its mask: the belt IS the fund
//   "It just" the build: the belt lurches in stutter steps at shrinking gaps (.13 → .07 s), the package heats flamingo
//   "jumped" PEAK: the package leaps off the belt; its chiplets erupt as a collage burst of die cards in 2-frame steps;
//            AMD sinks behind the belt as JUMPED springs whole out of the belt's top edge (one soft overshoot), emissive
//   "13"     +13.3% drops in whole (never counting), flamingo with bloom; JUMPED cools to the type white; the package
//            hovers with MONDAY CLOSE stuck on it; the rail label has already left (≤ 6 words on screen)
//   release  the package bobs, the belt crawls, the far belt runs, a highlight passes the figure on "percent"
//   exit     the belt surges (whip curve) and carries the whole hook off left; PickBelt's Google plate rides in behind it.
// The figure comes from prices.json figures (449.04 → 508.58) via props.fig. Every frame is a pure function of t.
'use strict';
E.shot('BeltHook', ctx => {
  const { props: p, at, cam } = ctx, { P, lerp, css } = E, FB = E.fb, cv = FB.cv;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.8;
  const fr = x => Math.round(x * 30) / 30;
  const fig = E.fig({ pct: p.fig.value });

  // ---- timing on the spoken words
  const tA = at.amd, tY = at.your, tNQ = at.nasdaq, tF = at.fund, tIt = at.it, tJ = at.jumped, tTh = at.thirteen, tPc = at.percent;
  const G = FB.geo(), STEPS = G.steps;
  const YS = tY - .12, R100 = tNQ + .21, SH = fr(tJ - .034), FIG = Math.ceil(tTh * 30 - 1e-6) / 30, TAG = FIG + .16, RAILOUT = FIG - .15;
  const W0 = N;                                                        // the surge starts with PickBelt

  // ---- layout (world px)
  const BY = FB.BY, YB = BY + 105;                                     // package feet on the belt surface
  const STAGE0 = 250;                                                  // the clip whose bottom edge is the belt's top edge
  const AMD = { cx: 478, cy: 1025, sc: 1.58 }, JMP = { cx: 480, cy: 1048, sc: .93 }, FG = { cx: 478, cy: 455, sc: .88 };
  const HOV = { x: 690, yb: 870, sc: 1.05, rot: 6 };
  const CARDS = [[-470, -170, 170, 'teal'], [-300, -330, 140, 'pink'], [180, -300, 190, 'pale'], [-520, 110, 150, 'pale'], [200, 160, 130, 'teal'], [-130, -400, 120, 'pink'], [-260, -40, 160, 'teal']];
  const COFF = [0, .067, .1, .167, .2, .267, .3], CEXIT = [0, .03, .05, .09, .1, .13, .15];

  let stage, amdEl, jEl, jPale, figEl, beltC, bg, pkg, your, mon, rail, railW = [], cards = [];
  const sx = t => (t > W0 ? -(FB.S(t) - FB.S(W0)) : 0);              // the surge carries everything off left
  const sxLag = (t, d) => (t > W0 ? -(FB.S(t - d) - FB.S(W0 - d)) : 0);

  return {
    win: [T, N + .45],
    keys: [[T, 478, 860, 1.0], [N + .45, 478, 860, 1.0]],               // the camera holds: the belt is shared with PickBelt
    fast: [[SH - .03, SH + .25]],
    events: [T, tA, tA + .28, YS, YS + .16, tNQ, R100, tF, ...STEPS, SH, SH + .09, SH + .21, SH + .36, FIG, TAG, tPc, tPc + .38, W0],
    build() {
      stage = E.el(`<div class="abs" style="left:0;top:${STAGE0}px;width:1080px;height:${BY - STAGE0}px;overflow:hidden"></div>`);
      amdEl = FB.word('AMD', 'amd-type', `color:transparent;-webkit-background-clip:text;background-clip:text;background-image:${FB.typeFill()}`);
      jEl = FB.word('JUMPED', 'jumped-type', `color:transparent;-webkit-background-clip:text;background-clip:text;background-image:${FB.pinkFill};opacity:0`);
      jPale = FB.word('JUMPED', 'jumped-type', `color:transparent;-webkit-background-clip:text;background-clip:text;background-image:${FB.typeFill()};opacity:0`);
      stage.append(amdEl, jPale, jEl);
      beltC = E.el(`<canvas class="abs" data-asset="fund-belt" width="1080" height="320" style="left:0;top:${BY - 60}px;width:1080px;height:320px"></canvas>`);
      bg = beltC.getContext('2d');
      rail = E.el(`<div class="abs" style="left:0;top:${BY + FB.BD}px;width:1080px;height:${FB.RH}px;overflow:hidden"><div style="position:absolute;left:92px;top:0;white-space:pre;font-family:Inter,sans-serif;font-weight:650;font-size:64px;line-height:${FB.RH}px;letter-spacing:.04em;color:${FB.C.type}">${['NASDAQ', '100', 'FUND'].map((w, i) => `<span data-asset="${['rail-nasdaq', 'rail-100', 'rail-fund'][i]}" style="display:inline-block;margin-right:26px;opacity:0;text-shadow:0 2px 10px rgba(0,0,0,.45)">${w}</span>`).join('')}</div></div>`);
      railW = [...rail.querySelectorAll('span')];
      pkg = FB.pkgEl({ w: 230, kind: 'cpu', asset: 'amd-package' });
      your = FB.sticker('YOUR', 'your-sticker', 64);
      mon = FB.sticker('MONDAY CLOSE', 'monday-sticker', 28);
      figEl = FB.word(fig, 'gain-figure', `color:transparent;-webkit-background-clip:text;background-clip:text;background-image:${FB.pinkFill};opacity:0`);
      cards = CARDS.map(([dx, dy, w, grade], j) => {
        const h = Math.round(w * .66), core = grade === 'pale' ? '#123B44' : grade === 'pink' ? `rgba(${FB.C.accRGB},.95)` : 'rgba(205,240,240,.8)';
        const bgc = grade === 'pale' ? 'linear-gradient(160deg,#E8F4F1,#B8D2CF)' : grade === 'pink' ? 'linear-gradient(160deg,#3A1830,#1A0E1C)' : 'linear-gradient(160deg,#145056,#0B2E35)';
        const cells = [...Array(8)].map((_, k) => `<div style="position:absolute;left:${10 + (k % 4) * 22}%;top:${k < 4 ? 16 : 54}%;width:17%;height:30%;border-radius:2px;background:${core};opacity:${(.65 + .35 * FB.H(j * 9 + k)).toFixed(2)}"></div>`).join('');
        const el = E.el(`<div class="abs" data-asset="chiplet-card" style="left:0;top:0;width:${w}px;height:${h}px;border-radius:6px;background:${bgc};box-shadow:0 12px 26px rgba(2,10,14,.55),inset 0 0 0 1px rgba(232,244,241,.22);opacity:0">${cells}</div>`);
        return { el, dx, dy, w, h, rot: (FB.H(j * 3.3) - .5) * 28 };
      });
      cam.append(stage, beltC, rail, pkg.el, your, mon, figEl, ...cards.map(c => c.el));
    },
    render(t) {
      const S = FB.S(t), U0 = FB.U0();
      // ---- the belt and the fund's other holdings
      const heat = cv.accel(P(t, tIt, tJ)) * (1 - .45 * P(t, SH + .3, SH + .9)) * (1 - P(t, W0, W0 + .3));
      const slotX = U0 - S;
      FB.drawBelt(bg, S, { heat: t < SH ? heat * .8 : .25 * heat, hx: t < SH ? slotX : HOV.x + sx(t) });
      for (let n = -6; n <= 2; n++) if (n) FB.drawPkg(bg, U0 + n * 300 - S, YB - (BY - 60), 170);

      // ---- AMD: on screen from frame 0 (focus settles), a kick on the spoken name, sinks behind the belt at the peak
      const kick = t > tA ? .025 * Math.sin(Math.PI * P(t, tA, tA + .3)) : 0;
      const stepK = STEPS.reduce((m, c) => m + (t > c ? .012 * (1 - cv.soft(P(t, c, c + .1))) : 0), 0);
      const sink = cv.exitE(P(t, tJ - .07, tJ + .07));
      FB.place(amdEl, AMD.cx, AMD.cy - STAGE0 + 430 * sink, AMD.sc * lerp(1.04, 1, cv.soft(P(t, 0, .5))) * (1 + kick + stepK));
      amdEl.style.opacity = sink >= 1 ? 0 : 1;
      amdEl.style.filter = `blur(${(6 * (1 - cv.blurE(P(t, 0, .2)))).toFixed(2)}px) ${FB.shade}`;

      // ---- JUMPED: springs whole out of the belt's top edge (single soft overshoot), cools when the figure lands
      if (t >= SH + .03) {
        const u = P(t, SH + .03, SH + .25), k = E.eBack(u), cool = cv.soft(P(t, FIG, FIG + .3));
        const x = JMP.cx + sx(t), y = JMP.cy - STAGE0 + 420 * (1 - k);
        const sc = JMP.sc * lerp(1.06, 1, cv.soft(u));
        FB.place(jEl, x, y, sc); FB.place(jPale, x, y, sc);
        jEl.style.opacity = (1 - cool).toFixed(3); jPale.style.opacity = cool.toFixed(3);
        jEl.style.filter = FB.bloom((1 - cool) * (1 + .6 * Math.exp(-(t - SH) / .2)));
        jPale.style.filter = FB.shade;
      } else { jEl.style.opacity = 0; jPale.style.opacity = 0 }

      // ---- the AMD package: rides the belt → leaps on "jumped" → hovers (bob) → carried off by the surge
      let px, pyb, psc = 1, prot = 0;
      if (t < SH) { px = slotX; pyb = YB }
      else {
        const u = P(t, SH, SH + .34), k = E.eBack(u), kx = cv.quint(u);
        const x0 = U0 - FB.S(SH);
        px = lerp(x0, HOV.x, kx) + sxLag(t, .04);
        pyb = lerp(YB, HOV.yb, k) + 6 * Math.sin(2 * Math.PI * (t - SH - .4) / 1.6) * P(t, SH + .34, SH + .7);
        psc = lerp(1, HOV.sc, cv.soft(u)); prot = lerp(0, HOV.rot, k);
      }
      FB.placePkg(pkg, px, pyb, psc, prot);
      pkg.heat.style.opacity = (t < SH ? heat : .55 + .25 * Math.sin(t * 7)) * (1 - P(t, W0, W0 + .3));
      pkg.sh.style.opacity = t < SH ? 1 : (1 - cv.fade(P(t, SH, SH + .12))).toFixed(3);

      // ---- YOUR sticker on the package (lands on "your", rides along)
      if (t >= YS) {
        const u = P(t, YS, YS + .16), k = cv.land(u);
        css(your, { opacity: cv.fade(P(t, YS, YS + .07)).toFixed(3), transform: `translate(${(px - 168).toFixed(1)}px,${(pyb - 205).toFixed(1)}px) rotate(${(prot + lerp(-18, -8, k)).toFixed(2)}deg) scale(${lerp(1.4, 1, k).toFixed(4)})` });
      } else your.style.opacity = 0;
      // ---- MONDAY CLOSE (tag step) on the hovering package
      if (t >= TAG) {
        const u = P(t, TAG, TAG + .16), k = cv.land(u);
        css(mon, { opacity: cv.fade(P(t, TAG, TAG + .07)).toFixed(3), transform: `translate(${(px - 150).toFixed(1)}px,${(pyb + 8).toFixed(1)}px) rotate(${(prot + lerp(12, 5, k)).toFixed(2)}deg) scale(${lerp(1.35, 1, k).toFixed(4)})` });
      } else mon.style.opacity = 0;

      // ---- rail label: NASDAQ · 100 · FUND slide in along the rail (mask), leave before the figure lands
      const RIN = [tNQ, R100, tF];
      railW.forEach((s, i) => {
        const k = cv.mask(P(t, RIN[i], RIN[i] + .24)), o = cv.fade(P(t, RIN[i], RIN[i] + .12));
        const out = cv.exitE(P(t, RAILOUT + i * .035, RAILOUT + i * .035 + .16));
        css(s, { opacity: (t < RIN[i] ? 0 : o * (1 - out)).toFixed(3), transform: `translateX(${(90 * (1 - k) - 70 * out).toFixed(1)}px)` });
      });

      // ---- chiplet collage burst (2-frame steps, uneven), clears before the figure
      cards.forEach((c, j) => {
        const t0 = SH + .02 + COFF[j], te = FIG - .26 + CEXIT[j];
        if (t < t0 || t > te + .15) { c.el.style.opacity = 0; return }
        const u = cv.expo(P(t, t0, t0 + .3)), out = cv.exitE(P(t, te, te + .14));
        const cx = HOV.x + c.dx * u, cy = (HOV.yb - 80) + c.dy * u;
        css(c.el, { opacity: (Math.min(1, P(t, t0, t0 + .034) * 2) * (1 - out)).toFixed(3), transform: `translate(${(cx - c.w / 2).toFixed(1)}px,${(cy - c.h / 2).toFixed(1)}px) rotate(${(c.rot * u).toFixed(2)}deg) scale(${(lerp(.3, 1, u) * (1 - .15 * out)).toFixed(4)})` });
      });

      // ---- +13.3%: drops in whole (rack focus), flamingo with bloom; a highlight passes on "percent"; slow push
      if (t >= FIG) {
        const u = t - FIG, kp = cv.land(P(u, 0, .2)), ks = cv.soft(P(u, 0, .26));
        const push = 1 + .02 * cv.ease(P(t, FIG + .3, N));
        FB.place(figEl, FG.cx + sxLag(t, .08), FG.cy - 60 * (1 - kp), FG.sc * lerp(1.08, 1, ks) * push);
        figEl.style.opacity = cv.fade(P(u, 0, .1)).toFixed(3);
        const hl = lerp(-30, 130, cv.ease(P(t, tPc, tPc + .42)));
        figEl.style.backgroundImage = (t > tPc && t < tPc + .42 ? `linear-gradient(100deg,rgba(255,255,255,0) ${(hl - 12).toFixed(1)}%,rgba(255,240,248,.85) ${hl.toFixed(1)}%,rgba(255,255,255,0) ${(hl + 12).toFixed(1)}%),` : '') + FB.pinkFill;
        figEl.style.filter = `blur(${(12 * (1 - cv.blurE(P(u, 0, .14)))).toFixed(2)}px) ${FB.bloom(1 + .5 * Math.exp(-u / .25))}`;
      } else figEl.style.opacity = 0;
    },
  };
});
