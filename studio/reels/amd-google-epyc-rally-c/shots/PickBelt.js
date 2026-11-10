// @shot {"props": [], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd"]}
// PickBelt — rows 3–4, the second frames of variant C (and the reel's signature). The same belt keeps running.
//   surge    the hook is carried off left; Sundar Pichai rides in on a plate and GOOGLE (814 px) slides in after it
//   "makes"  Google's mark sticks onto the plate (word on object)
//   "own" / "AI" / "chips"  three TPU packages drop onto the belt, one per word; OWN · AI · CHIPS slide along the rail
//   GOOGLE and the rail words recede first; then a second belt — AMD's, carrying the fund's holdings and the AMD
//   package — rolls in across the top half (split-screen) and BUT lands between the two belts
//   "still"  the AMD package lifts on its belt and heats
//   "picked" PICKED lands top-left; the package is lifted off AMD's belt and dropped onto Google's, in front of the TPUs
//   "AMD"    the halves collide: AMD's belt is knocked out right and AMD drops in huge with Lisa Su (holding the chip)
//            seen through its letters; GOOGLE CLOUD TPU 8tx slides along the rail; the package's heat breathes.
'use strict';
E.shot('PickBelt', ctx => {
  const { at, cam } = ctx, { P, lerp, css } = E, FB = E.fb, cv = FB.cv;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const tG = at.google, tMK = at.makes, tOWN = at.own, tAI = at.ai, tCH = at.chips, tBUT = at.but, tST = at.still, tPK = at.picked, tAM = at.amd;
  const HOOKEND = T + .45, SURGE1 = T + .6;
  const GOUT = tBUT - .27, BIN = tBUT - .17, LIFT = tPK + .02, DROP0 = tPK + .1, LAND = tPK + .4, TAGIN = tAM + .26;
  const BY = FB.BY, YB = BY + 105, YBACK = BY + 70, TOPBY = 580, TYB = TOPBY + 105;
  const GW = { cx: 478, cy: 760, sc: .99 }, BUTP = { cx: 679, cy: 970, sc: .78 }, PKD = { cx: 300, cy: 378, sc: .6 }, AM2 = { cx: 478, cy: 700, sc: 1.58 };
  const TPX = [480, 640, 800], TPT = [tOWN - .03, tAI - .03, tCH - .03];

  let root, beltC, bg, topG, topC, tg, plate, gstk, gEl, tpus = [], rail, railW = [], butEl, pkEl, amdEl, tag, pkg;
  const uP = () => 230 + FB.S(SURGE1);

  return {
    win: [T, N + .45],
    keys: [[T, 478, 860, 1.0], [N + .45, 478, 860, 1.0]],
    fast: [[T, T + .5]],
    events: [T, tG - .14, tG, tMK, tOWN, tAI, tCH, tCH + .27, GOUT, BIN, tBUT, tBUT + .3, tST, tPK, LAND, tAM, tAM + .2, TAGIN, tAM + .62],
    build() {
      beltC = E.el(`<canvas class="abs" data-asset="fund-belt" width="1080" height="320" style="left:0;top:${BY - 60}px;width:1080px;height:320px"></canvas>`);
      bg = beltC.getContext('2d');
      plate = E.el(`<div class="abs" data-asset="google-plate" style="left:0;top:0;width:240px;height:240px;border-radius:50%;background-image:url('${E.asset('assets/photo-sundar-pichai.jpg')}');background-size:150% auto;background-position:50% 18%;box-shadow:0 0 0 7px ${FB.C.type},0 0 0 9px rgba(12,36,49,.6),0 22px 34px rgba(2,10,14,.55)"></div>`);
      gstk = E.el(`<div class="abs" data-asset="google-sticker" style="left:0;top:0;width:150px;height:62px;border-radius:12px;background:linear-gradient(170deg,#F2FAF8,#D5E6E3);box-shadow:0 8px 18px rgba(2,10,14,.5);transform-origin:50% 50%;opacity:0"><img data-asset="logo-google" src="${E.asset('assets/logo-google.png')}" style="position:absolute;left:14px;top:12px;width:122px;height:auto;filter:brightness(0);opacity:.82"></div>`);
      gEl = FB.word('GOOGLE', 'google-type', `color:transparent;-webkit-background-clip:text;background-clip:text;background-image:${FB.typeFill()};opacity:0`);
      tpus = TPX.map((x, i) => FB.pkgEl({ w: 150, kind: 'tpu', asset: 'tpu-package' }));
      rail = E.el(`<div class="abs" style="left:0;top:${BY + FB.BD}px;width:1080px;height:${FB.RH}px;overflow:hidden"><div style="position:absolute;left:92px;top:0;white-space:pre;font-family:Inter,sans-serif;font-weight:650;line-height:${FB.RH}px;color:${FB.C.type}">${['OWN', 'AI', 'CHIPS'].map((w, i) => `<span data-asset="${['rail-own', 'rail-ai', 'rail-chips'][i]}" style="display:inline-block;margin-right:24px;font-size:64px;letter-spacing:.04em;opacity:0;text-shadow:0 2px 10px rgba(0,0,0,.45)">${w}</span>`).join('')}<span data-asset="tpu-tag" style="position:absolute;left:0;top:0;font-size:28px;letter-spacing:.14em;opacity:0">GOOGLE CLOUD TPU 8tx</span></div></div>`);
      railW = [...rail.querySelectorAll('span')]; tag = railW.pop();
      topG = E.el(`<div class="abs" data-asset="amd-belt" style="left:0;top:0;width:1080px;height:1920px;will-change:transform"></div>`);
      topC = E.el(`<canvas class="abs" width="1080" height="320" style="left:0;top:${TOPBY - 60}px;width:1080px;height:320px"></canvas>`);
      tg = topC.getContext('2d'); topG.append(topC);
      butEl = FB.word('BUT', 'seam-but', `color:transparent;-webkit-background-clip:text;background-clip:text;background-image:${FB.typeFill()};opacity:0`);
      pkEl = FB.word('PICKED', 'picked-type', `color:transparent;-webkit-background-clip:text;background-clip:text;background-image:${FB.typeFill()};opacity:0`);
      amdEl = FB.word('AMD', 'photo-type-amd', `color:transparent;-webkit-background-clip:text;background-clip:text;background-image:linear-gradient(180deg,rgba(232,244,241,.08),rgba(12,36,49,.34)),url('${E.asset('assets/photo-lisa-su.jpg')}');background-size:100% 100%,720px auto;background-position:0 0,170px -26px;-webkit-text-stroke:3px rgba(232,244,241,.9);opacity:0`);
      pkg = FB.pkgEl({ w: 200, kind: 'cpu', asset: 'amd-package' });
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      root.append(gEl, amdEl, topG, butEl, pkEl, beltC, plate, gstk, ...tpus.map(p => p.el), pkg.el, rail);
      cam.append(root);
    },
    render(t) {
      const S = FB.S(t);
      root.style.opacity = (1 - cv.exitE(P(t, N, N + .4))).toFixed(3);   // hands over to row 5
      // ---- Google's belt (the same belt; drawn here once the hook's layer has gone)
      const heatB = cv.expo(P(t, LAND, LAND + .15)) * (.6 + .15 * Math.sin(t * 6));
      const pkx = 560 - (S - FB.S(LAND));
      FB.drawBelt(bg, S, { heat: t > LAND ? heatB : 0, hx: pkx });
      beltC.style.opacity = t < HOOKEND - .01 ? 0 : 1;

      // ---- Sundar Pichai's plate rides in with the surge; Google's mark sticks on it on "makes"
      const plx = uP() - S;
      css(plate, { transform: `translate(${(plx - 120).toFixed(1)}px,${(YB - 10 - 240).toFixed(1)}px)` });
      if (t >= tMK - .04) {
        const u = P(t, tMK - .04, tMK + .12), k = cv.land(u);
        css(gstk, { opacity: cv.fade(P(t, tMK - .04, tMK + .03)).toFixed(3), transform: `translate(${(plx + 46).toFixed(1)}px,${(YB - 52).toFixed(1)}px) rotate(${lerp(-16, -6, k).toFixed(2)}deg) scale(${lerp(1.4, 1, k).toFixed(4)})` });
      } else gstk.style.opacity = 0;

      // ---- GOOGLE: lateral slide in (lands on "Google"), recedes before BUT
      if (t >= tG - .36 && t < GOUT + .2) {
        const k = cv.quint(P(t, tG - .36, tG)), out = cv.exitE(P(t, GOUT, GOUT + .18));
        FB.place(gEl, GW.cx + 900 * (1 - k) - 8 * Math.max(0, t - tG), GW.cy, GW.sc * (1 - .03 * out));
        gEl.style.opacity = (cv.fade(P(t, tG - .36, tG - .22)) * (1 - out)).toFixed(3);
        gEl.style.filter = `blur(${(8 * out).toFixed(2)}px) ${FB.shade}`;
      } else gEl.style.opacity = 0;

      // ---- TPU packages drop onto the belt on "own" / "AI" / "chips", then ride the belt crawl
      tpus.forEach((q, i) => {
        const t0 = TPT[i];
        if (t < t0) { q.el.style.opacity = 0; return }
        const u = P(t, t0, t0 + .2), k = cv.land(u);
        const x = TPX[i] - (S - FB.S(t0));
        FB.placePkg(q, x, YBACK, lerp(1.08, 1, cv.soft(u)), 0, 170 * (1 - k));
        q.el.style.opacity = cv.fade(P(t, t0, t0 + .08)).toFixed(3);
        q.el.style.filter = `blur(${(8 * (1 - cv.blurE(P(t, t0, t0 + .13)))).toFixed(2)}px)`;
        q.sh.style.opacity = k.toFixed(3);
      });

      // ---- rail: OWN · AI · CHIPS (mask), recede before BUT; GOOGLE CLOUD TPU 8tx after "AMD"
      const RIN = [tOWN, tAI, tCH];
      railW.forEach((s, i) => {
        const k = cv.mask(P(t, RIN[i], RIN[i] + .22)), out = cv.exitE(P(t, GOUT + i * .03, GOUT + i * .03 + .15));
        css(s, { opacity: (t < RIN[i] ? 0 : cv.fade(P(t, RIN[i], RIN[i] + .11)) * (1 - out)).toFixed(3), transform: `translateX(${(80 * (1 - k) - 60 * out).toFixed(1)}px)` });
      });
      { const k = cv.mask(P(t, TAGIN, TAGIN + .22)); css(tag, { opacity: (t < TAGIN ? 0 : cv.fade(P(t, TAGIN, TAGIN + .11))).toFixed(3), top: '34px', transform: `translateX(${(70 * (1 - k)).toFixed(1)}px)` }) }

      // ---- AMD's belt: rolls in across the top half (split-screen), knocked out right on "AMD"
      const kin = cv.whip(P(t, BIN, BIN + .32)), kout = cv.accel(P(t, tAM - .02, tAM + .26));
      const gx = -1100 * (1 - kin) + 1150 * kout;
      topG.style.opacity = t < BIN || t > tAM + .3 ? 0 : 1;
      topG.style.transform = `translateX(${gx.toFixed(1)}px)`;
      const s2 = -20 * Math.max(0, t - BIN);
      if (t >= BIN && t <= tAM + .3) {
        FB.drawBelt(tg, s2, { heat: .5 * cv.ease(P(t, tST, tPK)) * (1 - P(t, LIFT, LIFT + .2)), hx: 560 - s2 });
        for (let n = -3; n <= 3; n++) if (n) FB.drawPkg(tg, 560 + n * 300 - s2, TYB - (TOPBY - 60), 170);
      }

      // ---- the AMD package: on AMD's belt → lifts on "still" → picked across to Google's belt → rides it
      let x, yb, rot = 0, sc = 1, lift = 0;
      const topX = 560 - s2 + gx;
      if (t < LIFT) { x = topX; yb = TYB; lift = 22 * cv.soft(P(t, tST, tST + .25)) }
      else if (t < DROP0) { x = topX; yb = TYB; lift = 22 + 26 * cv.heavy(P(t, LIFT, DROP0)) }
      else {
        const u = P(t, DROP0, LAND), kx = cv.sym(u), ky = cv.drop(u);
        const x0 = 560 + 20 * (DROP0 - BIN) - 1100 * (1 - cv.whip(P(DROP0, BIN, BIN + .32)));
        x = lerp(x0, pkx, kx); yb = lerp(TYB - 48, YB + 20, ky); rot = -8 * Math.sin(Math.PI * u);
        sc = lerp(1, 1.08, cv.soft(u)) * (t > LAND ? 1 + .04 * (1 - cv.land(P(t, LAND, LAND + .2))) : 1);
        if (t > LAND) x = pkx;
      }
      FB.placePkg(pkg, x, yb, sc, rot, lift);
      pkg.el.style.opacity = t < BIN ? 0 : 1;
      pkg.heat.style.opacity = (t < tST ? 0 : t < LAND ? .35 + .45 * P(t, tST, LAND) : .55 + .3 * Math.sin(t * 6)).toFixed(3);
      pkg.sh.style.opacity = t > DROP0 && t < LAND ? .3 : 1;

      // ---- BUT between the belts; PICKED top-left; AMD drops in huge with Lisa Su seen through the letters
      if (t >= tBUT - .02 && t < tPK + .16) {
        const u = P(t, tBUT - .02, tBUT + .18), out = cv.exitE(P(t, tPK - .04, tPK + .1));
        FB.place(butEl, BUTP.cx, BUTP.cy + 30 * out, BUTP.sc * lerp(1.22, 1, cv.soft(u)));
        butEl.style.opacity = (cv.fade(P(u, 0, .4)) * (1 - out)).toFixed(3);
        butEl.style.filter = `blur(${(10 * (1 - cv.blurE(u))).toFixed(2)}px) ${FB.shade}`;
      } else butEl.style.opacity = 0;
      if (t >= tPK - .02) {
        const u = P(t, tPK - .02, tPK + .18);
        FB.place(pkEl, PKD.cx, PKD.cy, PKD.sc * lerp(1.2, 1, cv.soft(u)));
        pkEl.style.opacity = cv.fade(P(u, 0, .4)).toFixed(3);
        pkEl.style.filter = `blur(${(10 * (1 - cv.blurE(u))).toFixed(2)}px) ${FB.shade}`;
      } else pkEl.style.opacity = 0;
      if (t >= tAM) {
        const u = P(t, tAM, tAM + .24), push = 1 + .015 * cv.ease(P(t, tAM + .3, N + .45));
        FB.place(amdEl, AM2.cx, AM2.cy - 70 * (1 - cv.land(u)), AM2.sc * lerp(1.06, 1, cv.soft(u)) * push);
        amdEl.style.opacity = cv.fade(P(u, 0, .45)).toFixed(3);
        amdEl.style.backgroundPosition = `0 0,${(170 - 14 * Math.max(0, t - tAM)).toFixed(1)}px -26px`;
        amdEl.style.filter = `blur(${(14 * (1 - cv.blurE(P(u, 0, .6)))).toFixed(2)}px) ${FB.shade}`;
      } else amdEl.style.opacity = 0;
    },
  };
});
