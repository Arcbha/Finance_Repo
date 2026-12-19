// @shot {"props": [], "anchors": ["in", "nasdaq", "fund", "nvInside", "but", "index", "up"]}
// WallFund — rows 13–14 (chapter 05 FUND, explainer): on "Nasdaq" the outer tiles fall away (ease-in, staggered by
// distance) and the 25 around the red tile pull tight into one block; the box draws round them on "fund"
// (NASDAQ 100 FUND); the red tile flares inside on "Nvidia's"; on "but" the whole box rises 90 px as its green tiles
// brighten — they lift it, the red one rides along; INDEX ▲ on "index", the box glows green on "up". Zoom in (0.97 → 1.02).
'use strict';
E.shot('WallFund', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 880, 0.97], [T + 1.6, 478, 860, 1.0], [N, 478, 850, 1.02]],
    fast: [],
    events: [T, T + 0.2, T + 0.47, at.nasdaq, at.nasdaq + 0.3, at.nasdaq + 0.65, at.fund, at.fund + 0.2, at.nvInside, at.nvInside + 0.4, at.but, at.but + 0.45, at.index, at.index + 0.27, at.up, at.up + 0.5],
    build() { E.nv.ensure() }, render() {}, always(t) { E.nv.frame(t) },
  };
  E.nv.reg(ctx, mod, { ch5: T, n100: at.nasdaq, fund: at.fund, nvInside: at.nvInside, but2: at.but, index: at.index, up2: at.up });
  return mod;
});
