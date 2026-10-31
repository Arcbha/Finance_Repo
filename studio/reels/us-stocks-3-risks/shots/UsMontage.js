// @shot {"props": ["word", "cards", "kinetic"], "anchors": ["in", "snaps"]}
// Kinetic beat (T28, motion spec (a) of x-sol-launch-1m, re-timed with eased snaps — T32): the word pinned dead centre
// never moves; full-bleed launch cards (black ↔ white, the brand mark is the only colour) arrive beneath it on the
// reference's 0.53 / 0.47 s metronome. Each arrival is an eased 6-frame shutter: the new card wipes in from the right
// edge on the reference settle curve E.bez(.2,0,0,1) with a light edge, its mark slides 160 px + scale 1.06 → 1 + blur
// 12 → 0 settle, the card under it sinks to 0.96 and dims. The pinned word inverts with the card under it. Ends on a
// still read (the last card held, nothing moving).
// props: word, cards [{img, ground}], kinetic: true · anchors: in, snaps[] (one per card)
'use strict';
E.shot('UsMontage', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const sn = E.arr(at.snaps), cards = p.cards, DUR = 0.24;
  const BG = { black: 'radial-gradient(80% 55% at 50% 52%,#23262e 0%,#0a0b0e 60%,#000 100%)', white: 'radial-gradient(80% 55% at 50% 52%,#ffffff 0%,#eef0f4 55%,#c9ced8 100%)' };
  const OX = 478, OY = 1010;
  const caps = [];
  sn.forEach((s, j) => { if (cards[j].ground === 'black') caps.push([s, j === cards.length - 1 ? N + 0.3 : sn[j + 1], 'dark']) });
  let els, imgs, edges, word;
  return {
    win: [T - 0.05, N + 0.36],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.02]],
    fast: [],
    events: [T, ...sn],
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
    },
    render(t) {
      // hand-off: a hard cut when the next shot asks for one (props.cut) — never a dissolve under its heading
      const cut = ctx.next && ctx.next.props && ctx.next.props.cut, out = cut ? (t >= N ? 1 : 0) : E.eIO(E.P(t, N, N + 0.36));
      E.css(layer, { opacity: 1 - out, filter: `blur(${cut ? 0 : out * 16}px)` });
      els.forEach((el, j) => {
        const s = sn[j], k = K.SNAP(E.P(t, s, s + DUR)), a = E.eOut(E.P(t, s, s + DUR * 0.5));
        // sinks under the next card as it arrives
        const nx = j + 1 < sn.length ? K.SNAP(E.P(t, sn[j + 1], sn[j + 1] + DUR)) : 0;
        E.css(el, { opacity: t < s ? 0 : 1, clipPath: `inset(0 0 0 ${((1 - k) * 100).toFixed(2)}%)`,
          transform: `scale(${E.lerp(1, .96, nx)})`, filter: `brightness(${E.lerp(1, .55, nx)})` });
        E.css(imgs[j], { transform: `translateX(${(1 - k) * 160}px) scale(${E.lerp(1.06, 1, k)})`, filter: `${cards[j].ground === 'black' ? 'invert(1) hue-rotate(180deg) saturate(1.4) ' : ''}blur(${(1 - k) * 12}px)`, opacity: a });
        // the light edge rides the wipe and fades as it settles
        E.css(edges[j], { opacity: k > 0 && k < 1 ? .9 * Math.sin(Math.PI * k) : 0, transform: `translateX(${-60 + 1200 * (1 - k) - 40}px)` });
      });
      // the pinned word: settles in with the first card, then never moves
      const w = K.SNAP(E.P(t, sn[0], sn[0] + DUR));
      E.css(word, { opacity: E.eOut(E.P(t, sn[0], sn[0] + DUR * .6)), transform: `scale(${E.lerp(1.08, 1, w)})`, filter: `blur(${(1 - w) * 10}px)` });
    },
  };
});
