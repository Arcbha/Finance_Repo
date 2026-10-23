// @shot {"props": ["title", "label", "value", "bench", "path"], "optional": ["from", "to"], "anchors": ["in", "value", "valueEnd"], "optionalAnchors": ["bench"]}
// RallyTape — the hook. A strip of chart paper already recording at frame 0: the Nifty IT October closes draw left to
// right with an ink pen while the move counts up and lands on the end of the spoken figure; the Nifty 50 lies flat
// as a faint dashed line underneath on 'this month'. Camera: one slow push from frame 0, never back.
'use strict';
E.shot('RallyTape', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : at.valueEnd + 1.2;
  const v = p.value, bn = p.bench, VE = at.valueEnd, B = at.bench != null ? at.bench : VE + 0.2;
  const pcts = [0, ...E.arr(p.path).map(q => q.pct)];   // the October path, each point a prices.json ref (Sep 30 → that session)
  const L = 150, R = 810, TOP = 700, BOT = 1130;         // the paper strip
    // normalise both series to % from their first close so the flat benchmark reads against the rally
  const pmax = Math.max(...pcts) * 1.08, pmin = Math.min(0, ...pcts, bn.pct) - 2;
  const yOf = pct => BOT - 60 - (pct - pmin) / (pmax - pmin) * (BOT - TOP - 120);
  const line = pcts.map((c, j) => [L + 40 + j / Math.max(1, pcts.length - 1) * (R - L - 80), yOf(c)]);
  let head, fig, card, cv, g, lbl, tags;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.05]],
    fast: [],
    events: [T, T + 0.1, at.value, VE, B].filter(x => x != null),
    build() {
      head = E.el(`<div class="abs" style="left:${L}px;top:392px;width:${R - L}px">
        <div class="lbl" style="font-size:24px;letter-spacing:.12em;color:var(--sub)">${E.esc(p.label)}</div>
        <div style="margin-top:14px;font-size:58px;font-weight:600;letter-spacing:-.03em;color:var(--ink)">${E.esc(p.title)}</div></div>`);
      fig = E.el(`<div class="abs d" style="left:${L - 6}px;top:520px;font-size:170px;font-weight:500;letter-spacing:-.045em;line-height:1;color:var(--gain)"></div>`);
      card = E.el(`<div class="abs surf" style="left:${L}px;top:${TOP}px;width:${R - L}px;height:${BOT - TOP}px;border-radius:30px;overflow:hidden"></div>`);
      cv = E.el(`<canvas width="${R - L}" height="${BOT - TOP}" style="position:absolute;left:0;top:0"></canvas>`); card.appendChild(cv); g = cv.getContext('2d');
      tags = E.el(`<div class="abs" style="left:${L + 28}px;top:${BOT - 52}px;width:${R - L - 56}px;display:flex;justify-content:space-between;font-size:24px;font-weight:600;color:var(--sub)"><span>${E.esc(p.from || '')}</span><span>${E.esc(p.to || '')}</span></div>`);
      lbl = E.el(`<div class="abs" style="left:${R - 250}px;top:0;width:220px;text-align:right;font-size:24px;font-weight:600;color:var(--sub)"></div>`);
      cam.append(head, fig, card, tags, lbl);
    },
    render(t) {
      const ex = E.P(t, N, N + 0.4); E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      E.blurIn(head, t, T); E.blurIn(card, t, T, .3, 18); E.blurIn(tags, t, T + 0.15);
      const k = E.eIO(E.P(t, T + 0.1, VE));                 // counts from 0.1 s, lands on the end of the spoken figure
      fig.textContent = E.figAny(v, k); E.blurIn(fig, t, T + 0.05, .3, 0);
      const [r, gg, b] = E.rgb('inkRGB'), W = R - L, H = BOT - TOP;
      g.clearRect(0, 0, W, H);
      g.strokeStyle = `rgba(${r},${gg},${b},.07)`; g.lineWidth = 1;   // chart paper: mm grid, heavier every 5
      for (let x = 0; x <= W; x += 22) { g.globalAlpha = (Math.round(x / 22) % 5 === 0) ? 1.8 : 1; g.beginPath(); g.moveTo(x + .5, 0); g.lineTo(x + .5, H); g.stroke() }
      for (let y = 0; y <= H; y += 22) { g.globalAlpha = (Math.round(y / 22) % 5 === 0) ? 1.8 : 1; g.beginPath(); g.moveTo(0, y + .5); g.lineTo(W, y + .5); g.stroke() }
      g.globalAlpha = 1;
      // benchmark: flat dashed line, fades in on its word
      const bk = E.P(t, B, B + 0.35);
      if (bk > 0 && bn.first) {
        const y = yOf(bn.pct) - TOP;
        g.setLineDash([10, 9]); g.strokeStyle = `rgba(${r},${gg},${b},${.35 * bk})`; g.lineWidth = 3;
        g.beginPath(); g.moveTo(40, y); g.lineTo(40 + (W - 80) * E.eOut(bk), y); g.stroke(); g.setLineDash([]);
        lbl.style.top = (TOP + y - 44) + 'px'; lbl.style.opacity = bk; lbl.textContent = `${bn.display || 'Nifty 50'} ${E.figAny(bn, 1)}`;
      } else lbl.style.opacity = 0;
      // the rally: drawn by the pen from frame 0 to the end of the figure
      const d = E.P(t, T, VE) * (line.length - 1); const n = Math.floor(d), f = d - n;
      g.strokeStyle = 'var(--gain)'; g.strokeStyle = E.T.gain; g.lineWidth = 6; g.lineJoin = 'round'; g.lineCap = 'round';
      g.beginPath(); let hx = line[0][0] - L, hy = line[0][1] - TOP; g.moveTo(hx, hy);
      for (let j = 1; j <= n && j < line.length; j++) g.lineTo(line[j][0] - L, line[j][1] - TOP);
      if (n + 1 < line.length) { hx = E.lerp(line[n][0], line[n + 1][0], f) - L; hy = E.lerp(line[n][1], line[n + 1][1], f) - TOP; g.lineTo(hx, hy) } else { hx = line[line.length - 1][0] - L; hy = line[line.length - 1][1] - TOP }
      g.stroke();
      g.fillStyle = E.T.accent; g.beginPath(); g.arc(hx, hy, 11, 0, Math.PI * 2); g.fill();
      g.strokeStyle = E.T.ink; g.lineWidth = 3; g.beginPath(); g.moveTo(hx, hy); g.lineTo(hx + 60, hy - 120); g.stroke();   // the pen arm
    },
  };
});
