// @shot {"props": ["state", "label", "status"], "optional": ["level", "price", "levelLabel", "priceLabel", "priceSub"], "anchors": ["in", "cue", "turn"], "optionalAnchors": ["clear", "value", "valueEnd"]}
// RollerKiln — the reel's signature: a Morbi roller kiln in cross-section. A gas main with a pressure dial (in the right
// margin, clear of the text column) feeds a manifold in the kiln roof; two rows of blue-cored burners fire above and
// below a line of turning rollers; tiles ride through the fire zone and glow as they pass.
//   state "cold":  burners full → flicker on `cue` → gutter out left→right on `turn`; tiles coast to a stop; dial falls.
//   state "relit": the return. The kiln sits low and fires up left→right on `turn`; above it a tiler's laser level is
//                  set at `level` (figures:KEY): the beam fires on `cue`, the stock's close (`price`, prices:SYM .last)
//                  sits below on a glazed tile, the gap shades on `clear`, the level's figure counts value → valueEnd.
// props: state, label (micro-label, cold only), status [on, off] pill texts, level, price, levelLabel, priceLabel, priceSub
'use strict';
E.shot('RollerKiln', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const relit = p.state === 'relit', CUE = at.cue ?? T + 0.5, TURN = at.turn ?? T + 1;
  const CL = at.clear ?? CUE + 0.5, V0 = at.value ?? CL + 0.4, VE = at.valueEnd ?? V0 + 0.3;
  const KY = relit ? 944 : 700, KH = relit ? 276 : 360, RY = KY + Math.round(KH * 0.62), BURN = [];
  for (let x = 118; x <= 962; x += 84) BURN.push(x);
  const PX = 815, GY = 450, GR = 60;                                    // gas main + dial (cold only), inside x 70–887
  const hex = h => { const m = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(m.slice(i, i + 2), 16)) };
  const mix = (a, b, k) => { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(v * k + B[i] * (1 - k))).join(',')})` };
  const heatAt = (t, i) => relit
    ? E.eOut(E.P(t, TURN + i * 0.05, TURN + 0.32 + i * 0.05))
    : 1 - E.eOut(E.P(t, TURN + i * 0.03, TURN + 0.45 + i * 0.03));
  const speed = t => relit ? E.eIO(E.P(t, TURN + 0.1, TURN + 1.0)) : 1 - E.eOut(E.P(t, TURN + 0.1, TURN + 1.1));
  const dist = t => { let s = 0; const dt = 1 / 50; for (let u = T; u < t; u += dt) s += speed(u) * dt; return s * 190 };
  // level geometry (relit): price → height, ₹120 sits on the kiln roof
  const lv = p.level, last = p.price ? p.price.last : null;
  const yOf = v => KY - 14 - (v - 120) * 17, YL = lv ? yOf(lv.value) : 0, YP = last ? yOf(last) : 0, X0 = 200, X1 = 860;
  let cv, g, lbl, pill, pillTx, beam, emit, cap, val, gap, tile;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.04]],
    fast: [],
    events: relit ? [T, TURN + 0.3, TURN + 0.9, CUE, V0, CL] : [T, T + 0.6, CUE, TURN, TURN + 0.7, TURN + 1.4],
    build() {
      cv = E.el(`<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`); g = cv.getContext('2d');
      pill = E.el(`<div class="abs" style="${relit ? `right:${1080 - 860}px;top:${KY - 76}px` : `left:96px;top:${KY - 150}px`};padding:10px 20px;border-radius:999px;font-weight:600;font-size:24px;letter-spacing:.12em;white-space:nowrap;display:flex;align-items:center;gap:12px"><span style="width:12px;height:12px;border-radius:50%;background:currentColor"></span><span></span></div>`);
      pillTx = pill.lastElementChild;
      cam.append(cv, pill);
      if (!relit) { lbl = E.el(`<div class="abs lbl" style="left:96px;top:${KY - 64}px">${E.esc(p.label)}</div>`); cam.append(lbl) }
      if (relit && lv && last != null) {
        gap = E.el(`<div class="abs" style="left:${X0}px;top:${YL}px;width:${X1 - X0}px;height:${YP - YL - 6}px;transform-origin:0 50%;
          background:repeating-linear-gradient(135deg,rgba(var(--accentRGB),.16) 0 10px,rgba(var(--accentRGB),.05) 10px 22px)"></div>`);
        emit = E.el(`<div class="abs" style="left:${X0 - 90}px;top:${YL - 28}px;width:66px;height:56px;border-radius:14px;background:var(--ink);box-shadow:0 10px 24px rgba(var(--shadowRGB),.22)">
          <div style="position:absolute;right:10px;top:20px;width:16px;height:16px;border-radius:50%;background:var(--accent)"></div></div>`);
        beam = E.el(`<div class="abs" style="left:${X0}px;top:${YL - 3}px;width:${X1 - X0}px;height:6px;border-radius:3px;transform-origin:0 50%;
          background:var(--accent);box-shadow:0 0 18px rgba(var(--accentRGB),.85),0 0 46px rgba(var(--accentRGB),.45)"></div>`);
        cap = E.el(`<div class="abs lbl" style="right:${1080 - X1}px;top:${YL - 176}px;text-align:right">${E.esc(p.levelLabel || '')}</div>`);
        val = E.el(`<div class="abs d" style="right:${1080 - X1}px;top:${YL - 140}px;font-size:112px;font-weight:450;letter-spacing:-.045em;line-height:1;white-space:nowrap;color:var(--ink)"></div>`);
        tile = E.el(`<div class="abs" style="left:${X0}px;top:${YP}px;width:330px;height:${Math.min(220, KY - 30 - YP)}px;border-radius:14px;
          background:linear-gradient(150deg,var(--surf0),var(--surf1));box-shadow:0 1px 2px rgba(var(--shadowRGB),.08),0 10px 22px rgba(var(--shadowRGB),.10),0 34px 70px rgba(var(--shadowRGB),.12)">
          <div class="lbl" style="position:absolute;left:30px;top:28px">${E.esc(p.priceLabel || '')}</div>
          <div style="position:absolute;left:28px;top:76px;font-size:60px;font-weight:550;letter-spacing:-.035em;white-space:nowrap;color:var(--ink)">${E.esc(E.money(last, 'INR'))}</div>
          <div style="position:absolute;left:30px;bottom:24px;font-size:26px;font-weight:500;color:var(--sub);white-space:nowrap">${E.esc(p.priceSub || '')}</div></div>`);
        val.textContent = E.figText(lv, 1);
        cam.append(gap, tile, emit, beam, cap, val);
      }
    },
    render(t) {
      const out = E.P(t, N, N + 0.4), inn = E.eOut(E.P(t, T, T + 0.4));
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${((1 - inn) * 16 + out * 16).toFixed(1)}px)` });
      const heats = BURN.map((_, i) => heatAt(t, i)), H = heats.reduce((a, b) => a + b, 0) / heats.length;
      const ink = E.T.inkRGB, acc = E.T.accentRGB;
      g.clearRect(0, 0, 1080, 1920);
      // gas main (cold only): down the right of the column into the kiln roof; gas dashes flow while the burners are fed
      if (!relit) {
      g.save(); g.lineCap = 'round';
      g.strokeStyle = `rgba(${ink},.16)`; g.lineWidth = 24;
      g.beginPath(); g.moveTo(PX, 300); g.lineTo(PX, KY + 4); g.stroke();
      g.setLineDash([14, 22]); g.lineDashOffset = -t * 120;
      g.strokeStyle = `rgba(${acc},${(0.75 * H).toFixed(3)})`; g.lineWidth = 6;
      g.beginPath(); g.moveTo(PX, 300); g.lineTo(PX, KY + 4); g.stroke();
      g.restore();
      // pressure dial on the main: needle follows the burners' heat
      g.beginPath(); g.arc(PX, GY, GR, 0, Math.PI * 2); g.fillStyle = E.T.surf0; g.fill();
      g.lineWidth = 3; g.strokeStyle = `rgba(${ink},.22)`; g.stroke();
      for (let k = 0; k <= 8; k++) { const a = Math.PI * (0.8 + 1.4 * k / 8); g.beginPath(); g.moveTo(PX + Math.cos(a) * (GR - 10), GY + Math.sin(a) * (GR - 10)); g.lineTo(PX + Math.cos(a) * (GR - 20), GY + Math.sin(a) * (GR - 20)); g.strokeStyle = `rgba(${ink},${k > 5 ? .5 : .25})`; g.lineWidth = 3; g.stroke() }
      g.beginPath(); g.arc(PX, GY, GR - 26, Math.PI * (0.8 + 1.4 * 0.72), Math.PI * 2.2); g.strokeStyle = `rgba(${acc},.55)`; g.lineWidth = 5; g.stroke();
      const na = Math.PI * (0.8 + 1.4 * (0.06 + 0.82 * H));
      g.beginPath(); g.moveTo(PX, GY); g.lineTo(PX + Math.cos(na) * (GR - 16), GY + Math.sin(na) * (GR - 16)); g.strokeStyle = E.T.ink; g.lineWidth = 5; g.stroke();
      g.beginPath(); g.arc(PX, GY, 8, 0, Math.PI * 2); g.fillStyle = E.T.ink; g.fill();
      }
      // kiln body: an espresso shell running off both edges; the chamber glows with the burners
      g.fillStyle = E.T.ink; g.fillRect(-80, KY, 1240, KH);
      g.save(); g.beginPath(); g.rect(-80, KY + 34, 1240, KH - 68); g.clip();
      g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(-80, KY + 34, 1240, KH - 68);
      const glow = g.createRadialGradient(540, RY, 40, 540, RY, 620);
      glow.addColorStop(0, `rgba(${acc},${(0.85 * H).toFixed(3)})`); glow.addColorStop(1, `rgba(${acc},0)`);
      g.fillStyle = glow; g.fillRect(-80, KY + 34, 1240, KH - 68);
      g.strokeStyle = 'rgba(255,255,255,.05)'; g.lineWidth = 1.5;
      for (let y = KY + 60; y < KY + KH - 40; y += 26) { g.beginPath(); g.moveTo(-80, y); g.lineTo(1160, y); g.stroke() }
      // manifold in the roof (fed by the main) and the burners: blue gas cores, burnt-orange tips
      g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 6; g.beginPath(); g.moveTo(90, KY + 18); g.lineTo(relit ? 990 : PX, KY + 18); g.stroke();
      BURN.forEach((x, i) => {
        const h = heats[i], fl = 1 + (0.10 + 0.35 * (1 - h) * (relit ? 0 : E.P(t, CUE, CUE + 0.2))) * Math.sin(t * 26 + i * 1.9) * Math.sin(t * 9.3 + i);
        [[KY + 40, 1], [KY + KH - 40, -1]].forEach(([y0, d]) => {
          g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(x - 10, d > 0 ? y0 - 6 : y0, 20, 6);
          const L = (relit ? 40 : 52) * h * Math.max(0, fl); if (L < 1) return;
          const gr = g.createLinearGradient(x, y0, x, y0 + d * L);
          gr.addColorStop(0, `rgba(110,170,255,${(0.95 * h).toFixed(3)})`); gr.addColorStop(0.45, `rgba(${acc},${(0.9 * h).toFixed(3)})`); gr.addColorStop(1, `rgba(${acc},0)`);
          g.beginPath(); g.moveTo(x - 9, y0); g.quadraticCurveTo(x - 7, y0 + d * L * .6, x, y0 + d * L); g.quadraticCurveTo(x + 7, y0 + d * L * .6, x + 9, y0); g.closePath();
          g.fillStyle = gr; g.fill();
        });
      });
      // rollers + tiles riding through the fire zone
      const s = dist(t) + (relit ? 300 : 0), ang = s / 9;
      for (let x = 6; x < 1080; x += 30) {
        g.beginPath(); g.arc(x, RY, 9, 0, Math.PI * 2); g.fillStyle = 'rgba(255,255,255,.14)'; g.fill();
        g.beginPath(); g.moveTo(x - Math.cos(ang) * 8, RY - Math.sin(ang) * 8); g.lineTo(x + Math.cos(ang) * 8, RY + Math.sin(ang) * 8); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 2; g.stroke();
      }
      for (let i = 0; i < 9; i++) {
        const x = ((i * 150 + s) % 1350) - 150; if (x > 1100) continue;
        const hot = Math.max(0, 1 - Math.abs((x + 55) - 540) / 330) * H;
        g.fillStyle = mix(E.T.accentHi, E.T.surf1, hot * 0.85);
        if (hot > 0.05) { g.shadowColor = `rgba(${acc},${hot.toFixed(2)})`; g.shadowBlur = 16 * hot }
        g.fillRect(x, RY - 21, 110, 12); g.shadowBlur = 0;
      }
      g.restore();
      if (lbl) E.blurIn(lbl, t, T + 0.15, .32, 0);
      const on = heats[0] > 0.5;
      pillTx.textContent = on ? p.status[0] : p.status[1];
      E.css(pill, { opacity: E.eOut(E.P(t, T + 0.25, T + 0.55)), color: on ? E.T.onAccent : E.T.surf0, background: on ? E.T.accent : E.T.loss });
      if (tile) {
        E.blurIn(tile, t, T + 0.05, .34, 0); E.blurIn(emit, t, T + 0.15, .3, 0);
        const b = E.eIO(E.P(t, CUE, CUE + 0.4)); E.css(beam, { transform: `scaleX(${b.toFixed(3)})`, opacity: b > 0 ? 1 : 0 });
        const gw = E.eIO(E.P(t, CL, CL + 0.6)); E.css(gap, { transform: `scaleX(${gw.toFixed(3)})`, opacity: gw > 0 ? 1 : 0 });
        E.blurIn(cap, t, V0 - 0.05, .32, 0);
        E.blurIn(val, t, V0, .32, 0);                       // the level figure appears whole (never counts — no false partials)
      }
    },
  };
});
