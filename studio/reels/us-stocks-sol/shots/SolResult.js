// @shot {"props": ["shares", "usd", "inr"], "anchors": ["in", "usd", "inr"]}
// The app window returns (same asset, Holdings tab): the dollar return pops, then the rupee return lands and its bar
// shrinks from the dollar length to its own (E.bez(.24,.26,.18,1), 0.4 s) under a yellow highlight.
'use strict';
E.shot('SolResult', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, BW = 560;
  let win, rU, rI, bU, bI, hl;
  return {
    win: [T, N],
    events: [T, at.usd, at.inr, at.inr + 0.4],
    build() {
      const scr = S.screen(cam, 'linear-gradient(90deg,#f39a52 0%,#f8c79c 9%,#fbe7d6 18%,#fbf1e8 100%)');
      win = S.window(scr, 'Holdings');
      const m = E.el(`<div class="abs" style="left:240px;top:0;width:640px;height:580px"></div>`); win.append(m);
      m.append(E.el(`<div class="abs" style="left:0;top:22px;font-weight:600;font-size:18px;color:${S.INK}">Holdings</div>`));
      m.append(E.el(`<div class="abs" style="left:0;top:58px;width:640px;height:1px;background:#efe7e0"></div>`));
      m.append(E.el(`<div class="abs" style="left:0;top:78px;display:flex;align-items:center;gap:14px"><img src="${E.asset('assets/logo-google.png')}" style="width:104px;height:36px;object-fit:contain;object-position:0 50%"><span style="font-weight:500;font-size:18px;color:${S.GREY}">${p.shares.value} shares · bought and sold</span></div>`));
      const row = (y, lab, fig, col) => {
        const r = E.el(`<div class="abs" style="left:0;top:${y}px;width:640px;height:140px;opacity:0">
          <div style="font-weight:500;font-size:18px;color:${S.GREY}">${lab}</div>
          <div class="f" style="position:relative;display:inline-block;margin-top:6px;font-weight:650;font-size:56px;letter-spacing:-.03em;color:${col};line-height:1.1">${E.esc(S.pct(fig))}</div>
          <div class="bar" style="margin-top:10px;height:14px;width:${BW}px;border-radius:7px;background:${col};transform-origin:0 50%"></div></div>`);
        m.append(r); return r;
      };
      rU = row(140, 'Your return in dollars', p.usd, '#14864a');
      rI = row(300, 'Your return in rupees', p.inr, S.INK);
      hl = E.el(`<div class="abs" style="left:-6px;top:4px;height:62px;width:0;background:${S.YEL};z-index:-1;border-radius:4px"></div>`);
      const f = rI.querySelector('.f'); f.style.zIndex = 0; f.prepend(hl);
      bU = rU.querySelector('.bar'); bI = rI.querySelector('.bar');
    },
    render(t) {
      E.frame.sub = 'dark';
      css(win, { transform: `scale(${E.lerp(1.04, 1, S.settle(P(S.q(t - T), 0, 0.13)))})`, transformOrigin: '50% 30%' });
      rU.style.opacity = t >= at.usd ? (t >= at.inr ? 0.4 : 1) : 0;
      rI.style.opacity = t >= at.inr ? 1 : 0;
      bI.style.transform = `scaleX(${E.lerp(1, p.inr.value / p.usd.value, S.land(P(t, at.inr + 0.1, at.inr + 0.5)))})`;
      hl.style.width = (E.eOut(P(t, at.inr + 0.35, at.inr + 0.6)) * 200) + 'px';
    },
  };
});
