// @shot {"props": ["logo", "usd", "inr", "explain", "kinetic"], "anchors": ["in", "rupee", "stronger", "ninety", "so", "drop", "brings", "fewer", "google", "well", "but", "shrank"]}
// EXPLAIN 4–6 (T35) on the black keynote stage — what a stronger rupee does to the gain, one change per spoken step:
//  4 'the rupee gets stronger'  a pinned beam balance, $ coin left, ₹ coin right; on 'stronger' the ₹ pan swings
//                               down on one overshoot (the rupee now weighs more); on '₹90' the ₹ coin swells a notch
//  5 'each dollar … fewer'      the balance slides away, an exchange slot snaps in, the $ coin drops into it and ₹
//                               discs stack out below — 18 of them against a dotted outline of the old 19 (exactly
//                               90 : 95); on 'fewer' the missing 19th disc appears as a full red dotted
//                               disc, lifts clear of the stack and blinks — the gap reads muted
//  6 'your gain shrank'         $ +16.7% lands on a green bar; on 'but' it steps down to a heading; a gold bar starts
//                               at the same length and on 'shrank' shrinks to scale (10.5 / 16.7), ₹ +10.5% lands as
//                               the hero, the lost part left as a red dashed outline — then the still read
// props: logo, usd, inr (figures:…), explain, kinetic, ground, spill · anchors: see header
'use strict';
E.shot('ExplainFx', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 11;
  const PV = [478, 470], ARM = 280, STR = 170, DC = 150;
  const SL = [328, 360, 300, 270], MOUTH = [478, SL[1] + SL[3] - 24], BASE = 1150, DH = 18, NEW = 18, OLD = 19;
  const BX = 200, BW = 640, BY1 = 600, BY2 = 900, RATIO = p.inr.value / p.usd.value;
  const pct = (v, k) => '+' + E.figText({ ...v, unit: '%', dp: 1 }, k);
  let bal, beam, pans, post, cD, cR, slab, ghost, discs, gap, logo, usdHero, usdHead, barG, barR, lost, inrHero, cD2, cR2;
  const panXY = (th, side) => { const a = th * Math.PI / 180, s = side < 0 ? -1 : 1; return [PV[0] + s * ARM * Math.cos(a), PV[1] + s * ARM * Math.sin(a) + STR] };
  return {
    win: [T - 0.05, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.04]],
    fast: [],
    events: [T, at.rupee, at.stronger, at.ninety, at.so, at.drop, at.brings, at.brings + 0.5, at.fewer, at.google, at.well, at.but, at.shrank, at.shrank + 0.4],
    capModes: K.dark(T - 0.1, N + 0.3),
    build() {
      // ---- the balance (pinned post; the beam is the only thing that moves)
      bal = E.el(`<div data-asset="fx-balance" class="abs" style="left:0;top:0;width:1080px;height:1300px"></div>`);
      post = E.el(`<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1300">
        <ellipse cx="${PV[0]}" cy="1000" rx="170" ry="26" fill="#1b1e26"/><rect x="${PV[0] - 120}" y="972" width="240" height="30" rx="12" fill="#2b2f3a"/>
        <rect x="${PV[0] - 10}" y="${PV[1]}" width="20" height="${980 - PV[1]}" rx="8" fill="#8a909e"/>
        <circle cx="${PV[0]}" cy="${PV[1]}" r="20" fill="#cfd4de"/></svg>`);
      beam = E.el(`<div class="abs" style="left:${PV[0] - ARM - 14}px;top:${PV[1] - 9}px;width:${2 * ARM + 28}px;height:18px;border-radius:9px;background:linear-gradient(180deg,#e9edf5,#9aa1b0);transform-origin:${ARM + 14}px 9px"></div>`);
      pans = [-1, 1].map(() => E.el(`<svg class="abs" style="left:0;top:0;overflow:visible" width="240" height="${STR + 40}">
        <path d="M120 0 L20 ${STR} M120 0 L220 ${STR}" stroke="rgba(220,226,238,.7)" stroke-width="3"/>
        <path d="M0 ${STR} H240 Q 220 ${STR + 34} 120 ${STR + 34} Q 20 ${STR + 34} 0 ${STR}Z" fill="#c9ced8"/></svg>`));
      bal.append(post, beam, ...pans);
      cD = K.coin(ctx.uid + 'd', DC, 'dollar-coin'); cR = K.coin(ctx.uid + 'r', DC);
      // ---- the exchange slot and the ₹ stack
      slab = E.el(`<div data-asset="fx-slot" class="abs" style="left:${SL[0]}px;top:${SL[1]}px;width:${SL[2]}px;height:${SL[3]}px;border-radius:40px;background:linear-gradient(160deg,#3a3f4c,#14161c 60%);box-shadow:0 2px 0 rgba(255,255,255,.18) inset,0 0 0 1px rgba(255,255,255,.08),0 40px 80px rgba(0,0,0,.6)">
        <div class="abs" style="left:${SL[2] / 2 - 80}px;top:20px;width:160px;height:14px;border-radius:7px;background:#000;box-shadow:0 1px 0 rgba(255,255,255,.2)"></div>
        <svg class="abs" style="left:${SL[2] / 2 - 90}px;top:70px" width="180" height="110" viewBox="0 0 180 110"><path d="${K.DOLLAR}" transform="translate(40,55) scale(.62)" fill="none" stroke="#7fd6b0" stroke-width="12" stroke-linecap="round"/>
          <path d="M78 55 H112 M100 43 L112 55 L100 67" stroke="rgba(255,255,255,.6)" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="${K.RUPEE}" transform="translate(146,55) scale(.62)" fill="none" stroke="#f4cd55" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></svg>
        <div class="abs" style="left:${SL[2] / 2 - 100}px;top:${SL[3] - 34}px;width:200px;height:16px;border-radius:8px;background:#000"></div></div>`);
      ghost = E.el(`<svg data-asset="old-stack" class="abs" style="left:${478 - 100}px;top:${BASE - OLD * DH - 10}px;overflow:visible" width="200" height="${OLD * DH + 30}">
        <rect x="6" y="2" width="188" height="${OLD * DH + 10}" rx="22" fill="none" stroke="rgba(244,205,85,.7)" stroke-width="4" stroke-dasharray="10 10"/></svg>`);
      discs = [];
      for (let k = 0; k < NEW; k++) discs.push(E.el(`<div class="abs" style="left:${478 - 90}px;top:${BASE - (k + 1) * DH - 6}px;width:180px;height:${DH + 12}px;border-radius:50%;background:linear-gradient(180deg,#fff0b8,#f4cd55 35%,#b98420);box-shadow:0 2px 0 #7d5010"></div>`));
      const stack = E.el(`<div data-asset="rupee-stack" class="abs" style="left:${478 - 90}px;top:${BASE - NEW * DH - 6}px;width:180px;height:${NEW * DH + 12}px"></div>`);
      discs.forEach((d, k) => { d.style.left = '0px'; d.style.top = `${(NEW - k - 1) * DH}px`; stack.appendChild(d) }); discs.stack = stack;
      // the missing 19th disc: a full disc in red dots, same size as the others, lifted above the stack on 'fewer'
      gap = E.el(`<svg data-asset="missing-disc" class="abs" style="left:${478 - 100}px;top:${BASE - OLD * DH - 10}px;overflow:visible;opacity:0" width="200" height="${DH + 20}">
        <ellipse cx="100" cy="${(DH + 20) / 2}" rx="92" ry="${DH / 2 + 6}" fill="rgba(255,59,48,.5)" stroke="#ff6a5e" stroke-width="7" stroke-dasharray="2 9" stroke-linecap="round" style="filter:drop-shadow(0 0 14px rgba(255,59,48,.8))"/></svg>`);
      // ---- the result
      logo = E.el(`<img src="${E.asset(p.logo)}" class="abs" style="left:${BX - 90}px;top:290px;width:220px;height:74px;object-fit:contain;object-position:0 50%">`);
      usdHero = E.el(`<div class="abs" style="left:${BX - 70}px;top:400px;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:${E.T.gainHi};white-space:nowrap"></div>`);
      usdHead = E.el(`<div class="abs" style="left:${BX - 90}px;top:470px;font-size:${K.HEAD}px;font-weight:600;letter-spacing:-.035em;line-height:1;color:#9aa3b5;white-space:nowrap">$ ${pct(p.usd, 1)}</div>`);
      barG = E.el(`<div data-asset="gain-bar" class="abs" style="left:${BX}px;top:${BY1}px;width:${BW}px;height:40px;border-radius:12px;background:${E.T.gainHi};transform-origin:0 50%"></div>`);
      barR = E.el(`<div data-asset="gain-bar-rupee" class="abs" style="left:${BX}px;top:${BY2}px;width:${BW}px;height:40px;border-radius:12px;background:#f4cd55;transform-origin:0 50%"></div>`);
      lost = E.el(`<div class="abs" style="left:${BX + BW * RATIO}px;top:${BY2}px;width:${BW * (1 - RATIO)}px;height:40px;border-radius:12px;border:4px dashed #ff4a3d;box-sizing:border-box;opacity:0"></div>`);
      inrHero = E.el(`<div class="abs" style="left:${BX - 70}px;top:700px;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:#ffffff;white-space:nowrap"></div>`);
      cD2 = K.coin(ctx.uid + 'd2', 76, 'dollar-coin'); cR2 = K.coin(ctx.uid + 'r2', 76);
      cam.append(bal, cD.el, cR.el, ghost, discs.stack, gap, slab, logo, usdHero, usdHead, barG, lost, barR, inrHero, cD2.el, cR2.el);
    },
    render(t) {
      K.fade(layer, t, T, N);
      // ---- step 4: the balance
      const bOut = E.eIO(E.P(t, at.so, at.so + 0.4));
      K.snapIn(bal, t, T + 0.02, { dy: 40, dur: 0.36, out: at.so, ox: -260, outDur: 0.4 });
      const th = E.lerp(-8, 8, E.eBack(E.P(t, at.stronger, at.stronger + 0.6)));
      E.css(beam, { transform: `rotate(${th}deg)` });
      [-1, 1].forEach((s, j) => { const [x, y] = panXY(th, s); E.css(pans[j], { transform: `translate(${x - 120}px,${y - STR}px)` }) });
      const [dx, dy] = panXY(th, -1), [rx, ry] = panXY(th, 1);
      const dIn = E.eBack(E.P(t, T + 0.2, T + 0.55)), rIn = E.eBack(E.P(t, at.rupee, at.rupee + 0.35));
      const sw = E.eBack(E.P(t, at.ninety, at.ninety + 0.4));
      // step 5: the $ coin leaves its pan for the slot (ease-in drop), the ₹ coin leaves with the balance
      const go = E.P(t, at.drop - 0.1, at.drop + 0.4), gk = E.eIO(go);
      const bx = dx, by = dy - DC / 2 + 2 - (1 - dIn) * 120;
      const gx = E.lerp(bx, MOUTH[0], gk), gy = E.lerp(by, SL[1] + 26, gk) - 160 * Math.sin(Math.PI * gk);
      cD.set({ x: gx, y: gy, scale: E.lerp(1, .55, gk), o: E.eOut(E.P(t, T + 0.2, T + 0.35)) * (1 - E.eIO(E.P(t, at.drop + 0.3, at.drop + 0.42))), flip: 1, from: 'D', to: 'D', shadowA: .5 });
      cR.set({ x: rx - 260 * bOut, y: ry - DC / 2 + 2 - (1 - rIn) * 120, scale: E.lerp(1, 1.12, sw), o: E.eOut(E.P(t, at.rupee, at.rupee + 0.15)) * (1 - bOut), shadowA: .5 });
      // ---- step 5: slot, the old stack outline, 18 discs against 19
      const sOut = at.google;
      K.snapIn(slab, t, at.so + 0.15, { dx: 200, dur: 0.3, out: sOut, oy: -40, outDur: 0.35 });
      K.snapIn(ghost, t, at.drop + 0.25, { dy: 0, s0: 1.04, dur: 0.3, out: sOut, outDur: 0.35 });
      discs.forEach((d, k) => {
        const t0 = at.brings + k * 0.045, kk = K.LAND(E.P(t, t0, t0 + 0.2));
        const fallFrom = MOUTH[1] - (BASE - (k + 1) * DH);
        E.css(d, { opacity: E.eOut(E.P(t, t0, t0 + 0.08)), transform: `translateY(${(1 - kk) * fallFrom}px)` });
      });
      E.css(discs.stack, { opacity: E.eOut(E.P(t, at.brings, at.brings + 0.1)) * (1 - E.eIO(E.P(t, sOut, sOut + 0.35))), filter: `blur(${E.eIO(E.P(t, sOut, sOut + 0.35)) * 10}px)` });
      // the missing disc: fades up in its slot, lifts 90 px clear of the stack on one overshoot, blinks (2 soft pulses)
      const gp = E.eOut(E.P(t, at.fewer, at.fewer + 0.2)), lf = E.eBack(E.P(t, at.fewer + 0.08, at.fewer + 0.48));
      const bl = t > at.fewer + 0.48 ? .8 + .2 * Math.cos(Math.min(2, (t - at.fewer - 0.48) * 2.4) * 2 * Math.PI) : 1;
      E.css(gap, { opacity: gp * bl * (1 - E.eIO(E.P(t, sOut, sOut + 0.35))), transform: `translateY(${-90 * lf}px) scale(${E.lerp(1, 1.08, lf)})` });
      // ---- step 6: the result
      K.snapIn(logo, t, at.google, { dx: -40, dur: 0.3 });
      const u = E.eOut(E.P(t, at.well, at.well + 0.4));
      usdHero.textContent = '$ ' + pct(p.usd, u);
      K.snapIn(usdHero, t, at.well - 0.04, { dy: 24, dur: 0.3, out: at.but, oy: 40, os: .8, outDur: 0.22 });
      K.snapIn(usdHead, t, at.but + 0.18, { dy: -16, dur: 0.3 });
      const g = K.SNAP(E.P(t, at.well, at.well + 0.45));
      E.css(barG, { transform: `scaleX(${g})`, opacity: g > 0 ? 1 : 0 });
      const r0 = K.SNAP(E.P(t, at.but + 0.2, at.but + 0.6)), sh = E.eIO(E.P(t, at.shrank, at.shrank + 0.5));
      E.css(barR, { transform: `scaleX(${r0 * E.lerp(1, RATIO, sh)})`, opacity: r0 > 0 ? 1 : 0 });
      E.css(lost, { opacity: E.eOut(E.P(t, at.shrank + 0.3, at.shrank + 0.6)) });
      inrHero.textContent = '₹ ' + pct(p.inr, 1);
      K.snapIn(inrHero, t, at.shrank + 0.3, { dy: 24, dur: 0.32 });
      const c1 = E.eBack(E.P(t, at.well, at.well + 0.35)), c2 = E.eBack(E.P(t, at.but + 0.2, at.but + 0.55));
      cD2.set({ x: BX - 50, y: BY1 + 20, scale: Math.max(0.01, c1), o: E.eOut(E.P(t, at.well, at.well + 0.15)), flip: 1, from: 'D', to: 'D', shadowA: .4 });
      cR2.set({ x: BX - 50, y: BY2 + 20, scale: Math.max(0.01, c2), o: E.eOut(E.P(t, at.but + 0.2, at.but + 0.35)), shadowA: .4 });
    },
  };
});
