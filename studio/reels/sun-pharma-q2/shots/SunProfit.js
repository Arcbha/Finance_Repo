// @shot {"props": ["mode", "net"], "anchors": ["in", "land"]}
// The host: the PROFIT card on white inside the iridescent ring glow (reference 72–80 s). The value ticks on a fixed
// 0.40 s grid with no decoration (spec d) and lands on the spoken word; its bar follows the value.
// mode "down": last year → this quarter, the red pill after the landing.
// mode "adjusted": the same card without the two bills — ticks up to the adjusted profit; a ghost bar for last year
//   sits just behind; on "above" the green pill pops.
'use strict';
E.shot('SunProfit', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, L = at.land, adj = p.mode === 'adjusted';
  const ticks = [L - 1.2, L - 0.8, L - 0.4, L], BW = 620;
  const from = adj ? p.net.value : p.net.prev, to = adj ? p.adj.value : p.net.value, max = adj ? p.adj.value : p.net.prev;
  let ring, card, val, pill, bar, ghost, gl;
  return {
    win: [T, N],
    events: adj ? [T, ...ticks, at.above] : [T, ...ticks, L + 0.2],
    build() {
      const scr = S.screen(cam, '#fff');
      ring = S.ring(scr);
      card = E.el(`<div data-asset="profit-card" class="abs" style="left:${S.CX - 360}px;top:${S.CY - 270}px;width:720px;height:540px;border-radius:30px;background:#fff;box-shadow:0 0 0 1px rgba(0,0,0,.05),0 24px 60px rgba(60,40,120,.10);padding:44px 50px;box-sizing:border-box">
        <div style="display:flex;align-items:center;gap:18px">${S.logo('logo-sun-pharma', 64, 64, '50% 50%')}<span style="font-weight:500;font-size:28px;color:${S.GREY}">${adj ? 'Profit without the two bills' : 'Net profit · Jul–Sep 2026'}</span></div>
        <div class="v" style="margin-top:36px;font-weight:600;font-size:104px;letter-spacing:-.045em;color:${S.INK};line-height:1"></div>
        <div style="position:relative;margin-top:40px;height:${adj ? 92 : 20}px">
          ${adj ? `<div class="gh" style="position:absolute;left:0;top:56px;height:16px;width:${BW * p.adj.prev / max}px;border-radius:8px;background:#dcdce2"></div><div class="gl" style="position:absolute;left:0;top:${56 + 26}px;font-weight:500;font-size:24px;color:${S.GREY};opacity:0;white-space:nowrap">Last year ${S.cr(p.adj.prev)}</div>` : ''}
          <div class="bar" style="position:absolute;left:0;top:${adj ? 20 : 0}px;height:20px;width:${BW}px;border-radius:10px;background:${S.INK};transform-origin:0 50%"></div></div>
        <div class="pl" style="margin-top:${adj ? 58 : 40}px;display:flex;align-items:center;gap:16px;opacity:0">${adj ? S.pill(S.chg(p.adj), 32) + `<span style="font-weight:500;font-size:26px;color:${S.GREY}">vs last year</span>` : S.pill0(S.chg(p.net), 32) + `<span style="font-weight:500;font-size:26px;color:${S.GREY}">vs last year</span>`}</div></div>`);
      scr.append(card);
      val = card.querySelector('.v'); pill = card.querySelector('.pl'); bar = card.querySelector('.bar'); ghost = card.querySelector('.gh'); gl = card.querySelector('.gl');
    },
    render(t) {
      E.frame.sub = 'dark';
      ring(t, E.eOut(P(t, T, T + 0.5)));
      const k = ticks.reduce((a, c, i) => t >= c ? i + 1 : a, 0), v = E.lerp(from, to, k / ticks.length);
      val.textContent = S.cr(v);
      val.style.color = !adj && k === ticks.length ? S.RED : S.INK;
      bar.style.transform = `scaleX(${v / max})`;
      bar.style.background = !adj && k === ticks.length ? S.RED : S.INK;
      pill.style.opacity = t >= (adj ? at.above : L + 0.2) ? 1 : 0;
      if (gl) gl.style.opacity = t >= L + 0.2 ? 1 : 0;
      css(card, { transform: `scale(${E.lerp(1.03, 1, S.settle(P(S.q(t - T), 0, 0.13)))})` });
    },
  };
});
