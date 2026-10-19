// FieldFigure — a mid-reel full-bleed blue field (golden's 9–14 s "G5" register) carrying 1–3 figures in turn.
// The field arrives as a soft colour swap, each figure counts on its spoken word in white and lands at the end of it,
// the previous one pulls out of focus, and the cell grid tightens one step per figure. Captions go dark mode here.
// props: steps [{value: "figures:KEY"|"prices:SYM", label?, sub?}] (1–3), texture? (object id, default chip)
// anchors: in, values[] (word each count starts on), valuesEnd[] (word end each count lands on)
'use strict';
E.shot('FieldFigure', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const steps = p.steps, n = steps.length, tex = E.objects[p.texture || 'chip'];
  const VS = E.arr(at.values), VE = VS.map((v, i) => E.arr(at.valuesEnd)[i] ?? v + 0.6);
  const size = s => Math.min(280, Math.floor(816 / (E.figAny(s.value).length * 0.56)));
  let cv, g, els;
  return {
    win: [T, N + 0.42],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.12]],
    fast: [[T, T + 0.35], [N, N + 0.4]],
    capModes: [[T + 0.15, N + 0.15, E.T.fieldCapMode || 'dark']],
    events: [T, ...VS, ...VE],
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;inset:0"></canvas>`); layer.insertBefore(cv, cam); g = cv.getContext('2d');
      els = steps.map(s => {
        const lbl = E.el(`<div class="abs" style="left:0;width:956px;top:560px;text-align:center;color:rgba(var(--onFieldRGB),.78);font-weight:500;font-size:38px;letter-spacing:-.01em">${E.esc(s.label || '')}</div>`);
        const fig = E.el(`<div class="abs d" style="left:0;width:956px;top:${800 - size(s) * 0.5}px;text-align:center;color:var(--onField);font-weight:300;font-size:${size(s)}px;white-space:nowrap"></div>`);
        const sub = E.el(`<div class="abs" style="left:0;width:956px;top:${800 + size(s) * 0.62}px;text-align:center;color:rgba(var(--onFieldRGB),.7);font-weight:450;font-size:34px">${E.esc(s.sub || '')}</div>`);
        cam.append(lbl, fig, sub);
        return { lbl, fig, sub };
      });
    },
    render(t) {
      // which step are we on: the field tightens one notch per landed figure
      const landed = VE.reduce((k, e, i) => k + E.eIO(E.P(t, e, e + 0.6)) * (i < n - 1 ? 1 : 0), 0);
      const pulse = Math.max(0, ...VE.map(e => E.P(t, e - 0.05, e + 0.2) * (1 - E.P(t, e + 0.2, e + 0.7))));
      tex.inside(g, t, { arrive: 1 - E.P(t, T, T + 0.45), sweep: E.P(t, T + 0.1, T + 1.6), spot: pulse, density: n > 1 ? landed / (n - 1) : E.eIO(E.P(t, VE[0], VE[0] + 0.69)) });
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 18}px)` });
      els.forEach((e, i) => {
        const s0 = VS[i], next = VS[i + 1];
        E.blurIn(e.lbl, t, s0 - 0.35, .3, 12); E.blurIn(e.fig, t, s0 - 0.05, .35, 30); E.blurIn(e.sub, t, VE[i] + 0.05, .3, 12);
        e.fig.textContent = E.figAny(steps[i].value, E.eOut(E.P(t, s0 + 0.05, VE[i])));
        // the previous figure pulls out of focus as the next one arrives
        const fo = next === undefined ? 0 : E.P(t, next - 0.25, next + 0.05);
        if (fo > 0) [e.lbl, e.fig, e.sub].forEach(el => E.css(el, { opacity: (1 - fo) * Number(el.style.opacity || 1), filter: `blur(${fo * 18}px)` }));
      });
    },
  };
});
