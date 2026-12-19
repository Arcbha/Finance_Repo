// @shot {"props": [], "anchors": ["in", "nasdaq", "rose"]}
// GreenSlam — row 3, the pattern interrupt (T16, ≈ 3.5 s): on "The" it opens on the black SplatHook cut to (after the
// slam's white flash) and one small red Nvidia chip pops in — the −8.8% slam, folded; on "Nasdaq" a green field bursts out of the frame centre (whip circle, 0.34 s) as a giant ▲ slams down
// into place (heavy 0.34 s, scale 1.32 → 1 on its own softer curve, a 3-frame settle), six up-ticks flicker in around it
// at uneven offsets (0.06 / 0.11 / 0.20 / 0.24 / 0.33 / 0.37 s), NASDAQ 100 and COMPOSITE chips snap in; on "rose" the ▲
// lifts and the ticks follow at uneven delays — the red chip is the only red on screen. Chapter 01 opens on the rail.
'use strict';
E.shot('GreenSlam', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 1.4;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],
    fast: [[T + 0.04, T + 0.26]],
    events: [T, T + 0.18, at.nasdaq, at.nasdaq + 0.11, at.nasdaq + 0.2, at.nasdaq + 0.33, at.rose, at.rose + 0.07, at.rose + 0.3, at.rose + 0.41],
    build() { E.kx.ensure() }, render() {}, always(t) { E.nv.frame(t); E.kx.frame(t) },
  };
  E.kx.reg(ctx, { the: T, nasdaq: at.nasdaq, rose: at.rose });
  Object.assign(E.nv.at, { ch1: T });          // the A-roll spine starts here: chapter 01 MONDAY
  return mod;
});
