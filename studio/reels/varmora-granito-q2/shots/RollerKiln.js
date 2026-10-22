// @shot {"props": ["state", "label", "status"], "optional": ["value", "valueLabel", "prevLabel"], "anchors": ["in", "cue", "turn"], "optionalAnchors": ["value", "valueEnd", "prev"]}
// RollerKiln — the reel's signature: a Morbi roller kiln in cross-section. A gas main with a pressure dial feeds two
// rows of burners above and below a line of turning rollers; tiles ride through the fire zone and glow as they pass.
//   state "cold":  burners full → flicker on `cue` → gutter out left→right on `turn`; tiles coast to a stop; dial falls.
//   state "relit": dark kiln → burners re-ignite left→right on `turn`, rollers spin up; fired tiles drop onto the
//                  pallet stack, which climbs past last year's dashed stack while the figure counts (value → valueEnd);
//                  the ghost's own figure appears on `prev`.
// props: state, label (micro-label), status [on, off] pill texts, value "figures:KEY" (with prev), valueLabel, prevLabel
'use strict';
E.shot('RollerKiln', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const relit = p.state === 'relit', CUE = at.cue ?? T + 0.5, TURN = at.turn ?? T + 1;
  const V0 = at.value ?? TURN + 0.6, VE = at.valueEnd ?? V0 + 0.6, PV = at.prev ?? VE + 0.3;
  const KY = 880, KH = 300, RY = KY + 196, BURN = [];                  // kiln top, height, roller axis y
  for (let x = 118; x <= 962; x += 84) BURN.push(x);
  const GX = 228, GY = 620, GR = 84;                                    // pressure dial
  const SX = 586, SW = 290, BASE = KY - 18, TH = 14, TG = 4;            // pallet stack (right), base y
  const NT = 22, fig = p.value, ghostN = fig && fig.prev ? Math.round(NT * fig.prev / fig.value) : 0;
  const ink = () => E.T.inkRGB, acc = () => E.T.accentRGB;
  // heat per burner (0..1) and conveyor speed (0..1) — pure functions of t
  const heatAt = (t, i) => relit
    ? E.eOut(E.P(t, TURN + i * 0.055, TURN + 0.32 + i * 0.055))
    : 1 - E.eOut(E.P(t, TURN + i * 0.03, TURN + 0.45 + i * 0.03));
  const speed = t => relit ? E.eIO(E.P(t, TURN + 0.1, TURN + 1.3)) : 1 - E.eOut(E.P(t, TURN + 0.1, TURN + 1.1));
  const dist = t => { let s = 0; const dt = 1 / 50; for (let u = T; u < t; u += dt) s += speed(u) * dt; return s * 190 };
  const hex = h => { const m = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(m.slice(i, i + 2), 16)) };
  const mix = (a, b, k) => { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(v * k + B[i] * (1 - k))).join(',')})` };
  const hsh = n => { const x = Math.sin(n * 12.9898) * 43758.5453; return x - Math.floor(x) };
  let cv, g, lbl, pill, pillTx, valEl, vlbl, ghostEl;
  const pillText = on => on ? p.status[0] : p.status[1];
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, relit ? 1.05 : 1.04]],
    fast: [],
    events: relit ? [T, TURN, TURN + 0.6, V0, VE, PV, PV + 0.9] : [T, T + 0.6, CUE, TURN, TURN + 0.7, TURN + 1.4, TURN + 2.6],
    build() {
      cv = E.el(`<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`); g = cv.getContext('2d');
      lbl = E.el(`<div class="abs lbl" style="left:96px;top:${KY - 66}px">${E.esc(p.label)}</div>`);
      pill = E.el(`<div class="abs" style="right:${1080 - 887}px;top:${KY - 78}px;padding:10px 20px;border-radius:999px;font-weight:600;font-size:24px;letter-spacing:.12em;white-space:nowrap;display:flex;align-items:center;gap:12px"><span style="width:12px;height:12px;border-radius:50%;background:currentColor"></span><span></span></div>`);
      pillTx = pill.lastElementChild;
      cam.append(cv, lbl, pill);
      if (relit && fig) {
        vlbl = E.el(`<div class="abs lbl" style="left:96px;top:300px">${E.esc(p.valueLabel || '')}</div>`);
        valEl = E.el(`<div class="abs d" style="left:88px;top:340px;font-size:150px;font-weight:450;letter-spacing:-.045em;line-height:1;white-space:nowrap;color:var(--ink)"></div>`);
        ghostEl = E.el(`<div class="abs" style="left:${SX}px;width:${SW}px;top:${BASE - ghostN * (TH + TG) - 44}px;text-align:center;font-size:26px;font-weight:600;color:var(--sub);white-space:nowrap"></div>`);
        cam.append(vlbl, valEl, ghostEl);
      }
    },
    render(t) {
      const out = E.P(t, N, N + 0.4), inn = E.eOut(E.P(t, T, T + 0.4));
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${((1 - inn) * 16 + out * 16).toFixed(1)}px)` });
      const heats = BURN.map((_, i) => heatAt(t, i)), H = heats.reduce((a, b) => a + b, 0) / heats.length;
      g.clearRect(0, 0, 1080, 1920);
      // gas main: a pipe from the top into the kiln roof, gas dashes flow while the burners are fed
      g.save(); g.lineCap = 'round';
      g.strokeStyle = `rgba(${ink()},.16)`; g.lineWidth = 26;
      g.beginPath(); g.moveTo(GX, 230); g.lineTo(GX, KY - 6); g.stroke();
      g.beginPath(); g.moveTo(GX, KY - 40); g.lineTo(980, KY - 40); g.stroke();
      g.setLineDash([14, 22]); g.lineDashOffset = -t * 120;
      g.strokeStyle = `rgba(${acc()},${(0.75 * H).toFixed(3)})`; g.lineWidth = 6;
      g.beginPath(); g.moveTo(GX, 230); g.lineTo(GX, KY - 40); g.lineTo(980, KY - 40); g.stroke();
      g.restore();
      // pressure dial on the main: needle follows the burners' heat
      g.beginPath(); g.arc(GX, GY, GR, 0, Math.PI * 2); g.fillStyle = E.T.surf0; g.fill();
      g.lineWidth = 3; g.strokeStyle = `rgba(${ink()},.22)`; g.stroke();
      for (let k = 0; k <= 8; k++) { const a = Math.PI * (0.8 + 1.4 * k / 8); g.beginPath(); g.moveTo(GX + Math.cos(a) * (GR - 12), GY + Math.sin(a) * (GR - 12)); g.lineTo(GX + Math.cos(a) * (GR - 24), GY + Math.sin(a) * (GR - 24)); g.strokeStyle = `rgba(${ink()},${k > 5 ? .5 : .25})`; g.lineWidth = 3; g.stroke() }
      g.beginPath(); g.arc(GX, GY, GR - 30, Math.PI * (0.8 + 1.4 * 0.72), Math.PI * 2.2); g.strokeStyle = `rgba(${acc()},.55)`; g.lineWidth = 6; g.stroke();
      const na = Math.PI * (0.8 + 1.4 * (0.06 + 0.82 * H));
      g.beginPath(); g.moveTo(GX, GY); g.lineTo(GX + Math.cos(na) * (GR - 20), GY + Math.sin(na) * (GR - 20)); g.strokeStyle = E.T.ink; g.lineWidth = 5; g.stroke();
      g.beginPath(); g.arc(GX, GY, 9, 0, Math.PI * 2); g.fillStyle = E.T.ink; g.fill();
      // kiln body: an espresso shell running off both edges; the chamber glows with the burners
      const r = 36;
      g.beginPath(); g.moveTo(-80, KY); g.lineTo(1160, KY); g.lineTo(1160, KY + KH); g.lineTo(-80, KY + KH); g.closePath();
      g.fillStyle = E.T.ink; g.fill();
      g.save(); g.beginPath(); g.rect(-80, KY + 34, 1240, KH - 68); g.clip();
      g.fillStyle = `rgba(0,0,0,.35)`; g.fillRect(-80, KY + 34, 1240, KH - 68);
      const glow = g.createRadialGradient(540, RY, 40, 540, RY, 620);
      glow.addColorStop(0, `rgba(${acc()},${(0.85 * H).toFixed(3)})`); glow.addColorStop(1, `rgba(${acc()},0)`);
      g.fillStyle = glow; g.fillRect(-80, KY + 34, 1240, KH - 68);
      // brick courses on the chamber wall
      g.strokeStyle = 'rgba(255,255,255,.05)'; g.lineWidth = 1.5;
      for (let y = KY + 60; y < KY + KH - 40; y += 26) { g.beginPath(); g.moveTo(-80, y); g.lineTo(1160, y); g.stroke() }
      // burners: blue gas cores with burnt-orange tips, above (pointing down) and below (pointing up) the rollers
      BURN.forEach((x, i) => {
        const h = heats[i], fl = 1 + (0.10 + 0.35 * (1 - h) * (relit ? 0 : E.P(t, CUE, CUE + 0.2))) * Math.sin(t * 26 + i * 1.9) * Math.sin(t * 9.3 + i);
        [[KY + 40, 1], [KY + KH - 40, -1]].forEach(([y0, d]) => {
          g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(x - 10, d > 0 ? y0 - 6 : y0, 20, 6);
          const L = 46 * h * Math.max(0, fl); if (L < 1) return;
          const gr = g.createLinearGradient(x, y0, x, y0 + d * L);
          gr.addColorStop(0, `rgba(110,170,255,${(0.95 * h).toFixed(3)})`); gr.addColorStop(0.45, `rgba(${acc()},${(0.9 * h).toFixed(3)})`); gr.addColorStop(1, `rgba(${acc()},0)`);
          g.beginPath(); g.moveTo(x - 9, y0); g.quadraticCurveTo(x - 7, y0 + d * L * .6, x, y0 + d * L); g.quadraticCurveTo(x + 7, y0 + d * L * .6, x + 9, y0); g.closePath();
          g.fillStyle = gr; g.fill();
        });
      });
      // rollers + tiles riding through the fire zone
      const s = dist(t), ang = s / 9;
      for (let x = 6; x < 1080; x += 30) {
        g.beginPath(); g.arc(x, RY, 9, 0, Math.PI * 2); g.fillStyle = 'rgba(255,255,255,.14)'; g.fill();
        g.beginPath(); g.moveTo(x - Math.cos(ang) * 8, RY - Math.sin(ang) * 8); g.lineTo(x + Math.cos(ang) * 8, RY + Math.sin(ang) * 8); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 2; g.stroke();
      }
      const PER = 1350;
      for (let i = 0; i < 9; i++) {
        const x = ((i * 150 + s) % PER) - 150; if (x > 1100) continue;
        const z = Math.max(0, 1 - Math.abs((x + 55) - 540) / 330);    // fire-zone bump
        const hot = z * H;
        g.fillStyle = mix(E.T.accentHi, E.T.surf1, hot * 0.85);
        g.fillRect(x, RY - 9 - 12, 110, 12);
        if (hot > 0.05) { g.shadowColor = `rgba(${acc()},${hot.toFixed(2)})`; g.shadowBlur = 16 * hot; g.fillRect(x, RY - 9 - 12, 110, 12); g.shadowBlur = 0 }
      }
      g.restore();
      // pallet: empty while cold; when relit, fired tiles drop onto it until the stack reaches the figure
      g.fillStyle = `rgba(${ink()},.55)`; g.fillRect(SX - 10, BASE, SW + 20, 10);
      if (relit && fig) {
        const pg = E.eOut(E.P(t, PV - 0.05, PV + 0.35));
        if (ghostN && pg > 0) {
          g.save(); g.setLineDash([10, 8]); g.strokeStyle = `rgba(${ink()},${(0.45 * pg).toFixed(3)})`; g.lineWidth = 3;
          g.strokeRect(SX, BASE - ghostN * (TH + TG), SW, ghostN * (TH + TG) - TG); g.restore();
        }
        const kv = E.eOut(E.P(t, V0 - 0.4, VE)), n = kv * NT;
        for (let i = 0; i < Math.ceil(n); i++) {
          const f = E.clamp(n - i, 0, 1), y = BASE - (i + 1) * (TH + TG) + 4 - (1 - E.eOut(f)) * 70;   // drops down into place
          g.globalAlpha = f; g.fillStyle = E.T.surf0; g.fillRect(SX, y, SW, TH);
          g.fillStyle = `rgba(${acc()},${(0.35 + 0.5 * hsh(i)).toFixed(2)})`; g.fillRect(SX, y + TH - 3, SW, 3);
          g.strokeStyle = `rgba(${ink()},.18)`; g.lineWidth = 1; g.strokeRect(SX + .5, y + .5, SW - 1, TH - 1);
        }
        g.globalAlpha = 1;
        valEl.textContent = E.figText(fig, E.eOut(E.P(t, V0, VE)));
        E.blurIn(vlbl, t, TURN + 0.2, .32, 0); E.css(valEl, { opacity: E.eOut(E.P(t, V0 - 0.15, V0 + 0.15)) });
        ghostEl.textContent = `${E.figText({ ...fig, value: fig.prev })} · ${p.prevLabel || ''}`;
        E.css(ghostEl, { opacity: pg });
      }
      E.blurIn(lbl, t, T + 0.15, .32, 0);
      const on = heats[0] > 0.5;
      pillTx.textContent = pillText(on);
      E.css(pill, { opacity: E.eOut(E.P(t, T + 0.25, T + 0.55)), color: on ? E.T.onAccent : E.T.surf0, background: on ? E.T.accent : `rgba(${E.T.lossRGB},1)` });
    },
  };
});
