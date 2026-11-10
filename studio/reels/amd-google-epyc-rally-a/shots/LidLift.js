// @shot {"props": ["fig", "aroll", "kinetic"], "anchors": ["in", "amd", "your", "nasdaq", "fund", "it", "jumped", "thirteen", "percent"]}
// LidLift — the hook as a product-launch film. The AMD EPYC package turns to the lens in a cold graphite void, AMD
// engraved on its nickel lid; the focus racks down the tilted lid and each engraved word of YOUR NASDAQ 100 FUND exists
// only once it is in focus. Pressure: the seam under the lid glows ice-cyan, SMD caps catch the light faster and faster.
// On "jumped" the lid lifts off toward the lens, 13 dies rise out of the package lit from inside (JUMPED is the IO die's
// mark) and the lid turns over in the air: +13.3% is etched in its copper underside, lit by the open chip below.
// Exit: the lid drops back, the package seals and orbits into the foreground while Google's tray arrives (HostSocket).
'use strict';
E.shot('LidLift', ctx => {
  const { props: p, at, cam } = ctx, K = E.EK;
  const nx = ctx.next ? ctx.next.at : {};
  // the package's pose spans both shots: hook anchors + the second frames' (A.amd = the seat on the second "AMD")
  const A = { ...at, google: nx.google ?? at.percent + .66, makes: nx.makes, own: nx.own, ai: nx.ai, but: nx.but, still: nx.still, picked: nx.picked, amd: nx.amd };
  const SWAP = A.google - .19;                 // HostSocket takes the package over here (identical pose, same frame)
  const J = at.jumped, F = at.thirteen;
  let stage, H;
  const gain = p.fig ? ((p.fig.value > 0 ? '+' : '') + E.figText({ ...p.fig, unit: '%' })) : '';   // 13.26 → +13.3% (computed, never typed)
  return {
    win: [at.in, SWAP + .02],
    keys: [[at.in, 478, 860, 1.0], [SWAP, 478, 860, 1.03]],
    fast: [[J + .01, J + .16]],
    // frame 0 turning · AMD catches the die-light · each engraved word racks in · caps ignite at shrinking gaps · lift ·
    // dies rise at uneven offsets · the figure faces the lens · tag · read · reassembly · seal (gap CV 0.58, 19 % near the median)
    events: [0, .1, .36, .58, at.your, at.your + .09, at.nasdaq, at.nasdaq + .31, at.fund, at.fund + .1,
      at.it, at.it + .13, at.it + .24, at.it + .33, at.it + .4, at.it + .455, J, J + .07, J + .16, J + .27, at.thirteen, at.thirteen + .12,
      at.thirteen + .79, at.percent, A.google - .44, A.google - .08],
    build() {
      stage = K.stage(); cam.append(stage);
      H = K.buildPackage(stage);
      H.fig.textContent = gain;
    },
    render(t) {
      const ps = K.pose(t, A);
      // focus plane: AMD mark → racks down the lid to the fund line on "your" → the package under pressure → the flying lid
      const ch = [['x', ps.rx], ['z', ps.rz]];
      const zLogo = K.worldZ(ps, ch, [ps.lx - 90, ps.ly - 146, 40 + ps.lift]);
      const zFund = K.worldZ(ps, ch, [ps.lx - 60, ps.ly + 120, 40 + ps.lift]);
      const zPkg = K.worldZ(ps, ch, [0, 0, 20]);
      const zLid = K.worldZ(ps, ch, [ps.lx, ps.ly, 20 + ps.lift]);
      const r1 = K.heavy(E.P(t, at.your - .06, at.your + .3)), r2 = K.std(E.P(t, at.it, J)), r3 = K.expo(E.P(t, J + .05, J + .4));
      let zf = E.lerp(zLogo, zFund, r1); zf = E.lerp(zf, (zLogo + zFund) / 2, r2); zf = E.lerp(zf, zLid + 10, r3);
      zf = E.lerp(zf, zPkg + 160, E.P(t, A.google - .44, A.google - .2));
      K.renderPackage(H, t, ps, zf, A);
      E.frame.pool = { x: ps.x, y: ps.y + 260 * ps.s, r: .8 + .5 * ps.bloom, k: .25 + .6 * ps.bloom + .3 * ps.seam };
    },
  };
});
