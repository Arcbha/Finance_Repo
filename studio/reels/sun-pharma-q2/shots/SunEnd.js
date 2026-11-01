// @shot {"props": ["top", "bottom"], "anchors": ["in"]}
// The white end card (reference 1:39–1:44, "Get early access · icon · hellosol.app"), stood upright: the orange ₹
// icon alone first, then the two lines above and below it and a small footer. No third-party marks.
'use strict';
E.shot('SunEnd', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in;
  let ic, a, b, foot;
  return {
    win: [T, T + 30],
    events: [T, T + 0.6],
    build() {
      const scr = S.screen(cam, '#fff');
      ic = S.icon(170, 'orange'); css(ic, { left: (S.CX - 85) + 'px', top: (S.CY - 85) + 'px' }); scr.append(ic);
      a = E.el(`<div class="abs" style="left:0;width:${S.W}px;top:${S.CY - 200}px;text-align:center;font-weight:500;font-size:46px;letter-spacing:-.01em;color:#2a2a2c">${E.esc(p.top)}</div>`); scr.append(a);
      b = E.el(`<div class="abs" style="left:0;width:${S.W}px;top:${S.CY + 135}px;text-align:center;font-weight:500;font-size:46px;letter-spacing:-.01em;color:#2a2a2c">${E.esc(p.bottom)}</div>`); scr.append(b);
      foot = E.el(`<div class="abs" style="left:0;top:1420px;width:${S.W}px;text-align:center;font-weight:500;font-size:24px;line-height:1.35;color:#a5a7ad">${E.esc(p.foot || '')}</div>`); scr.append(foot);
    },
    render(t) {
      E.frame.sub = 'off';
      const u = S.settle(P(S.q(t - T), 0, 0.2));
      css(ic, { transform: `scale(${E.lerp(0.86, 1, u)})`, opacity: u > 0 ? 1 : 0 });
      [a, b, foot].forEach(x => { x.style.opacity = t >= T + 0.6 ? 1 : 0 });
    },
  };
});
