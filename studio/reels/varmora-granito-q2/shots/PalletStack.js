// @shot {"props": ["value", "label", "prevLabel"], "anchors": ["in", "value", "valueEnd", "prev"]}
// PalletStack — the quarter's result as fired tiles on a pallet. Tiles drop down onto the stack (never travel upward)
// while the figure counts; the stack ends at the figure's height and stands past last year's dashed stack, whose own
// figure appears on `prev`. A gloss pass runs up the finished stack.
// props: value "figures:KEY" (with prev), label (micro-label over the figure), prevLabel
'use strict';
E.shot('PalletStack', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const V0 = at.value, VE = at.valueEnd ?? V0 + 0.6, PV = at.prev ?? VE + 0.3;
  const f = p.value, NT = 24, TH = 16, TG = 4, SX = 360, SW = 500, BASE = 1190;
  const ghostN = f.prev ? Math.round(NT * f.prev / f.value) : 0;
  const hsh = n => { const x = Math.sin(n * 12.9898) * 43758.5453; return x - Math.floor(x) };
  let cv, g, lbl, val, ghostEl;
  return {
    win: [T, N + 0.45],
    keys: [[T, 520, 860, 1.0], [N, 520, 860, 1.05]],
    fast: [],
    events: [T, V0 - 0.4, V0, VE, PV, PV + 0.8, PV + 1.6],
    build() {
      cv = E.el(`<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`); g = cv.getContext('2d');
      lbl = E.el(`<div class="abs lbl" style="left:206px;top:300px">${E.esc(p.label)}</div>`);
      val = E.el(`<div class="abs d" style="left:198px;top:340px;font-size:150px;font-weight:450;letter-spacing:-.045em;line-height:1;white-space:nowrap;color:var(--ink)"></div>`);
      ghostEl = E.el(`<div class="abs" style="left:70px;width:${SX - 100}px;top:${BASE - ghostN * (TH + TG) - 8}px;text-align:right;font-size:28px;font-weight:600;line-height:1.25;color:var(--sub)"></div>`);
      cam.append(cv, lbl, val, ghostEl);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.4)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${((1 - inn) * 16 + out * 16).toFixed(1)}px)` });
      const ink = E.T.inkRGB, acc = E.T.accentRGB;
      g.clearRect(0, 0, 1080, 1920);
      // pallet: two skids and a deck
      g.fillStyle = `rgba(${ink},.62)`; g.fillRect(SX - 16, BASE, SW + 32, 12);
      g.fillStyle = `rgba(${ink},.35)`; [SX, SX + SW / 2 - 30, SX + SW - 60].forEach(x => g.fillRect(x, BASE + 12, 60, 22));
      // last year's stack: dashed outline
      const pg = E.eOut(E.P(t, PV - 0.05, PV + 0.35));
      if (ghostN && pg > 0) {
        g.save(); g.setLineDash([12, 9]); g.strokeStyle = `rgba(${ink},${(0.5 * pg).toFixed(3)})`; g.lineWidth = 3;
        g.strokeRect(SX - 8, BASE - ghostN * (TH + TG) - 4, SW + 16, ghostN * (TH + TG)); g.restore();
      }
      // fired tiles drop down into place, one after another, finishing as the figure lands
      const n = E.eOut(E.P(t, V0 - 0.4, VE)) * NT;
      for (let i = 0; i < Math.ceil(n); i++) {
        const k = E.clamp(n - i, 0, 1), y = BASE - (i + 1) * (TH + TG) + TG - (1 - E.eOut(k)) * 80;
        g.globalAlpha = k;
        g.fillStyle = E.T.surf0; g.fillRect(SX, y, SW, TH);
        g.fillStyle = `rgba(${acc},${(0.30 + 0.45 * hsh(i)).toFixed(2)})`; g.fillRect(SX, y + TH - 4, SW, 4);
        g.strokeStyle = `rgba(${ink},.16)`; g.lineWidth = 1; g.strokeRect(SX + .5, y + .5, SW - 1, TH - 1);
      }
      g.globalAlpha = 1;
      // gloss pass up the finished stack
      const gl = E.eIO(E.P(t, PV + 0.8, PV + 1.7));
      if (gl > 0 && gl < 1) {
        const top = BASE - NT * (TH + TG), y = BASE - gl * (BASE - top);
        const gr = g.createLinearGradient(0, y - 60, 0, y + 60);
        gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
        g.fillStyle = gr; g.fillRect(SX, Math.max(top, y - 60), SW, 120);
      }
      E.blurIn(lbl, t, T + 0.2, .32, 0);
      val.textContent = E.figText(f, E.eOut(E.P(t, V0, VE)));
      E.css(val, { opacity: E.eOut(E.P(t, V0 - 0.15, V0 + 0.15)) });
      ghostEl.innerHTML = `${E.esc(E.figText({ ...f, value: f.prev }))}<br>${E.esc(p.prevLabel || '')}`;
      E.css(ghostEl, { opacity: pg });
    },
  };
});
