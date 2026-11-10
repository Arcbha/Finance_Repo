// @shot {"props": ["heading"], "optional": ["value", "tag", "tone", "kinetic", "aroll", "explain"], "anchors": ["in"], "optionalAnchors": ["value", "tag"]}
// PlantBeat — STAND-IN for sections 2+ (until the editor signs section 1 off): one heading, an optional figure landing
// whole on its spoken figure, an optional tag, on the molasses world. Same palette and type ladder as the hook.
'use strict';
E.shot('PlantBeat', ctx => {
  const { props: p, at, cam } = ctx, C = E.SW.C;
  const T = at.in, NX = ctx.next ? ctx.next.at.in : T + 3;
  const glide = E.bez(.2, 0, 0, 1), land = E.bez(.08, .55, .2, 1), line = E.bez(.25, .8, .25, 1);
  const UNB = 'Unbounded, Inter, sans-serif';
  const col = p.tone === 'cold' ? C.counter : p.tone === 'hot' ? C.accent : C.type;
  const vTxt = p.value ? String(p.value.display || E.figAny(p.value, 1)) : '';
  const tv = at.value || T + 0.4, tt = at.tag || tv + 0.5;
  let hd, val, tg;
  return {
    z: 4,
    win: [T - 0.05, NX + 0.35],
    keys: [[T, 478, 860, 1.0], [NX, 478, 860, 1.04]],
    fast: [],
    events: [T, ...(p.value ? [tv] : []), ...(p.tag ? [tt] : [])],
    build() {
      hd = E.el(`<div class="abs" data-asset="beat-heading" style="left:84px;top:330px;font-family:${UNB};font-weight:800;font-size:84px;line-height:1;white-space:nowrap;transform-origin:0 0;color:${col}">${E.esc(p.heading)}</div>`);
      val = E.el(`<div class="abs" data-asset="beat-figure" style="left:84px;top:520px;font-family:${UNB};font-weight:800;font-size:200px;line-height:1;white-space:nowrap;font-feature-settings:normal;font-variant-numeric:normal;transform-origin:0 0;color:${C.type}">${E.esc(vTxt)}</div>`);
      tg = E.el(`<div class="abs" data-asset="beat-tag" style="left:90px;top:780px;font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:28px;letter-spacing:.14em;color:rgba(${C.typeRGB},.8);white-space:nowrap">${E.esc(p.tag || '')}</div>`);
      cam.append(hd, val, tg);
    },
    render(t) {
      if (!hd._s && document.fonts.check(`800 84px ${UNB}`)) { hd._s = Math.min(1, 800 / hd.offsetWidth); val._s = Math.min(0.8, 760 / Math.max(1, val.offsetWidth)) }
      const out = E.P(t, NX - 0.1, NX + 0.25);
      const h = glide(E.P(t, T, T + 0.3));
      E.css(hd, { opacity: h * (1 - out), transform: `translateX(${(1 - h) * -24}px) scale(${hd._s || 0.8})`, filter: `blur(${(1 - h) * 8 + out * 12}px)` });
      const v = land(E.P(t, tv - 0.04, tv + 0.24));
      E.css(val, { opacity: (p.value ? v : 0) * (1 - out), transform: `scale(${val._s || 0.6})`, filter: `blur(${(1 - v) * 8 + out * 12}px)` });
      const k = line(E.P(t, tt, tt + 0.24));
      E.css(tg, { opacity: (p.tag ? k : 0) * (1 - out), transform: `translateX(${(1 - k) * 20}px)` });
    },
  };
});
