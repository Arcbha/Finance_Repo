// @shot {"props": ["words1", "words2", "net", "sales", "india"], "anchors": ["in", "words1", "words2", "fold"]}
// A statement on black whose payoff becomes the mark (reference 57–62 s: "Until now." → O → the 3D Sol glyph).
// 9:16: two lines stacked at the centre, each building word by word with its own glide. On the fold the words fall
// away and a green ▲ rises out of the second line's end, glides to centre, grows and turns as an extruded glyph.
'use strict';
E.shot('SunMark', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, t1 = E.arr(at.words1), t2 = E.arr(at.words2), F = at.fold;
  const w1 = p.words1.map(w => w.replace('%NET%', S.pct0(S.chg(p.net)).replace('−', '')));
  let l1, l2, mark, layers = [], tag;
  const fold = E.bez(.21, .18, .20, .87), Z = 12, SZ = 400;
  return {
    win: [T, N],
    events: [T, ...t1, ...t2, F, F + 0.5],
    build() {
      const scr = S.screen(cam, '#000');
      l1 = S.statement(scr, w1, t1, { size: 52, y: S.CY - 44 });
      l2 = S.statement(scr, p.words2, t2, { size: 52, y: S.CY + 36 });
      mark = E.el(`<div data-asset="up-mark" class="abs" style="left:${S.CX - SZ / 2}px;top:${S.CY - SZ / 2}px;width:${SZ}px;height:${SZ}px;transform-style:preserve-3d;opacity:0"></div>`);
      for (let i = 0; i < Z; i++) {
        const top = i === Z - 1;
        const l = E.el(`<div style="position:absolute;inset:0;clip-path:polygon(50% 8%,96% 88%,4% 88%);transform:translateZ(${-(Z - 1 - i) * 5}px);background:${top ? 'linear-gradient(160deg,#c9f7d9 0%,#3fcf7a 45%,#14864a 100%)' : `rgb(${10 + i * 4},${50 + i * 7},${30 + i * 4})`}"></div>`);
        mark.append(l); layers.push(l);
      }
      scr.append(mark);
      tag = E.el(`<div class="abs" style="left:0;top:${S.CY + 210}px;width:${S.W}px;text-align:center;font-weight:500;font-size:30px;color:#9a9ca3;opacity:0">sales <span style="color:#fff">${E.esc(S.pct(S.chg(p.sales)))}</span> · India <span style="color:#fff">${E.esc(S.pct(S.chg(p.india)))}</span></div>`);
      scr.append(tag);
    },
    render(t) {
      E.frame.sub = 'off';
      l1.render(t); l2.render(t);
      const out = E.eIO(P(t, F, F + 0.25));
      [l1, l2].forEach(l => css(l.line, { opacity: 1 - out, filter: `blur(${out * 6}px)` }));
      // the mark starts glyph-size just after the end of line 2 and grows to the centre, turning in 3D
      const k = fold(P(t, F, F + 0.5));
      const ex = l2.left + l2.width() + 46, ey = S.CY + 36;
      const s = Math.exp(Math.log(0.12) * (1 - k)), ry = t >= F ? E.lerp(-55, -8, k) + 7 * Math.sin((t - F) * 2.4) : 0;
      css(mark, { opacity: t >= F ? 1 : 0, transform: `translate(${(ex - S.CX) * (1 - k)}px,${(ey - S.CY) * (1 - k)}px) perspective(1100px) rotateY(${ry}deg) scale(${s})` });
      tag.style.opacity = t >= F + 0.45 ? 1 : 0;
    },
  };
});
