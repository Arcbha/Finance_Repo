// LinkLine — a short blue connector under the previous card with a micro-label ("Same week", "Because", "Then").
// props: label   anchors: in
'use strict';
E.shot('LinkLine', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, pr = ctx.prev && ctx.prev.rect || { x: 98, y: 440, w: 760, h: 320 };
  const top = pr.y + pr.h;
  let line, lbl;
  return {
    joins: true,
    win: [T, T + 1],
    events: [T],
    build() {
      line = E.el(`<div class="abs" data-reset-filter="1" data-reset-opacity="1" style="left:476px;top:${top}px;width:4px;height:140px;background:linear-gradient(var(--accent),rgba(var(--accentRGB),.15));transform-origin:50% 0"></div>`);
      lbl = E.el(`<div class="abs" style="left:500px;top:${top + 50}px;font-weight:600;font-size:24px;letter-spacing:.12em;color:var(--accentText)">${E.esc(p.label.toUpperCase())}</div>`);
      cam.append(line, lbl);
      ctx.rect = { x: pr.x, y: top + 140, w: pr.w, h: 0 };
      ctx.fadeEls = [line, lbl];
    },
    render(t) {
      E.css(line, { transform: `scaleY(${E.eOut(E.P(t, T, T + 0.38))})` });
      E.blurIn(lbl, t, T + 0.1, .3, 0);
    },
  };
});
