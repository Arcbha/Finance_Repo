// @shot {"props": ["run", "now", "label"], "anchors": ["in", "a", "b", "c"]}
// SpeedDial — signature. The share price read off a speed-test gauge. The needle opens with a full-scale test sweep,
// settles on the first close (a), climbs to the high (b) where a peak-hold tick stays behind, then falls to today's
// close (c); the arc it gave back turns loss-red. Readout counts between closes and lands at the end of each spoken price.
// props: run = prices ref (first → high), now = prices ref (first → today), label = micro-label
'use strict';
E.shot('SpeedDial', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const v0 = p.run.first, v1 = p.run.last, v2 = p.now.last;
  const lo = Math.floor(Math.min(v0, v2)) - 2, hi = Math.ceil(Math.max(v1, v2)) + 1;   // scale from the data
  const CX = 478, CY = 820, RAD = 330, A0 = Math.PI * 0.75, SPAN = Math.PI * 1.5;     // 270° gauge, opening at the bottom
  const ang = v => A0 + SPAN * E.clamp((v - lo) / (hi - lo));
  const d = s => { const [y, m, dd] = s.split('-').map(Number); return `${dd} ${['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m - 1]}` };
  const LAND = [at.a, at.b, at.c], TRAV = [0.55, 0.6, 0.6];
  const dates = [d(p.run.firstDate), d(p.run.lastDate), d(p.now.lastDate)];
  let cv, g, read, chip, lab, peakLab;
  // needle value at time t (sweep → v0 → v1 → v2), plus readout value
  const val = t => {
    if (t < LAND[0] - TRAV[0]) { const k = E.P(t, T + 0.1, LAND[0] - TRAV[0]); return lo + (hi - lo) * Math.sin(Math.PI * E.eIO(k)) * 0.92 }
    if (t < LAND[0]) return E.lerp(lo, v0, E.eOut(E.P(t, LAND[0] - TRAV[0], LAND[0])));
    if (t < LAND[1]) return E.lerp(v0, v1, E.eIO(E.P(t, LAND[1] - TRAV[1], LAND[1])));
    return E.lerp(v1, v2, E.eIO(E.P(t, LAND[2] - TRAV[2], LAND[2])));
  };
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [LAND[2] + 0.2, 478, 840, 1.07]],
    events: [T, T + 0.1, ...LAND],
    build() {
      cv = E.el('<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>'); g = cv.getContext('2d');
      lab = E.el(`<div class="abs" style="left:138px;top:330px;font-size:24px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--sub)">${E.esc(p.label)}</div>`);
      read = E.el(`<div class="abs d" style="left:${CX - 300}px;width:600px;top:${CY + 34}px;text-align:center;line-height:1;font-size:116px;font-weight:500;letter-spacing:-.045em;color:var(--ink);white-space:nowrap"></div>`);
      chip = E.el(`<div class="abs" style="left:${CX - 120}px;width:240px;top:${CY + 196}px;height:56px;border-radius:28px;background:var(--surf1);box-shadow:0 2px 10px rgba(var(--shadowRGB),.08);text-align:center;line-height:56px;font-size:28px;font-weight:550;color:var(--sub)"></div>`);
      peakLab = E.el(`<div class="abs" style="left:${CX - 200}px;width:400px;top:${CY + 272}px;text-align:center;font-size:26px;font-weight:600;color:var(--accentText);white-space:nowrap"></div>`);
      cam.append(cv, lab, read, chip, peakLab);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N - 0.05, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 14 + out * 16}px)` });
      E.blurIn(lab, t, T + 0.15);
      const ink = E.rgb('inkRGB'), acc = E.rgb('accentRGB'), loss = E.rgb('lossRGB');
      g.clearRect(0, 0, 1080, 1920);
      // dial face: soft disc + track
      g.fillStyle = E.T.surf0; g.shadowColor = `rgba(${E.T.shadowRGB},.12)`; g.shadowBlur = 60; g.shadowOffsetY = 24;
      g.beginPath(); g.arc(CX, CY, RAD + 70, 0, Math.PI * 2); g.fill(); g.shadowColor = 'transparent';
      g.lineCap = 'round'; g.lineWidth = 34; g.strokeStyle = E.T.track;
      g.beginPath(); g.arc(CX, CY, RAD, A0, A0 + SPAN); g.stroke();
      // ticks + scale labels (from the data range)
      g.font = '500 26px Inter, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      for (let v = lo; v <= hi; v++) {
        const a = ang(v), c = Math.cos(a), s = Math.sin(a), k = E.P(t, T + 0.15 + (v - lo) * 0.03, T + 0.45 + (v - lo) * 0.03);
        g.strokeStyle = `rgba(${ink},${0.25 * k})`; g.lineWidth = 3;
        g.beginPath(); g.moveTo(CX + c * (RAD - 40), CY + s * (RAD - 40)); g.lineTo(CX + c * (RAD - 58), CY + s * (RAD - 58)); g.stroke();
        g.fillStyle = `rgba(${ink},${0.5 * k})`; g.fillText(String(v), CX + c * (RAD - 92), CY + s * (RAD - 92));
      }
      const v = val(t), peak = t >= LAND[1] - TRAV[1] ? Math.max(v0, Math.min(v1, t >= LAND[1] ? v1 : v)) : null;
      // progress arc (accent) up to the needle
      g.lineWidth = 34; g.strokeStyle = `rgba(${acc},1)`;
      g.beginPath(); g.arc(CX, CY, RAD, A0, ang(v)); g.stroke();
      // given-back arc: from needle to the peak, loss tone, after the high
      if (peak !== null && v < peak - 0.01) {
        const k = E.P(t, LAND[1] + 0.05, LAND[1] + 0.4);
        g.strokeStyle = `rgba(${loss},${0.75 * k})`; g.beginPath(); g.arc(CX, CY, RAD, ang(v), ang(peak)); g.stroke();
      }
      // peak-hold tick + its date label
      if (t >= LAND[1] - 0.05) {
        const a = ang(v1), c = Math.cos(a), s = Math.sin(a), k = E.eOut(E.P(t, LAND[1] - 0.05, LAND[1] + 0.25));
        g.strokeStyle = `rgba(${acc},${k})`; g.lineWidth = 8; g.lineCap = 'round';
        g.beginPath(); g.moveTo(CX + c * (RAD + 28), CY + s * (RAD + 28)); g.lineTo(CX + c * (RAD + 62), CY + s * (RAD + 62)); g.stroke();
        peakLab.textContent = `${E.money(v1, 'INR')} · ${dates[1]} high`;
        E.css(peakLab, { opacity: E.eOut(E.P(t, LAND[2] - TRAV[2] + 0.1, LAND[2] - TRAV[2] + 0.45)) });   // only once the needle leaves the high (no double ₹15.60)   // under the date chip, inside the dial face: clear of the safe zone at any tick angle
      } else E.css(peakLab, { opacity: 0 });
      // needle
      const a = ang(v), c = Math.cos(a), s = Math.sin(a);
      g.strokeStyle = `rgba(${ink},.9)`; g.lineWidth = 9; g.lineCap = 'round';
      g.beginPath(); g.moveTo(CX - c * 30, CY - s * 30); g.lineTo(CX + c * (RAD - 70), CY + s * (RAD - 70)); g.stroke();
      g.fillStyle = E.T.ink; g.beginPath(); g.arc(CX, CY, 20, 0, Math.PI * 2); g.fill();
      // readout: blank during the opening sweep, then counts between closes and lands on each spoken price
      if (t < LAND[0] - TRAV[0]) { read.textContent = ''; E.css(read, { opacity: 0 }) }
      else { read.textContent = E.money(v, 'INR'); E.css(read, { opacity: E.P(t, LAND[0] - TRAV[0], LAND[0] - TRAV[0] + 0.25), color: t >= LAND[2] - TRAV[2] ? 'var(--loss)' : 'var(--ink)' }) }
      const di = t < LAND[1] - 0.3 ? 0 : t < LAND[2] - 0.3 ? 1 : 2;
      chip.textContent = dates[di];
      E.blurIn(chip, t, di === 0 ? LAND[0] - 0.3 : LAND[di] - 0.3, 0.3, 10);
    },
  };
});
