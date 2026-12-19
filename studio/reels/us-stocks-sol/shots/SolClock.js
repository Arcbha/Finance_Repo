// @shot {"props": ["words", "months"], "anchors": ["in", "words", "fold"]}
// Statement on black that turns into a mark (reference 57–60 s, "Until now." → O): the line pulls into the centre and
// a white clock ring draws around the holding period.
'use strict';
E.shot('SolClock', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, times = E.arr(at.words), F = at.fold;
  let st, ring, arc, hand, num;
  const C = 2 * Math.PI * 96;
  return {
    win: [T, N],
    events: [T, ...times, F, F + 0.25],
    build() {
      const scr = S.screen(cam, '#000');
      st = S.statement(scr, p.words, times, { size: 40, y: S.H / 2 - 20 });
      ring = E.el(`<svg data-asset="clock-ring" class="abs" width="260" height="260" viewBox="-130 -130 260 260" style="left:${S.W / 2 - 130}px;top:${S.H / 2 - 150}px;overflow:visible">
        ${Array.from({ length: 12 }, (_, i) => { const a = i * Math.PI / 6; return `<line x1="${Math.sin(a) * 112}" y1="${-Math.cos(a) * 112}" x2="${Math.sin(a) * 122}" y2="${-Math.cos(a) * 122}" stroke="#fff" stroke-width="3" stroke-linecap="round" class="tk" opacity="0"/>` }).join('')}
        <circle class="arc" r="96" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="${C}" stroke-dashoffset="${C}" transform="rotate(-90)"/>
        <circle class="hd" cx="0" cy="-96" r="11" fill="${S.OR}" opacity="0"/></svg>`);
      scr.append(ring); arc = ring.querySelector('.arc'); hand = ring.querySelector('.hd');
      num = E.el(`<div class="abs" style="left:0;top:${S.H / 2 - 64}px;width:${S.W}px;text-align:center;color:#fff;opacity:0">
        <div style="font-weight:600;font-size:64px;letter-spacing:-.03em;line-height:1">${p.months.value}</div>
        <div style="margin-top:6px;font-weight:600;font-size:16px;letter-spacing:.18em;color:#bbb">MONTHS</div></div>`);
      scr.append(num);
    },
    render(t) {
      E.frame.sub = 'off';
      st.render(t);
      const f = E.bez(.32, 0, .67, 0)(P(t, F, F + 0.25));          // ease-in collapse
      if (t >= F) css(st.line, { transform: `translateX(${st.left}px) scale(${1 - 0.85 * f})`, opacity: 1 - f, filter: `blur(${f * 8}px)` });
      const d = S.settle(P(t, F + 0.12, F + 0.52));
      arc.setAttribute('stroke-dashoffset', C * (1 - d));
      ring.querySelectorAll('.tk').forEach((x, i) => x.setAttribute('opacity', t >= F + 0.12 + i * 0.03 ? 1 : 0));
      hand.setAttribute('opacity', t >= F + 0.12 ? 1 : 0); hand.setAttribute('transform', `rotate(${d * 360})`);
      num.style.opacity = t >= F + 0.2 ? 1 : 0;
    },
  };
});
