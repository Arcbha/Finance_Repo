// @shot {"props": ["sell", "kinetic"], "anchors": ["in", "reveal", "coin", "tag", "steps"]}
// Kinetic, on the white cyc (opens under the NYSE photo): a wall of small nameless ticker tiles ripples in; the SELL
// button is the pinned anchor (subtitle size, never a heading — the voice says "sell"); the buyer column beside it holds
// one faint bid that fades away — empty. The coin drops onto SELL on one overshoot; a red price tag clips onto a rail
// beside it and steps down three notches in eased 5-frame snaps (spec (a) settle curve), one per spoken word.
// props: sell (button label), kinetic, ground · anchors: in, reveal, coin, tag, steps[3]
'use strict';
E.shot('SellFloor', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const R = at.reveal, st = E.arr(at.steps), D = 130;
  const BTN = [110, 700, 290, 120], SEAT = [BTN[0] + BTN[2] / 2, BTN[1] - D / 2 + 6];
  const RAIL = 480, NOTCH = [610, 700, 790, 880], COLX = 590;
  let wall, tiles, btn, lab, col, bid, rail, tag, string, coin;
  return {
    win: [T - 0.05, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.04]],
    fast: [],
    events: [T, R, R + 0.4, at.coin, at.tag, ...st],
    build() {
      wall = E.el(`<div data-asset="ticker-wall" class="abs" style="left:110px;top:300px;width:740px;height:230px"></div>`);
      tiles = [];
      for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) {
        const h = K.hash(r * 6 + c);
        const el = E.el(`<div class="abs" style="left:${c * 125}px;top:${r * 58}px;width:112px;height:46px;border-radius:12px;background:#e2e5ec;box-shadow:0 1px 0 rgba(255,255,255,.8) inset">
          <div class="abs" style="left:12px;top:12px;width:${30 + 34 * h}px;height:8px;border-radius:4px;background:#b8bdc8"></div>
          <div class="abs" style="left:12px;top:28px;width:${18 + 24 * K.hash(r * 6 + c + 40)}px;height:6px;border-radius:3px;background:${h > .55 ? 'rgba(255,59,48,.45)' : '#cfd3db'}"></div></div>`);
        wall.appendChild(el); tiles.push(el);
      }
      btn = E.el(`<div data-asset="sell-button" class="abs" style="left:${BTN[0]}px;top:${BTN[1]}px;width:${BTN[2]}px;height:${BTN[3]}px;border-radius:${BTN[3] / 2}px;background:#0d1222;box-shadow:0 20px 40px rgba(13,18,34,.3)">
        <div class="abs" style="left:0;top:${BTN[3] / 2 - K.SUB * .62}px;width:${BTN[2]}px;text-align:center;font-size:${K.SUB}px;font-weight:650;letter-spacing:.06em;line-height:1.24;color:#fff">${E.esc(p.sell)}</div></div>`);
      col = E.el(`<svg data-asset="buyer-column" class="abs" style="left:${COLX}px;top:600px;overflow:visible" width="260" height="380" viewBox="0 0 260 380">
        ${[0, 1, 2, 3].map(i => `<rect x="4" y="${4 + i * 92}" width="252" height="70" rx="20" fill="none" stroke="#9aa1b0" stroke-width="4" stroke-dasharray="10 10"/>
          <circle cx="44" cy="${39 + i * 92}" r="14" fill="none" stroke="#b8bdc8" stroke-width="4"/>`).join('')}</svg>`);
      bid = E.el(`<div class="abs" style="left:${COLX + 4}px;top:604px;width:252px;height:70px;border-radius:20px;background:rgba(52,168,83,.22);border:4px solid rgba(52,168,83,.75);box-sizing:border-box"></div>`);
      rail = E.el(`<svg data-asset="price-rail" class="abs" style="left:${RAIL - 10}px;top:${NOTCH[0] - 40}px;overflow:visible" width="20" height="${NOTCH[3] - NOTCH[0] + 80}">
        <rect x="7" y="0" width="6" height="${NOTCH[3] - NOTCH[0] + 80}" rx="3" fill="#c3c8d2"/>
        ${NOTCH.map(y => `<rect x="0" y="${y - NOTCH[0] + 37}" width="20" height="6" rx="3" fill="#9aa1b0"/>`).join('')}</svg>`);
      string = E.el(`<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1300"><path d="" fill="none" stroke="#0d1222" stroke-width="3" stroke-dasharray="6 6"/></svg>`);
      tag = E.el(`<svg data-asset="price-tag" class="abs" style="left:0;top:0;overflow:visible" width="130" height="76" viewBox="0 0 130 76">
        <path d="M24 4 H122 A6 6 0 0 1 128 10 V66 A6 6 0 0 1 122 72 H24 L2 38 Z" fill="#ffffff" stroke="#ff3b30" stroke-width="5" stroke-linejoin="round"/>
        <circle cx="26" cy="38" r="7" fill="none" stroke="#ff3b30" stroke-width="4"/>
        <rect class="lv" x="44" y="28" width="66" height="20" rx="6" fill="#ff3b30"/></svg>`);
      coin = K.coin(ctx.uid, D);
      cam.append(wall, col, bid, btn, rail, string, tag, coin.el);
    },
    render(t) {
      K.fade(layer, t, T, N);
      // the wall ripples in as the photo hands the frame over (left → right, 1 frame apart)
      tiles.forEach((el, i) => K.snapIn(el, t, R - 0.35 + (i % 6) * 0.04 + Math.floor(i / 6) * 0.03, { dy: 22, dur: 0.22 }));
      K.snapIn(btn, t, R - 0.2, { dy: 30, dur: 0.3 });
      K.snapIn(col, t, R - 0.1, { dx: 40, dur: 0.3 });
      // the last bid fades: the buyer side goes empty
      const bOut = E.eIO(E.P(t, R + 0.15, R + 0.6));
      E.css(bid, { opacity: E.eOut(E.P(t, R - 0.1, R + 0.1)) * (1 - bOut), transform: `translateX(${bOut * 40}px)` });
      // coin drops on SELL (single overshoot)
      const c = E.eBack(E.P(t, at.coin, at.coin + 0.38));
      coin.set({ x: SEAT[0], y: E.lerp(SEAT[1] - 260, SEAT[1], c), o: E.eOut(E.P(t, at.coin, at.coin + 0.12)), rot: E.lerp(-30, 0, c), scale: 1, shadowA: .3 });
      // rail + tag: clips on, then three eased notches down
      K.snapIn(rail, t, at.tag - 0.1, { dy: -20, dur: 0.24 });
      let y = E.lerp(NOTCH[0] - 120, NOTCH[0], E.eBack(E.P(t, at.tag, at.tag + 0.3)));
      st.forEach((s, j) => { y += (NOTCH[j + 1] - NOTCH[j]) * K.SNAP(E.P(t, s, s + 0.2)) });
      const tx = RAIL - 20, ty = y - 38;
      const red = st.reduce((a, s) => a + K.SNAP(E.P(t, s, s + 0.2)), 0) / 3;
      E.css(tag, { opacity: E.eOut(E.P(t, at.tag, at.tag + 0.12)), transform: `translate(${tx}px,${ty}px)` });
      tag.querySelector('.lv').setAttribute('width', (66 * (1 - .6 * red)).toFixed(1));
      string.firstChild.setAttribute('d', `M${SEAT[0] + 40} ${SEAT[1] + 10} Q ${(SEAT[0] + tx) / 2 + 20} ${y + 30} ${tx + 4} ${y}`);
      E.css(string, { opacity: E.eOut(E.P(t, at.tag, at.tag + 0.2)) });
    },
  };
});
