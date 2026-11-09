// @shot {"props": [], "anchors": ["in", "nvidia", "fell", "value", "valueEnd", "tag"]}
// WallLine — row 4, the explainer (T35): the red tile unfolds into its own price panel (heavy, 0.55 s; the wall dims
// as a reaction 0.2 s later). Friday's close lands with "Nvidia", the line draws down on "fell", Monday's low lands
// at its end, and the day-low figure counts in over "almost 9%" and settles on its last syllable; DAY LOW on "one".
// Camera creeps in (1.00 → 1.07).
'use strict';
E.shot('WallLine', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.4;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 880, 1.0], [N, 478, 890, 1.07]],
    fast: [],
    events: [T, T + 0.2, T + 0.45, at.nvidia, at.nvidia + 0.2, at.fell, at.fell + 0.5, at.fell + 0.8, at.value, at.valueEnd, at.valueEnd + 0.1, at.tag, at.tag + 0.55, at.tag + 1.0],
    build() { E.nv.ensure() }, render() {}, always(t) { E.nv.frame(t) },
  };
  E.nv.reg(ctx, mod, { lineIn: T, nvidia2: at.nvidia, fell: at.fell, value: at.value, valueEnd: at.valueEnd, dayLow: at.tag });
  return mod;
});
