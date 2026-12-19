// @shot {"props": [], "anchors": ["in", "quote", "cash"]}
// QuoteScreen — macro on the cash machine's own screen: the glass fills the frame (LCD pixel grid, scanlines, the
// street's lights reflected in it). v4 (T29): no name card and no quote text of its own — the subtitle says who is
// speaking. A pair of quote marks presses up on the glass as the analyst is named (an asset, not words); on `quote` the
// subtitle itself lands on the glass (capStyle 'glass', target data-glass) word by word at the subtitle size, and the
// rest of the quote drops into the band. On `cash` ("instead of its own cash") the machine's own cash cassette slides
// out of the bezel — empty.
// props: none
// anchors: in, quote (the quoted words begin), cash (the cassette)
'use strict';
E.shot('QuoteScreen', ctx => {
  const { at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const { P, eOut, eBack, eIO, lerp, css } = E, h = E.kh;
  const Q = at.quote ?? T + 3, CASH = at.cash ?? Q + 1.5;
  let glass, refl, bok, marks, mk = [], cur, cas;
  const MARK = 'M0 70 C0 30 22 6 58 0 L64 16 C42 24 34 38 34 52 L58 52 L58 110 L0 110 Z';   // one drawn quote mark (no glyph)
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 850, 1.06]],
    events: [T, T + 0.15, T + 0.25, T + 1.0, Q, Q + 0.4, CASH, CASH + 0.35],
    build() {
      glass = E.el(`<div class="abs" data-asset="lcd-glass" style="left:-220px;top:-260px;width:1520px;height:2440px;overflow:hidden;background:radial-gradient(70% 46% at 50% 36%,rgba(var(--accentRGB),.42),rgba(var(--accentRGB),.12) 55%,rgba(6,14,8,.97) 90%),#020403">
        <div class="abs" style="inset:0;background:repeating-linear-gradient(180deg,rgba(0,0,0,0) 0 5px,rgba(0,0,0,.35) 5px 7px),repeating-linear-gradient(90deg,rgba(0,0,0,0) 0 5px,rgba(0,0,0,.22) 5px 7px)"></div>
        <div class="abs bok" style="inset:0"></div>
        <div class="abs refl" style="top:-10%;width:260px;height:120%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.07),rgba(255,255,255,0));transform:rotate(16deg)"></div>
        <div class="abs" style="inset:0;background:radial-gradient(75% 60% at 50% 45%,rgba(0,0,0,0),rgba(0,0,0,.75))"></div></div>`);
      bok = glass.querySelector('.bok'); refl = glass.querySelector('.refl');
      for (let i = 0; i < 9; i++) bok.append(E.el(`<div class="abs" style="width:${200 + h(i) * 240}px;height:${200 + h(i) * 240}px;border-radius:50%;filter:blur(30px);background:rgba(${i % 3 === 0 ? '255,170,80' : i % 3 === 1 ? '90,190,255' : 'var(--accentRGB)'},.22)"></div>`));
      // a bezel edge top and bottom: we are pressed against the machine
      const bz = E.el(`<div class="abs" style="left:-220px;top:-260px;width:1520px;height:2440px;pointer-events:none;box-shadow:inset 0 330px 0 -10px #0b0d10,inset 0 -560px 0 -10px #0b0d10"></div>`);
      marks = E.el(`<div class="abs" data-asset="quote-mark" style="left:358px;top:386px;width:240px;height:150px"></div>`);
      [0, 1].forEach(k => { const m = E.el(`<svg class="abs" style="left:${k * 130}px;top:0;overflow:visible" width="110" height="150" viewBox="0 0 64 110"><path d="${MARK}" style="fill:var(--accentHi)"/></svg>`); m.style.filter = 'drop-shadow(0 0 18px rgba(var(--accentRGB),.95))'; marks.append(m); mk.push(m) });
      // where the hand-off subtitle lands (the caption layer draws it, in screen light)
      const tgt = E.el(`<div class="abs" data-glass="quote" style="left:110px;top:590px;width:740px;height:270px"></div>`);
      cur = E.el(`<div class="abs" style="left:454px;top:880px;width:48px;height:12px;background:var(--accentHi);box-shadow:0 0 14px rgba(var(--accentRGB),.9)"></div>`);
      // the machine's own cash cassette: a steel drawer seen from above, open, empty, Google's seal on its front
      cas = E.el(`<div class="abs" data-asset="cash-cassette" style="left:208px;top:930px;width:540px;height:250px">
        <div class="abs" style="left:0;top:0;width:540px;height:190px;border-radius:12px;background:linear-gradient(180deg,#59626d,#2b3138);box-shadow:inset 0 2px 0 rgba(255,255,255,.35),0 22px 40px rgba(0,0,0,.8)"></div>
        <div class="abs" style="left:26px;top:20px;width:488px;height:150px;border-radius:6px;background:linear-gradient(180deg,#07090b,#14181c);box-shadow:inset 0 10px 24px rgba(0,0,0,1)">
          <div class="abs" style="left:18px;top:118px;width:452px;height:4px;border-radius:2px;background:rgba(255,255,255,.08)"></div></div>
        <div class="abs" style="left:0;top:178px;width:540px;height:72px;border-radius:0 0 12px 12px;background:linear-gradient(180deg,#8d96a1,#4a525b);box-shadow:inset 0 1px 0 rgba(255,255,255,.6)">
          <div class="abs" style="left:242px;top:12px;width:56px;height:48px;border-radius:24px;background:#fff;opacity:.92"></div>
          <div class="abs" style="left:252px;top:16px">${E.gMark(40)}</div></div></div>`);
      cam.append(glass, bz, marks, tgt, cur, cas);
    },
    render(t) {
      const en = eOut(P(t, T, T + 0.4)), ex = P(t, N, N + 0.45);
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${(1 - en) * 16 + ex * 16}px)` });
      [...bok.children].forEach((b, i) => css(b, { left: (200 + h(i + 3) * 1100 + 40 * Math.sin(t * .3 + i)) + 'px', top: (600 + h(i + 4) * 1300) + 'px' }));
      css(refl, { left: (((t * 70) % 1900) - 300) + 'px' });
      // the two marks press up out of the glass, staggered 0.08 s, one soft overshoot; they rise a little when the words land
      mk.forEach((m, k) => {
        const u = P(t, T + 0.15 + k * 0.08, T + 0.5 + k * 0.08), e = eBack(u);
        css(m, { opacity: u > 0 ? Math.min(1, u * 3) : 0, transform: `scale(${lerp(.5, 1, e)})`, transformOrigin: '50% 100%' });
      });
      const lift = eIO(P(t, Q - 0.3, Q + 0.1));
      css(marks, { transform: `translateY(${-120 * lift}px) scale(${1 - .3 * lift})`, transformOrigin: '50% 0' });
      // a block cursor blinks on the glass until the words arrive
      cur.style.opacity = String(t < Q - 0.05 && Math.sin(t * 6.3) > 0 ? .9 : 0);
      // the empty cassette slides out of the bottom bezel toward us (scale, not travel up), one soft overshoot
      const kc = eBack(P(t, CASH, CASH + 0.38));
      css(cas, { opacity: t >= CASH ? Math.min(1, P(t, CASH, CASH + 0.12) * 1.2) : 0, transform: `perspective(1400px) rotateX(${lerp(48, 26, kc)}deg) scale(${lerp(.55, 1, kc)})`, transformOrigin: '50% 100%' });
    },
  };
});
