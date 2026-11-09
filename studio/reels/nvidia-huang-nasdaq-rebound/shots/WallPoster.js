// @shot {"props": ["low", "prev"], "anchors": ["in", "hurt"]}
// WallPoster — rows 1–2, the BOLD poster hook (T40) inside the A-roll world: frame 0 is a macro on the red Nvidia tile in
// the green wall; the day-low figure (computed: day low ÷ Friday close − 1) is already sliding down out from behind the
// tile; NVDA + DAY LOW · MON tick in as metadata; on "hurt" the figure takes one more step, the tile flares, the camera
// presses in. One zoom direction (in). Everything is drawn by world.js; this shot lends it the window + camera.
'use strict';
E.shot('WallPoster', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.5, h = at.hurt;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 879, 3.55], [h - 0.02, 478, 879, 3.66], [h + 0.24, 478, 879, 3.80], [N, 478, 879, 3.84]],
    fast: [],
    events: [T, 0.15, 0.28, 0.55, 0.84, 0.98, 1.12, 1.3, 1.58, 2.02, h, h + 0.12, h + 0.3],
    build() { E.nv.ensure() }, render() {}, always(t) { E.nv.frame(t) },
  };
  E.nv.reg(ctx, mod, { hurt: h });
  return mod;
});
