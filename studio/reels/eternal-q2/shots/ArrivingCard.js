// @shot {"props": ["title", "eta", "steps", "value", "valueLabel"], "anchors": ["in", "due", "deliver"]}
// ArrivingCard — the payoff of the opening bill: the results as an order in transit. A delivery-tracker card:
// a mini street map with the rider closing in on the home pin, "Arriving" + the results date on its word, a status
// stepper (estimated ✓ · packed ✓ · out for delivery ● · delivered ○) whose last step pulses on "deliver" — the
// loop stays honestly open until Wednesday. The bill from the hook rides along as a torn stub.
// props: title, eta, steps [4 labels], value (figures:KEY), valueLabel
// anchors: in, due (eta lands), deliver (last step pulses)
'use strict';
E.shot('ArrivingCard', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const X = 96, W = 780, Y = 300, MAPH = 300;
  const steps = p.steps || [];
  let cardEl, mapCv, mg, eta, etaLbl, dots, stub;
  const ROUTE = [[60, 250], [60, 170], [250, 170], [250, 90], [520, 90], [520, 150], [700, 150]];
  const seg = ROUTE.slice(1).map((q, i) => Math.hypot(q[0] - ROUTE[i][0], q[1] - ROUTE[i][1])), tot = seg.reduce((a, b) => a + b, 0);
  const pt = d => { let i = 0; while (i < seg.length - 1 && d > seg[i]) { d -= seg[i]; i++ } const k = Math.min(1, d / seg[i]), a = ROUTE[i], b = ROUTE[i + 1]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k] };
  return {
    win: [T - 0.1, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 820, 1.06]],
    fast: [],
    events: [T, T + 0.3, at.due, at.deliver],
    build() {
      cardEl = E.el(`<div class="abs surf" style="left:${X}px;top:${Y}px;width:${W}px;height:820px;border-radius:44px;overflow:hidden">
        <canvas width="${W}" height="${MAPH}" style="position:absolute;left:0;top:0"></canvas>
        <div class="abs" style="left:40px;top:${MAPH + 34}px;font-size:24px;font-weight:600;letter-spacing:.12em;color:var(--sub)">${E.esc((p.title || '').toUpperCase())}</div>
        <div class="abs el" style="left:40px;top:${MAPH + 70}px;font-size:30px;font-weight:500;color:var(--sub)">Arriving</div>
        <div class="abs d eta" style="left:36px;top:${MAPH + 108}px;font-size:96px;font-weight:450;letter-spacing:-.045em;line-height:1;color:var(--ink);white-space:nowrap">${E.esc(p.eta || '')}</div>
        <div class="abs" style="left:58px;top:${MAPH + 280}px;width:${W - 116}px;height:6px;border-radius:3px;background:var(--track)"></div>
        <div class="abs bar" style="left:58px;top:${MAPH + 280}px;width:0;height:6px;border-radius:3px;background:var(--accent)"></div>
        ${steps.map((s, i) => `<div class="abs dot" style="left:${58 + i * (W - 116) / (steps.length - 1) - 17}px;top:${MAPH + 266}px;width:34px;height:34px;border-radius:17px;box-sizing:border-box;border:5px solid var(--track);background:var(--surf0)"></div>
          <div class="abs" style="left:${58 + i * (W - 116) / (steps.length - 1) - 90}px;top:${MAPH + 316}px;width:180px;text-align:center;font-size:24px;font-weight:550;color:var(--${i < 3 ? 'ink' : 'sub'})">${E.esc(s)}</div>`).join('')}
      </div>`);
      stub = E.el(`<div class="abs" style="left:${X + 40}px;top:${Y + 820 - 8}px;width:420px;padding:18px 26px 26px;background:var(--surf1);box-shadow:0 14px 30px rgba(var(--shadowRGB),.14);transform-origin:0 0;
          -webkit-mask:linear-gradient(#000,#000) top/100% calc(100% - 12px) no-repeat, conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/24px 12px repeat-x;
          mask:linear-gradient(#000,#000) top/100% calc(100% - 12px) no-repeat, conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/24px 12px repeat-x">
        <div style="font-size:24px;font-weight:600;letter-spacing:.12em;color:var(--sub)">${E.esc((p.valueLabel || '').toUpperCase())}</div>
        <div style="font-size:44px;font-weight:600;letter-spacing:-.03em;color:var(--gain)">${p.value && p.value.value > 0 ? '+' : ''}${E.esc(E.figAny(p.value))}</div></div>`);
      cam.append(stub, cardEl);
      mapCv = cardEl.querySelector('canvas'); mg = mapCv.getContext('2d');
      eta = cardEl.querySelector('.eta'); etaLbl = cardEl.querySelector('.el'); dots = [...cardEl.querySelectorAll('.dot')];
    },
    render(t) {
      const ink = E.rgb('inkRGB').join(','), acc = E.rgb('accentRGB').join(',');
      // mini map
      mg.fillStyle = E.T.chip; mg.fillRect(0, 0, W, MAPH);
      mg.strokeStyle = `rgba(${ink},.08)`; mg.lineWidth = 3;
      for (let x = 20; x < W; x += 74) { mg.beginPath(); mg.moveTo(x, 0); mg.lineTo(x + 30, MAPH); mg.stroke() }
      for (let y = 30; y < MAPH; y += 64) { mg.beginPath(); mg.moveTo(0, y); mg.lineTo(W, y - 18); mg.stroke() }
      const prog = E.lerp(.62, .93, E.eIO(E.P(t, T, at.deliver + 0.4))), D = tot * prog;
      mg.lineWidth = 9; mg.lineCap = 'round'; mg.lineJoin = 'round'; mg.strokeStyle = `rgba(${acc},.95)`; mg.beginPath(); mg.moveTo(...ROUTE[0]);
      let d = 0; for (let i = 0; i < seg.length; i++) { if (d + seg[i] <= D) { mg.lineTo(...ROUTE[i + 1]); d += seg[i] } else { mg.lineTo(...pt(D)); break } } mg.stroke();
      mg.setLineDash([2, 16]); mg.lineWidth = 7; mg.strokeStyle = `rgba(${ink},.3)`; mg.beginPath(); mg.moveTo(...pt(D));
      d = 0; for (let i = 0; i < seg.length; i++) { d += seg[i]; if (d > D) mg.lineTo(...ROUTE[i + 1]) } mg.stroke(); mg.setLineDash([]);
      const home = ROUTE[ROUTE.length - 1], hp = .5 + .5 * Math.sin(t * 5), dl = E.P(t, at.deliver - 0.1, at.deliver + 0.3);
      mg.fillStyle = `rgba(${acc},${.18 + .2 * hp * dl})`; mg.beginPath(); mg.arc(home[0], home[1], 30 + 14 * hp * dl, 0, Math.PI * 2); mg.fill();
      mg.fillStyle = `rgba(${ink},.85)`; mg.beginPath(); mg.arc(home[0], home[1], 15, 0, Math.PI * 2); mg.fill();
      const [rx, ry] = pt(D); mg.fillStyle = `rgba(${acc},1)`; mg.beginPath(); mg.arc(rx, ry, 17, 0, Math.PI * 2); mg.fill();
      mg.strokeStyle = `rgba(${ink},.9)`; mg.lineWidth = 4; mg.beginPath(); mg.arc(rx, ry, 17, 0, Math.PI * 2); mg.stroke();
      // card, eta, stepper
      const inn = E.eOut(E.P(t, T - 0.1, T + 0.3)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 16 + out * 18}px)` });
      E.blurIn(etaLbl, t, T + 0.2, .3, 10); E.blurIn(eta, t, at.due - 0.05, .32, 22);
      const n = dots.length, fillTo = E.lerp(0, 2, E.eOut(E.P(t, T + 0.15, T + 0.75)));
      cardEl.querySelector('.bar').style.width = ((W - 116) * fillTo / (n - 1)) + 'px';
      dots.forEach((el, i) => {
        const on = fillTo >= i - 0.02;
        if (i < 2) E.css(el, { background: on ? 'var(--accent)' : 'var(--surf0)', borderColor: on ? 'var(--accent)' : 'var(--track)' });
        else if (i === 2) { const pl = .5 + .5 * Math.sin(t * 6); E.css(el, { background: on ? 'var(--accent)' : 'var(--surf0)', borderColor: on ? 'var(--accent)' : 'var(--track)', boxShadow: on ? `0 0 0 ${8 + 6 * pl}px rgba(${acc},.25)` : 'none' }) }
        else { const pl = .5 + .5 * Math.sin(t * 6); E.css(el, { borderColor: dl > 0 ? 'var(--ink)' : 'var(--track)', boxShadow: dl > 0 ? `0 0 0 ${(8 + 8 * pl) * dl}px rgba(${ink},.12)` : 'none' }) }
      });
      // the bill from the hook, as a torn stub tucked under the card
      const s = E.eOut(E.P(t, T + 0.35, T + 0.75));
      E.css(stub, { opacity: s, transform: `translateY(${(1 - s) * -60}px) rotate(${-3 * s}deg)` });
    },
  };
});
