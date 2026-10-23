// @shot {"props": ["title", "sub"], "optional": ["calmLabel", "mode"], "anchors": ["in", "quake"], "optionalAnchors": ["calm", "side"]}
// Seismograph — the signature world. A drum seismograph drawn on the certificate paper: chart paper feeds down from
// a brass roller, an ink stylus on a long arm records the line. First look (mode "quake"): calm hairline jitter, then
// on the twist word the pen throws a tremor across the paper and keeps scribbling. Return (mode "duel"): the same
// instrument with two pens — a calm one (calmLabel) beside the shaking one; on 'side' a marigold rule drops between
// them, on 'calm' the calm pen's label is marked. Camera: one direction per shot (keys creep in).
'use strict';
E.shot('Seismograph', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const duel = p.mode === 'duel', Q = at.quake, SPD = 150;   // paper speed px/s
  const L = 150, R = 810, TOP = 470, BOT = 1190, PENY = 560;
  const lanes = duel ? [[L + 30, L + 300], [L + 330, R - 30]] : [[L + 30, R - 30]];
  const hash = n => { const x = Math.sin(n * 91.345 + 7.13) * 47453.5453; return x - Math.floor(x) };
  // amplitude of the shaking pen at virtual time s (0 = quake word); calm before it
  const amp = s => s < 0 ? 9 : 9 + 220 * Math.min(1, s / 0.22) * (0.62 + 0.38 * Math.exp(-s * 1.6));
  const wig = (s, seed) => Math.sin(s * 23.1 + seed) * 0.55 + Math.sin(s * 37.7 + seed * 2.1) * 0.3 + (hash(Math.floor(s * 60) + seed * 999) - 0.5) * 0.5;
  let cv, g, head, plate, rule, marks;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, duel ? 1.03 : 1.05]],
    fast: [],
    events: [T, Q, at.side, at.calm].filter(x => x != null),
    build() {
      head = E.el(`<div class="abs" style="left:${L}px;top:330px;width:${R - L}px">
        <div class="lbl" style="font-size:24px;letter-spacing:.12em;color:var(--sub)">${E.esc(p.sub)}</div>
        <div style="margin-top:12px;font-size:52px;font-weight:600;letter-spacing:-.03em;color:var(--ink)">${E.esc(p.title)}</div></div>`);
      plate = E.el(`<div class="abs surf" style="left:${L}px;top:${TOP}px;width:${R - L}px;height:${BOT - TOP}px;border-radius:30px;overflow:hidden"></div>`);
      cv = E.el(`<canvas width="${R - L}" height="${BOT - TOP}" style="position:absolute;left:0;top:0"></canvas>`); plate.appendChild(cv); g = cv.getContext('2d');
      marks = E.el(`<div class="abs" style="left:${L}px;top:${TOP + 16}px;width:${R - L}px;height:40px;font-size:24px;font-weight:600;color:var(--sub)">${duel ? `
        <span class="abs" style="left:${lanes[0][0] - L}px;width:${lanes[0][1] - lanes[0][0]}px;text-align:center"><span style="padding:2px 8px;background-size:100% 100%;background-repeat:no-repeat">${E.esc(p.calmLabel || '')}</span></span>
        <span class="abs" style="left:${lanes[1][0] - L}px;width:${lanes[1][1] - lanes[1][0]}px;text-align:center">${E.esc(p.title)}</span>` : ''}</div>`);
      rule = E.el(`<div class="abs" style="left:${L + 315 - 3}px;top:${TOP}px;width:6px;height:0;border-radius:3px;background:var(--accent)"></div>`);
      cam.append(head, plate, marks, rule);
    },
    render(t) {
      const ex = E.P(t, N, N + 0.4); E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      E.blurIn(head, t, T); E.blurIn(plate, t, T, .3, 0); E.blurIn(marks, t, T + 0.1, .3, 0);
      const [r, gg, b] = E.rgb('inkRGB'), W = R - L, H = BOT - TOP, ink = a => `rgba(${r},${gg},${b},${a})`;
      g.clearRect(0, 0, W, H);
      // paper feeding down: grid offset by speed
      const off = ((t - T) * SPD) % 24;
      g.lineWidth = 1;
      for (let y = -24 + off; y <= H; y += 24) { g.strokeStyle = ink(.06); g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke() }
      for (let x = 12; x <= W; x += 24) { g.strokeStyle = ink(.045); g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke() }
      // brass roller at the top of the paper
      const rg = g.createLinearGradient(0, 40, 0, 96); rg.addColorStop(0, E.T.accentHi || E.T.accent); rg.addColorStop(.5, E.T.accent); rg.addColorStop(1, E.T.fieldDeep || E.T.accent);
      g.fillStyle = rg; g.fillRect(14, 58, W - 28, 30);
      g.fillStyle = ink(.18); g.fillRect(14, 88, W - 28, 3);
      const py = PENY - TOP;
      // traces: one per lane; lane 0 in duel is the calm pen
      lanes.forEach(([a, z], li) => {
        const calm = duel && li === 0, cx = (a + z) / 2 - L, half = (z - a) / 2 - 12, seed = li * 3.7 + (duel ? 5 : 0);
        g.strokeStyle = calm ? E.T.gain : E.T.ink; g.lineWidth = calm ? 4 : 3.2; g.lineJoin = 'round';
        g.beginPath(); let first = true, hx = cx;
        for (let y = py; y <= H + 4; y += 3) {
          const s = t - (y - py) / SPD;                      // the virtual time this row of paper was written
          const qs = duel ? s - T + 3 : s - Q;               // duel: already shaking when the shot opens
          const A = calm ? 7 : Math.min(half, amp(qs));
          const x = cx + A * wig(s, seed);
          if (first) { g.moveTo(x, y); hx = x; first = false } else g.lineTo(x, y);
        }
        g.stroke();
        // stylus: a long arm from a pivot at the lane's right edge to the pen tip
        const px = Math.min(W - 6, z - L + 34);
        g.strokeStyle = ink(.85); g.lineWidth = 3; g.beginPath(); g.moveTo(px, py - 70); g.lineTo(hx, py); g.stroke();
        g.fillStyle = ink(.85); g.beginPath(); g.arc(px, py - 70, 8, 0, Math.PI * 2); g.fill();
        g.fillStyle = calm ? E.T.gain : E.T.accent; g.beginPath(); g.arc(hx, py, 9, 0, Math.PI * 2); g.fill();
      });
      // duel: the marigold rule drops between the lanes on 'side'; the calm label is marked on 'calm'
      if (duel) {
        const s1 = at.side != null ? E.eOut(E.P(t, at.side, at.side + 0.45)) : 0; rule.style.height = (H * s1) + 'px';
        const m = marks.querySelector('span span');
        if (m && at.calm != null) { const c = E.eOut(E.P(t, at.calm, at.calm + 0.3)); m.style.backgroundImage = `linear-gradient(90deg, rgba(var(--accentRGB),.55) ${c * 100}%, transparent ${c * 100}%)`; m.style.color = c > .5 ? 'var(--ink)' : 'var(--sub)' }
      } else rule.style.height = 0;
    },
  };
});
