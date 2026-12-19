// @shot {"props": ["tag", "logo", "paid", "usd", "explain", "kinetic"], "anchors": ["in", "swap", "shares", "level", "notes", "rate", "pay", "zoom", "rise", "newprice", "mark"]}
// EXPLAIN 1–3 (T35) on the white cyc — the worked example, one visual change per spoken step, readable muted:
//  0 opening step      the Google mark lands first — no source headline on screen (T36)
//  1 '10 Google shares'    ten share tiles land in a pinned 2×5 grid, 2 frames apart (count them: 10)
//    '$240'                a dashed price floor draws under the grid as the price is said; on 'dollars' a $ coin
//                          the size of a tile rolls in under it (the voice says the number, the screen never does)
//  2 'dollar at ₹95'       a stack of ₹ notes the width of the grid slides in; the $ coin slides onto it and on
//                          'ninety-five' flips to ₹; on 'rupees' the stack + coin become YOU PAY ₹2,28,000 in place
//  3 'Google rises'        two stepped zoom pushes (spec (c) curve), the grid lifts one notch off its floor on green
//                          pillars, ₹2,28,000 steps down to a tag beside the notes, $ +16.7% counts up; on '$280' a
//                          green dashed line draws at the new price level — then a still read
// props: tag, logo, headline? (unused under T36), paid (figures:…), usd (figures:…), explain, kinetic, ground
// anchors: in, swap, shares, level, notes, rate, pay, zoom, rise
'use strict';
E.shot('ExplainBuy', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 12;
  const DY = 110, GX = 110, GY = 460 + DY, TS = 128, GAP = 24, FLOOR = 756 + DY, LIFT = 46;   // DY centres the group
  const GW = 5 * TS + 4 * GAP, NW = 720, SY = 905 + DY, PAYY = 800 + DY, HY = 895 + DY, MK = [GX + TS / 2, FLOOR + 84], ON = [GX + GW / 2, SY + 46];
  const COLS = ['#4285f4', '#ea4335', '#fbbc05', '#34a853'];
  const Z1 = at.zoom, Z2 = at.rise;
  const pct = (v, k) => '+' + E.figText({ ...v, unit: '%', dp: 1 }, k);
  let mark, tag, head, logo, tiles, floor, newp, pillars, notes, pay, hero, paidTag, usd;
  return {
    win: [T - 0.05, N + 0.4],
    // spec (c), re-timed: two pushes on its ease-in-out, each 0.4 s, then a long still read (one zoom direction)
    keys: [[T, 478, 860, 1.0], [Z1, 478, 860, 1.0], [Z1 + 0.4, 478, 860, 1.04], [Z2, 478, 860, 1.04], [Z2 + 0.4, 478, 860, 1.08], [N, 478, 860, 1.085]],
    fast: [],
    events: [T, at.swap, at.shares, at.shares + 0.5, at.level, at.mark, at.notes, at.notes + 0.3, at.rate, at.pay, Z1, Z2, Z2 + 0.6, at.newprice],
    build() {
      tag = E.el(`<div class="abs" style="left:${GX}px;top:${300 + DY}px;font-size:${K.TAG}px;font-weight:600;letter-spacing:.14em;color:var(--sub)">${E.esc(p.tag)}</div>`);
      // no source headline on screen (T36): the explainer opens straight on the example
      if (p.headline) head = E.el(`<div data-asset="source-headline" class="abs" style="left:${GX}px;top:${356 + DY}px;width:760px;height:298px;border-radius:18px;overflow:hidden;background:#fff;box-shadow:0 30px 60px rgba(13,18,34,.18)">
        <img src="${E.asset(p.headline)}" style="width:760px;height:298px;object-fit:cover;object-position:0 0"></div>`);
      logo = E.el(`<img src="${E.asset(p.logo)}" class="abs" style="left:${GX}px;top:${350 + DY}px;width:250px;height:84px;object-fit:contain;object-position:0 50%">`);
      tiles = [];
      for (let i = 0; i < 10; i++) {
        const r = Math.floor(i / 5), c = i % 5;
        tiles.push(E.el(`<div data-asset="google-share" class="abs" style="left:${GX + c * (TS + GAP)}px;top:${GY + r * (TS + GAP)}px;width:${TS}px;height:${TS}px;border-radius:30px;background:${COLS[i % 4]};box-shadow:0 14px 26px rgba(13,18,34,.18),0 2px 0 rgba(255,255,255,.35) inset">
          <svg class="abs" style="left:28px;top:30px" width="72" height="68" viewBox="0 0 72 68"><path d="M6 56 L26 36 L40 46 L66 14" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`));
      }
      floor = E.el(`<svg data-asset="price-floor" class="abs" style="left:${GX - 14}px;top:${FLOOR - 4}px;overflow:visible" width="770" height="8"><path d="M0 4 H762" stroke="var(--ink)" stroke-width="5" stroke-dasharray="16 12" stroke-linecap="round"/></svg>`);
      newp = E.el(`<svg data-asset="new-price" class="abs" style="left:${GX - 14}px;top:${FLOOR - LIFT - 10}px;overflow:visible" width="770" height="14"><path d="M0 7 H762" stroke="${E.T.gain}" stroke-width="6" stroke-dasharray="16 12" stroke-linecap="round"/></svg>`);
      pillars = E.el(`<div data-asset="rise-pillars" class="abs" style="left:${GX}px;top:${FLOOR - LIFT - 12}px;width:${5 * TS + 4 * GAP}px;height:${LIFT + 12}px"></div>`);
      for (let c = 0; c < 5; c++) pillars.appendChild(E.el(`<div class="abs" style="left:${c * (TS + GAP) + TS / 2 - 14}px;top:0px;width:28px;height:${LIFT + 12}px;border-radius:8px;background:${E.T.gain};transform-origin:50% 100%"></div>`));
      // ₹ notes, the width of the tile grid: lavender paper, inner frame, watermark, security thread, a ₹ at the end
      notes = E.el(`<div data-asset="rupee-notes" class="abs" style="left:${GX}px;top:${SY}px;width:${GW}px;height:136px;transform-origin:50% 50%"></div>`);
      for (let i = 0; i < 5; i++) notes.appendChild(E.el(`<div class="abs" style="left:${i * 4}px;top:${28 - i * 7}px;width:${NW}px;height:100px;border-radius:10px;overflow:hidden;background:linear-gradient(90deg,#b4a7d8,#d8cff0 42%,#c2b5e2);box-shadow:0 6px 14px rgba(13,18,34,.2)">
          <div class="abs" style="left:8px;top:8px;width:${NW - 20}px;height:80px;border-radius:6px;border:2px solid rgba(74,52,130,.38)"></div>
          <div class="abs" style="left:36px;top:18px;width:64px;height:64px;border-radius:50%;background:radial-gradient(closest-side,rgba(74,52,130,.32),rgba(74,52,130,.08))"></div>
          <div class="abs" style="left:150px;top:0;width:6px;height:100px;background:repeating-linear-gradient(180deg,rgba(52,40,96,.65) 0 8px,rgba(0,0,0,0) 8px 14px)"></div>
          ${[0, 1, 2].map(j => `<div class="abs" style="left:${190 + j * 40}px;top:${30 + j * 14}px;width:${[150, 110, 130][j]}px;height:6px;border-radius:3px;background:rgba(74,52,130,.3)"></div>`).join('')}
          <svg class="abs" style="left:${NW - 96}px;top:14px;overflow:visible" width="72" height="72" viewBox="-60 -60 120 120"><path d="${K.RUPEE}" fill="none" stroke="#4a3482" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`));
      pay = E.el(`<div class="abs" style="left:${GX}px;top:${PAYY}px;font-size:${K.HEAD}px;font-weight:600;letter-spacing:-.03em;line-height:1;color:var(--ink)">YOU PAY</div>`);
      hero = E.el(`<div class="abs" style="left:${GX - 6}px;top:${HY}px;transform-origin:30% 50%;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:var(--ink);white-space:nowrap"></div>`);
      paidTag = E.el(`<div class="abs" style="left:${GX}px;top:${PAYY + 30}px;font-size:${K.TAG}px;font-weight:600;letter-spacing:.06em;color:var(--sub);white-space:nowrap"></div>`);
      usd = E.el(`<div class="abs" style="left:${GX - 6}px;top:${HY}px;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:${E.T.gain};white-space:nowrap"></div>`);
      mark = K.coin(ctx.uid + 'm', TS, 'dollar-coin');   // tile size: one share's price
      cam.append(...[tag, head, logo].filter(Boolean), floor, newp, pillars, ...tiles, notes, pay, hero, paidTag, usd, mark.el);
    },
    render(t) {
      K.fade(layer, t, T, N);
      K.snapIn(tag, t, T + 0.02, { dx: -30, dur: 0.26 });
      // step 0 — the source, then Google
      if (head) K.snapIn(head, t, T + 0.02, { dx: 120, dur: 0.28, out: at.swap, oy: -60, os: .9, outDur: 0.32 });
      K.snapIn(logo, t, head ? at.swap + 0.12 : T + 0.08, { dx: 60, dur: 0.3 });
      // step 1 — ten tiles land 2 frames apart (one overshoot each); they lift together on 'rises'
      const lift = E.eBack(E.P(t, Z2, Z2 + 0.42));
      // the source tag and the Google mark ride up with the grid, so the lifted top row never clips the mark's 'g' (critic v2-2)
      E.css(tag, { top: `${300 + DY - lift * LIFT}px` }); E.css(logo, { top: `${350 + DY - lift * LIFT}px` });
      tiles.forEach((el, i) => {
        const t0 = at.shares + i * 0.08, k = E.eBack(E.P(t, t0, t0 + 0.28));
        E.css(el, { opacity: E.eOut(E.P(t, t0, t0 + 0.14)), transform: `translateY(${(1 - k) * -70 - lift * LIFT}px) scale(${E.lerp(.75, 1, k)})`, filter: `blur(${(1 - E.eOut(E.P(t, t0, t0 + 0.2))) * 8}px)` });
      });
      const fl = K.SNAP(E.P(t, at.level, at.level + 0.5));
      E.css(floor, { clipPath: `inset(0 ${((1 - fl) * 100).toFixed(2)}% 0 0)`, opacity: fl > 0 ? 1 : 0 });
      E.css(pillars, { opacity: E.eOut(E.P(t, Z2, Z2 + 0.2)) });
      const np = K.SNAP(E.P(t, at.newprice, at.newprice + 0.5));
      E.css(newp, { clipPath: `inset(0 ${((1 - np) * 100).toFixed(2)}% 0 0)`, opacity: np > 0 ? 1 : 0 });
      [...pillars.children].forEach((c, i) => { const k = E.eBack(E.P(t, Z2 + i * 0.03, Z2 + 0.42 + i * 0.03)); E.css(c, { transform: `scaleY(${Math.max(0, k)})`, opacity: k > 0.01 ? 1 : 0 }) });
      // the $ coin (one share's price) rolls in under the floor; on 'dollar' the ₹ notes slide in and the coin slides onto
      // them; on 'ninety-five' it flips to ₹; on 'rupees' stack + coin become YOU PAY ₹2,28,000 in the same place
      const mk = E.eOut(E.P(t, at.mark, at.mark + 0.45)), on = E.eIO(E.P(t, at.notes + 0.3, at.notes + 0.75));
      const fz = E.eIO(E.P(t, at.rate, at.rate + 0.3)), m = E.eIO(E.P(t, at.pay, at.pay + 0.3));
      const mx = E.lerp(E.lerp(GX - 200, MK[0], mk), ON[0], on), my = E.lerp(MK[1], ON[1], on) - 70 * Math.sin(Math.PI * on);
      mark.set({ x: E.lerp(mx, GX + 50, m), y: E.lerp(my, HY + 80, m), scale: E.lerp(1, .6, m), rot: E.lerp(-360, 0, mk) + 360 * on, flip: fz, from: 'D', to: 'R',
        o: E.eOut(E.P(t, at.mark, at.mark + 0.15)) * (1 - E.eIO(E.P(t, at.pay + 0.12, at.pay + 0.32))), shadowA: .25 });
      E.css(notes, { opacity: E.eOut(E.P(t, at.notes, at.notes + 0.15)) * (1 - m), transform: `scale(${E.lerp(1, .94, m)})`, filter: `blur(${m * 14}px)` });
      [...notes.children].forEach((c, i) => K.snapIn(c, t, at.notes + i * 0.06, { dx: -90, dur: 0.24 }));
      K.snapIn(pay, t, at.pay, { dy: 16, dur: 0.3, out: Z2, oy: -20 });
      const cu = E.eOut(E.P(t, at.pay, at.pay + 0.4));
      hero.textContent = E.figText({ ...p.paid, currency: 'INR', dp: 0 }, cu);
      K.snapIn(hero, t, at.pay + 0.06, { s0: 1.06, dur: 0.32, out: Z2 - 0.02, oy: 30, os: .9, outDur: 0.2 });
      // step 3 — the paid figure steps up to a tag where YOU PAY stood; the dollar gain counts up after the zoom push lands
      paidTag.textContent = E.figText({ ...p.paid, currency: 'INR', dp: 0 }, 1);
      K.snapIn(paidTag, t, Z2 + 0.1, { dx: -20, dur: 0.3 });
      const ug = E.eOut(E.P(t, Z2 + 0.28, Z2 + 0.8));
      usd.textContent = '$ ' + pct(p.usd, ug);
      K.snapIn(usd, t, Z2 + 0.26, { dy: 24, dur: 0.3 });
    },
  };
});
