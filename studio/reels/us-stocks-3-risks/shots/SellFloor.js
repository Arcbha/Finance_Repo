// @shot {"props": ["sell"], "anchors": ["in", "buyers", "sell", "slash", "slide", "bite"]}
// Liquidity on the white cyc: a wall of nameless small-cap ticker tiles, mostly dark; the coin (as $) sits on a black
// SELL button that pulses while the buyer side — three dotted, empty silhouettes — never fills. Then the button goes
// quiet, a red price tag clips onto the coin and is slashed, the coin slides down a ramp and the second bite fills.
// props: sell (button label), ground · anchors: in, buyers, sell (tag clips on), slash, slide, bite
'use strict';
E.shot('SellFloor', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const D = 150, BX = 520, BY = 700, BW = 320, BH = 120, SEAT = [BX + BW / 2, BY - D / 2 + 6], RAMP = [[560, 900], [800, 1110]];
  let wall, tilesEl, bids, btn, lab, tagEl, slash, ramp, coin;
  return {
    win: [T - 0.05, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.05]],
    fast: [],
    events: [T, T + 0.5, at.buyers, at.buyers + 0.5, at.sell, at.slash, at.slide, at.bite],
    build() {
      wall = E.el(`<div data-asset="ticker-wall" class="abs" style="left:110px;top:280px;width:740px;height:250px"></div>`);
      tilesEl = [];
      for (let r = 0; r < 4; r++) for (let c = 0; c < 7; c++) {
        const el = E.el(`<div class="abs" style="left:${c * 106}px;top:${r * 62}px;width:94px;height:50px;border-radius:12px;background:#e2e5ec;box-shadow:0 1px 0 rgba(255,255,255,.8) inset">
          <div class="abs" style="left:14px;top:14px;width:${30 + 30 * K.hash(r * 7 + c)}px;height:8px;border-radius:4px;background:#b8bdc8"></div>
          <div class="abs" style="left:14px;top:30px;width:${18 + 20 * K.hash(r * 7 + c + 40)}px;height:6px;border-radius:3px;background:#cfd3db"></div></div>`);
        wall.appendChild(el); tilesEl.push(el);
      }
      bids = E.el(`<svg data-asset="empty-bids" class="abs" style="left:110px;top:640px;overflow:visible" width="380" height="220" viewBox="0 0 380 220">
        ${[0, 1, 2].map(i => `<g transform="translate(${60 + i * 120},0)"><circle cx="0" cy="58" r="34" fill="none" stroke="#9aa1b0" stroke-width="5" stroke-dasharray="9 10"/><path d="M-56 190 C-56 120 56 120 56 190" fill="none" stroke="#9aa1b0" stroke-width="5" stroke-dasharray="9 10" stroke-linecap="round"/></g>`).join('')}</svg>`);
      btn = E.el(`<div data-asset="sell-button" class="abs" style="left:${BX}px;top:${BY}px;width:${BW}px;height:${BH}px;border-radius:${BH / 2}px;background:#0d1222;box-shadow:0 20px 40px rgba(13,18,34,.3)"></div>`);
      lab = E.el(`<div class="abs" style="left:${BX}px;top:${BY + BH / 2 - K.HEAD * .6}px;width:${BW}px;text-align:center;font-size:${K.HEAD}px;font-weight:600;letter-spacing:-.02em;line-height:1.2;color:#fff">${E.esc(p.sell)}</div>`);
      ramp = E.el(`<svg data-asset="discount-ramp" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1300"><path d="M${RAMP[0][0]} ${RAMP[0][1]} L${RAMP[1][0]} ${RAMP[1][1]}" stroke="#0d1222" stroke-width="10" stroke-linecap="round"/><path d="M${RAMP[1][0] - 40} ${RAMP[1][1] + 20} H${RAMP[1][0] + 40}" stroke="#0d1222" stroke-width="10" stroke-linecap="round"/></svg>`);
      tagEl = E.el(`<svg data-asset="price-tag" class="abs" style="left:0;top:0;overflow:visible" width="140" height="90" viewBox="0 0 140 90">
        <path d="M0 45 L34 4 H136 V86 H34 Z" fill="${E.T.loss}"/><circle cx="34" cy="45" r="9" fill="#fff"/>
        <path class="sl" d="M56 72 L124 18" stroke="#fff" stroke-width="10" stroke-linecap="round"/></svg>`);
      slash = tagEl.querySelector('.sl');
      coin = K.coin(ctx.uid, D);
      cam.append(wall, bids, ramp, btn, lab, coin.el, tagEl);
    },
    render(t) {
      K.fade(layer, t, T, N);
      tilesEl.forEach((el, i) => { const lit = K.hash(i * 3.1) > .86 ? .55 + .45 * Math.max(0, Math.sin(t * 2 + i)) : .55; el.style.opacity = lit * E.P(t, T + i * 0.012, T + 0.3 + i * 0.012) });
      E.blurIn(bids, t, at.buyers - 0.1, .35, 16);
      // SELL pulses while nobody bids; goes quiet just before 'that you sell…' (the word lives in the subtitle then)
      const quiet = E.P(t, at.sell - 0.3, at.sell - 0.05), pulse = 1 + .04 * Math.max(0, Math.sin((t - T) * 6)) * (1 - quiet);
      E.blurIn(btn, t, T + 0.2, .3, 20); btn.style.transform = `scale(${pulse})`; btn.style.background = quiet > 0 ? `rgba(13,18,34,${1 - .6 * quiet})` : '#0d1222';
      E.css(lab, { opacity: E.P(t, T + 0.25, T + 0.5) * (1 - quiet), transform: `scale(${pulse})` });
      // coin on the button → ramp
      const sl = E.eIO(E.P(t, at.slide, at.bite - 0.15)), onRamp = t >= at.slide;
      const x = onRamp ? E.lerp(RAMP[0][0] + 20, RAMP[1][0] - 10, sl) : SEAT[0], y = onRamp ? E.lerp(RAMP[0][1] - D / 2 - 6, RAMP[1][1] - D / 2 - 6, sl) : SEAT[1] + (pulse - 1) * -60;
      const drop = onRamp ? 0 : 0;
      coin.set({ x, y: y + drop, rot: onRamp ? 320 * sl : 0, from: 'D', scale: 1, bites: [1, E.eOut(E.P(t, at.bite, at.bite + 0.3)), 0], shadowA: .3, o: E.P(t, T + 0.3, T + 0.5) });
      E.css(ramp, { opacity: E.P(t, at.slash, at.slide), clipPath: `inset(0 ${100 - 100 * E.eOut(E.P(t, at.slash, at.slide))}% 0 0)` });
      // the price tag clips on, gets slashed, rides down with the coin and swings
      const clip = E.eBack(E.P(t, at.sell, at.sell + 0.25));
      E.css(tagEl, { opacity: E.P(t, at.sell - 0.02, at.sell + 0.08), transform: `translate(${x + D * .28}px,${y + D * .05}px) rotate(${-24 + 30 * clip + (onRamp ? 20 * Math.sin(t * 9) * (1 - sl) : 0)}deg) scale(${E.lerp(.6, 1, clip)})`, transformOrigin: '0 45px' });
      slash.style.strokeDasharray = '90'; slash.style.strokeDashoffset = String(90 * (1 - E.eOut(E.P(t, at.slash, at.slash + 0.2))));
    },
  };
});
