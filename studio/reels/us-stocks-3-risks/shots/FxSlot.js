// @shot {"props": ["tag", "logo", "usd", "inr"], "anchors": ["in", "google", "climb", "climbEnd", "board", "back", "shrink", "convert"]}
// Mint's currency example on the white cyc: the ₹ coin drops into a black exchange slab and comes out a bigger $ coin;
// ten Google share tiles step up and the dollar gain lands. The slab's own display flips (₹ side bulks up, $ side
// thins — direction only). The $ coin goes back in, a smaller ₹ coin comes out, the rupee gain lands beside the dimmed
// dollar one, the first bite fills, a conversion slip prints.
// props: tag, logo, usd (figures:…), inr (figures:…), ground · anchors: in, google, climb, climbEnd, board, back, shrink, convert
'use strict';
E.shot('FxSlot', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 9;
  const MX = 330, MY = 560, MW = 300, MH = 330, SLOT = [MX + MW / 2, MY + 22], TRAY = [MX + MW / 2, MY + MH - 20];
  const SEAT = [178, 1118], D = 130;
  const pct = (v, k) => '+' + E.figText({ ...v, unit: '%', dp: 1 }, k);
  let tag, logo, tiles, mach, barR, barD, coin, usdBig, usdSmall, inrBig, slip, arrow;
  return {
    win: [T - 0.05, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.04]],
    fast: [],
    events: [T, T + 0.7, at.google, at.climb, at.climbEnd, at.board, at.board + 0.7, at.back, at.back + 0.5, at.shrink, at.convert, at.convert + 0.9],
    build() {
      tag = E.el(`<div class="abs" style="left:110px;top:282px;font-size:${K.TAG}px;font-weight:600;letter-spacing:.14em;color:var(--sub)">${E.esc(p.tag)}</div>`);
      logo = E.el(`<img src="${E.asset(p.logo)}" class="abs" style="left:110px;top:338px;width:250px;height:84px;object-fit:contain;object-position:0 50%">`);
      tiles = E.el(`<div data-asset="google-shares" class="abs" style="left:392px;top:352px;width:470px;height:60px"></div>`);
      for (let i = 0; i < 10; i++) tiles.appendChild(E.el(`<div class="abs" style="left:${i * 46}px;top:8px;width:38px;height:38px;border-radius:10px;background:${['#4285f4', '#ea4335', '#fbbc05', '#34a853'][i % 4]};box-shadow:0 6px 12px rgba(13,18,34,.18)"></div>`));
      arrow = E.el(`<svg class="abs" style="left:392px;top:300px;overflow:visible" width="470" height="120"><path d="M0 100 L440 10" fill="none" stroke="${E.T.gain}" stroke-width="5" stroke-linecap="round" stroke-dasharray="8 10"/><path d="M420 4 L446 8 L434 32" fill="none" stroke="${E.T.gain}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
      mach = E.el(`<div data-asset="fx-slab" class="abs" style="left:${MX}px;top:${MY}px;width:${MW}px;height:${MH}px;border-radius:40px;background:linear-gradient(160deg,#2a2d35,#0b0c10 60%);box-shadow:0 2px 0 rgba(255,255,255,.08) inset,0 30px 60px rgba(13,18,34,.35),0 80px 120px rgba(13,18,34,.25)">
        <div class="abs" style="left:${MW / 2 - 70}px;top:16px;width:140px;height:12px;border-radius:6px;background:#000;box-shadow:0 1px 0 rgba(255,255,255,.15)"></div>
        <div data-asset="fx-board" class="abs" style="left:34px;top:60px;width:${MW - 68}px;height:180px;border-radius:18px;background:#05070b;box-shadow:0 0 0 1px rgba(255,255,255,.06) inset;overflow:hidden">
          <svg class="abs" style="left:28px;top:18px" width="40" height="40" viewBox="-50 -50 100 100"><path d="${K.RUPEE}" fill="none" stroke="#f4cd55" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></svg>
          <svg class="abs" style="left:${MW - 68 - 68}px;top:18px" width="40" height="40" viewBox="-60 -60 120 120"><path d="${K.DOLLAR}" fill="none" stroke="#7fd6b0" stroke-width="12" stroke-linecap="round"/></svg>
          <div class="bR abs" style="left:24px;bottom:16px;width:48px;border-radius:8px;background:#f4cd55"></div>
          <div class="bD abs" style="left:${MW - 68 - 72}px;bottom:16px;width:48px;border-radius:8px;background:#7fd6b0"></div>
        </div>
        <div class="abs" style="left:${MW / 2 - 90}px;top:${MH - 34}px;width:180px;height:16px;border-radius:8px;background:#000"></div></div>`);
      barR = mach.querySelector('.bR'); barD = mach.querySelector('.bD');
      slip = E.el(`<div data-asset="fx-receipt" class="abs" style="left:${MX + MW - 30}px;top:${MY + 70}px;width:120px;height:0;overflow:hidden;border-radius:4px;background:#fff;box-shadow:0 10px 24px rgba(13,18,34,.22)">
        ${[0, 1, 2, 3, 4, 5].map(i => `<div class="abs" style="left:16px;top:${22 + i * 26}px;width:${[80, 60, 88, 50, 70, 40][i]}px;height:8px;border-radius:4px;background:${i === 4 ? E.T.loss : '#c9ced8'}"></div>`).join('')}</div>`);
      usdBig = E.el(`<div class="abs" style="left:260px;top:${SEAT[1] - K.HERO * .56}px;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:${E.T.gain};white-space:nowrap"></div>`);
      usdSmall = E.el(`<div class="abs" style="left:112px;top:930px;font-size:${K.HEAD}px;font-weight:600;letter-spacing:-.035em;line-height:1;color:var(--sub);white-space:nowrap"></div>`);
      inrBig = E.el(`<div class="abs" style="left:260px;top:${SEAT[1] - K.HERO * .56}px;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:var(--ink);white-space:nowrap"></div>`);
      coin = K.coin(ctx.uid, D);
      cam.append(tag, arrow, logo, tiles, slip, mach, coin.el, usdBig, usdSmall, inrBig);
    },
    render(t) {
      K.fade(layer, t, T, N);
      E.blurIn(tag, t, T + 0.1, .3, 10);
      E.blurIn(mach, t, T, .35, 30);
      // coin path: ₹ above → into the slot → out of the tray as $ → to its seat · back: $ → slot → out as smaller ₹
      const C = at.back, S = at.shrink;
      let x, y, sc = 1, o = 1, flip = 0, from = 'R', to = 'R', bites = [0, 0, 0];
      if (t < T + 0.55) { const k = E.eExpIn(E.P(t, T - 0.1, T + 0.55)); x = SLOT[0]; y = E.lerp(400, SLOT[1], k); sc = E.lerp(1, .7, k); o = 1 - E.P(t, T + 0.45, T + 0.55) }
      else if (t < C) {
        const k = E.eOut(E.P(t, T + 0.7, T + 1.3)); from = 'R'; to = 'D'; flip = E.P(t, T + 0.7, T + 1.1);
        x = E.lerp(TRAY[0], SEAT[0], k); y = E.lerp(TRAY[1] + 30, SEAT[1], k) - 90 * Math.sin(Math.PI * k); sc = E.lerp(.8, 1.12, k); o = E.P(t, T + 0.6, T + 0.75);
      } else if (t < C + 0.55) { const k = E.eIO(E.P(t, C, C + 0.55)); from = to = 'D'; x = E.lerp(SEAT[0], SLOT[0], k); y = E.lerp(SEAT[1], SLOT[1], k) - 200 * Math.sin(Math.PI * k); sc = E.lerp(1.12, .7, k); o = 1 - E.P(t, C + 0.45, C + 0.55) }
      else {
        const k = E.eOut(E.P(t, C + 0.65, S)); from = 'D'; to = 'R'; flip = E.P(t, C + 0.65, C + 1.0);
        x = E.lerp(TRAY[0], SEAT[0], k); y = E.lerp(TRAY[1] + 30, SEAT[1], k) - 90 * Math.sin(Math.PI * k); sc = E.lerp(.6, .86, k); o = E.P(t, C + 0.6, C + 0.72);
        bites = [E.eOut(E.P(t, S + 0.1, S + 0.45)), 0, 0];
      }
      coin.set({ x, y, scale: sc, o, flip, from, to, bites, shadowA: .3 });
      // Google + ten shares; the tiles step up on 'climbs'
      E.blurIn(logo, t, at.google, .3, 14); E.blurIn(tiles, t, at.google + 0.1, .3, 14);
      [...tiles.children].forEach((c, i) => { const k = E.eBack(E.P(t, at.climb + i * 0.04, at.climb + 0.3 + i * 0.04)); c.style.transform = `translateY(${-k * (6 + i * 5)}px)` });
      E.css(arrow, { opacity: E.P(t, at.climb, at.climb + .2) * (1 - .6 * E.P(t, C, C + .4)), clipPath: `inset(0 ${100 - 100 * E.eOut(E.P(t, at.climb, at.climbEnd))}% 0 0)` });
      // dollar gain: counts on 'climbs', lands at its end; dims to heading size when the rupee comes back
      const cu = E.eOut(E.P(t, at.climb, at.climbEnd)), dim = E.eIO(E.P(t, S - 0.8, S - 0.42));   // the dollar gain clears the seat before the rupee gain lands (no overlap)
      usdBig.textContent = pct(p.usd, cu); E.css(usdBig, { opacity: E.P(t, at.climb - 0.05, at.climb + 0.1) * (1 - dim), transform: `translateY(${-60 * dim}px)` });
      usdSmall.textContent = '$ ' + pct(p.usd, 1); E.css(usdSmall, { opacity: dim * .9, filter: `blur(${(1 - dim) * 10}px)` });
      // the display: ₹ bulks up, $ thins (direction only)
      const fb = E.eIO(E.P(t, at.board, at.board + 1.1));
      barR.style.height = E.lerp(46, 120, fb) + 'px'; barD.style.height = E.lerp(120, 50, fb) + 'px';
      // rupee gain lands at the end of 'shrinks'
      const ru = E.eOut(E.P(t, S - 0.36, S)); inrBig.textContent = pct(p.inr, ru);
      E.css(inrBig, { opacity: E.P(t, S - 0.38, S - 0.26), transform: `translateY(${(1 - E.eOut(E.P(t, S - 0.38, S - 0.1))) * 20}px)` });
      // the conversion slip prints out of the slab's side
      slip.style.height = 200 * E.eOut(E.P(t, at.convert, at.convert + 0.9)) + 'px';
    },
  };
});
