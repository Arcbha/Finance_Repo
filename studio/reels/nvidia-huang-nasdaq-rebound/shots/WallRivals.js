// @shot {"props": [], "anchors": ["in", "rivals", "amd", "amdUp", "avgo", "avgoUp", "went", "up"]}
// WallRivals — row 5, the kinetic beat (T28): chapter 02. The panel folds back into the tile (exit ≈ 65 % of its
// entrance), the host bead hops to station 02 (0.27 s E.bez(.5,1,.89,1), ref ig-DfKFK7RJdjl hand-off), the camera
// leans in on the trio. The red tile is the pinned anchor; around it the assets snap on the voice: both neighbours wake
// on "rivals" (lead + a 0.22 s reaction), AMD flips green and takes its mark on "A M D", its ▲ on the D; Broadcom on its
// name, ▲ 0.39 s later; the red tile flares on "went", a green wave and one soft overshoot on "up"; a still read after.
'use strict';
E.shot('WallRivals', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.8;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 890, 1.07], [T + 0.7, 478, 880, 1.24], [N, 478, 878, 1.28]],
    fast: [],
    events: [T, T + 0.2, T + 0.44, at.rivals, at.rivals + 0.22, at.amd, at.amd + 0.16, at.amdUp, at.avgo, at.avgo + 0.16, at.avgoUp, at.went, at.up, at.up + 0.35, at.up + 0.62],
    build() { E.nv.ensure() }, render() {}, always(t) { E.nv.frame(t) },
  };
  E.nv.reg(ctx, mod, { ch2: T, rivals: at.rivals, amd: at.amd, amdUp: at.amdUp, avgo: at.avgo, avgoUp: at.avgoUp, went: at.went, up: at.up });
  return mod;
});
