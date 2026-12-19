// @shot {"props": ["low", "prev"], "anchors": ["in", "nvidia", "fell", "value", "valueEnd", "tag"]}
// PriceDrop — row 4, the explainer (T35, one change per spoken step): the green drains on "but"; on "Nvidia" Friday's
// close folds in as flap type over a dashed level line (cells trail the lead by 0.03–0.16 s), FRI + the wordmark react;
// on "fell" the row physically falls (accelerating curve, 0.42 s) while its flaps count down to Monday's low and a red
// candle grows under it; it lands with a squash settle, MON snaps beside it and a low marker starts to pulse. The −8.8 %
// board returns as the hero on "almost" and finishes counting on the last syllable of "9%"; DAY LOW on "one". Then a
// ~1 s still read (the release) kept alive by the marker pulse and a 2 % push.
'use strict';
E.shot('PriceDrop', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.4;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],
    fast: [],
    events: [T, T + 0.07, at.nvidia, at.nvidia + 0.22, at.nvidia + 0.34, at.fell, at.fell + 0.2, at.fell + 0.42, at.fell + 0.47, at.value, at.value + 0.27, at.valueEnd, at.tag, at.tag + 0.6],
    build() { E.kx.ensure() }, render() {}, always(t) { E.nv.frame(t); E.kx.frame(t) },
  };
  E.kx.reg(ctx, { but: T, nvidia2: at.nvidia, fell: at.fell, value: at.value, valueEnd: at.valueEnd, one: at.tag });
  return mod;
});
