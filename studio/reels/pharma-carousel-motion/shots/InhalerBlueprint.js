// @shot {"props": ["kicker", "head", "accent", "hero", "heroLabel", "none", "callouts", "last"], "anchors": ["in", "draw", "hero"]}
// InhalerBlueprint: carousel slide 5 (BODY 3 · proof; a designed STILL, the companion frame at the window's end is used).
// An engineering drawing on cream graph paper: an inhaler (canister in an L-shaped actuator, the mouthpiece, its cap) drawn in
// line by line with dimension lines and two callouts, "Few makers" and "Price holds". Left: Cipla's planned US filings, 45–50
// in three years, none of them plain generics. Deep drafting teal on paper: a new world after the charcoal sheet.
'use strict';
E.shot('InhalerBlueprint', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 2;
  const C = { paper: '#F3EEE2', grid: '#DDD4C1', gridM: '#CFC4AD', ink: '#1E2B27', inkRGB: '30,43,39', teal: '#0E6B5E', tealL: '#7FB9AE' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), drawE = E.bez(.4, 0, .2, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  let els = {}, paths = [];

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, at.draw, at.draw + .5, at.draw + 1, at.hero],
    build() {
      // graph paper: fine 12 px grid, major every 60 px
      const gp = `repeating-linear-gradient(0deg, ${C.gridM} 0 1.5px, transparent 1.5px 60px), repeating-linear-gradient(90deg, ${C.gridM} 0 1.5px, transparent 1.5px 60px),
        repeating-linear-gradient(0deg, ${C.grid} 0 1px, transparent 1px 12px), repeating-linear-gradient(90deg, ${C.grid} 0 1px, transparent 1px 12px)`;
      layer.appendChild(E.el(`<div class="abs" data-asset="graph-paper" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:${gp},${C.paper};background-position:6px 9px"></div>`));
      const add = (html, css) => { const e = E.el(`<div class="abs" style="${css}">${html}</div>`); layer.appendChild(e); return e };
      els.kick = add(E.esc(p.kicker), `left:72px;top:${sy(150)}px;z-index:6;opacity:0;font:600 30px ${BODY};color:rgba(${C.inkRGB},.72);white-space:nowrap`);
      const H = (txt, top) => add(E.esc(txt).replace(E.esc(p.accent), `<span style="color:${C.teal}">${E.esc(p.accent)}</span>`), `left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:96px;line-height:1;color:${C.ink}`);
      els.h1 = H(p.head[0], 206); els.h2 = H(p.head[1], 310);
      els.hero = add(E.esc(p.hero), `left:66px;top:${sy(470)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:168px;line-height:.9;color:${C.teal}`); els.hero.dataset.hero = '1';
      els.hl = add(E.esc(p.heroLabel), `left:72px;top:${sy(642)}px;width:440px;z-index:6;opacity:0;font:700 32px ${BODY};line-height:1.2;color:${C.ink};text-wrap:balance`);
      els.none = add(E.esc(p.none), `left:72px;top:${sy(790)}px;width:440px;z-index:6;opacity:0;font-family:${HEAD};${HVAR};font-weight:800;font-size:50px;line-height:1.05;color:${C.ink};text-wrap:balance`);
      els.last = add(E.esc(p.last), `left:72px;top:${sy(1124)}px;z-index:6;opacity:0;font:700 42px ${BODY};color:${C.ink};white-space:nowrap`);
      // the drawing (slide px): an inhaler, three-quarter-flat technical view
      const svg = E.el(`<svg class="abs" data-asset="inhaler-drawing" width="1080" height="1350" viewBox="0 0 1080 1350" style="left:0;top:${BAND}px;z-index:5;overflow:visible">
        <g fill="none" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">
          <path d="M740 428 h60 v12 h-60 z"/>
          <path d="M712 600 v-146 a14 14 0 0 1 14 -14 h88 a14 14 0 0 1 14 14 v146"/>
          <path d="M716 600 h108 a26 26 0 0 1 26 26 v248 a26 26 0 0 1 -26 26 h-238 a30 30 0 0 1 -30 -30 v-20 a30 30 0 0 1 30 -30 h104 v-194 a26 26 0 0 1 26 -26 z"/>
          <path d="M712 600 v190 h116 v-190" stroke-width="3" stroke-dasharray="10 8" data-keepdash="1"/>
          <path d="M574 832 v56" stroke-width="3"/>
          <circle cx="790" cy="700" r="15" stroke-width="3"/>
        </g>
        <g fill="none" stroke="${C.teal}" stroke-width="2.5">
          <path d="M556 950 h294 M556 940 v20 M850 940 v20" />
          <path d="M828 500 L846 488" /><path d="M640 950 L620 968" />
        </g>
        <g fill="${C.teal}"><circle cx="828" cy="500" r="6"/><circle cx="640" cy="950" r="6"/></g>
      </svg>`);
      layer.appendChild(svg);
      paths = [...svg.querySelectorAll('path, circle')];
      paths.forEach(q => { const L = q.getTotalLength ? q.getTotalLength() : 200; q.dataset.len = L; q.style.strokeDasharray = L; q.style.strokeDashoffset = L });
      els.dots = [...svg.querySelectorAll('g:last-of-type circle')];
      els.c1 = add(E.esc(p.callouts[0]), `left:${846}px;top:${sy(458)}px;z-index:6;opacity:0;font:800 26px ${BODY};color:${C.teal};white-space:nowrap;background:${C.paper};padding:2px 4px`);
      els.c2 = add(E.esc(p.callouts[1]), `left:${560}px;top:${sy(968)}px;z-index:6;opacity:0;font:800 28px ${BODY};color:${C.teal};white-space:nowrap;background:${C.paper};padding:2px 8px`);
    },
    render(t) {
      const enter = (el, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };
      enter(els.kick, T0); enter(els.h1, T0 + .12); enter(els.h2, T0 + .24);
      const hk = E.bez(.34, 1.4, .64, 1)(E.P(t, at.hero, at.hero + .4));
      E.css(els.hero, { opacity: String(Math.min(1, hk * 1.5)), transform: `scale(${(.86 + .14 * hk).toFixed(4)})`, transformOrigin: '0 60%', filter: `blur(${((1 - Math.min(1, hk)) * 6).toFixed(2)}px)` });
      enter(els.hl, at.hero + .15); enter(els.none, at.hero + .35); enter(els.last, at.hero + .55);
      paths.forEach((q, k) => { const L = +q.dataset.len, u = drawE(E.P(t, at.draw + k * .07, at.draw + .55 + k * .07)); if (q.dataset.keepdash) { q.style.strokeDasharray = '10 8'; q.style.opacity = String(u) } else q.style.strokeDashoffset = String(L * (1 - u)) });
      els.dots.forEach(d => d.style.opacity = String(E.P(t, at.draw + .8, at.draw + 1)));
      E.css(els.c1, { opacity: String(out(E.P(t, at.draw + .85, at.draw + 1.2))) }); E.css(els.c2, { opacity: String(out(E.P(t, at.draw + .95, at.draw + 1.3))) });
    },
  };
});
