// EntityCard — the second party: letters typed on their spoken words, sub line, tag.
// props: letters, sub, tag   anchors: in, letters[] (one per spoken letter/word), sub, tag
'use strict';
E.shot('EntityCard', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, pr = ctx.prev && ctx.prev.rect || { x: 98, y: 760, w: 760, h: 140 };
  const solo = ctx.first, N = ctx.next ? ctx.next.at.in : T + 2.5;
  const R = { x: 98, y: solo ? 680 : pr.y + pr.h, w: 760, h: 360 };
  // letters: one span per anchor; extra characters ride on the last anchor
  const L = E.arr(at.letters), n = L.length, chars = [...p.letters];
  const groups = chars.length <= n ? chars : [...chars.slice(0, n - 1), chars.slice(n - 1).join('')];
  let card, ls, sub, tag;
  return {
    joins: true,
    win: [T, solo && ctx.last ? N + 0.42 : T + 1],
    keys: solo ? [[T, 478, 860, 1.0], [N, 478, 860, Math.min(1.1, Math.pow(1.025, Math.max(.5, N - T)))]] : [[T, 478, 860, 1.0], [T + 0.7, 478, R.y + 140, 1.0]],
    events: [T, ...L, at.sub, at.tag].filter(x => x !== undefined),
    build() {
      card = E.el(`<div class="abs surf" style="left:${R.x}px;top:${R.y}px;width:${R.w}px;height:${R.h}px">
        <div class="abs d" style="left:42px;top:48px;font-weight:600;font-size:112px;display:flex;letter-spacing:-.03em">${groups.map(g => `<span>${E.esc(g)}</span>`).join('')}</div>
        <div class="abs" style="left:46px;top:178px;font-size:30px;color:var(--sub);font-weight:450">${E.esc(p.sub || '')}</div>
        <div class="abs" style="left:46px;top:262px;font-weight:600;font-size:26px;letter-spacing:.12em;color:var(--accentText)">${E.esc((p.tag || '').toUpperCase())}</div></div>`);
      ls = [...card.children[0].children]; sub = card.children[1]; tag = card.children[2];
      cam.append(card);
      ctx.rect = R; ctx.camY = solo ? 860 : R.y + 140;
      ctx.fadeEls = [card];
    },
    render(t) {
      if (solo) { const inn = E.eOut(E.P(t, T, T + 0.4)), out = ctx.last && ctx.next ? E.P(t, N, N + 0.4) : 0; E.css(ctx.layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 16}px)` }) }
      const cx = E.eOut(E.P(t, T, T + 0.4));
      E.css(card, { opacity: cx, transform: `translateY(${(1 - cx) * 110}px)`, filter: `blur(${(1 - cx) * 10}px)` });
      ls.forEach((l, i) => E.blurIn(l, t, L[i] - 0.04, .18, 18));
      if (at.sub !== undefined) E.blurIn(sub, t, at.sub, .3, 10); else sub.style.opacity = 0;
      if (at.tag !== undefined) E.blurIn(tag, t, at.tag, .3, 10); else tag.style.opacity = 0;
    },
  };
});
