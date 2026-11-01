// @shot {"props": ["word", "cards", "kinetic"], "anchors": ["in", "snaps"]}
// Kinetic beat (T28, motion spec (a) of x-sol-launch-1m, re-timed with eased snaps — T32): the word pinned dead centre
// never moves; full-bleed launch cards (black ↔ white, the brand mark is the only colour) arrive beneath it on the
// reference's 0.53 / 0.47 s metronome. Each arrival is an eased 6-frame shutter: the new card wipes in from the right
// edge on the reference settle curve E.bez(.2,0,0,1) with a light edge, its mark slides 160 px + scale 1.06 → 1 + blur
// 12 → 0 settle, the card under it sinks to 0.96 and dims. The pinned word inverts with the card under it. Ends on a
// still read (the last card held, nothing moving).
// One world (T37): the A-roll's gold spine hairline and the host coin chip stay on top of every card (alpha ≥ .85), and
// the exit is a coin drop — the last card irises down into the coin while its mark (and the pinned word) shrink into
// it, 0.3 s from the next shot's in; the A-roll world is already back underneath (no dissolve).
// props: word, cards [{img, ground}], kinetic: true · anchors: in, snaps[] (one per card)
'use strict';
E.shot('UsMontage', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const sn = E.arr(at.snaps), cards = p.cards, DUR = 0.24;
  const BG = { black: 'radial-gradient(80% 55% at 50% 52%,#23262e 0%,#0a0b0e 60%,#000 100%)', white: 'radial-gradient(80% 55% at 50% 52%,#ffffff 0%,#eef0f4 55%,#c9ced8 100%)' };
  const OX = 478, OY = 1010, RX = 104, SY = 490, XD = 0.3, X1 = N + XD;     // spine x · coin station y · exit
  const IRIS = E.bez(.55, 0, .45, 1);
  const caps = [];
  sn.forEach((s, j) => { if (cards[j].ground === 'black') caps.push([s, j === cards.length - 1 ? N + 0.3 : sn[j + 1], 'dark']) });
  let els, imgs, edges, word, hair, hairLo, coin;
  return {
    win: [T - 0.05, X1 + 0.02],
    keys: [[T, 478, 860, 1.0], [X1, 478, 860, 1.0]],      // locked: the coin chip sits exactly on the world's coin
    fast: [],
    events: [T, ...sn, N, X1],
    capModes: [[T - 0.1, sn[0] + 0.1, 'dark'], ...caps],
    build() {
      els = cards.map(c => {
        const blk = c.ground === 'black';
        return E.el(`<div data-asset="launch-card-${c.ground}" class="abs" style="left:-60px;top:-60px;width:1200px;height:2040px;background:${blk ? BG.black : BG.white};transform-origin:${60 + OX}px ${60 + OY}px">
          <img src="${E.asset(c.img)}" style="position:absolute;left:${60 + OX - 380}px;top:${60 + OY - 170}px;width:760px;height:340px;object-fit:contain;transform-origin:380px 170px;${blk ? 'filter:invert(1) hue-rotate(180deg) saturate(1.4)' : ''}"></div>`);
      });
      imgs = els.map(e => e.querySelector('img'));
      edges = cards.map(() => E.el(`<div class="abs" style="left:0;top:-60px;width:80px;height:2040px;opacity:0;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.85),rgba(255,255,255,0))"></div>`));
      word = E.el(`<div class="abs" style="left:110px;top:${700 - K.HERO * .55}px;width:736px;text-align:center;font-size:${K.HERO}px;font-weight:650;letter-spacing:-.04em;line-height:1.1;color:#fff;mix-blend-mode:difference">${E.esc(p.word)}</div>`);
      els.forEach((e, j) => cam.append(e, edges[j]));
      cam.append(word);
      hair = E.el(`<div data-asset="spine" class="abs" style="left:${RX - 1.5}px;top:-60px;width:3px;height:${SY + 60}px;background:#d6a22a;opacity:.9"></div>`);
      hairLo = E.el(`<div class="abs" style="left:${RX - 1.5}px;top:${SY}px;width:3px;height:${1980 - SY}px;background:#d6a22a;opacity:.85"></div>`);
      coin = K.coin(ctx.uid, 64);
      cam.append(hair, hairLo, coin.el);
    },
    render(t) {
      // exit: the last card irises down into the coin (circle clip centred on it), its mark shrinks into the coin
      const xk = E.P(t, N, X1), xe = E.eIO(xk), L = cards.length - 1;
      E.css(layer, { opacity: t < X1 ? 1 : 0, filter: 'none' });
      els.forEach((el, j) => {
        const s = sn[j], k = K.SNAP(E.P(t, s, s + DUR)), a = E.eOut(E.P(t, s, s + DUR * 0.5));
        // sinks under the next card as it arrives
        const nx = j + 1 < sn.length ? K.SNAP(E.P(t, sn[j + 1], sn[j + 1] + DUR)) : 0;
        const last = j === L, iris = last && xk > 0;
        const r = E.lerp(2300, 32, Math.pow(IRIS(xk), 1.6));
        E.css(el, { opacity: t < s || (!last && xk > 0) ? 0 : 1,
          clipPath: iris ? `circle(${r.toFixed(1)}px at ${60 + RX}px ${60 + SY}px)` : `inset(0 0 0 ${((1 - k) * 100).toFixed(2)}%)`,
          transform: `scale(${E.lerp(1, .96, nx)})`, filter: `brightness(${E.lerp(1, .55, nx)})` });
        const mx = iris ? (RX - OX) * xe : 0, my = iris ? (SY - OY) * xe : 0, ms = iris ? E.lerp(1, .05, xe) : 1;
        E.css(imgs[j], { transform: `translate(${((1 - k) * 160 + mx).toFixed(1)}px,${my.toFixed(1)}px) scale(${(E.lerp(1.06, 1, k) * ms).toFixed(4)})`, filter: `${cards[j].ground === 'black' ? 'invert(1) hue-rotate(180deg) saturate(1.4) ' : ''}blur(${(1 - k) * 12}px)`, opacity: a });
        // the light edge rides the wipe and fades as it settles
        E.css(edges[j], { opacity: k > 0 && k < 1 ? .9 * Math.sin(Math.PI * k) : 0, transform: `translateX(${-60 + 1200 * (1 - k) - 40}px)` });
      });
      // the pinned word: settles in with the first card, then never moves
      const w = K.SNAP(E.P(t, sn[0], sn[0] + DUR));
      const wy = 700 - K.HERO * .55 + K.HERO * .55;   // the word's centre y
      E.css(word, { opacity: E.eOut(E.P(t, sn[0], sn[0] + DUR * .6)) * (1 - E.eIO(E.P(t, N + 0.12, X1))),
        transform: `translate(${((RX - 478) * xe).toFixed(1)}px,${((SY - wy) * xe).toFixed(1)}px) scale(${(E.lerp(1.08, 1, w) * E.lerp(1, .08, xe)).toFixed(4)})`, filter: `blur(${(1 - w) * 10}px)` });
      // the spine + host coin chip ride on top of every card; the lower hairline hands over to the world's grey rail
      E.css(hair, { opacity: .9 });
      E.css(hairLo, { opacity: .85 * (1 - xe) });
      const catchK = Math.sin(Math.PI * E.P(t, N + 0.12, X1));
      coin.set({ x: RX, y: SY, scale: 1 + .1 * catchK, rot: 0, shadowA: .6 });
    },
  };
});
