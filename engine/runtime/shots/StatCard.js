// StatCard — a calm card: title, sub, figure. With in:"morph" after OpeningFigure it adopts that title and figure.
// props: title, sub, value (prices ref)   anchors: in
'use strict';
E.shot('StatCard', ctx => {
  const { props: p, at, cam } = ctx, T = at.in;
  const adopt = ctx.in === 'morph' && ctx.prev && ctx.prev.morphEls;
  const solo = ctx.first && !adopt, N = ctx.next ? ctx.next.at.in : T + 2.5;
  const R = { x: 98, y: solo ? 700 : 440, w: 760, h: 320 };
  let card, sub, title, val;
  return {
    joins: true,
    win: [T, solo && ctx.last ? N + 0.42 : T + 1],
    keys: [[T + 0.5, 478, 860, 1.0]],
    events: [T],
    build() {
      card = E.el(`<div class="abs surf" data-reset-filter="1" style="left:${R.x}px;top:${R.y}px;width:${R.w}px;height:${R.h}px"></div>`);
      sub = E.el(`<div class="abs" data-reset-filter="1" style="left:140px;top:${R.y + 106}px;font-size:28px;color:var(--sub);font-weight:450">${E.esc(p.sub || '')}</div>`);
      cam.prepend(card, sub);                       // beneath the morphing title/figure
      if (!adopt) {
        title = E.el(`<div class="abs d" style="left:138px;top:${R.y + 42}px;font-size:54px;font-weight:600;white-space:nowrap">${E.esc(p.title)}</div>`);
        val = E.el(`<div class="abs d" style="left:132px;top:${R.y + 150}px;font-size:150px;font-weight:500;white-space:nowrap;color:var(--${E.tone(p.value)})">${E.esc(E.figAny(p.value))}</div>`);
        cam.append(title, val);
      }
      ctx.rect = R;
      ctx.fadeEls = adopt ? [card, sub] : [card, sub, title, val];
    },
    render(t) {
      if (solo) { const inn = E.eOut(E.P(t, T, T + 0.4)), out = ctx.last && ctx.next ? E.P(t, N, N + 0.4) : 0; E.css(ctx.layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 16}px)` }) }
      const cd = E.eOut(E.P(t, T + 0.15, T + 0.5));
      E.css(card, { opacity: cd, transform: `scale(${E.lerp(1.04, 1, cd)})` });
      E.css(sub, { opacity: E.P(t, T + 0.35, T + 0.65) });
      if (!adopt) { E.blurIn(title, t, T + 0.2); E.blurIn(val, t, T + 0.35); val.textContent = E.figAny(p.value, E.eOut(E.P(t, T + 0.35, T + 1.1))) }
    },
  };
});
