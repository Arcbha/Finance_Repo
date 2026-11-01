// @shot {"props": ["words", "close"], "anchors": ["in", "words", "fold"]}
// Statement on black that turns into a mark (reference 57–60 s, "Until now." → O): the line collapses into the centre
// and a white year ring draws — twelve month ticks, the first three (Jan–Mar) orange — around the year of the close.
'use strict';
E.shot('SunClock', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, times = E.arr(at.words), F = at.fold;
  const R = 210, C = 2 * Math.PI * R;
  const year = String(p.close.value), lab = String(p.close.display || '').replace(year, '').trim();
  const words = p.words.map(w => w.replace('%YEAR%', year));
  let st, ring, arc, hand, num;
  return {
    win: [T, N],
    events: [T, ...times, F, F + 0.25, F + 0.52],
    build() {
      const scr = S.screen(cam, '#000');
      st = S.statement(scr, words, times, { size: 50 });
      ring = E.el(`<svg data-asset="year-ring" class="abs" width="560" height="560" viewBox="-280 -280 560 560" style="left:${S.CX - 280}px;top:${S.CY - 280}px;overflow:visible">
        ${Array.from({ length: 12 }, (_, i) => { const a = (i + 0.5) * Math.PI / 6; return `<line x1="${Math.sin(a) * (R + 26)}" y1="${-Math.cos(a) * (R + 26)}" x2="${Math.sin(a) * (R + 50)}" y2="${-Math.cos(a) * (R + 50)}" stroke="${i < 3 ? S.OR : '#fff'}" stroke-width="${i < 3 ? 9 : 5}" stroke-linecap="round" class="tk" opacity="0"/>` }).join('')}
        <circle class="arc" r="${R}" fill="none" stroke="#fff" stroke-width="8" stroke-dasharray="${C}" stroke-dashoffset="${C}" transform="rotate(-90)"/>
        <circle class="hd" cx="0" cy="${-R}" r="18" fill="${S.OR}" opacity="0"/></svg>`);
      scr.append(ring); arc = ring.querySelector('.arc'); hand = ring.querySelector('.hd');
      num = E.el(`<div data-asset="year-mark" class="abs" style="left:0;top:${S.CY - 92}px;width:${S.W}px;text-align:center;color:#fff;opacity:0">
        <div style="font-weight:600;font-size:28px;letter-spacing:.2em;color:${S.OR}">${E.esc(lab)}</div>
        <div style="margin-top:8px;font-weight:600;font-size:120px;letter-spacing:-.04em;line-height:1">${E.esc(year)}</div>
        <div style="margin-top:14px;font-weight:500;font-size:26px;color:#9a9ca3">deal close</div></div>`);
      scr.append(num);
    },
    render(t) {
      E.frame.sub = 'off';
      st.render(t);
      const f = S.inEase(P(t, F, F + 0.25));                       // ease-in collapse
      if (t >= F) css(st.line, { transform: `translateX(${st.left}px) scale(${1 - 0.85 * f})`, opacity: 1 - f, filter: `blur(${f * 8}px)` });
      const d = S.settle(P(t, F + 0.12, F + 0.52));
      arc.setAttribute('stroke-dashoffset', C * (1 - d));
      ring.querySelectorAll('.tk').forEach((x, i) => x.setAttribute('opacity', t >= F + 0.12 + i * 0.03 ? 1 : 0));
      // the hand sweeps to the end of March (a quarter of the year) and stops
      hand.setAttribute('opacity', t >= F + 0.12 ? 1 : 0); hand.setAttribute('transform', `rotate(${d * 90})`);
      num.style.opacity = t >= F + 0.2 ? 1 : 0;
    },
  };
});
