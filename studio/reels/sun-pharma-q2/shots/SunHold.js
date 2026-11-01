// @shot {"props": ["price", "closes"], "anchors": ["in", "up"]}
// 01 THE PARADOX — frame 0 already moving: the holdings screen of a phone app on a peach ground (the reference's
// product UI, stood upright). The two-week line draws in 15 Hz steps, the price ticks on a 0.40 s grid (spec d) and
// lands on "up" with the green pill; the results-day point jumps a notch higher on the same frame.
'use strict';
E.shot('SunHold', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, U = at.up;
  const ticks = [U - 1.2, U - 0.8, U - 0.4, U];
  let win, price, pill, poly, dot, cw = 652, ch = 260;
  const cl = p.closes, lo = Math.min(...cl, p.price.first), hi = Math.max(...cl, p.price.last);
  const px = i => 10 + i * (cw - 20) / cl.length, py = v => 16 + (hi - v) / (hi - lo) * (ch - 32);
  return {
    win: [T, N],
    events: [T, ...ticks, U + 0.1],
    build() {
      const scr = S.screen(cam, S.PEACH);
      const ph = S.phone(scr, 'Portfolio', 'Holdings'); win = ph.win;
      const b = ph.body;
      b.append(E.el(`<div class="abs" style="left:0;top:10px;display:flex;align-items:center;gap:22px">
        <div style="width:104px;height:104px;border-radius:24px;background:#fff;box-shadow:inset 0 0 0 1.5px #efe7e0;display:flex;align-items:center;justify-content:center">${S.logo('logo-sun-pharma', 86, 86, '50% 50%')}</div>
        <div><div style="font-weight:600;font-size:36px;color:${S.INK};letter-spacing:-.01em">Sun Pharma</div><div style="margin-top:4px;font-weight:500;font-size:24px;color:${S.GREY}">SUNPHARMA · NSE</div></div></div>`));
      price = E.el(`<div class="abs" style="left:0;top:160px;font-weight:600;font-size:96px;letter-spacing:-.04em;color:${S.INK};line-height:1"></div>`); b.append(price);
      pill = E.el(`<div class="abs" style="left:0;top:282px;display:flex;align-items:center;gap:16px;opacity:0">${S.pill(p.price.pct, 30)}<span style="font-weight:500;font-size:26px;color:${S.GREY}">today</span></div>`); b.append(pill);
      const svg = E.el(`<svg data-asset="price-line" class="abs" width="${cw}" height="${ch}" style="left:0;top:380px;overflow:visible"><polyline fill="none" stroke="${S.GRN}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/><circle r="11" fill="${S.GRN}" stroke="#fff" stroke-width="4" opacity="0"/></svg>`);
      b.append(svg); poly = svg.querySelector('polyline'); dot = svg.querySelector('circle');
      b.append(E.el(`<div class="abs" style="left:0;top:${380 + ch + 30}px;width:${cw}px;height:1.5px;background:#efe7e0"></div>`));
      ['Invested', 'Current value', 'Day’s change'].forEach((l, i) => b.append(E.el(`<div class="abs" style="left:0;top:${380 + ch + 60 + i * 64}px;width:${cw}px;display:flex;justify-content:space-between;align-items:center"><span style="font-weight:500;font-size:26px;color:${S.GREY}">${l}</span><span style="height:14px;width:${150 + S.hash(i + 3) * 110}px;border-radius:7px;background:#efe9e3"></span></div>`)));
    },
    render(t) {
      E.frame.sub = 'dark';
      const u = S.settle(P(S.q(t - T), 0, 0.13));
      css(win, { transform: `scale(${E.lerp(1.04, 1, u)})`, transformOrigin: '50% 30%' });
      const k = ticks.reduce((a, c, i) => t >= c ? i + 1 : a, 0);
      price.textContent = S.rs(E.lerp(p.price.first, p.price.last, k / ticks.length));
      pill.style.opacity = t >= U ? 1 : 0;
      // the line draws over the earlier closes on the 15 Hz grid; the last point (results day) only on "up"
      const n = cl.length, shown = Math.min(n, 1 + Math.floor(S.q(t - T) * 15 / 2));
      const pts = cl.slice(0, shown).map((v, i) => [px(i), py(v)]);
      if (t >= U) pts.push([px(n), py(p.price.last)]);
      poly.setAttribute('points', pts.map(q => q.join(',')).join(' '));
      const last = pts[pts.length - 1]; dot.setAttribute('cx', last[0]); dot.setAttribute('cy', last[1]); dot.setAttribute('opacity', 1);
    },
  };
});
