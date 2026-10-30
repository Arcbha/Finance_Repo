// @shot {"props": ["filled"], "anchors": ["in", "bite"]}
// The coin alone under one keynote spotlight. filled 0: three dotted bite outlines close in on its rim from off-frame
// and lock there (the three risks, unnamed). filled 1: the first bite is gone — the bitten piece slides away, two
// outlines remain, the next one pulses on its word.
// props: filled (0|1), ground, spill · anchors: in, bite (outlines lock / the next one pulses)
'use strict';
E.shot('CoinBites', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 2.5, BT = at.bite;
  const D = 400, CX = 478, CY = 760, f = +p.filled || 0, s = D / 200;
  let beam, coin, marks, rings, chunk;
  return {
    win: [T - 0.05, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.06]],
    fast: [],
    events: [T, BT - 0.5, BT - 0.25, BT, T + 0.4],
    capModes: K.dark(T, N + 0.3),
    build() {
      beam = E.el(`<div class="abs" style="left:${CX - 420}px;top:150px;width:840px;height:1120px;clip-path:polygon(38% 0,62% 0,100% 100%,0 100%);background:linear-gradient(180deg,rgba(255,240,200,.30),rgba(255,240,200,.05) 75%,rgba(255,240,200,0));filter:blur(18px)"></div>`);
      const pool = E.el(`<div class="abs" style="left:${CX - 380}px;top:${CY + D / 2 + 40}px;width:760px;height:150px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,230,170,.35),rgba(255,230,170,0))"></div>`);
      coin = K.coin(ctx.uid, D);
      marks = E.el(`<svg data-asset="bite-marks" class="abs" style="left:${CX - 450}px;top:${CY - 450}px;overflow:visible" width="900" height="900" viewBox="-450 -450 900 900">
        ${[0, 1, 2].map(j => `<circle r="${34 * s}" fill="none" stroke="#ffffff" stroke-width="6" stroke-dasharray="12 14" stroke-linecap="round"/>`).join('')}</svg>`);
      rings = [...marks.querySelectorAll('circle')];
      chunk = E.el(`<div data-asset="bitten-piece" class="abs" style="left:0;top:0;width:${68 * s}px;height:${68 * s}px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#fff0b8,#e8b84a 50%,#9a6a18);box-shadow:0 20px 40px rgba(0,0,0,.5)"></div>`);
      cam.append(beam, pool, marks, chunk, coin.el);
    },
    render(t) {
      K.fade(layer, t, T, N);
      const sp = E.P(t, T, N);
      coin.set({ x: CX, y: CY + 6 * Math.sin(t * 1.4), rot: -8 + 16 * sp, bites: [f, 0, 0], shadowA: .65 });
      rings.forEach((r, j) => {
        let k, o;
        if (!f) { k = E.eOut(E.P(t, BT - 0.75 + j * 0.25, BT - 0.2 + j * 0.25)); o = E.P(t, BT - 0.8 + j * 0.25, BT - 0.6 + j * 0.25) }
        else { k = 1; o = j === 0 ? 0 : 1 }
        const pulse = f && j === 1 ? Math.max(0, Math.sin(Math.PI * E.P(t, BT, BT + 0.6))) : 0;
        const [x, y] = K.biteXY(j, (100 + 330 * (1 - k)) * s), rot = -8 + 16 * sp, a = rot * Math.PI / 180;
        r.setAttribute('cx', (x * Math.cos(a) - y * Math.sin(a)).toFixed(1)); r.setAttribute('cy', (x * Math.sin(a) + y * Math.cos(a) + 6 * Math.sin(t * 1.4)).toFixed(1));
        r.setAttribute('r', (34 * s * (1 + .18 * pulse)).toFixed(1)); r.setAttribute('opacity', o.toFixed(3));
        r.setAttribute('stroke', pulse > .05 ? E.T.lossHi : '#ffffff');
      });
      // the bitten piece slides away (filled only)
      const g = E.eIO(E.P(t, T + 0.15, T + 1.1)), [bx, by] = K.biteXY(0, 100 * s);
      E.css(chunk, { display: f ? 'block' : 'none', opacity: 1 - E.P(t, T + 0.7, T + 1.2), transform: `translate(${CX + bx - 34 * s + 260 * g}px,${CY + by - 34 * s - 120 * g}px) rotate(${40 * g}deg) scale(${1 - .3 * g})` });
    },
  };
});
