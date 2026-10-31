// @shot {"props": ["months", "unit", "slab", "kinetic"], "anchors": ["in", "reveal", "leave", "ladder", "slip", "salary"]}
// Kinetic, on the white cyc (opens under the phone photo): a 24-tick clock pinned left, "24" in its face, MONTHS
// under it; the hand sweeps on an ease-in-out and the coin rides its tip — and hops off long before the hand closes the
// loop. Tax slabs snap in as a staircase on the right, a payslip slides onto the top step on 'like', and on 'salary'
// the coin drops onto the same step (one overshoot); SLAB RATE tags it.
// props: months (figures:… hero), unit (tag), slab (tag), kinetic, ground, spill · anchors: see header
'use strict';
E.shot('TaxClock', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const C = [300, 620], R = 175, D = 84, LEFT = at.leave;
  const STEPS = [[560, 900, 120], [560, 830, 180], [560, 760, 240], [560, 690, 300]], TOPY = 690;
  const SLIP = [575, 440, 170, 236], LAND = [790, TOPY - D / 2 + 4];
  const months = Math.round(p.months.value), LEAVE_ANG = -90 + 360 * 9 / months;
  let face, hand, wedge, hero, unit, steps, slip, slab, coin;
  const ang = t => -90 + 360 * (11 / months) * E.eIO(E.P(t, T, LEFT + 1.4));
  const polar = (a, r) => [C[0] + r * Math.cos(a * Math.PI / 180), C[1] + r * Math.sin(a * Math.PI / 180)];
  return {
    win: [T - 0.05, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.04]],
    fast: [],
    events: [T, at.reveal, LEFT, at.ladder, at.slip, at.salary, at.salary + 0.4],
        build() {
      face = E.el(`<svg data-asset="tax-clock" class="abs" style="left:${C[0] - R - 20}px;top:${C[1] - R - 20}px;overflow:visible" width="${2 * R + 40}" height="${2 * R + 40}" viewBox="${-R - 20} ${-R - 20} ${2 * R + 40} ${2 * R + 40}">
        <circle r="${R + 12}" fill="#0c0e13" stroke="rgba(255,255,255,.18)" stroke-width="3"/>
        ${Array.from({ length: months }, (_, i) => { const a = (i / months) * 2 * Math.PI - Math.PI / 2, r1 = R - (i % 6 ? 6 : 20); return `<line x1="${(r1 * Math.cos(a)).toFixed(1)}" y1="${(r1 * Math.sin(a)).toFixed(1)}" x2="${(R * Math.cos(a)).toFixed(1)}" y2="${(R * Math.sin(a)).toFixed(1)}" stroke="rgba(255,255,255,${i % 6 ? .45 : .9})" stroke-width="${i % 6 ? 3 : 5}" stroke-linecap="round"/>` }).join('')}
        <path class="wd" d="" fill="rgba(80,150,255,.28)"/></svg>`);
      wedge = face.querySelector('.wd');
      hand = E.el(`<div class="abs" style="left:${C[0] - 4}px;top:${C[1] - R + 24}px;width:8px;height:${R - 24}px;border-radius:4px;background:#ffffff;transform-origin:4px ${R - 24}px"></div>`);
      hero = E.el(`<div class="abs" style="left:${C[0] - 150}px;top:${C[1] - K.HERO * .52}px;width:300px;text-align:center;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:#ffffff">${months}</div>`);
      unit = E.el(`<div class="abs" style="left:${C[0] - 150}px;top:${C[1] + R + 34}px;width:300px;text-align:center;font-size:${K.TAG}px;font-weight:600;letter-spacing:.16em;color:var(--accent)">${E.esc(p.unit)}</div>`);
      steps = E.el(`<div data-asset="tax-slabs" class="abs" style="left:560px;top:690px;width:300px;height:266px"></div>`);
      STEPS.forEach(([x, y, w], i) => steps.appendChild(E.el(`<div class="abs" style="left:${x - 560}px;top:${y - 690}px;width:${w}px;height:56px;border-radius:12px;background:linear-gradient(180deg,${['#2b3a5c', '#33497a', '#3d5a99', '#4a6fc0'][i]},#1a2238);box-shadow:0 1px 0 rgba(255,255,255,.2) inset,0 20px 40px rgba(13,18,34,.25)"></div>`)));
      slip = E.el(`<div data-asset="payslip" class="abs" style="left:${SLIP[0]}px;top:${SLIP[1]}px;width:${SLIP[2]}px;height:${SLIP[3]}px;border-radius:10px;background:#f7f8fb;box-shadow:0 24px 50px rgba(13,18,34,.25);overflow:hidden">
        <div class="abs" style="left:0;top:0;width:${SLIP[2]}px;height:46px;background:#34a853"></div>
        ${[0, 1, 2, 3, 4].map(i => `<div class="abs" style="left:18px;top:${70 + i * 30}px;width:${[110, 80, 120, 70, 100][i]}px;height:9px;border-radius:5px;background:#c9ced8"></div><div class="abs" style="left:${SLIP[2] - 52}px;top:${70 + i * 30}px;width:34px;height:9px;border-radius:5px;background:#9aa1b0"></div>`).join('')}</div>`);
      slab = E.el(`<div class="abs" style="left:560px;top:${STEPS[0][1] + 84}px;font-size:${K.TAG}px;font-weight:600;letter-spacing:.16em;color:var(--accent)">${E.esc(p.slab)}</div>`);
      coin = K.coin(ctx.uid, D);
      cam.append(face, hand, hero, unit, steps, slip, slab, coin.el);
    },
    render(t) {
      K.fade(layer, t, T, N);
      K.snapIn(face, t, T, { s0: 1.08, dur: 0.36 });
      K.snapIn(hero, t, T + 0.12, { dy: 20, dur: 0.3 });
      K.snapIn(unit, t, T + 0.2, { dy: 10, dur: 0.3 });
      const a = ang(t);
      E.css(hand, { transform: `rotate(${a + 90}deg)`, opacity: E.eOut(E.P(t, T, T + 0.3)) });
      const pr = (a + 90) / 360, big = pr > .5 ? 1 : 0, [wx, wy] = [R * Math.cos(a * Math.PI / 180), R * Math.sin(a * Math.PI / 180)];
      wedge.setAttribute('d', pr > 0.002 ? `M0 0 L0 ${-R} A${R} ${R} 0 ${big} 1 ${wx.toFixed(1)} ${wy.toFixed(1)}Z` : '');
      // the coin rides the hand's tip, hops off at LEFT, arcs to the top step, lands on 'salary'
      const tip = polar(Math.min(a, LEAVE_ANG), R + 6);
      const h = E.eIO(E.P(t, LEFT, at.salary + 0.05)), land = E.eBack(E.P(t, at.salary - 0.05, at.salary + 0.3));
      const x = E.lerp(tip[0], LAND[0], h), y = E.lerp(tip[1], LAND[1] - 60, h) - 220 * Math.sin(Math.PI * h) + 60 * land;
      coin.set({ x, y, rot: 300 * h, o: E.eOut(E.P(t, T + 0.1, T + 0.3)), shadowA: .5 });
      // slabs, then the payslip slides onto the top step, then the coin; the tag lands with it
      E.css(steps, { opacity: E.eOut(E.P(t, at.ladder, at.ladder + 0.1)) });
      [...steps.children].forEach((s, i) => K.snapIn(s, t, at.ladder + i * 0.07, { dx: 60, dur: 0.24 }));
      K.snapIn(slip, t, at.slip, { dx: 120, dy: -40, dur: 0.32, ease: K.LAND });
      K.snapIn(slab, t, at.salary + 0.1, { dy: 12, dur: 0.3 });
    },
  };
});
