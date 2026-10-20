// @shot {"props": ["series", "labels"], "optional": ["title", "sub", "codes"], "anchors": ["in", "row1", "row1End", "row2", "row2End", "strike"]}
// GoNoGo — the mission-control GO / NO-GO poll as a market comparison. Two station rows (the stock, the index), each with
// a status lamp and one move computed from prices: refs (first → last close). Row 1 counts on its spoken figure and its
// lamp goes NO-GO red (or GO green); row 2 the same; the active row's figure is the one hero, the other steps back.
// On `strike` row 1 dims and a thin rule strikes through it. series = [prices:A, prices:B], labels = ["SpaceX", "Nasdaq"].
'use strict';
E.shot('GoNoGo', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const S = p.series, L = p.labels, C = p.codes || S.map(s => s.symbol);
  const RS = [at.row1, at.row2], RE = [at.row1End, at.row2End], ST = at.strike;
  const X0 = 70, W = 817, Y0 = 470, RH = 330;
  let head, sub, frame, rows;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.05]],
    fast: [[T, T + 0.35], [N, N + 0.4]],
    events: [T, T + 0.3, ...RS, ...RE, ST],
    build() {
      head = E.el(`<div class="abs" style="left:${X0}px;top:330px;font-weight:650;font-size:44px;letter-spacing:.08em;color:var(--ink)">${E.esc(p.title || 'GO / NO-GO POLL')}</div>`);
      sub = E.el(`<div class="abs" style="left:${X0}px;top:392px;font-weight:450;font-size:30px;color:var(--sub)">${E.esc(p.sub || '')}</div>`);
      frame = E.el(`<div class="abs" style="left:${X0}px;top:${Y0}px;width:${W}px;height:${RH * 2}px;border-top:2px solid rgba(var(--inkRGB),.14);border-bottom:2px solid rgba(var(--inkRGB),.14)"></div>`);
      cam.append(head, sub, frame);
      rows = S.map((s, i) => {
        const y = Y0 + i * RH;
        const g = E.el(`<div class="abs" style="left:${X0}px;top:${y}px;width:${W}px;height:${RH}px;${i ? 'border-top:2px solid rgba(var(--inkRGB),.08)' : ''}"></div>`);
        g.innerHTML = `<div class="abs" style="left:0;top:42px;font-weight:650;font-size:40px;letter-spacing:.1em">${E.esc(L[i].toUpperCase())}</div>
          <div class="abs" style="left:0;top:96px;font-weight:450;font-size:26px;letter-spacing:.08em;color:var(--sub)">${E.esc(C[i])}</div>
          <div class="abs d fig" style="left:-8px;top:140px;font-weight:300;font-size:150px;white-space:nowrap;transform-origin:0 50%"></div>
          <div class="abs lamp" style="right:12px;top:52px;width:76px;height:76px;border-radius:50%;box-sizing:border-box"></div>
          <div class="abs st" style="right:0;top:150px;width:100px;text-align:center;font-weight:650;font-size:30px;letter-spacing:.1em">STBY</div>
          <div class="abs rule" style="left:-12px;top:212px;height:4px;width:0;border-radius:2px;background:var(--ink)"></div>`;
        cam.append(g);
        return { g, fig: g.querySelector('.fig'), lamp: g.querySelector('.lamp'), st: g.querySelector('.st'), rule: g.querySelector('.rule') };
      });
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 18}px)` });
      E.blurIn(head, t, T, .3, 10); E.blurIn(sub, t, T + 0.08, .3, 10); E.blurIn(frame, t, T + 0.1, .35, 0);
      rows.forEach((r, i) => {
        E.blurIn(r.g, t, T + 0.15 + i * 0.12, .35, 18);
        const s = S[i], tone = E.tone(s), on = t >= RS[i] - 0.05, done = t >= RE[i];
        const k = E.eOut(E.P(t, RS[i] + 0.05, RE[i]));
        r.fig.textContent = on ? E.fig(s, k) : '—';
        // one hero: the row being polled is full size, the other steps back
        const active = i === 0 ? t < RS[1] - 0.1 : t >= RS[1] - 0.1, a = E.eIO(E.P(t, RS[1] - 0.2, RS[1] + 0.15));
        const sc = i === 0 ? E.lerp(1, 0.6, a) : E.lerp(0.6, 1, a);
        E.css(r.fig, { transform: `scale(${sc})`, color: done ? `var(--${tone})` : on ? 'var(--ink)' : 'var(--sub)', opacity: on ? 1 : 0.5 });
        const go = s.pct >= 0, lit = E.eOut(E.P(t, RE[i], RE[i] + 0.25)), col = go ? E.T.gain : E.T.loss, rgb = go ? E.T.gainRGB : E.T.lossRGB;
        const blink = on && !done ? 0.5 + 0.5 * Math.cos((t - RS[i]) * 12) : 0;
        E.css(r.lamp, { border: `4px solid ${lit > 0 ? col : E.T.sub}`, background: lit > 0 ? col : `rgba(${E.T.inkRGB},${0.08 + 0.15 * blink})`,
          boxShadow: lit > 0 ? `0 0 ${40 * lit}px rgba(${rgb},${0.6 * lit})` : 'none', transform: `scale(${1 + 0.18 * lit * (1 - E.P(t, RE[i] + 0.25, RE[i] + 0.6))})` });
        r.st.textContent = done ? (go ? 'GO' : 'NO-GO') : on ? 'POLL' : 'STBY';
        r.st.style.color = done ? col : E.T.sub; r.st.style.width = done && !go ? '150px' : '100px'; r.st.style.right = done && !go ? '-25px' : '0';
        // strike: row 1 steps out of the poll
        if (i === 0) { const z = E.eIO(E.P(t, ST, ST + 0.45)); r.rule.style.width = 330 * z + 'px'; r.g.style.opacity = String((+r.g.style.opacity || 0) * (1 - 0.6 * z)) }
      });
    },
  };
});
