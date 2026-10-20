// @shot {"props": ["value"], "optional": ["title", "from", "to"], "anchors": ["in", "value", "valueEnd", "clock"]}
// NextDayClock — the webcast mission clock is the subject. "Q2 RESULTS · 4 AUG": a T+ clock races through the night
// while the reaction counts; both land together at the end of the spoken figure (the clock on T+24:00:00, the % as the
// readout), then on "next" the event line flips to "T+1 DAY · 5 AUG CLOSE" and the background altitude ladder drops a
// notch (orbit-deck reads this shot's `clock` anchor). value = prices:SPCX_Q2 (pct computed from the two closes).
'use strict';
E.shot('NextDayClock', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const VS = at.value, VE = at.valueEnd, CK = at.clock, v = p.value;
  const pad = n => String(Math.floor(n)).padStart(2, '0');
  let ttl, ev0, ev1, clk, fig, sub, bar, tick;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 800, 1.0], [N, 478, 800, 1.04]],
    fast: [[T, T + 0.35], [N, N + 0.4]],
    events: [T, VS, VE, CK, CK + 0.4],
    build() {
      ttl = E.el(`<div class="abs lbl" style="left:70px;width:817px;text-align:center;top:380px">${E.esc(p.title || 'SPCX · mission clock')}</div>`);
      ev0 = E.el(`<div class="abs" style="left:70px;width:817px;text-align:center;top:430px;font-weight:600;font-size:38px;letter-spacing:.06em;color:var(--ink)">${E.esc(p.from || 'Q2 RESULTS · 4 AUG')}</div>`);
      ev1 = E.el(`<div class="abs" style="left:70px;width:817px;text-align:center;top:430px;font-weight:600;font-size:38px;letter-spacing:.06em;color:var(--accentText);opacity:0">${E.esc(p.to || 'T+1 DAY · 5 AUG CLOSE')}</div>`);
      clk = E.el(`<div class="abs" style="left:70px;width:817px;text-align:center;top:510px;font-weight:300;font-size:88px;letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:var(--sub)"></div>`);
      tick = E.el(`<div class="abs" style="left:170px;top:640px;width:617px;height:4px;border-radius:2px;background:var(--track)"><div style="height:4px;border-radius:2px;background:var(--accent);width:0"></div></div>`);
      fig = E.el(`<div class="abs d" style="left:70px;width:817px;text-align:center;top:720px;font-weight:300;font-size:210px;white-space:nowrap;color:var(--loss)"></div>`);
      sub = E.el(`<div class="abs" style="left:70px;width:817px;text-align:center;top:980px;font-weight:450;font-size:34px;color:var(--sub);font-variant-numeric:tabular-nums">close ${E.money(v.first, v.currency)} → ${E.money(v.last, v.currency)}</div>`);
      bar = tick.firstChild;
      cam.append(ttl, ev0, ev1, clk, tick, fig, sub);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 18}px)` });
      E.blurIn(ttl, t, T, .3, 10); E.blurIn(ev0, t, T + 0.05, .3, 10); E.blurIn(clk, t, T + 0.1, .3, 14); E.blurIn(tick, t, T + 0.1, .3, 0);
      // the night races by: T+00:00:00 → T+24:00:00, landing with the figure
      const k = E.eIO(E.P(t, T + 0.1, VE)), h = 24 * k, s = h * 3600;
      clk.textContent = `T+${pad(h)}:${pad((s / 60) % 60)}:${pad(s % 60)}`;
      clk.style.color = t >= VE ? E.T.ink : E.T.sub;
      bar.style.width = (k * 100) + '%';
      E.blurIn(fig, t, VS - 0.1, .3, 26);
      fig.textContent = E.fig(v, E.eOut(E.P(t, VS + 0.05, VE)));
      E.blurIn(sub, t, VE + 0.05, .3, 10);
      // on "next": the event line flips to the day after
      const f = E.P(t, CK - 0.05, CK + 0.3);
      E.css(ev0, { opacity: Math.min(+ev0.style.opacity || 0, 1 - f), filter: `blur(${f * 12}px)` });
      E.css(ev1, { opacity: E.eOut(f), filter: `blur(${(1 - E.eOut(f)) * 12}px)`, transform: `translateY(${(1 - E.eOut(f)) * 12}px)` });
    },
  };
});
