// @shot {"props": ["rows"], "anchors": ["in", "values", "valuesEnd"]}
// SpeedResult — a speed-test result screen. Each row is one test: arrow badge, plain label, date span, a readout
// that counts on its spoken words and lands at the end of them, and a thin meter that fills with the readout.
// When a new run starts (row 2) the earlier row settles back. No verdict chips: the two readouts sit side by side.
// props: rows [{value: prices ref, label}] (2–3)   anchors: in, values[] (count starts), valuesEnd[] (count lands)
'use strict';
E.shot('SpeedResult', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const rows = p.rows, VS = E.arr(at.values), VE = VS.map((v, i) => E.arr(at.valuesEnd)[i] ?? v + 0.6);
  const d = s => { const [y, m, dd] = s.split('-').map(Number); return `${dd} ${['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m - 1]}` };
  const X = 98, Wd = 764, RH = 200, Y0 = 470, scale = Math.max(...rows.map(r => Math.abs(r.value.pct))) * 1.15;
  const yOf = i => Y0 + 40 + i * RH;
  let card, els = [];
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 820, 1.0], [N, 478, 820, 1.05]],
    events: [T, ...VS, ...VE],
    build() {
      card = E.el(`<div class="abs surf" style="left:${X}px;top:${Y0}px;width:${Wd}px;height:${rows.length * RH + 80}px"></div>`);
      cam.append(card);
      rows.forEach((r, i) => {
        const up = r.value.pct >= 0, tone = up ? 'gain' : 'loss', y = yOf(i);
        const e = {
          badge: E.el(`<div class="abs" style="left:${X + 44}px;top:${y + 34}px;width:72px;height:72px;border-radius:36px;background:rgba(var(--${tone}RGB),.12);color:var(--${tone});text-align:center;line-height:72px;font-size:40px;font-weight:600">${up ? '↑' : '↓'}</div>`),
          lab: E.el(`<div class="abs" style="left:${X + 140}px;top:${y + 30}px;font-size:36px;font-weight:600;color:var(--ink);white-space:nowrap">${E.esc(r.label)}</div>`),
          sub: E.el(`<div class="abs" style="left:${X + 140}px;top:${y + 80}px;font-size:26px;font-weight:500;color:var(--sub);white-space:nowrap">${E.esc(d(r.value.firstDate))} → ${E.esc(d(r.value.lastDate))}</div>`),
          val: E.el(`<div class="abs d" style="right:${1080 - X - Wd + 44}px;top:${y + 22}px;font-size:92px;line-height:1;font-weight:500;letter-spacing:-.04em;color:var(--${tone});white-space:nowrap;text-align:right"></div>`),
          track: E.el(`<div class="abs" style="left:${X + 44}px;top:${y + 140}px;width:${Wd - 88}px;height:8px;border-radius:4px;background:var(--track)"></div>`),
          fill: E.el(`<div class="abs" style="left:${X + 44}px;top:${y + 140}px;width:${Wd - 88}px;height:8px;border-radius:4px;background:var(--${tone});transform-origin:left"></div>`),
          rule: i ? E.el(`<div class="abs" style="left:${X + 44}px;top:${y - 2}px;width:${Wd - 88}px;height:2px;background:var(--line)"></div>`) : null,
        };
        els.push(e); cam.append(...Object.values(e).filter(Boolean));
      });
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N - 0.05, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 14 + out * 16}px)` });
      const cd = E.eOut(E.P(t, T + 0.05, T + 0.4));
      E.css(card, { opacity: cd, transform: `scale(${E.lerp(1.04, 1, cd)})` });
      rows.forEach((r, i) => {
        const e = els[i], t0 = Math.min(VS[i] - 0.35, i === 0 ? T + 0.15 : VS[i] - 0.35), k = E.eOut(E.P(t, VS[i], VE[i]));
        // a later run settles the earlier row back
        const later = VS.findIndex((v, j) => j > i && t >= v - 0.35) >= 0 && i === 0 && rows.length > 2;
        const dim = later ? E.lerp(1, 0.42, E.P(t, VS[1] - 0.35, VS[1])) : 1;
        for (const el of [e.badge, e.lab, e.sub, e.track, e.rule].filter(Boolean)) { E.blurIn(el, t, t0, 0.32, 14); el.style.opacity = +el.style.opacity * dim }
        E.blurIn(e.val, t, VS[i] - 0.1, 0.25, 0); e.val.style.opacity = +e.val.style.opacity * dim;
        e.val.textContent = E.fig(r.value, k);
        E.css(e.fill, { opacity: (t >= VS[i] ? 1 : 0) * dim, transform: `scaleX(${k * Math.abs(r.value.pct) / scale})` });
      });
    },
  };
});
