// @shot {"props": [], "anchors": ["in", "rivals", "amd", "amdUp", "avgo", "avgoUp", "went", "up"]}
// RivalSnap — row 5, chapter 02 and the hand-off into the market wall. On "Even" the price chart clears (exits ease-in,
// uneven offsets) and the figure folds blank; the red Nvidia tile of the wall lands where it stood (scale 1.3 → 1) and is
// the pinned anchor from here to the end of the reel. The rivals wake on "rivals" and flip green on their names
// (world.js), the −8.8 % board flips back in small under the red tile and a green ▲ drops under each rival. On "went"
// the board and the ▲s slide up into their tiles and the rest of the wall is pulled in from the camera around the trio
// (heavy, rippling outward with uneven delays, ≥ 0.1 s overlap); the green wave runs on "up"; the camera eases
// 1.30 → 1.28 so WallCase picks up the same frame. The bead hops to station 02 (ref ig-DfKFK7RJdjl hand-off).
'use strict';
E.shot('RivalSnap', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.8;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 878, 1.30], [at.went - 0.05, 478, 878, 1.30], [N, 478, 878, 1.28]],
    fast: [],
    events: [T, T + 0.11, T + 0.35, at.rivals, at.rivals + 0.22, at.amd, at.amd + 0.16, at.amdUp, at.amdUp + 0.12, at.avgo, at.avgo + 0.16, at.avgoUp, at.avgoUp + 0.12, at.went, at.went + 0.2, at.up, at.up + 0.35],
    build() { E.kx.ensure() }, render() {}, always(t) { E.nv.frame(t); E.kx.frame(t) },
  };
  E.kx.reg(ctx, { even: T, amdUp: at.amdUp, avgoUp: at.avgoUp, went: at.went, kEnd: N });
  E.kx.camAt = ctx.camAt;
  E.nv.reg(ctx, mod, { kin: 1, ch2: T, hostIn: T + 0.2, rivals: at.rivals, amd: at.amd, amdUp: at.amdUp, avgo: at.avgo, avgoUp: at.avgoUp,
    went: at.went, up: at.up, rose: at.up, wallIn: at.went - 0.03 });
  return mod;
});
