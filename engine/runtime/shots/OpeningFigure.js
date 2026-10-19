// OpeningFigure — the hardest figure, huge, white on the blue field, in the first second; morphs into the next StatCard.
// props: subject, value (prices ref → {pct}), unit?, tailWords[], oversize? (enter bleeding off the frame)
// anchors: in, value, valueEnd, tail[]
'use strict';
E.shot('OpeningFigure', ctx => {
  const { props: p, at, cam } = ctx, s = p.value;
  // optional tail words: if no anchors were given, they follow the figure 0.25 s apart
  const tail = at.tail || (p.tailWords || []).map((_, i) => at.valueEnd + 0.15 + i * 0.25);
  const morph = !!(ctx.next && ctx.next.type === 'StatCard' && ctx.next.in === 'morph');
  const M = ctx.next ? ctx.next.at.in : 1e9;           // the blue field sweeps away here (and the figure morphs, or pulls out of focus)
  const pctFig = s.pct !== undefined;                   // a price move (prices:) or an amount (figures:)
  const tone = E.rgb(!pctFig ? 'inkRGB' : s.pct < 0 ? 'lossRGB' : 'gainRGB'), ink = E.rgb('inkRGB'), on = E.rgb('onFieldRGB'), onC = `rgb(${on})`;
  const mix = (a, b, m) => `rgb(${a.map((x, i) => E.lerp(x, b[i], m)).join(',')})`;
  const show = k => pctFig ? E.fig(s, k).replace('%', p.unit || '%') : E.figText(s, k);
  // house size is 300px; long amounts (₹30,213 Cr) shrink to fit the 816px content column
  const BASE = pctFig ? 300 : Math.min(300, Math.floor(816 / (show(1).length * 0.56)));
  let mic, num, sess, words;
  return {
    z: 6,
    win: [-1e9, ctx.next ? ctx.next.at.in + 1 : 1e9],
    keys: [[at.in, 478, 860, 1.0], [M - 0.05, 478, 860, 1.11]],
    fast: ctx.next ? [[M, M + 0.55]] : [],
    capModes: [[-1e9, M + 0.25, 'blue']],
    events: [at.in, at.value, at.valueEnd, ...tail],
    build() {
      mic = E.el(`<div class="abs d" style="left:138px;font-weight:550;white-space:nowrap">${E.esc(p.subject)}</div>`);
      num = E.el(`<div class="abs d" style="left:132px;font-weight:450;white-space:nowrap">${E.esc(show(1))}</div>`);
      sess = E.el(`<div class="abs" style="left:142px;top:1012px;font-size:46px;font-weight:450;color:var(--onField);letter-spacing:-.02em">${(p.tailWords || []).map(w => `<span>${E.esc(w)} </span>`).join('')}</div>`);
      if (sess.lastChild) sess.lastChild.textContent = sess.lastChild.textContent.trimEnd();
      words = [...sess.children];
      cam.append(mic, num, sess);
      ctx.morphEls = { title: mic, value: num };           // the StatCard it morphs into adopts these
      ctx.fadeEls = [mic, num];
    },
    always(t) {   // blue field: on until the sweep has cleared
      if (t < M + 0.6) E.frame.blue = (t >= M ? -1350 * E.eIO(E.P(t, M, M + 0.55)) : 0);
    },
    render(t) {
      const m = morph ? E.eIO(E.P(t, M, M + 0.5)) : 0, out = morph ? 0 : E.eOut(E.P(t, M - 0.05, M + 0.35)), up = E.eIO(E.P(t, at.value, at.value + 0.34));
      const ent = E.eOut(E.P(t, at.in - 0.15, at.in + 0.35));
      E.css(mic, { top: E.lerp(E.lerp(640, 540, up), 482, m) + 'px', fontSize: E.lerp(E.lerp(150, 92, up), 54, m) + 'px', color: m > 0 ? mix(on, ink, m) : onC,
        opacity: ent * (1 - out), filter: `blur(${(1 - ent) * 14 + out * 16}px)`, fontWeight: Math.round(E.lerp(550, 600, m)) });
      const ne = E.eOut(E.P(t, at.value, at.value + 0.4)), cnt = E.eOut(E.P(t, at.value + 0.09, at.valueEnd));
      num.textContent = show(cnt);
      // oversize: the figure enters ~140% (bleeding off both edges) and eases to the house 300px while it is spoken
      const ov = p.oversize ? E.eIO(E.P(t, at.value, at.valueEnd)) : 1;
      E.css(num, { top: E.lerp(E.lerp(760, 690, ne), 590, m) + 'px', fontSize: E.lerp(E.lerp(BASE * 1.4, BASE, ov), BASE / 2, m) + 'px', left: E.lerp(-70, 132, ov) + 'px', opacity: ne * (1 - out), filter: `blur(${(1 - ne) * 16 + out * 18}px)`,
        color: m > 0 ? mix(on, tone, m) : onC, fontWeight: Math.round(E.lerp(450, 500, m)) });
      words.forEach((w, i) => E.blurIn(w, t, tail[i], .25, 14));
      E.css(sess, { opacity: 1 - E.P(t, M - 0.05, M + 0.2) });
    },
  };
});
