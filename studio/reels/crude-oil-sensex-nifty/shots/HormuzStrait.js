// @shot {"props": ["mode"], "anchors": ["in", "name", "act", "glow"]}
// HormuzStrait — the reel's signature world: a drawn sea chart of the Strait of Hormuz on the full-bleed colour field.
// Iran's coast across the top, the Musandam peninsula hooking up from the south, a dashed shipping lane through the
// neck and a convoy of AIS chevrons (the same marker the captions ride on).
//   mode "choke": the convoy sails in; on `act` a loss-red barrier draws across the neck and the convoy bunches into a
//                 queue; on `glow` a red heat pools over the queue. Camera pushes into the neck.
//   mode "open":  opens on the queued convoy and the barrier; on `act` the barrier parts and the convoy streams
//                 through; on `glow` the red heat cools to the field blue. Camera pulls back to the whole strait.
'use strict';
E.shot('HormuzStrait', ctx => {
  const { props: p, at, cam } = ctx;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4, open = p.mode === 'open';
  const OX = 160, OY = 260;                                  // canvas overfill so pushes never show an edge
  let fld, cv, g, lbl, lI, lO;
  // geography (world px)
  const IRAN = [[-160, 560], [120, 600], [330, 650], [520, 700], [640, 760], [720, 742], [860, 790], [1000, 860], [1240, 930], [1240, -260], [-160, -260]];
  const ARAB = [[-160, 1260], [160, 1190], [330, 1080], [470, 960], [560, 880], [612, 862], [640, 905], [660, 1010], [720, 1130], [880, 1290], [1060, 1420], [1240, 1520], [1240, 2180], [-160, 2180]];
  const LANE = [[-60, 980], [200, 930], [420, 860], [600, 812], [700, 840], [840, 930], [1000, 1060], [1180, 1200]];
  const NECK = [[632, 736], [602, 892]];                     // barrier: coast to coast across the narrows (ends inside both coasts)
  // lane as arc-length table
  const seg = []; let L = 0;
  for (let k = 1; k < LANE.length; k++) { const [a, b] = [LANE[k - 1], LANE[k]], d = Math.hypot(b[0] - a[0], b[1] - a[1]); seg.push([a, b, L, d]); L += d }
  const pt = s => { const u = E.clamp(s, 0, 1) * L; for (const [a, b, l0, d] of seg) if (u <= l0 + d) { const f = (u - l0) / d; return [E.lerp(a[0], b[0], f), E.lerp(a[1], b[1], f), Math.atan2(b[1] - a[1], b[0] - a[0])] } const [a, b] = [LANE[LANE.length - 2], LANE[LANE.length - 1]]; return [b[0], b[1], Math.atan2(b[1] - a[1], b[0] - a[0])] };
  // where the lane crosses the barrier (lane fraction)
  const SB = (() => { let best = [0.5, 1e9]; const [a, b] = NECK; for (let k = 300; k <= 700; k++) { const [x, y] = pt(k / 1000), cr = Math.abs((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])); if (cr < best[1]) best = [k / 1000, cr] } return best[0] })();
  const NS = 16, V = 0.03, GAP = 22 / L, HEAD = SB - 20 / L;  // GAP = nose to tail (26 px hull + 4 px)
  const free = (i, t) => -0.32 + i * 0.05 + V * (t - T + 6);  // free-sailing position
  const qpos = j => HEAD - j * GAP;
  const past = i => free(i, at.act) > HEAD;                     // already through the narrows when it closes
  const pos = (i, t) => {
    if (!open) {
      const f = free(i, t);
      if (past(i)) return f + 0.8 * E.P(t, at.act - 0.3, at.act + 1.3) ** 2;   // downstream lane empties
      let j = 0; for (let m = i + 1; m < NS; m++) if (!past(m)) j++;
      const slot = qpos(j), c = E.eIO(E.P(t, at.act, at.act + 0.7 + 0.1 * j));
      return Math.min(E.lerp(f, slot, c), slot);                 // never past its slot: nobody crosses the barrier
    }
    const j = NS - 1 - i, q = qpos(j), d = at.act + 0.1 + j * 0.06;
    return q + V * 2.4 * Math.max(0, t - d) * E.eIO(E.P(t, d, d + 0.5));
  };
  const poly = (P) => { g.beginPath(); P.forEach(([x, y], k) => k ? g.lineTo(x + OX, y + OY) : g.moveTo(x + OX, y + OY)); g.closePath() };
  return {
    win: [T, N + 0.45],
    keys: open ? [[T, 610, 900, 1.16], [N, 560, 930, 1.0]] : [[T, 560, 900, 1.0], [N, 600, 860, 1.13]],
    fast: [],
    events: [T, at.name, at.act, at.glow],
    capModes: [[T, N, 'dark']],
    build() {
      fld = E.el(`<div class="abs" style="left:${-OX}px;top:${-OY}px;width:${1080 + 2 * OX}px;height:${1920 + 2 * OY}px;background:radial-gradient(90% 70% at 50% 42%, var(--field2) 0%, var(--field1) 45%, var(--field0) 100%)"></div>`);
      cv = E.el(`<canvas width="${1080 + 2 * OX}" height="${1920 + 2 * OY}" class="abs" style="left:${-OX}px;top:${-OY}px"></canvas>`);
      g = cv.getContext('2d');
      const ml = 'font-size:26px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--onField);white-space:nowrap';
      lbl = E.el(`<div class="abs" style="left:700px;top:600px;${ml}">Strait of Hormuz</div>`);
      lI = E.el(`<div class="abs" style="left:780px;top:420px;${ml};opacity:.85;font-size:26px">Iran</div>`);
      lO = E.el(`<div class="abs" style="left:340px;top:1150px;${ml};opacity:.85;font-size:26px">Oman · UAE</div>`);
      cam.append(fld, cv, lbl, lI, lO);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.45)), out = ctx.next ? E.P(t, N, N + 0.45) : 0;
      E.css(ctx.layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 16}px)` });
      const W = 1080 + 2 * OX, H = 1920 + 2 * OY, on = E.T.onFieldRGB || '255,255,255', lo = E.T.lossRGB || '255,59,48';
      g.clearRect(0, 0, W, H);
      // land: soft fill + shallow-water halo + coastline
      [IRAN, ARAB].forEach(P => {
        poly(P); g.fillStyle = `rgba(${on},.24)`; g.fill();   // land reads as land, not sea
        g.strokeStyle = `rgba(${on},.06)`; g.lineWidth = 64; g.stroke();
        g.strokeStyle = `rgba(${on},.10)`; g.lineWidth = 30; g.stroke();
        g.strokeStyle = `rgba(${on},.7)`; g.lineWidth = 2.5; g.stroke();
      });
      // shipping lane
      g.setLineDash([10, 14]); g.lineDashOffset = -t * 18; g.strokeStyle = `rgba(${on},.38)`; g.lineWidth = 2;
      g.beginPath(); LANE.forEach(([x, y], k) => k ? g.lineTo(x + OX, y + OY) : g.moveTo(x + OX, y + OY)); g.stroke(); g.setLineDash([]);
      // heat over the queue: blooms on choke/glow, cools in open mode
      const hq = pt(HEAD - 5 * GAP);
      const heat = open ? 1 - E.eIO(E.P(t, at.glow - 0.2, at.glow + 0.9)) : E.eOut(E.P(t, at.act, at.glow + 0.8));
      if (heat > 0.01) {
        const rg = g.createRadialGradient(hq[0] + OX, hq[1] + OY, 0, hq[0] + OX, hq[1] + OY, 420);
        rg.addColorStop(0, `rgba(${lo},${0.78 * heat})`); rg.addColorStop(0.45, `rgba(${lo},${0.42 * heat})`); rg.addColorStop(1, `rgba(${lo},0)`);
        g.fillStyle = rg; g.fillRect(0, 0, W, H);
      }
      // barrier across the neck
      const bOn = open ? 1 - E.eIO(E.P(t, at.act - 0.05, at.act + 0.5)) : E.eOut(E.P(t, at.act - 0.1, at.act + 0.35));
      if (bOn > 0.01) {
        const [a, b] = NECK, mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, sp = open ? (1 - bOn) * 40 : 0;
        g.strokeStyle = E.T.loss; g.lineWidth = 14; g.lineCap = 'round'; g.globalAlpha = bOn; g.shadowColor = E.T.loss; g.shadowBlur = 30;
        g.beginPath();
        g.moveTo(a[0] + OX, a[1] + OY - sp); g.lineTo(E.lerp(a[0], mx, open ? 1 : bOn) + OX, E.lerp(a[1], my, open ? 1 : bOn) + OY - sp);
        g.moveTo(b[0] + OX, b[1] + OY + sp); g.lineTo(E.lerp(b[0], mx, open ? 1 : bOn) + OX, E.lerp(b[1], my, open ? 1 : bOn) + OY + sp);
        g.stroke(); g.globalAlpha = 1; g.lineCap = 'butt'; g.shadowBlur = 0;
      }
      // convoy: AIS chevrons with short wakes
      for (let i = 0; i < NS; i++) {
        const s = pos(i, t); if (s < -0.02 || s > 1.02) continue;
        const [x, y, a] = pt(s), wk = pt(s - 0.012);
        g.strokeStyle = `rgba(${on},.28)`; g.lineWidth = 3; g.beginPath(); g.moveTo(wk[0] + OX, wk[1] + OY); g.lineTo(x + OX, y + OY); g.stroke();
        g.save(); g.translate(x + OX, y + OY); g.rotate(a);
        g.fillStyle = `rgba(${on},.96)`; g.beginPath(); g.moveTo(15, 0); g.lineTo(-11, -9); g.lineTo(-6, 0); g.lineTo(-11, 9); g.closePath(); g.fill();
        g.restore();
      }
      // AIS ping at the head of the queue
      const ph = ((t - T) % 1.2) / 1.2, hd = pt(SB - 0.02);
      g.strokeStyle = `rgba(${on},${0.45 * (1 - ph)})`; g.lineWidth = 2; g.beginPath(); g.arc(hd[0] + OX, hd[1] + OY, 14 + ph * 70, 0, Math.PI * 2); g.stroke();
      E.blurIn(lbl, t, at.name - 0.1);
      E.css(lI, { opacity: 0.6 * E.P(t, T + 0.2, T + 0.6) }); E.css(lO, { opacity: 0.6 * E.P(t, T + 0.3, T + 0.7) });
    },
  };
});
