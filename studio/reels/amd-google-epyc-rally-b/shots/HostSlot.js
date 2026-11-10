// @shot {"props": ["aroll", "kinetic"], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd"]}
// HostSlot — amd-google-epyc-rally-b second frames (ui-world, the reel's signature). Exit of the hook: the gain chip docks
// back into the phone as the AMD screen's badge while that screen pushes in from the right. Then Google's spec card:
// its own TPU die (Made in-house), the cores light on "AI", the stack grows on "chips"; on "but" a Host CPU slot opens and
// the card lifts out of the phone; the thumb picks the slot and AMD's EPYC card drops in; the gain chip hops onto it.
'use strict';
E.shot('HostSlot', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  E.FW.a2 = at;
  const b = at;
  return {
    z: 6,
    win: [T, N + .3],
    keys: [[T, 478, 860, 1.0], [N + .3, 478, 860, 1.006]],
    events: [T, T + .04, b.google, b.google + .34, T + .45, b.makes, b.makes + .25, b.own, b.ai, b.chips, b.chips + .11, b.chips + .2,
      b.but - .07, b.but, b.but + .08, b.but + .16, b.still, b.picked, b.picked + .04, b.amd, b.amd + .05, b.amd + .38],
    build() { },
    render(t) { E.FW.attach(ctx.cam); E.FW.render(t) },
  };
});
