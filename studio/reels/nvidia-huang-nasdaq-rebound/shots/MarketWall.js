// @shot {"props": ["mode"], "anchors": ["in", "a", "b"]}
// MarketWall — the signature set piece (shown 3×): one red tile in a full-bleed wall of green, the stock against its
// market as a heatmap you can stand in front of. mode "reveal" (row 3): the camera pulls back from the poster macro to
// the whole wall (heavy in-out, the T16 scale jump), a green wave runs out from the tile on "rose". mode "sold"
// (row 12): the case cards leave, the wall flares on "Monday", the tile drops a notch on "sold" and again on "anyway".
// mode "alone" (row 16): the wall rebuilds around the tile, and on "can't" the tile falls out of its row — the same
// framing as frame 0, now with an empty slot (V11). Each window zooms one way only (out).
'use strict';
E.shot('MarketWall', ctx => {
  const { at, props: p } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 2;
  const K = {
    reveal: [[T, 478, 879, 3.84], [T + 0.9, 478, 880, 1.03], [N, 478, 880, 1.0]],
    sold: [[T, 650, 935, 1.04], [T + 0.8, 478, 880, 1.0], [N, 478, 880, 0.97]],
    alone: [[T, 478, 860, 1.05], [T + 0.8, 478, 880, 1.0], [N, 478, 880, 0.98]],
  }[p.mode];
  const R = {
    reveal: { reveal: T, nasdaq: at.a, ch1: at.a, rose: at.b },
    sold: { soldIn: T, monday: at.a, sold: at.b, anyway: at.c },
    alone: { aloneIn: T, single: at.a, cant: at.b },
  }[p.mode];
  const ev = {
    reveal: [T, T + 0.18, at.a - 0.2, at.a, at.a + 0.2, at.a + 0.32, at.b - 0.2, at.b, at.b + 0.26, at.b + 0.5],
    sold: [T, T + 0.07, T + 0.16, T + 0.45, at.a, at.a + 0.35, at.b, at.b + 0.2, at.b + 0.46, at.c, at.c + 0.3],
    alone: [T, T + 0.2, T + 0.42, at.a, at.a + 0.3, at.b, at.b + 0.35, at.b + 0.62],
  }[p.mode];
  const mod = {
    win: [T, N + 0.02], keys: K,
    fast: p.mode === 'reveal' ? [[T + 0.05, T + 0.6]] : p.mode === 'alone' ? [[at.b + 0.1, at.b + 0.6]] : [],
    events: ev.filter(x => x < N),
    build() { E.nv.ensure() }, render() {}, always(t) { E.nv.frame(t) },
  };
  E.nv.reg(ctx, mod, R);
  return mod;
});
