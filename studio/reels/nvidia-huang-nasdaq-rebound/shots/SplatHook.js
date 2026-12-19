// @shot {"props": ["low", "prev"], "anchors": ["in", "nvidia", "from", "india", "monday", "hurt"]}
// SplatHook — rows 1–2, the poster hook (editor 2026-11-10: "I want that level of visual hook in the beginning", ref
// ig-DfEBI1SFOQS, motion/spec.md beats A–C). Near-black ground, a breathing halftone field, ONE neon: the loss red.
//   0.00  frame 0 is already moving: a red comet streaks in from top-right and lands mid-frame (impact ring + ripple)
//   "If"  the dot draws a price axis out both ways (0.20 s, E.bez(.87,0,.13,1)), a vertical tick up the left (0.15 s)
//   "you" NVDA tag snaps in (company on screen by 0.5 s, T41)
//   →"Nvidia" the dot hops to the top of the tick on an arc and rides one letter ahead while NVIDIA (Anton, 60 % of the
//         frame width) reveals letter by letter bottom-up in a clip (0.045 s/letter, beat B/C) → bloom, 5 %/s push
//   "from" ₹ coin snaps in · "India" it flips to $ (the stock is in dollars) and a ripple runs the halftone
//   "Monday" NVIDIA squashes to a line (scaleY → 0.05, 0.13 s, E.bez(.32,0,.67,0)) under a diagonal slash; MON lands
//         with a 1-frame glitch slice, DAY one frame later (beat B "NO"+"T"), 3-frame settle
//   "hurt" the idle dot becomes a 0.25 s comet (E.bez(.87,0,.13,1)) that delivers the splat: 1-frame flash, then −8.8%
//         lands WHOLE (scale 0.6 → 1.02 → 1, 0.13 s, E.bez(.34,1.3,.64,1)) with 18 specks + 5 drips (gone in 0.47 s);
//         DAY LOW +0.21 s, the NVDA tag turns red +0.36 s; a 0.26 s read
//   → "The" SLAM: scale 1 → 3.8 through the % in 0.27 s (E.bez(.32,0,.67,0)) with blur to 50 px and skew, a 1-frame
//         white flash, then black — GreenSlam bursts green out of the black on "Nasdaq".
// The figure is computed from props (low ÷ prev − 1) and never counts (T7). Every element is a pure function of t.
'use strict';
E.shot('SplatHook', ctx => {
  const { props: p, at, cam } = ctx, { P, lerp, css } = E, B = E.bez;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.5;
  if (E.kx) E.kx.noFlap = true;                                        // kinetic.js: the old flap-board hook stays off
  // curves (spec.md ig-DfEBI1SFOQS + studio/TRANSITIONS.md)
  const expo = B(.87, 0, .13, 1), splatE = B(.34, 1.3, .64, 1), accel = B(.32, 0, .67, 0), letterE = B(.25, .1, .25, 1),
    out8 = B(.2, .8, .3, 1), grav = B(.4, 0, 1, 1), settleE = B(.16, 1, .3, 1), land = B(.08, .55, .2, 1), fade = B(.4, 0, .2, 1),
    soft = B(.2, 0, 0, 1), exitE = B(.5, 0, .8, .4), whip = B(.8, 0, .2, 1), heavy = B(.65, 0, .3, 1), ease = B(.25, .1, .25, 1),
    entry = B(.3, .05, .15, 1);
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const L = E.T.lossRGB, F = 1 / 30;
  const fr = x => Math.ceil(x * 30 - 1e-6) / 30;                       // the first frame at or after x (render is 30 fps)
  const frameOf = (t, f0) => t >= f0 - .001 && t < f0 + .02;           // exactly one frame
  const pct = { pct: (p.low.value / p.prev.value - 1) * 100 };

  // ---- type layout (Anton advances per 1000 em, measured off engine/runtime/fonts/Anton-Regular.ttf)
  const ADV = { N: 498.05, V: 469.23, I: 226.56, D: 493.17, A: 485.36, M: 746.09, O: 486.33, Y: 446.3 };
  const FS1 = 256, LS1 = .03 * FS1, Y1 = 720;                          // NVIDIA: caps 736 → 956
  const nvW = [...'NVIDIA'].map(c => ADV[c] * FS1 / 1000), nvTot = nvW.reduce((a, b) => a + b) + 5 * LS1;
  const nvX = []; nvW.reduce((x, w, i) => (nvX[i] = x, x + w + LS1), 478 - nvTot / 2);
  const CAP1 = Y1 + .0633 * FS1, BASE1 = Y1 + .9235 * FS1;
  const FS2 = 236, LS2 = .02 * FS2, Y2 = 640, Y3 = 884;                // MONDAY caps 655 → 858 · −8.8% caps 899 → 1102
  const monW = [...'MON'].reduce((a, c) => a + ADV[c] * FS2 / 1000 + LS2, 0), dayW = [...'DAY'].reduce((a, c) => a + ADV[c] * FS2 / 1000, 0) + 2 * LS2;
  const mdX = 478 - (monW + dayW) / 2, dayX = mdX + monW;
  const figW = (311.03 + 494.14 + 228.52 + 494.14 + 1056.64) * FS2 / 1000 + 4 * .01 * FS2, figX = 478 - figW / 2;
  const SPX = 478, SPY = 1000;                                         // splat centre (the figure's centre)
  const OX = figX + (311.03 + 494.14 + 228.52 + 494.14) * FS2 / 1000 + 4 * .01 * FS2 + 1056.64 * FS2 / 2000, OY = 1000;   // slam origin: the %
  const AXY = BASE1 + 24, VX = nvX[0] - 12;                            // price axis under the name; tick at its left

  // ---- timing (all from spoken words; frame-aligned where a beat is one frame)
  const tN = at.nvidia, tFrom = at.from, tIn = at.india, tMon = at.monday, tHurt = at.hurt;
  const LSTEP = .045, L0 = tN - .26, LD = .07, Lt = i => L0 + i * LSTEP, Ldone = Lt(5) + LD;
  const LAND0 = T + .30, AX0 = T + Math.max(.33, (L0 - T) * .44), VT0 = AX0 + .2, HOP0 = L0 - .18;
  const Q0 = tMon - .135, Q1 = tMon - .005;                            // NVIDIA squash → line
  const MON = fr(tMon), DAY = MON + 2 * F;                             // MON lands, DAY one frame (15 fps) later
  const S = fr(tHurt - .02), FH = S - F, C0 = FH - .25;                // splat frame · comet-landing flash frame · comet fire
  const XF = fr(N) - F, X1 = XF, X0 = X1 - .27;                        // slam ends on the flash frame, the frame before "The"
  const DL = S + .21, RED = S + .36;

  // ---- the dot (one path for the whole hook): entry comet → axis centre → hop → rides the letters → parks → comet
  const qb = (a, c, b, k) => [(1 - k) * (1 - k) * a[0] + 2 * k * (1 - k) * c[0] + k * k * b[0], (1 - k) * (1 - k) * a[1] + 2 * k * (1 - k) * c[1] + k * k * b[1]];
  const P_ENTRY = [[1130, 380], [760, 540], [478, AXY]], TOPV = [VX, CAP1 - 30];
  const edge = i => i < 0 ? VX : nvX[i] + nvW[i] + 26;
  const PARK = [846, 668], MIDLE = [874, 610];
  const dotAt = t => {
    if (t < LAND0) return qb(...P_ENTRY, entry(P(t, T - .14, LAND0)));
    if (t < HOP0) return [478, AXY];
    if (t < L0) return qb([478, AXY], [300, CAP1 - 120], TOPV, expo(P(t, HOP0, L0)));
    if (t < Ldone) {
      let i = Math.min(5, Math.floor((t - L0) / LSTEP));
      return [lerp(edge(i - 1), edge(i), out8(P(t, Lt(i), Lt(i) + LSTEP))), TOPV[1] + 4 * Math.sin((t - L0) * 30)];
    }
    if (t < Ldone + .2) return qb([edge(5), TOPV[1]], [edge(5) + 40, TOPV[1] - 70], PARK, settleE(P(t, Ldone, Ldone + .2)));
    if (t < Q0) return [PARK[0] + 3 * Math.sin((t - Ldone) * 3.1), PARK[1] + 5 * Math.sin((t - Ldone) * 4.3)];   // idle bob (ambient)
    if (t < C0) { const k = land(P(t, Q0, Q0 + .22)); return [lerp(PARK[0], MIDLE[0], k) + 2 * Math.sin((t - Q0) * 4), lerp(PARK[1], MIDLE[1], k) + 4 * Math.sin((t - Q0) * 5)] }
    return qb(MIDLE, [800, 860], [SPX, SPY], expo(P(t, C0, FH)));
  };
  const speedAt = t => { const a = dotAt(t - 1 / 120), b = dotAt(t); return [(b[0] - a[0]) * 120, (b[1] - a[1]) * 120] };
  const comet = t => (t >= T - .2 && t < LAND0) || (t >= C0 && t < FH);

  let root, gnd, g2, vig, glowC, axH, axV, capL, capR, nv, letters = [], tagNv, tagTri, coin, coinF, coinB, md, monEl, monTop, dayEl,
    sg, fig, spray, sp2, dlow, ax, dot, ring, cm, trail, tr2, slash, flash, blk;
  const tag = (id, text, extra) => `<div class="abs" data-asset="${id}" style="height:44px;padding:0 16px;border-radius:10px;display:flex;align-items:center;gap:10px;background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1px rgba(255,255,255,.24);font-size:26px;font-weight:600;letter-spacing:.12em;color:#fff;white-space:nowrap;opacity:0;${extra}">${text}</div>`;

  const ripples = () => [[LAND0, 478, AXY, 0], [Ldone, 478, 846, 0], [tIn, PARK[0], PARK[1], 0], [S, SPX, SPY, 1]];

  return {
    win: [T, N + 0.02],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],                   // the camera holds; every push is inside the poster
    fast: [[T, LAND0], [HOP0, L0], [Q0, Q0 + .16], [C0, FH], [X0 + .06, X1]],
    events: [T, LAND0, AX0, VT0, T + .42, HOP0, ...[0, 1, 2, 3, 4, 5].map(Lt), Ldone + .02, tFrom, tIn, tIn + .2, Q0, MON, DAY, C0, FH, S, DL, RED, X0, XF, N],
    build() {
      document.fonts.load(`400 ${FS1}px Anton`);                       // main.js awaits document.fonts.ready after build
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden;background:rgb(5,6,10)"></div>`);
      gnd = E.el(`<canvas class="abs" data-asset="halftone" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 960px"></canvas>`);
      g2 = gnd.getContext('2d');
      glowC = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      vig = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(110% 80% at 50% 48%,rgba(0,0,0,0) 50%,rgba(0,0,0,.72) 100%)"></div>`);
      // price axis + tick
      ax = E.el(`<div class="abs" data-asset="price-axis" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      axH = E.el(`<div class="abs" style="top:${AXY - 1.5}px;height:3px;border-radius:2px"></div>`);
      axV = E.el(`<div class="abs" style="left:${VX - 1.5}px;width:3px;border-radius:2px"></div>`);
      capL = E.el(`<div class="abs" style="top:${AXY - 6}px;width:12px;height:12px;border-radius:6px"></div>`);
      capR = E.el(`<div class="abs" style="top:${AXY - 6}px;width:12px;height:12px;border-radius:6px"></div>`);
      ax.append(axH, axV, capL, capR);
      // NVIDIA — one clip per letter (bottom-up reveal)
      nv = E.el(`<div class="abs" data-asset="nvidia-type" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px ${(CAP1 + BASE1) / 2}px"></div>`);
      [...'NVIDIA'].forEach((c, i) => {
        const w = E.el(`<div class="abs" style="left:${nvX[i].toFixed(1)}px;top:${Y1}px;width:${(nvW[i] + 6).toFixed(1)}px;height:${FS1 + 30}px;overflow:hidden">
          <div class="abs" style="left:0;top:0;font-family:Anton,Inter,sans-serif;font-size:${FS1}px;line-height:${FS1}px;font-weight:400;color:#fff;white-space:pre">${c}</div></div>`);
        nv.append(w); letters.push({ w, g: w.firstElementChild });
      });
      tagNv = E.el(tag('nvda-tag', `NVDA<span class="tt" style="display:inline-block;width:0;height:0;border-left:11px solid transparent;border-right:11px solid transparent;border-top:18px solid rgb(${L});opacity:0"></span>`, `left:${nvX[0].toFixed(1)}px;top:590px`));
      tagTri = tagNv.querySelector('.tt');
      coin = E.el(`<div class="abs" data-asset="inr-usd" style="left:${766 - 38}px;top:${612 - 38}px;width:76px;height:76px;perspective:400px;opacity:0">
        <div class="abs cf" style="left:0;top:0;width:76px;height:76px;border-radius:38px;background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.26),rgba(255,255,255,.04) 62%),rgb(14,15,22);box-shadow:inset 0 0 0 3px rgba(255,255,255,.8);display:flex;align-items:center;justify-content:center;font-size:46px;font-weight:600;color:#fff;backface-visibility:hidden">₹</div>
        <div class="abs cb" style="left:0;top:0;width:76px;height:76px;border-radius:38px;background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.26),rgba(255,255,255,.04) 62%),rgb(14,15,22);box-shadow:inset 0 0 0 3px rgba(${L},.95);display:flex;align-items:center;justify-content:center;font-size:46px;font-weight:600;color:#fff;backface-visibility:hidden;transform:rotateY(180deg)">$</div></div>`);
      coinF = coin.querySelector('.cf'); coinB = coin.querySelector('.cb');
      // the slam group: MONDAY + the splat figure + its spray + DAY LOW
      sg = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:${OX.toFixed(1)}px ${OY}px"></div>`);
      md = E.el(`<div class="abs" data-asset="monday-type" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 760px"></div>`);
      const word = (s, x, extra = '') => E.el(`<div class="abs" style="left:${x.toFixed(1)}px;top:${Y2}px;font-family:Anton,Inter,sans-serif;font-size:${FS2}px;line-height:${FS2}px;font-weight:400;letter-spacing:.02em;color:#fff;white-space:pre;opacity:0;${extra}">${s}</div>`);
      monEl = word('MON', mdX); monTop = word('MON', mdX, 'clip-path:inset(0 0 52% 0)'); dayEl = word('DAY', dayX);
      md.append(monEl, monTop, dayEl);
      spray = E.el(`<canvas class="abs" data-asset="splat-spray" width="1000" height="760" style="left:${SPX - 500}px;top:${SPY - 380}px;width:1000px;height:760px"></canvas>`);
      sp2 = spray.getContext('2d');
      fig = E.el(`<div class="abs" data-asset="loss-splat" style="left:${figX.toFixed(1)}px;top:${Y3}px;font-family:Anton,Inter,sans-serif;font-size:${FS2}px;line-height:${FS2}px;font-weight:400;letter-spacing:.01em;color:rgb(${L});white-space:pre;opacity:0;transform-origin:${(SPX - figX).toFixed(1)}px ${SPY - Y3}px">${E.esc(E.fig(pct, 1))}</div>`);
      dlow = E.el(tag('daylow-tag', 'DAY LOW', `left:${(figX + figW).toFixed(1)}px;top:1132px;background:rgba(${L},.18);box-shadow:inset 0 0 0 1px rgba(${L},.85)`));
      sg.append(md, spray, fig, dlow);
      // the dot, its impact ring, the comet, the trail
      trail = E.el(`<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`); tr2 = trail.getContext('2d');
      ring = E.el(`<div class="abs" style="width:20px;height:20px;border-radius:50%;box-shadow:0 0 0 3px rgb(${L}),0 0 24px rgba(${L},.8);opacity:0"></div>`);
      dot = E.el(`<div class="abs" data-asset="red-dot" style="width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,rgba(255,236,232,1) 0 7px,rgba(${L},1) 9px 11px,rgba(${L},.38) 16px,rgba(${L},0) 60px);opacity:0"></div>`);
      cm = E.el(`<div class="abs" data-asset="comet" style="left:0;top:0;height:60px;transform-origin:100% 50%;opacity:0"><div class="abs" style="left:0;right:0;top:22px;height:16px;border-radius:8px;background:linear-gradient(90deg,rgba(${L},0) 0%,rgba(${L},.75) 55%,rgba(255,226,220,1) 92%,#fff 100%);box-shadow:0 0 26px rgba(${L},.75);filter:blur(1px)"></div></div>`);
      slash = E.el(`<div class="abs" data-asset="slash" style="left:0;top:0;width:620px;height:40px;transform-origin:50% 50%;opacity:0"><div class="abs" style="left:0;right:0;top:15px;height:10px;border-radius:5px;background:linear-gradient(90deg,rgba(${L},0),rgba(${L},.9) 70%,#fff);box-shadow:0 0 22px rgba(${L},.8)"></div></div>`);
      flash = E.el(`<div class="abs" data-asset="slam-flash" style="left:0;top:0;width:1080px;height:1920px;background:rgb(255,244,242);display:none"></div>`);
      blk = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:#000;display:none"></div>`);
      root.append(gnd, glowC, vig, ax, nv, sg, tagNv, coin, trail, ring, dot, cm, slash, flash, blk);
      cam.append(root);
    },
    render(t) {
      const black = t >= XF + .02;                                     // after the flash frame: cut to black (GreenSlam holds it)
      E.show(blk, black); if (black) { E.show(flash, false); return }
      const flashOn = frameOf(t, XF), slamK = accel(P(t, X0, X1));
      E.show(flash, flashOn);

      // ---- ground: halftone that breathes (ambient) + ripples on the beats; one red glow under the dot
      const [dx, dy] = dotAt(t);
      const hitF = frameOf(t, FH) ? 1 : 0;
      g2.clearRect(0, 0, 1080, 1920);
      const rp = ripples(), drift = (t * 7) % 40;                       // linear drift: ambient only
      for (let gy = 20; gy < 1920; gy += 40) for (let gx = 20 - drift; gx < 1100; gx += 40) {
        const n = .5 + .5 * Math.sin(gx * .011 + gy * .007 + t * 1.7) * Math.sin(gx * .006 - gy * .009 - t * 1.1);
        let a = .06 + .08 * n, r = 1.2 + 1.4 * n, red = 0;
        for (const [e, cx, cy, rr] of rp) {
          const u = P(t, e, e + 1.1); if (u <= 0 || u >= 1) continue;
          const R = 1500 * out8(u), d = Math.hypot(gx - cx, gy - cy), w = Math.max(0, 1 - Math.abs(d - R) / 70) * (1 - u);
          a += .32 * w; r += 1.6 * w; red = Math.max(red, rr * w);
        }
        const dd = Math.hypot(gx - dx, gy - dy); a += .12 * Math.max(0, 1 - dd / 300); a += .15 * hitF;
        g2.fillStyle = red > .05 ? `rgba(255,${Math.round(lerp(255, 80, red))},${Math.round(lerp(255, 70, red))},${Math.min(.8, a).toFixed(3)})` : `rgba(255,255,255,${Math.min(.8, a).toFixed(3)})`;
        g2.beginPath(); g2.arc(gx, gy, r, 0, 6.2832); g2.fill();
      }
      gnd.style.transform = `scale(${(1 + .35 * slamK).toFixed(4)})`;
      const glowA = .16 + .06 * Math.sin(t * 9) + .22 * hitF + .3 * Math.max(0, 1 - (t - S) / .5) * (t >= S ? 1 : 0);
      glowC.style.background = `radial-gradient(420px 420px at ${dx.toFixed(0)}px ${dy.toFixed(0)}px,rgba(${L},${glowA.toFixed(3)}),rgba(${L},0))` +
        (t >= S ? `,radial-gradient(620px 420px at ${SPX}px ${SPY}px,rgba(${L},${(.16 + .03 * Math.sin(t * 13)).toFixed(3)}),rgba(${L},0))` : '');

      // ---- price axis: draws out of the dot both ways, then the tick; red → slate; leaves with the name
      const axOut = 1 - exitE(P(t, Q0, Q0 + .12));
      E.show(ax, t >= AX0 - .001 && axOut > .001);
      const ak = expo(P(t, AX0, AX0 + .2)), aL = lerp(478, 96, ak), aR = lerp(478, 860, ak);
      const axCol = k => `rgba(${Math.round(lerp(+L.split(',')[0], 150, k))},${Math.round(lerp(+L.split(',')[1], 160, k))},${Math.round(lerp(+L.split(',')[2], 190, k))},${lerp(1, .42, k).toFixed(3)})`;
      const ac = axCol(ease(P(t, AX0 + .25, AX0 + .7)));
      css(axH, { left: aL + 'px', width: (aR - aL) + 'px', background: ac, opacity: (t >= AX0 ? 1 : 0) * axOut });
      css(capL, { left: aL - 6 + 'px', background: ac, opacity: (t >= AX0 ? 1 : 0) * axOut }); css(capR, { left: aR - 6 + 'px', background: ac, opacity: (t >= AX0 ? 1 : 0) * axOut });
      const vk = settleE(P(t, VT0, VT0 + .15));
      css(axV, { top: (AXY - 260 * vk) + 'px', height: (300 * vk) + 'px', background: axCol(ease(P(t, VT0 + .2, VT0 + .65))), opacity: (t >= VT0 ? 1 : 0) * axOut });

      // ---- NVIDIA: bottom-up clip per letter (cool-white entry frame, then white), bloom, push, squash to a line
      const sq = accel(P(t, Q0, Q1)), nvO = 1 - P(t, Q0 + .09, Q1 + .01);
      const push = 1 + .055 * ease(P(t, Ldone, Q0));
      E.show(nv, t >= L0 - .01 && nvO > .001);
      css(nv, { transform: `scale(${(push * lerp(1, 1.3, sq)).toFixed(4)},${(push * lerp(1, .05, sq)).toFixed(4)})`, opacity: nvO.toFixed(3) });
      const bloom = fade(P(t, Ldone, Ldone + .2)) * (.9 + .1 * Math.sin(t * 17)) + 1.5 * sq;
      letters.forEach(({ w, g }, i) => {
        const k = letterE(P(t, Lt(i), Lt(i) + LD)), hot = 1 - fade(P(t, Lt(i) + LD, Lt(i) + LD + .1));
        w.style.display = k > 0 ? 'block' : 'none';
        w.style.clipPath = `inset(${(16 + (1 - k) * 222).toFixed(1)}px 0 0 0)`;
        css(g, { transform: `translateY(${((1 - k) * 66).toFixed(1)}px)`, filter: k < 1 ? 'blur(2.5px)' : 'none',
          color: `rgb(${Math.round(lerp(255, 205, hot))},${Math.round(lerp(255, 222, hot))},255)`,
          textShadow: `0 0 ${Math.round(10 + 40 * bloom)}px rgba(255,255,255,${(.18 + .3 * bloom).toFixed(3)})` });
      });

      // ---- NVDA tag (company by 0.5 s) — turns red with a ▼ after the splat; leaves on the slam
      const tk = land(P(t, T + .42, T + .64)), tOut = exitE(P(t, X0, X0 + .12)), rk = land(P(t, RED, RED + .2));
      css(tagNv, { opacity: fade(P(t, T + .42, T + .53)) * (1 - tOut), transform: `translateX(${((1 - tk) * -22).toFixed(1)}px)`,
        background: `rgba(${rk > 0 ? L : '255,255,255'},${lerp(.07, .2, rk).toFixed(3)})`, boxShadow: `inset 0 0 0 1px rgba(${rk > 0 ? L : '255,255,255'},${lerp(.24, .85, rk).toFixed(3)})` });
      css(tagTri, { opacity: fade(P(t, RED, RED + .1)), transform: `translateY(${((1 - rk) * -10).toFixed(1)}px)` });

      // ---- ₹ coin on "from", flips to $ on "India"; leaves with the name
      const ck = land(P(t, tFrom, tFrom + .22)), cf = heavy(P(t, tIn, tIn + .32)), cOut = exitE(P(t, Q0, Q0 + .13));
      css(coin, { opacity: fade(P(t, tFrom, tFrom + .11)) * (1 - cOut), transform: `translateX(${((1 - ck) * 24).toFixed(1)}px) scale(${(1 - .12 * cOut + .06 * Math.max(0, 1 - Math.abs(t - tIn - .3) / .15)).toFixed(3)})` });
      coinF.style.transform = `rotateY(${(180 * cf).toFixed(1)}deg)`; coinB.style.transform = `rotateY(${(180 * cf - 180).toFixed(1)}deg)`;

      // ---- MONDAY: MON with a 1-frame glitch slice (dim blue), DAY one frame later, 3-frame settle; slow push
      const tint = (el, t0) => { const hot = t < t0 + F - .002; el.style.color = hot ? 'rgb(120,150,215)' : (frameOf(t, FH) ? `rgb(255,196,190)` : '#fff'); el.style.opacity = t >= t0 - .001 ? 1 : 0 };
      tint(monEl, MON); tint(dayEl, DAY); E.show(md, t >= MON - .001);
      const glitch = frameOf(t, MON);
      monEl.style.clipPath = glitch ? 'inset(48% 0 0 0)' : 'none';
      css(monTop, { opacity: glitch ? 1 : 0, color: 'rgb(120,150,215)', transform: 'translateX(43px)' });
      md.style.transform = `scale(${(lerp(1.06, 1, soft(P(t, MON, MON + .13))) * (1 + .02 * pulse(t, FH, .3))).toFixed(4)})`;

      // ---- the splat: whole word, overshoot, specks + drips; read; then the slam through the %
      const sk = splatE(P(t, S, S + .13)), on = t >= S - .001;
      css(fig, { opacity: on ? 1 : 0, transform: `scale(${lerp(.6, 1, sk).toFixed(4)})`,
        textShadow: `0 0 ${Math.round(30 + 26 * Math.max(0, 1 - (t - S) / .4) + 8 * Math.sin(t * 19))}px rgba(${L},${(.55 + .05 * Math.sin(t * 23)).toFixed(3)})`,
        color: t < S + F - .002 ? 'rgb(255,236,232)' : `rgb(${L})` });
      const dk = land(P(t, DL, DL + .22));
      css(dlow, { opacity: fade(P(t, DL, DL + .11)), transform: `translateX(-100%) translateX(${((1 - dk) * 22).toFixed(1)}px)` });
      drawSpray(t); E.show(spray, t >= S - .001 && t < S + .5);
      const sPush = 1 + .04 * ease(P(t, MON, X0));
      const sc = sPush * lerp(1, 3.8, slamK);
      css(sg, { transform: `translate(${((478 - OX) * slamK).toFixed(1)}px,${((900 - OY) * slamK).toFixed(1)}px) scale(${sc.toFixed(4)}) skewX(${(-6 * slamK).toFixed(2)}deg)`,
        filter: slamK > .001 ? `blur(${(50 * slamK).toFixed(1)}px) brightness(${(1 + .5 * slamK).toFixed(3)})` : 'none' });

      // ---- dot / ring / comet / trail
      const isC = comet(t), dotOn = t >= LAND0 - .001 && t < C0 && !isC;
      const pop = lerp(1.8, 1, settleE(P(t, LAND0, LAND0 + .2))) * (1 + .12 * Math.sin(t * 8.3));
      css(dot, { left: (dx - 60).toFixed(1) + 'px', top: (dy - 60).toFixed(1) + 'px', opacity: dotOn ? 1 : 0, transform: `scale(${pop.toFixed(3)})` });
      const ru = P(t, LAND0, LAND0 + .4), rs = 1 + 7 * out8(ru);
      css(ring, { left: (478 - 10) + 'px', top: (AXY - 10) + 'px', opacity: (ru > 0 && ru < 1 ? 1 - ru : 0).toFixed(3), transform: `scale(${rs.toFixed(3)})` });
      if (isC) {
        const [vx, vy] = speedAt(t), sp = Math.hypot(vx, vy), k = t < LAND0 ? P(t, T - .14, LAND0) : P(t, C0, FH);
        const len = Math.min(lerp(70, 160, k), 26 + sp * .05);
        css(cm, { opacity: 1, width: len.toFixed(1) + 'px', left: (dx - len).toFixed(1) + 'px', top: (dy - 30).toFixed(1) + 'px', transform: `rotate(${(Math.atan2(vy, vx) * 57.2958).toFixed(2)}deg)` });
      } else cm.style.opacity = 0;
      tr2.clearRect(0, 0, 1080, 1920);
      const trailOn = (t > HOP0 && t < Ldone + .3) || (t > Q0 && t < Q0 + .35);
      if (trailOn) {
        const t0 = Math.max(t - .14, t > Q0 ? Q0 : HOP0); let prev = null;
        for (let s = t0; s <= t + 1e-6; s += 1 / 120) {
          const q = dotAt(s), u = (s - t0) / Math.max(.001, t - t0);
          if (prev) { tr2.strokeStyle = `rgba(${L},${(.85 * u).toFixed(3)})`; tr2.lineWidth = 2 + 6 * u; tr2.lineCap = 'round'; tr2.beginPath(); tr2.moveTo(prev[0], prev[1]); tr2.lineTo(q[0], q[1]); tr2.stroke() }
          prev = q;
        }
      }
      // diagonal slash: across the squash (top-left → bottom-right) and again as the slam's trigger (top-right → bottom-left)
      const sl1 = P(t, Q0 + .01, Q0 + .17), sl2 = P(t, X0 - .07, X0 + .09);
      if (sl1 > 0 && sl1 < 1) { const k = whip(sl1); css(slash, { opacity: 1, transform: `translate(${lerp(-640, 1100, k).toFixed(0)}px,${lerp(520, 1240, k).toFixed(0)}px) rotate(24deg)` }) }
      else if (sl2 > 0 && sl2 < 1) { const k = whip(sl2); css(slash, { opacity: 1, transform: `translate(${lerp(1100, -600, k).toFixed(0)}px,${lerp(560, 1260, k).toFixed(0)}px) rotate(-23deg) scaleX(-1)` }) }
      else slash.style.opacity = 0;
    },
  };

  function pulse(t, t0, len) { const u = t - t0; return u <= 0 ? 0 : land(P(u, 0, .06)) * (1 - land(P(u, 0, len))) }
  function drawSpray(t) {
    sp2.clearRect(0, 0, 1000, 760);
    const u = t - S; if (u < 0 || u > .5) return;
    const cx = 500, cy = 380, Lc = L;
    // the impact splash: irregular lobes for 2 frames
    if (u < .08) {
      const a = 1 - u / .08;
      for (let i = 0; i < 14; i++) {                                    // radial splash streaks, thrown out from the word
        const th = i / 14 * 6.2832 + H(i * 4.1) * .5, d = 210 + 120 * H(i * 2.9), r = 7 + 9 * H(i * 7.3), ex = Math.cos(th) * 1.45, ey = Math.sin(th) * .62;
        sp2.fillStyle = `rgba(${Lc},${(.8 * a).toFixed(3)})`; sp2.beginPath(); sp2.ellipse(cx + ex * d, cy + ey * d, r * 3.2, r, Math.atan2(ey, ex), 0, 6.2832); sp2.fill();
      }
    }
    // specks: burst out radially in 1–2 frames, ease-out over 0.25 s, a little gravity, fade by 0.44 s
    const sk = out8(P(u, 0, .25)), sa = 1 - P(u, .2, .44);
    for (let i = 0; i < 18; i++) {
      const th = i / 18 * 6.2832 + (H(i * 1.7) - .5) * .5, d = 140 + 300 * H(i * 3.7), ox = cx + (H(i * 1.1) - .5) * 360, oy = cy + (H(i * 2.3) - .5) * 110;
      const x = ox + Math.cos(th) * d * sk * 1.3, y = oy + Math.sin(th) * d * sk * .8 + 60 * P(u, 0, .45) ** 2, r = 2 + 4 * H(i * 5.9);
      sp2.fillStyle = u < .05 ? `rgba(255,232,226,${sa.toFixed(3)})` : `rgba(${Lc},${sa.toFixed(3)})`;
      sp2.beginPath(); sp2.arc(x, y, r, 0, 6.2832); sp2.fill();
    }
    // drips: fall 65–108 px under gravity, thin, fade by 0.47 s
    const da = 1 - P(u, .3, .47);
    [[-262, .1], [-150, .35], [-20, .8], [96, .55], [228, .2]].forEach(([x0, h], i) => {
      const len = 65 + 43 * h, k = grav(P(u, .03 + .04 * H(i * 9.1), .43)), x = cx + x0, y0 = cy + 96, y1 = y0 + len * k;
      if (k <= 0) return;
      sp2.strokeStyle = `rgba(${Lc},${(.95 * da).toFixed(3)})`; sp2.lineWidth = 5; sp2.lineCap = 'round';
      sp2.beginPath(); sp2.moveTo(x, y0); sp2.lineTo(x, y1); sp2.stroke();
      sp2.fillStyle = `rgba(${Lc},${da.toFixed(3)})`; sp2.beginPath(); sp2.arc(x, y1, 6, 0, 6.2832); sp2.fill();
    });
  }
});
