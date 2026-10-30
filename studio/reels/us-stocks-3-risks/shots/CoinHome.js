// @shot {"props": ["shape", "labels"], "anchors": ["in", "ghost", "labels", "comment"]}
// The loop closes (V11): frame 0's stage again — the red Nifty line, the Nasdaq sign now dark — and the coin back on
// the line, smaller, three bites out of its rim. The outline of the coin it was hangs around it; each bite gets its
// name as a tag; on 'Comment' a speech bubble pops beside it. Holds as the read-breather.
// props: shape (same closes as CoinLeap — geometry only), labels [3 tags], ground · anchors: in, ghost, labels[3], comment
'use strict';
E.shot('CoinHome', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const X0 = 110, X1 = 700, Y0 = 640, Y1 = 900;
  const v = p.shape, mx = Math.max(...v), mn = Math.min(...v);
  const pts = v.map((c, i) => [X0 + (X1 - X0) * i / (v.length - 1), Y0 + (mx - c) / (mx - mn) * (Y1 - Y0)]);
  const [ex, ey] = pts[pts.length - 1];
  const SIGN = [500, 300, 350, 150], D = 200, C = [ex - 60, ey - D / 2 - 6], lt = E.arr(at.labels);
  // each name sits on its own bite, off the coin and off the red line (RUPEE upper right · EXIT left · TAX under the line)
  const LAB = [[C[0] + 92, C[1] - 150, 'center'], [C[0] - 140, C[1] - 52, 'right'], [C[0] + 6, C[1] + 212, 'center']];
  let line, sign, ghost, coin, labs, bubble;
  return {
    win: [T - 0.05, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.03]],
    fast: [],
    events: [T, at.ghost, ...lt, at.comment],
    capModes: K.dark(T, N + 0.3),
    build() {
      const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join(' ');
      const red = E.el(`<div class="abs" style="left:${ex - 420}px;top:${ey - 300}px;width:840px;height:600px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,59,48,.26),rgba(255,59,48,0))"></div>`);
      line = E.el(`<svg data-asset="nifty-line" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1300">
        <path d="${d}" fill="none" stroke="rgba(255,59,48,.35)" stroke-width="22" stroke-linejoin="round" stroke-linecap="round" style="filter:blur(10px)"/>
        <path d="${d}" fill="none" stroke="#ff4a3d" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/></svg>`);
      sign = E.el(`<div data-asset="nasdaq-sign" class="abs" style="left:${SIGN[0]}px;top:${SIGN[1]}px;width:${SIGN[2]}px;height:${SIGN[3]}px;border-radius:20px;background:linear-gradient(180deg,#ffffff,#e4eeff);overflow:hidden;filter:brightness(.32) saturate(.4);box-shadow:0 30px 60px rgba(0,0,0,.6)">
        <img src="${E.asset('assets/logo-nasdaq-inc.png')}" style="position:absolute;left:22px;top:35px;width:210px;height:80px;object-fit:contain;object-position:0 50%"></div>`);
      ghost = E.el(`<svg data-asset="coin-ghost" class="abs" style="left:${C[0] - 140}px;top:${C[1] - 140}px;overflow:visible" width="280" height="280"><circle cx="140" cy="140" r="134" fill="none" stroke="rgba(244,205,85,.6)" stroke-width="4" stroke-dasharray="10 12"/></svg>`);
      labs = p.labels.map((s, j) => E.el(`<div class="abs" style="left:${LAB[j][2] === 'right' ? LAB[j][0] - 300 : LAB[j][0] - 150}px;top:${LAB[j][1] - 26}px;width:300px;text-align:${LAB[j][2]};font-size:${K.SUB}px;font-weight:700;letter-spacing:.08em;line-height:1.1;color:#ffffff;text-shadow:0 2px 16px rgba(0,0,0,.7)">${E.esc(s)}</div>`));
      bubble = E.el(`<svg data-asset="comment-bubble" class="abs" style="left:150px;top:470px;overflow:visible" width="250" height="190" viewBox="0 0 250 190">
        <path d="M30 0 H220 A30 30 0 0 1 250 30 V110 A30 30 0 0 1 220 140 H90 L44 186 L52 140 H30 A30 30 0 0 1 0 110 V30 A30 30 0 0 1 30 0Z" fill="#ffffff"/>
        ${[0, 1, 2].map(i => `<circle class="dt" cx="${85 + i * 40}" cy="70" r="12" fill="${E.T.accent}"/>`).join('')}</svg>`);
      coin = K.coin(ctx.uid, D);
      cam.append(red, sign, line, ghost, coin.el, ...labs, bubble);
    },
    render(t) {
      K.fade(layer, t, T, N, false);
      coin.set({ x: C[0], y: C[1] + 4 * Math.sin(t * 1.3), rot: -6 + 4 * Math.sin(t * .5), bites: [1, 1, 1], shadowA: .6 });
      const g = E.eOut(E.P(t, at.ghost - .1, at.ghost + .4));
      E.css(ghost, { opacity: g, transform: `scale(${E.lerp(1.15, 1, g)}) rotate(${t * 6}deg)` });
      labs.forEach((l, j) => { const k = E.eOut(E.P(t, (lt[j] ?? lt[lt.length - 1]) - 0.04, (lt[j] ?? lt[lt.length - 1]) + 0.2)); E.css(l, { opacity: k > 0 ? 1 : 0, transform: `scale(${E.lerp(1.25, 1, k)})` }) });
      const b = E.eBack(E.P(t, at.comment - 0.05, at.comment + 0.3));
      E.css(bubble, { opacity: E.P(t, at.comment - 0.06, at.comment + 0.06), transform: `scale(${E.lerp(.5, 1, b)})`, transformOrigin: '44px 186px' });
      [...bubble.querySelectorAll('.dt')].forEach((d, i) => d.setAttribute('cy', (70 - 10 * Math.max(0, Math.sin((t - at.comment) * 6 - i * .8))).toFixed(1)));
    },
  };
});
