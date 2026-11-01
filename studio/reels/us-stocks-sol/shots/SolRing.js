// @shot {"props": ["buy", "sell", "gain"], "anchors": ["in", "land"]}
// White UI inside the iridescent ring glow (reference 72–80 s). The price card ticks on a fixed 0.40 s grid with
// no decoration (spec d), landing on the spoken figure; the gain pill pops after it.
'use strict';
E.shot('SolRing', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, L = at.land;
  const ticks = [L - 1.2, L - 0.8, L - 0.4, L];
  let ring, card, price, pill;
  return {
    win: [T, N],
    events: [T, ...ticks, L + 0.2],
    build() {
      const scr = S.screen(cam, '#fff');
      ring = S.ring(scr, 940, 600);
      card = E.el(`<div data-asset="price-card" class="abs" style="left:${S.W / 2 - 230}px;top:${S.H / 2 - 140}px;width:460px;height:250px;border-radius:16px;background:#fff;box-shadow:0 0 0 1px rgba(0,0,0,.05),0 18px 40px rgba(60,40,120,.10);padding:24px 28px">
        <div style="display:flex;align-items:center;gap:12px"><img src="${E.asset('assets/logo-google.png')}" style="width:96px;height:32px;object-fit:contain;object-position:0 50%"><span style="font-weight:500;font-size:17px;color:${S.GREY}">GOOGL · per share</span></div>
        <div class="pr" style="margin-top:18px;font-weight:600;font-size:76px;letter-spacing:-.04em;color:${S.INK};line-height:1"></div>
        <div class="pl" style="margin-top:18px;display:flex;align-items:center;gap:12px;opacity:0"><span style="padding:6px 14px;border-radius:8px;background:#e3f6ea;color:#14864a;font-weight:600;font-size:24px">${E.esc(S.pct(p.gain))}</span><span style="font-weight:500;font-size:18px;color:${S.GREY}">in dollars</span></div></div>`);
      scr.append(card); price = card.querySelector('.pr'); pill = card.querySelector('.pl');
    },
    render(t) {
      E.frame.sub = 'dark';
      ring(t, E.eOut(P(t, T, T + 0.5)));
      const k = ticks.reduce((a, c, i) => t >= c ? i + 1 : a, 0);
      price.textContent = S.usd(E.lerp(p.buy.value, p.sell.value, k / ticks.length));
      pill.style.opacity = t >= L + 0.2 ? 1 : 0;
      css(card, { transform: `scale(${E.lerp(1.03, 1, S.settle(P(S.q(t - T), 0, 0.13)))})` });
    },
  };
});
