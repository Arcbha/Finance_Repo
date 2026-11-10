// @shot {"props": ["aroll", "kinetic"], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd"]}
// HostSocket — the second frames, same lit void. Google's TPU tray glides in from the depth on the right (GOOGLE in
// its silkscreen, the TPU powers on, OWN AI CHIP); the sealed AMD package waits in the foreground, dark and out of
// focus. On "but" an empty host socket on Google's own tray lights up (HOST CPU); on "picked" the AMD package racks into
// focus, glides down out of the foreground and seats in the socket on "AMD" — and the two chips breathe together.
'use strict';
E.shot('HostSocket', ctx => {
  const { at, cam } = ctx, K = E.EK;
  const pv = ctx.prev ? ctx.prev.at : {};
  const A = { ...pv, ...at, hookAmd: pv.amd };
  const T = at.in, N = ctx.next ? ctx.next.at.in : at.amd + .9;
  let stage, H, TR;
  return {
    win: [T, N + .45],
    keys: [[T, 478, 860, 1.03], [N, 478, 860, 1.06]],
    fast: [[at.picked + .1, at.picked + .32]],
    events: [T, at.google, at.google + .24, at.makes, at.makes + .37, at.own, at.ai, at.chips + .1, at.chips + .45, at.but, at.but + .15,
      at.still, at.picked, at.picked + .25, at.amd + .05, at.amd + .26, at.amd + .52],
    build() {
      stage = K.stage(); cam.append(stage);
      TR = K.buildTray(stage);
      H = K.buildPackage(stage);
      H.fig.textContent = '';
    },
    render(t) {
      const tp = K.trayPose(t, A), ps = K.pose(t, A);
      const tch = [['x', tp.rx], ['z', tp.rz]];
      const zTpu = K.worldZ(tp, tch, [K.TPU[0], K.TPU[1], 20]), zSock = K.worldZ(tp, tch, [K.SOCK[0], K.SOCK[1], 20]);
      const pch = [['x', ps.rx], ['z', ps.rz]], zPkg = K.worldZ(ps, pch, [0, 0, 20]);
      // focus: (the hook's package) → Google's TPU → the empty socket on "but" → follows AMD down into it
      let zf = E.lerp(zPkg + 160, zTpu, K.heavy(E.P(t, at.google - .2, at.google + .3)));
      zf = E.lerp(zf, zSock, K.std(E.P(t, at.but, at.but + .35)));
      zf = E.lerp(zf, zSock, 1);
      K.renderTray(TR, t, tp, zf, A);
      K.renderPackage(H, t, ps, zf, A);
      const seat = E.P(t, at.amd, at.amd + .3);
      E.frame.pool = { x: E.lerp(tp.x + 40, tp.x - 20, seat), y: tp.y + 210, r: 1.1 + .25 * seat, k: .3 + .25 * K.expo(E.P(t, at.makes, at.makes + .4)) + .3 * seat };
      // fade out under the next shot's entry (rows after section 1 are stand-ins)
      const o = 1 - E.P(t, N, N + .42);
      E.css(ctx.layer, { opacity: o.toFixed(3), filter: o < 1 ? `blur(${((1 - o) * 14).toFixed(1)}px)` : 'none' });
    },
  };
});
