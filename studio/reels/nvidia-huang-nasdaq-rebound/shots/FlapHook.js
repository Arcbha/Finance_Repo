// @shot {"props": ["low", "prev"], "anchors": ["in", "nvidia", "india", "monday", "hurt"]}
// FlapHook — rows 1–2, the BOLD poster hook built kinetically (T40/T26/T41): frame 0 is already folding — the pinned
// NVIDIA wordmark over a split-flap board whose cells fold the day-low figure in one by one, a 2–3-frame flap burst (computed
// from props low ÷ prev − 1, readable at 0.33 s), then assets snap around the pinned pair at uneven gaps: NVDA 0.30 · DAY LOW
// 0.62 · FRI flap on "Nvidia" · ₹ coin on "India" that turns to $ · FRI → MON on "Monday" · on "hurt" the wordmark
// bleeds red left→right, the board drops a notch, three ▼ fall in (lead + 0.21 / 0.47 s reactions), a 3.5 % stepped push.
// Drawn by kinetic.js; this shot lends it the window + anchors.
'use strict';
E.shot('FlapHook', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.5;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],
    fast: [],
    events: [T, 0.07, 0.16, 0.21, 0.3, 0.33, 0.62, at.nvidia, at.nvidia + 0.2, at.india, at.india + 0.2, at.monday, at.monday + 0.26, at.hurt, at.hurt + 0.21, at.hurt + 0.47],
    build() { E.kx.ensure() }, render() {}, always(t) { E.nv.frame(t); E.kx.frame(t) },
  };
  E.kx.reg(ctx, { nvidia1: at.nvidia, india: at.india, monday: at.monday, hurt: at.hurt });
  return mod;
});
