// @shot {"props": ["words", "gain"], "anchors": ["in", "words", "fold"]}
// A statement on black whose last word is the mark (reference 57–62 s: "Until now." → O → the 3D Sol glyph):
// the line ends in a ₹, the other words fall away and the ₹ glides to centre, grows and turns as an extruded glyph.
'use strict';
E.shot('SolMark', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, times = E.arr(at.words), F = at.fold;
  let st, g, g3, tag;
  const fold = E.bez(.21, .18, .20, .87);
  return {
    win: [T, N],
    events: [T, ...times, F, F + 0.5],
    build() {
      const scr = S.screen(cam, '#000');
      st = S.statement(scr, p.words, times, { size: 40 });
      g = st.spans[st.spans.length - 1];
      g.setAttribute('data-asset', 'rupee-mark');
      const L = 10;
      g.style.position = 'relative';
      g.innerHTML = `<span style="color:transparent">₹</span><span style="position:absolute;left:50%;top:50%;width:0;height:0"><span class="g3" style="position:absolute;left:0;top:0;display:inline-block;font-size:220px;line-height:1;transform-style:preserve-3d;transform-origin:50% 55%">` +
        Array.from({ length: L }, (_, i) => `<span style="position:${i === L - 1 ? 'relative' : 'absolute'};left:0;top:0;display:inline-block;transform:translateZ(${-(L - 1 - i) * 4}px);color:${i === L - 1 ? 'transparent' : `rgb(${36 + i * 8},${36 + i * 8},${40 + i * 8})`};${i === L - 1 ? 'background:linear-gradient(160deg,#ffffff 0%,#dcdce0 40%,#8d8f96 100%);-webkit-background-clip:text;background-clip:text' : ''}">₹</span>`).join('') + `</span></span>`;
      g3 = g.querySelector('.g3');
      tag = E.el(`<div class="abs" style="left:0;top:${S.H / 2 + 128}px;width:${S.W}px;text-align:center;font-weight:500;font-size:22px;color:#9a9ca3;opacity:0">your gain at home <span style="color:#fff">${E.esc(S.pct(p.gain))}</span></div>`);
      scr.append(tag);
    },
    render(t) {
      E.frame.sub = 'off';
      st.render(t);
      const k = fold(P(t, F, F + 0.5));
      st.spans.forEach((s, i) => { if (s !== g) css(s, { opacity: t >= times[i] ? 1 - E.eIO(P(t, F, F + 0.25)) : 0, filter: `blur(${P(t, F, F + 0.25) * 6}px)` }) });
      // glyph centre → screen centre, ×5.5, turning in 3D
      const gx = st.left + g.offsetLeft + g.offsetWidth / 2, gy = S.H / 2;
      const dx = (S.W / 2 - gx) * k, dy = (-14) * k, s = (40 / 220) * Math.exp(Math.log(5.5) * k), ry = t >= F ? E.lerp(-55, -8, k) + 7 * Math.sin((t - F) * 2.4) : 0;
      css(g3, { transform: `translate(${dx}px,${dy}px) translate(-50%,-55%) scale(${s}) perspective(900px) rotateY(${ry}deg)` });
      tag.style.opacity = t >= F + 0.45 ? 1 : 0;
    },
  };
});
