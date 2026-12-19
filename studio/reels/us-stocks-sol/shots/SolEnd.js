// @shot {"props": ["left", "right"], "anchors": ["in"]}
// The white end card (reference 1:39–1:44, "Get early access · icon · hellosol.app"): the orange ₹ icon alone first,
// then the two words either side and a small footer.
'use strict';
E.shot('SolEnd', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in;
  let ic, l, r, foot;
  return {
    win: [T, T + 30],
    events: [T, T + 0.6],
    build() {
      const scr = S.screen(cam, '#fff');
      ic = S.icon(112, 'orange'); css(ic, { left: (S.W / 2 - 56) + 'px', top: (S.H / 2 - 66) + 'px' }); scr.append(ic);
      l = E.el(`<div class="abs" style="right:${S.W / 2 + 92}px;top:${S.H / 2 - 27}px;font-weight:500;font-size:30px;letter-spacing:-.01em;color:#2a2a2c;white-space:nowrap">${E.esc(p.left)}</div>`); scr.append(l);
      r = E.el(`<div class="abs" style="left:${S.W / 2 + 92}px;top:${S.H / 2 - 27}px;font-weight:500;font-size:30px;letter-spacing:-.01em;color:#2a2a2c;white-space:nowrap">${E.esc(p.right)}</div>`); scr.append(r);
      foot = E.el(`<div class="abs" style="left:0;top:${S.H - 62}px;width:${S.W}px;text-align:center;font-weight:500;font-size:16px;line-height:1.35;color:#a5a7ad">${E.esc(p.foot || '')}</div>`); scr.append(foot);
    },
    render(t) {
      E.frame.sub = 'off';
      const u = S.settle(P(S.q(t - T), 0, 0.2));
      css(ic, { transform: `scale(${E.lerp(0.86, 1, u)})`, opacity: u > 0 ? 1 : 0 });
      [l, r, foot].forEach(x => { x.style.opacity = t >= T + 0.6 ? 1 : 0 });
    },
  };
});
