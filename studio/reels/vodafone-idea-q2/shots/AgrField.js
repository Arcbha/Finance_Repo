// @shot {"props": ["value", "label", "dues"], "anchors": ["in", "value", "valueEnd"]}
// AgrField — the AGR relief on a full-bleed radio field (texture: towerwaves). The field swaps in softly, the mast
// pulses as the figure counts on its spoken words and lands at the end of them; then the old bill → new bill line
// writes in under it, the old amount struck through. Captions read in the field palette.
// props: value = figures ref (the cut), label = micro-label, dues = figures ref with prev (provisional → final)
'use strict';
E.shot('AgrField', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const VS = at.value, VE = at.valueEnd, tex = E.objects.towerwaves;
  const txt = E.figText(p.value), size = Math.min(230, Math.floor(816 / (txt.length * 0.56)));
  const oldTxt = E.figText({ ...p.dues, value: p.dues.prev }), newTxt = E.figText(p.dues);
  let cv, g, lab, fig, line, strike;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.06]],
    events: [T, VS, VE, VE + 0.35],
    capModes: [[T, N + 0.3, E.T.fieldCapMode || 'dark']],
    build() {
      cv = E.el('<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>'); g = cv.getContext('2d');
      layer.prepend(cv);
      lab = E.el(`<div class="abs" style="left:138px;top:600px;font-size:26px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--onField);opacity:.85">${E.esc(p.label)}</div>`);
      fig = E.el(`<div class="abs d" style="left:132px;top:660px;font-size:${size}px;line-height:1;font-weight:450;letter-spacing:-.045em;color:var(--onField);white-space:nowrap"></div>`);
      line = E.el(`<div class="abs" style="left:138px;top:${680 + size}px;font-size:36px;font-weight:500;color:var(--onField);white-space:nowrap"><span class="o" style="position:relative;opacity:.7">${E.esc(oldTxt)}<i class="s" style="position:absolute;left:0;top:52%;height:3px;width:100%;background:var(--onField);transform-origin:left"></i></span>&nbsp;&nbsp;→&nbsp;&nbsp;<span class="n">${E.esc(newTxt)}</span></div>`);
      strike = line.querySelector('.s');
      cam.append(lab, fig, line);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.45)), out = E.P(t, N - 0.05, N + 0.4);
      E.css(layer, { opacity: 1 - out, filter: `blur(${out * 16}px)` });
      E.css(cv, { opacity: inn });
      const pulse = Math.exp(-Math.pow((t - VE) / 0.25, 2));
      tex.inside(g, t, { arrive: 1 - E.P(t, T, T + 0.45), sweep: E.P(t, T + 0.1, T + 1.6), spot: pulse, density: E.eIO(E.P(t, VS, VE)) });
      E.blurIn(lab, t, T + 0.25);
      E.blurIn(fig, t, VS - 0.15);
      fig.textContent = E.figText(p.value, E.eOut(E.P(t, VS, VE)));
      E.blurIn(line, t, VE + 0.2, 0.32, 12);
      E.css(strike, { transform: `scaleX(${E.eOut(E.P(t, VE + 0.45, VE + 0.8))})` });
    },
  };
});
