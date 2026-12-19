// @shot {"props": ["kinetic", "cut"], "anchors": ["in", "book", "gain", "flip"]}
// Kinetic: the ₹ coin pinned centre on the white cyc — the reel's repeatable asset, held still as the anchor while
// the statement builds under it (slot-cut). It drops in on a single overshoot, a gold ring breathes out on 'gain',
// and on 'dollars' it takes an eased half-turn from ₹ to $. An Indian passbook eases up beneath it and waits (it opens
// for the coin in the last shot). Then everything holds still for the read before the hand-off cut.
// props: kinetic, ground, spill · anchors: in, book, gain, flip
'use strict';
E.shot('CoinFlip', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 2.5;
  const C = [478, 540], D = 250, BOOK = [478, 850];
  let coin, ring, book;
  return {
    win: [T - 0.05, N + 0.36],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.03]],
    fast: [],
    events: [T, at.book, at.gain, at.flip],
    build() {
      ring = E.el(`<div data-asset="gain-ring" class="abs" style="left:${C[0] - 200}px;top:${C[1] - 200}px;width:400px;height:400px;border-radius:50%;border:6px solid rgba(244,205,85,.9);opacity:0"></div>`);
      book = K.passbook(ctx.uid, 300);
      coin = K.coin(ctx.uid, D);
      cam.append(ring, book.el, coin.el);
    },
    render(t) {
      K.fade(layer, t, T, N, !p.cut);   // props.cut: enters on the hand-off cut (the coin's own drop is the ease)
      // drop in from above on one soft overshoot, then pinned
      const d = E.eBack(E.P(t, T, T + 0.42));
      const f = E.eIO(E.P(t, at.flip, at.flip + 0.3));
      coin.set({ x: C[0], y: E.lerp(C[1] - 140, C[1], d), scale: E.lerp(.7, 1, d), o: E.eOut(E.P(t, T - 0.02, T + 0.2)), flip: f, from: 'R', to: 'D', shadowA: .3 });
      const r = E.P(t, at.gain, at.gain + 0.7);
      E.css(ring, { opacity: r > 0 ? .8 * (1 - E.eOut(r)) : 0, transform: `scale(${E.lerp(.7, 1.25, E.eOut(r))})` });
      const b = K.SNAP(E.P(t, at.book, at.book + 0.4));
      book.set({ x: BOOK[0], y: E.lerp(BOOK[1] + 90, BOOK[1], b), o: E.eOut(E.P(t, at.book, at.book + 0.25)), open: 0, rot: E.lerp(-8, -3, b) });
    },
  };
});
