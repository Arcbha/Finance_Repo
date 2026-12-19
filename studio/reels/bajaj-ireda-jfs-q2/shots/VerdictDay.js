// @shot {"props": ["days", "players"], "anchors": ["in", "shut", "next", "votes"]}
// VerdictDay — the open loop as a three-day planner. Monday is ticked (results after the bell), Tuesday is struck
// through (exchange shut for the holiday), Wednesday lights up in the accent field on its word, and on the last word the
// three plants' names drop into Wednesday's slot as pending pills with a pulsing dot: the verdict hasn't happened yet.
// props: days [{d, note, state: "done"|"shut"|"next"}] ×3, players [names]
'use strict';
E.shot('VerdictDay', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const X = 70, W = 817, H = 200, GAP = 26, Y0 = 300;
  let rows = [], strike, pills = [], dot;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 800, 1.0], [at.next, 478, 820, 1.03], [N, 478, 900, 1.1]],
    fast: [],
    events: [T, T + 0.5, at.shut, at.next, at.votes],
    build() {
      p.days.forEach((d, i) => {
        const y = Y0 + i * (H + GAP);
        const box = E.el(`<div class="abs surf" style="left:${X}px;top:${y}px;width:${W}px;height:${H}px;border-radius:36px"></div>`);
        const fill = E.el(`<div class="abs" style="left:${X}px;top:${y}px;width:${W}px;height:${H}px;border-radius:36px;background:linear-gradient(120deg,var(--field0),var(--field1) 60%,var(--field2));transform-origin:0 50%"></div>`);
        const day = E.el(`<div class="abs d" style="left:${X + 48}px;top:${y + 50}px;font-weight:500;font-size:96px;white-space:nowrap">${E.esc(d.d)}</div>`);
        const note = E.el(`<div class="abs" style="left:${X + 400}px;top:${y + 62}px;width:${W - 440}px;font-weight:600;font-size:34px;line-height:1.15;letter-spacing:-.015em">${E.esc(d.note)}</div>`);
        const mark = E.el(`<div class="abs" style="left:${X + W - 92}px;top:${y + 24}px;width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:650;font-size:32px"></div>`);
        if (d.state === 'done') { mark.textContent = '✓'; mark.style.background = 'rgba(var(--inkRGB),.12)'; mark.style.color = 'var(--ink)' }
        if (d.state === 'shut') { mark.textContent = '×'; mark.style.background = 'rgba(var(--lossRGB),.9)'; mark.style.color = '#fff' }
        cam.append(box, fill, day, note);
        if (d.state !== 'next') cam.append(mark);
        rows.push({ box, fill, day, note, mark, y, d });
      });
      const sr = rows.find(r => r.d.state === 'shut');
      strike = E.el(`<div class="abs" style="left:${X + 36}px;top:${sr.y + H / 2 - 3}px;width:${W - 72}px;height:6px;border-radius:3px;background:var(--loss);transform-origin:0 50%"></div>`);
      cam.append(strike);
      const nr = rows.find(r => r.d.state === 'next');
      p.players.forEach((n, i) => {
        const pl = E.el(`<div class="abs" style="left:${X + 400 + i * 0}px;top:${nr.y + H + 34 + i * 74}px;padding:10px 22px 10px 48px;border-radius:999px;background:var(--surf0);box-shadow:0 12px 26px rgba(0,0,0,.3);font-weight:600;font-size:32px;white-space:nowrap">${E.esc(n)}<span style="position:absolute;left:18px;top:50%;width:16px;height:16px;margin-top:-8px;border-radius:50%;background:var(--accent)"></span></div>`);
        cam.append(pl); pills.push(pl);
      });
    },
    render(t) {
      const out = E.P(t, N, N + 0.35), inn = E.eOut(E.P(t, T, T + 0.4));
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 16 + out * 16}px)` });
      rows.forEach((r, i) => {
        const s = T + 0.1 + i * 0.18;
        [r.box, r.day, r.note].forEach((e, j) => E.blurIn(e, t, s + j * 0.05, .3, 14));
        if (r.d.state !== 'next') E.blurIn(r.mark, t, s + 0.25, .28, 8);
        const lit = r.d.state === 'next' ? E.eOut(E.P(t, at.next - 0.05, at.next + 0.35)) : 0;
        E.css(r.fill, { opacity: lit > 0 ? 1 : 0, transform: `scaleX(${lit})` });
        if (r.d.state === 'next') { r.day.style.color = lit > .5 ? 'var(--onField)' : 'var(--ink)'; r.note.style.color = lit > .5 ? 'var(--onField)' : 'var(--ink)' }
        if (r.d.state === 'shut') { const k = E.P(t, at.shut + 0.4, at.shut + 0.8); r.day.style.opacity = Math.min(+r.day.style.opacity, 1 - .55 * k); r.note.style.opacity = Math.min(+r.note.style.opacity, 1 - .45 * k) }
      });
      E.css(strike, { transform: `scaleX(${E.eOut(E.P(t, at.shut - 0.05, at.shut + 0.3))})` });
      pills.forEach((pl, i) => {
        const k = E.P(t, at.votes - 0.15 + i * 0.1, at.votes + 0.15 + i * 0.1);
        E.css(pl, { opacity: k, transform: `translateY(${(1 - E.eOut(k)) * -40}px)`, filter: `blur(${(1 - k) * 10}px)` });
        const d = pl.querySelector('span'); d.style.opacity = .45 + .55 * (0.5 + 0.5 * Math.cos((t - at.votes) * 7));
      });
    },
  };
});
