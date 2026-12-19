// @shot {"props": ["from", "to"], "anchors": ["in", "tick"]}
// The ₹ icon on black with a red badge (reference 34.5–37.1 s, spec d): the badge counts the rupees a dollar buys,
// hard digit swaps every 0.40 s, no scale pop; 0.2 s after the last value the icon swells through (accelerating,
// ln-scale E.bez(.77,0,.91,1.02)) until its blue is the whole screen.
'use strict';
E.shot('SolBadge', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, n = Math.round(p.from.value - p.to.value);
  const ticks = Array.from({ length: n }, (_, i) => at.tick + i * 0.4), sw = ticks[n - 1] + 0.6;
  let wrap, badge;
  return {
    win: [T, N],
    events: [T, ...ticks, sw],
    build() {
      const scr = S.screen(cam, '#000');
      wrap = E.el(`<div class="abs" style="left:${S.W / 2 - 66}px;top:${S.H / 2 - 92}px;width:132px;height:132px;transform-origin:50% 50%"></div>`);
      const ic = S.icon(132); E.css(ic, { left: 0, top: 0 }); wrap.append(ic);
      badge = E.el(`<div data-asset="rate-badge" class="abs" style="right:-24px;top:-22px;min-width:60px;height:60px;padding:0 12px;border-radius:30px;background:#ff3b30;color:#fff;font-weight:600;font-size:30px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 4px #000"></div>`);
      wrap.append(badge); scr.append(wrap);
    },
    render(t) {
      const k = ticks.reduce((a, c, i) => t >= c ? i + 1 : a, 0);
      badge.textContent = String(Math.round(E.lerp(p.from.value, p.to.value, k / n)));
      const u = P(S.q(t), sw, sw + 0.61), s = Math.exp(Math.log(9) * S.swellE(u));
      css(wrap, { transform: `translateY(${-20 * S.swellE(u)}px) scale(${s})` });
      badge.style.opacity = u > 0.75 ? 0 : 1;
    },
  };
});
