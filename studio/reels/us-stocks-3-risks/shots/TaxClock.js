// @shot {"props": ["head", "months", "unit"], "anchors": ["in", "form", "head", "clock", "slab", "leave", "bite"]}
// Tax on the black stage: the coin flies its arc home from the top-right and lands on an Indian income-tax return;
// then a 24-tick clock (one tick per month) sweeps; tax slabs rise as steps; the coin hops off the rim before the
// hand completes its loop and lands on the top slab — the third bite fills.
// props: head (heading), months (figures:… — the hero), unit (tag), ground · anchors: in, form, head, clock, slab, leave, bite
'use strict';
E.shot('TaxClock', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const C = [478, 680], R = 210, D = 120, FORM = [300, 960], TOP = [C[0], C[1] - R], STEP = [804, 1010 - D / 2 + 4];
  const months = Math.round(p.months.value);
  let head, form, clock, ticks, wedge, hand, hero, unit, slabs, coin, trail;
  return {
    win: [T - 0.05, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.05]],
    fast: [],
    events: [T, at.form, at.head, at.clock, at.clock + 0.6, at.slab, at.leave, at.bite],
    capModes: K.dark(T, N + 0.3),
    build() {
      head = E.el(`<div class="abs" style="left:110px;top:282px;width:736px;text-align:center;font-size:${K.HEAD}px;font-weight:600;letter-spacing:-.03em;line-height:1.1;color:#fff">${E.esc(p.head)}</div>`);
      form = E.el(`<div data-asset="itr-form" class="abs" style="left:${FORM[0] - 190}px;top:${FORM[1] - 150}px;width:380px;height:300px;border-radius:18px;background:#f7f8fb;box-shadow:0 30px 60px rgba(0,0,0,.55);overflow:hidden">
        <div class="abs" style="left:0;top:0;width:380px;height:70px;background:linear-gradient(90deg,#1d3f8f,#2b5bd0)"></div>
        <svg class="abs" style="left:20px;top:11px" width="48" height="48" viewBox="-24 -24 48 48"><circle r="20" fill="none" stroke="#fff" stroke-width="3"/>${[...Array(12)].map((_, i) => `<line x1="0" y1="0" x2="${(17 * Math.cos(i * Math.PI / 6)).toFixed(1)}" y2="${(17 * Math.sin(i * Math.PI / 6)).toFixed(1)}" stroke="#fff" stroke-width="2"/>`).join('')}</svg>
        <div class="abs" style="left:84px;top:22px;width:180px;height:10px;border-radius:5px;background:rgba(255,255,255,.85)"></div>
        <div class="abs" style="left:84px;top:40px;width:120px;height:8px;border-radius:4px;background:rgba(255,255,255,.55)"></div>
        ${[0, 1, 2, 3, 4].map(i => `<div class="abs" style="left:28px;top:${100 + i * 36}px;width:${[300, 240, 280, 180, 220][i]}px;height:12px;border-radius:6px;background:#d5d9e2"></div>`).join('')}
        <div class="abs" style="left:250px;top:236px;width:100px;height:36px;border-radius:8px;border:3px solid ${E.T.loss}"></div></div>`);
      clock = E.el(`<svg data-asset="tax-clock" class="abs" style="left:${C[0] - R - 30}px;top:${C[1] - R - 30}px;overflow:visible" width="${2 * R + 60}" height="${2 * R + 60}" viewBox="${-R - 30} ${-R - 30} ${2 * R + 60} ${2 * R + 60}">
        <circle r="${R + 18}" fill="rgba(255,255,255,.04)"/><path class="wd" d="" fill="rgba(${E.T.accentRGB},.28)"/>
        <circle r="${R}" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="5"/>
        ${[...Array(months)].map((_, i) => { const a = -Math.PI / 2 + i * 2 * Math.PI / months; return `<line class="tk" x1="${((R - 26) * Math.cos(a)).toFixed(1)}" y1="${((R - 26) * Math.sin(a)).toFixed(1)}" x2="${((R - 8) * Math.cos(a)).toFixed(1)}" y2="${((R - 8) * Math.sin(a)).toFixed(1)}" stroke="rgba(255,255,255,.4)" stroke-width="6" stroke-linecap="round"/>` }).join('')}
        <line class="hd" x1="0" y1="0" x2="0" y2="${-(R - 40)}" stroke="${E.T.accentHi}" stroke-width="8" stroke-linecap="round"/><circle r="12" fill="${E.T.accentHi}"/></svg>`);
      ticks = [...clock.querySelectorAll('.tk')]; wedge = clock.querySelector('.wd'); hand = clock.querySelector('.hd');
      hero = E.el(`<div class="abs" style="left:${C[0] - 300}px;top:${C[1] - K.HERO * .62}px;width:600px;text-align:center;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:#fff">${months}</div>`);
      unit = E.el(`<div class="abs" style="left:${C[0] - 200}px;top:${C[1] + 66}px;width:400px;text-align:center;font-size:${K.TAG}px;font-weight:600;letter-spacing:.16em;color:rgba(255,255,255,.75)">${E.esc(p.unit)}</div>`);
      slabs = E.el(`<div data-asset="tax-slabs" class="abs" style="left:590px;top:950px;width:260px;height:230px"></div>`);
      [50, 90, 130, 170].forEach((h, i) => slabs.appendChild(E.el(`<div class="abs" style="left:${i * 62}px;top:${230 - h}px;width:56px;height:${h}px;border-radius:10px 10px 4px 4px;background:linear-gradient(180deg,${i === 3 ? E.T.lossHi : '#e8ebf1'},${i === 3 ? E.T.loss : '#9aa1b0'});transform-origin:50% 100%"></div>`)));
      trail = E.el(`<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1300"><path d="M900 250 Q 640 300 ${FORM[0] + 40} ${FORM[1] - 150}" fill="none" stroke="rgba(244,205,85,.55)" stroke-width="4" stroke-dasharray="4 14" stroke-linecap="round"/></svg>`);
      coin = K.coin(ctx.uid, D);
      cam.append(trail, form, clock, slabs, hero, unit, head, coin.el);
    },
    render(t) {
      K.fade(layer, t, T, N);
      const ck = E.eOut(E.P(t, at.clock - 0.1, at.clock + 0.35)), back = E.eIO(E.P(t, at.clock - 0.2, at.clock + 0.4));
      E.css(trail, { opacity: .9 * E.P(t, T, T + .3) * (1 - back), clipPath: `inset(0 0 0 ${100 - 100 * E.eOut(E.P(t, T, at.form))}%)` });
      // the return lands on the tax return, which then steps back for the clock
      const fk = E.eOut(E.P(t, at.form - 0.45, at.form + 0.05));
      E.css(form, { opacity: fk * (1 - .6 * back), transform: `translate(${-150 * back}px,${(1 - fk) * 60 + 150 * back}px) rotate(${-4 + 2 * back}deg) scale(${1 - .45 * back})`, filter: `blur(${(1 - fk) * 12}px)` });
      E.blurIn(head, t, at.head, .32, 16);
      E.css(clock, { opacity: ck, transform: `scale(${E.lerp(.9, 1, ck)})` });
      E.css(hero, { opacity: ck, filter: `blur(${(1 - ck) * 14}px)` });
      E.blurIn(unit, t, at.clock + 0.2, .3, 10);
      // the hand: from the clock's entrance it sweeps; the coin leaves before the loop completes
      const sw = .66 * E.P(t, at.clock + 0.2, at.bite + 0.4);
      hand.setAttribute('transform', `rotate(${(sw * 360).toFixed(2)})`);
      const a0 = -Math.PI / 2, a1 = a0 + sw * 2 * Math.PI;
      wedge.setAttribute('d', sw > .002 ? `M0 0 L0 ${-R} A${R} ${R} 0 ${sw > .5 ? 1 : 0} 1 ${(R * Math.cos(a1)).toFixed(1)} ${(R * Math.sin(a1)).toFixed(1)} Z` : '');
      ticks.forEach((tk, i) => tk.setAttribute('stroke', i / months <= sw ? '#ffffff' : 'rgba(255,255,255,.35)'));
      [...slabs.children].forEach((s, i) => { const k = E.eBack(E.P(t, at.slab + i * 0.08, at.slab + 0.3 + i * 0.08)); s.style.transform = `scaleY(${k})`; s.style.opacity = E.P(t, at.slab + i * 0.08 - .02, at.slab + i * 0.08 + .05) });
      // coin: arc from the top-right onto the form → up to the clock's rim → hops off onto the top slab
      let x, y, sc = 1;
      if (t < at.clock) { const k = E.eOut(E.P(t, T, at.form)); x = E.lerp(900, FORM[0] + 40, k); y = E.lerp(250, FORM[1] - 150, k) - 120 * Math.sin(Math.PI * k) * (1 - k); sc = E.lerp(.6, 1, k) }
      else if (t < at.leave) { const k = E.eIO(E.P(t, at.clock, at.clock + 0.5)); x = E.lerp(FORM[0] + 40, TOP[0], k); y = E.lerp(FORM[1] - 150, TOP[1], k) - 80 * Math.sin(Math.PI * k) }
      else { const k = E.eIO(E.P(t, at.leave, at.bite - 0.05)); x = E.lerp(TOP[0], STEP[0], k); y = E.lerp(TOP[1], STEP[1], k) - 150 * Math.sin(Math.PI * k) }
      coin.set({ x, y, scale: sc, rot: t < at.clock ? -200 * (1 - E.P(t, T, at.form)) : 0, bites: [1, 1, E.eOut(E.P(t, at.bite, at.bite + 0.3))], shadowA: .6 });
    },
  };
});
