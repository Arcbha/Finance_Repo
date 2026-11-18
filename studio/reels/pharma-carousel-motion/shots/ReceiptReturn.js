// @shot {"props": ["close", "accent", "receiptTitle", "rows", "brand", "tagline", "follow", "following"], "anchors": ["in", "jaws", "recoil", "print", "brand", "tick"]}
// ReceiptReturn: carousel slide 7, the last slide = THE RECEIPT (cover playbook §3) + the end card. The cover's world returns
// (signature-return): near-black print ground, the saffron circle, the cream jaws; this time they close on an INHALER (a
// hard-to-copy drug) and recoil, they can't grip it. A till receipt prints out with the whole story in four lines; then the
// Rupee Mechanics lockup, "Capital markets, in under a minute." and a Follow button that ticks to "Following ✓".
'use strict';
E.shot('ReceiptReturn', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 6;
  const C = { saf: '#FF7A1A', type: '#F3EBDD', typeRGB: '243,235,221', ink: '#0B0A0C', paper: '#F6F0E2' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), slam = E.bez(.6, 0, .9, .4), snap = E.bez(.34, 1.45, .64, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const CX = 790, CY = 580, R = 196, JAW = [180, -45, 75].map(d => d * Math.PI / 180);
  let els = {}, jaws = [];

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, at.jaws, at.recoil, at.recoil + .4, at.print, at.print + .5, at.print + 1, at.brand, at.tick],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="print-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:linear-gradient(180deg,#151416,#121113 45%,#0F0E10)"></div>`));
      const add = (html, css) => { const e = E.el(`<div class="abs" style="${css}">${html}</div>`); layer.appendChild(e); return e };
      const H = (txt, top) => add(E.esc(txt).replace(E.esc(p.accent), `<span style="color:${C.saf}">${E.esc(p.accent)}</span>`), `left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:80px;line-height:1;color:${C.type}`);
      els.l1 = H(p.close[0], 150); els.l2 = H(p.close[1], 244);
      // the circle + the inhaler (flat cream silhouette, constructivist)
      els.svg = add(`<svg width="1080" height="1350" viewBox="0 0 1080 1350" style="overflow:visible">
        <circle data-asset="saffron-circle" cx="${CX}" cy="${CY}" r="${R}" fill="${C.saf}"/>
        <g data-asset="inhaler" transform="translate(${CX - 92} ${CY - 150})"><g transform="scale(.62) translate(-556 -428)">
          <path d="M740 428 h60 v12 h-60 z" fill="${C.ink}"/>
          <path d="M712 600 v-146 a14 14 0 0 1 14 -14 h88 a14 14 0 0 1 14 14 v146 z" fill="${C.type}" stroke="${C.ink}" stroke-width="7"/>
          <path d="M716 600 h108 a26 26 0 0 1 26 26 v248 a26 26 0 0 1 -26 26 h-238 a30 30 0 0 1 -30 -30 v-20 a30 30 0 0 1 30 -30 h104 v-194 a26 26 0 0 1 26 -26 z" fill="${C.type}" stroke="${C.ink}" stroke-width="7"/>
          <circle cx="790" cy="700" r="16" fill="none" stroke="${C.ink}" stroke-width="5"/>
          <path d="M574 832 v56" stroke="${C.ink}" stroke-width="5"/>
        </g></g></svg>`, `left:0;top:${BAND}px;z-index:1;opacity:0`);
      for (let k = 0; k < 3; k++) {
        const j = add(`<div style="position:absolute;inset:0;background:${C.type};box-shadow:8px 8px 0 ${C.ink}"></div>${[0, 1, 2, 3].map(r => `<div style="position:absolute;left:${8 + r * 11}px;top:8px;bottom:8px;width:4px;background:${C.ink};opacity:.85"></div>`).join('')}`,
          `left:0;top:${BAND}px;width:150px;height:78px;z-index:2;transform-origin:0 50%;opacity:0`);
        j.dataset.asset = 'buyer-jaw'; jaws.push(j);
      }
      // the receipt: prints out of a slot, line by line
      const rows = p.rows.map(r => `<div style="display:flex;justify-content:space-between;align-items:baseline;gap:16px;padding:16px 0;border-top:2px dashed rgba(11,10,12,.25)">
          <span style="font:700 27px ${BODY};color:${C.ink}">${E.esc(r[0])}</span><span style="font-family:${HEAD};${HVAR};font-weight:900;font-size:34px;color:${C.ink};white-space:nowrap">${E.esc(r[1])}</span></div>`).join('');
      els.slot = add('', `left:60px;top:${sy(392)}px;width:452px;height:14px;z-index:4;background:#2A282C;border-radius:7px;opacity:0`);
      els.rc = add(`<div data-asset="receipt" style="position:relative;background:${C.paper};padding:26px 28px 34px;box-shadow:0 22px 40px rgba(0,0,0,.45);
          -webkit-mask:linear-gradient(#000,#000) top/100% calc(100% - 14px) no-repeat, conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/24px 14px repeat-x">
          <div style="font:800 24px ${BODY};color:rgba(11,10,12,.55);margin-bottom:6px">${E.esc(p.receiptTitle)}</div>${rows}</div>`,
        `left:72px;top:${sy(399)}px;width:428px;z-index:3;clip-path:inset(0 0 100% 0)`);
      // the brand lockup + Follow
      els.brand = add(`<span>${E.esc(p.brand[0])} </span><span style="color:${C.saf}">${E.esc(p.brand[1])}</span>`, `left:72px;top:${sy(1010)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:62px;line-height:1;color:${C.type}`);
      els.tag = add(E.esc(p.tagline), `left:72px;top:${sy(1088)}px;z-index:6;opacity:0;white-space:nowrap;font:600 30px ${BODY};color:rgba(${C.typeRGB},.78)`);
      els.follow = add(`<span data-a>${E.esc(p.follow)}</span><span data-b style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;opacity:0">${E.esc(p.following)}</span>`,
        `left:768px;top:${sy(1020)}px;width:240px;height:84px;z-index:6;opacity:0;border-radius:42px;display:flex;align-items:center;justify-content:center;font:800 34px ${BODY};background:${C.saf};color:${C.ink};white-space:nowrap`);
      layer.appendChild(E.el(`<svg class="abs" width="1080" height="1920" style="left:0;top:0;z-index:7;pointer-events:none;mix-blend-mode:overlay;opacity:.2"><filter id="grr"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="11"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1920" filter="url(#grr)"/></svg>`));
    },
    render(t) {
      const enter = (el, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };
      enter(els.l1, T0 + .05); enter(els.l2, T0 + .25);
      const ci = E.bez(.2, 1.25, .4, 1)(E.P(t, T0 + .1, T0 + .6));
      E.css(els.svg, { opacity: String(Math.min(1, ci * 2)) });
      els.svg.querySelector('circle').setAttribute('r', (R * (.55 + .45 * ci)).toFixed(1));
      // the jaws slam in and recoil: the inhaler's shape won't let them grip (a damped spring back)
      JAW.forEach((a, k) => {
        const far = 620, stop = 200, inK = slam(E.P(t, at.jaws + k * .08, at.recoil));
        const rec = t > at.recoil ? 34 * (1 - Math.exp(-(t - at.recoil) * 5) * Math.cos((t - at.recoil) * 14)) : 0;
        const dist = far + (stop - far) * inK + rec, x = CX + Math.cos(a) * dist, y = CY + Math.sin(a) * dist;
        E.css(jaws[k], { opacity: String(Math.min(1, inK * 3)), transform: `translate(${x.toFixed(1)}px, ${(y - 39).toFixed(1)}px) rotate(${(a * 180 / Math.PI).toFixed(2)}deg)` });
      });
      const shake = t > at.recoil ? Math.exp(-(t - at.recoil) * 10) * Math.sin((t - at.recoil) * 80) * 3 : 0;
      els.svg.querySelector('g').setAttribute('transform', `translate(${(CX - 92 + shake).toFixed(1)} ${CY - 150})`);   // the inhaler holds: it only shudders
      // the receipt prints
      els.slot.style.opacity = String(out(E.P(t, at.print - .3, at.print)));
      const pr = E.P(t, at.print, at.print + 1.4), steps = Math.floor(pr * 26) / 26;      // the printer advances in small steps
      els.rc.style.clipPath = `inset(0 0 ${(100 - 100 * steps).toFixed(2)}% 0)`;
      enter(els.brand, at.brand); enter(els.tag, at.brand + .15);
      const fk = snap(E.P(t, at.brand + .3, at.brand + .7));
      E.css(els.follow, { opacity: String(Math.min(1, fk * 1.5)), transform: `scale(${(.8 + .2 * fk).toFixed(3)})` });
      const tk = out(E.P(t, at.tick, at.tick + .3));
      els.follow.querySelector('[data-a]').style.opacity = String(1 - tk); els.follow.querySelector('[data-b]').style.opacity = String(tk);
      els.follow.style.background = tk > .5 ? C.type : C.saf;
      if (t > at.tick && t < at.tick + .35) els.follow.style.transform = `scale(${(1 + .08 * Math.sin((t - at.tick) / .35 * Math.PI)).toFixed(3)})`;
    },
  };
});
