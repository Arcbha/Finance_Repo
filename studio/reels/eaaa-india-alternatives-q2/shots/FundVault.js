// @shot {"props": ["dps", "fpaum", "raiseLabel", "deployLabel", "feeLabel"], "optional": ["kinetic", "aroll", "explain"], "anchors": ["in", "money", "fees", "raises", "big", "investors", "puts", "loans", "offices", "toll", "roads", "and", "charges", "every", "year", "end"]}
// FundVault — S3 INDUSTRY SET PIECE (studio/SECTIONS.md), owned by the setpiece-director. An alternative asset manager's
// machine drawn as an orthographic CUTAWAY of a closed-ended fund: a riveted indigo-steel vault. THE JUMP from S2 (scale +
// medium): on "But" the camera dives into the teetering ₹7 payout coin on the ledger page until its brass fills the frame,
// then pulls back out of it INSIDE the vault — the coin drops through a slot of sage light into a vault already full of money
// ("But the real money is in fees"). The mechanism the voice says, step by step:
//   RAISE  ("raises cash from big investors")  two investor downcomers hold committed money as stationary coin columns
//          above their valves (commitments); the valves open (capital calls) and the coins pour into the vault; the second
//          pipe opens on "big" (institutions / families, ~50/50).
//   DEPLOY ("puts it into loans, offices and toll roads")  three drop pipes, one valve each, opening on their words: a loan
//          file stacks sheets and is sealed, an office tower lights floor by floor, a toll plaza's booms lift and cars run.
//          Every drawdown is a fresh capital call: the investor valves pulse again as each drop opens.
//   FEE    ("and charges them every year")  a ratchet beside the vault clicks once a year (hub Y1, Y2, Y3: "charges" +0.15
//          +0.65), each click yanks the spout's gate and one coin drops out of the investors' pool into EAAA's strongbox;
//          after the hold the flows reverse (the assets pay back up the same pipes) and Y4 clicks.
// Hero readout: the vault's odometer counts the money the fee is charged on (figures:fpaum_cr, fee-paying AUM) as it is
// called in and deployed, accelerates through the fee clicks and stops dead — gold, thump — on "every". Never typed: the digits are the
// figure's value; the ₹7 face is figures:dividend_per_share. Exit: closes on the readout for S4 ("That fee-paying money…").
'use strict';
E.shot('FundVault', ctx => {
  const { props: p, at, cam } = ctx;
  const T = at.in, N = ctx.next ? ctx.next.at.in : at.end + 1;
  // tokens from color.json "setpiece": ground #141B3E → #0A0F26 → #04060F (indigo vault steel) · type #EEF1F8 · accent #FFB627
  // (coins, the fee click, the readout's gold) · pipes and objects in steel #8FA0C4. #10201E is S2's ledger ink, kept only on
  // the ₹7 coin's face so the dive matches the coin it came from. Counter coral is not used here (it belongs to S4's costs bar).
  const C = { g0: '#141B3E', g1: '#0A0F26', g2: '#04060F', type: '#EEF1F8', accent: '#FFB627', steel: '#8FA0C4', ink: '#10201E', sage: '#E6EDE4' };
  const hx = h => h.startsWith('rgb') ? h.match(/[\d.]+/g).slice(0, 3).map(Number) : h.match(/\w\w/g).map(x => parseInt(x, 16));
  const mix = (a, b, k) => { const A = hx(a), B = hx(b); return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * k)).join(',')})` };
  const rgba = (h, a) => `rgba(${hx(h).join(',')},${a})`;
  // curves (studio/easing-library.json): accel-push (the dive), snap-land (landings), impact-pop (strikes, clicks), line-slide
  // (draw-ins), heavy-stop (the readout's last roll, valve turns), edge-arrive (fills), glide-settle (dims), whip-land (booms)
  const accel = E.bez(.32, 0, .67, 0), land = E.bez(.08, .55, .2, 1), pop = E.bez(.34, 1.3, .64, 1), line = E.bez(.25, .8, .25, 1);
  const heavy = E.bez(.65, 0, .3, 1), edge = E.bez(.24, .26, .18, 1), glide = E.bez(.2, 0, 0, 1), whipL = E.bez(.16, 1, .3, 1);
  const P = E.P, lerp = E.lerp;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const bell = (t, a, d) => { const x = (t - a) / d; return x <= 0 || x >= 1 ? 0 : Math.sin(Math.PI * x) ** 2 };
  const AR = 'Archivo, "Space Grotesk", Inter, sans-serif';

  // ---- clock: every mark is a spoken word
  const T0 = T + 0.27;                                              // the match frame: S2's coin fills the screen, mine takes over
  const tMoney = at.money, tFees = at.fees, tRaise = at.raises, tBig = at.big, tInv = at.investors, tPuts = at.puts;
  const tLoan = at.loans, tOff = at.offices, tToll = at.toll, tRoads = at.roads, tAnd = at.and, tCharge = at.charges;
  const tEvery = at.every, tYear = at.year, tEnd = at.end;
  // fix loop 1 (pacer): the fee meter clicks once a "year" on an accelerating, uneven grid INTO the hero — Y1 on "charges",
  // Y2 +0.15, Y3 +0.65 — then the readout lands on "every" (its own hit), one clean hold to ~22.9 while the ratchet keeps
  // creeping toward the next tooth, then the flows reverse (the assets pay back) and Y4 clicks: energy builds, then releases.
  const tRev = tEvery + 0.72;                                       // ≈ 22.9: the flow-home reversal, after the hold
  const CLICKS = [tCharge, tCharge + 0.151, tCharge + 0.651, tRev + 0.4].filter(c => c < N + 0.4);
  const tGate = tPuts + 0.255;                                      // "it": the vault's outlet manifold unlocks (pacer 18.10)

  // ---- figures (never typed)
  const rs = v => '₹' + Math.round(v).toLocaleString('en-IN');
  const DPS = rs(p.dps.value);
  const VAL = p.fpaum.value;                                         // 49164 (₹ crore, fee-paying AUM)
  const DIGITS = Math.round(VAL).toLocaleString('en-IN');            // '49,164'
  const UNIT = (String(p.fpaum.display || '').split(DIGITS)[1] || ' Cr').trim();   // 'Cr' read off the figure's display

  // ---- world (1080 × 1920 at zoom 1; camera centre F = the optical centre, so world = screen at rest)
  const A = [478, 860], F = [478, 860];
  const V = { x0: 110, x1: 770, y0: 400, y1: 880 };                // vault body
  const WN = { x0: 142, x1: 738, y0: 432, y1: 692 };               // cutaway window onto the money inside
  const M = { x0: 142, x1: 738, y0: 712, y1: 856 };                // the meter plate (odometer)
  const SLOT = { x: 435, y: 400 };
  const IN = [260, 610], PW = 46, VIN_Y = 250, IN_TOP = -90;        // investor downcomers, their valves
  const DROP = [{ x: 225, y1: 1004 }, { x: 475, y1: 1000 }, { x: 720, y1: 1040 }], VD_Y = 940, D_TOP = 860;
  // the fee side (fix loop 1): a big ratchet with a year hub (Y1…Y4), a pushrod to the spout's gate, a short chute and the
  // manager's own strongbox, its door stamped EAAA: each yearly click lets one coin out of the investors' pool into EAAA
  const FEE = { x: 838, wy: 470, wr: 48, spout: 668, top: 650, bot: 762 };
  const BOX = { x0: 790, x1: 886, y0: 762, y1: 884, cx: 838, cy: 824, r: 44 };
  const FLOOR = 1226;

  // ---- flows: rates → belt offsets, integrated once (pure functions of t afterwards)
  const callPulse = t => bell(t, tLoan - 0.12, 0.62) + bell(t, tOff - 0.12, 0.62) + bell(t, tToll - 0.12, 0.62);
  const rInL = t => P(t, tRaise, tRaise + 0.14) * (1 - P(t, tInv + 0.25, tInv + 0.6)) + 0.85 * callPulse(t);
  const rInR = t => P(t, tBig, tBig + 0.14) * (1 - P(t, tInv + 0.25, tInv + 0.6)) + 0.85 * callPulse(t);
  const REV = [tRev, tRev + 0.31, tRev + 0.14];                      // the assets start paying back, uneven (loan, office, toll)
  const OPEN = [tLoan, tOff, tToll];
  const rDrop = i => t => 1.0 * P(t, OPEN[i], OPEN[i] + 0.12) * (1 - P(t, REV[i] - 0.2, REV[i])) - 0.72 * P(t, REV[i], REV[i] + 0.25);
  const DT = 1 / 240, T_A = T - 0.1, NS = Math.ceil((N + 0.8 - T_A) / DT) + 2;
  const table = (rate, sp) => { const o = new Float32Array(NS); for (let i = 1; i < NS; i++) o[i] = o[i - 1] + rate(T_A + i * DT) * sp * DT; return o };
  const look = (tb, t) => { const x = Math.max(0, Math.min(NS - 1.001, (t - T_A) / DT)), i = Math.floor(x); return tb[i] + (tb[i + 1] - tb[i]) * (x - i) };
  const BL = table(rInL, 640), BR = table(rInR, 640), BD = [0, 1, 2].map(i => table(rDrop(i), 560));
  // the readout (fee-paying money) as the steps happen: half as the commitments are called in, a tenth with each asset funded,
  // the last fifth accelerating through the fee clicks and stopping dead on "every" (it never sits finished before its word)
  const K = t => t >= tEvery ? 1 : Math.min(1, 0.5 * edge(P(t, tRaise + 0.25, tInv + 0.55))
    + 0.1 * OPEN.reduce((s, o) => s + heavy(P(t, o + 0.05, o + 0.47)), 0) + 0.2 * P(t, tToll + 0.5, tEvery) ** 2.6);
  const peak = tb => { const o = new Float32Array(NS); for (let i = 1; i < NS; i++) o[i] = Math.max(o[i - 1], tb[i]); return o };
  const BDmax = BD.map(peak);
  // pool level: the money in the vault rises as it is raised, dips as it is deployed, refills as the assets pay back
  const LV = t => 612 - 66 * edge(P(t, tRaise + 0.55, tInv + 0.6)) - 12 * (bell(t, tLoan, 0.9) + bell(t, tOff, 0.9) + bell(t, tToll, 0.9))
    - 7 * bell(t, tGate, 0.5) + 22 * edge(P(t, tPuts + 0.2, tToll + 0.9)) - 16 * edge(P(t, tRev + 0.1, tRev + 0.8)) + 1.5 * CLICKS.filter(c => t > c + 0.05).length;
  // asset arrival (first coin in) and fill progress
  const arrive = DROP.map((d, i) => OPEN[i] + (d.y1 - VD_Y) / 560 + 0.03);
  const fill = (i, t) => edge(P(t, arrive[i], arrive[i] + [1.0, 0.95, 0.6][i]));

  // ---- camera: out of the coin, pulling back through the vault (zoom only ever decreases)
  const TAU = 0.42;                                                 // fix loop 1: out of the coin fast, so the meter is whole in frame by ~14.3 s
  const R7 = 40, CW0 = { x: 435, y: 478 };                          // my ₹7 coin (world), just under the slot
  let cm = null;                                                    // {z0, Sp, rot0} fixed at the match frame
  const SMAX = 34;                                                  // how far into S2's coin the dive goes
  const sDive = t => Math.exp(Math.log(SMAX) * accel(P(t, T, T0)));
  const prevPivot = t => {
    const pr = ctx.prev, pose = pr && pr.mod.coinPose && pr.mod.coinPose(t); if (!pose) return null;
    const c = pr.camAt(t), off = 0.5 * pose.r, rot = pose.rot || 0;
    const s = E.toScr(c, pose.x + Math.sin(rot) * off, pose.y - Math.cos(rot) * off);
    return { x: s[0], y: s[1], r: pose.r * c[2], rot };
  };
  function matchCam() {
    if (cm) return cm;
    const pv = prevPivot(T0) || { x: 775, y: 652, r: 41.8, rot: 0.05 };
    return (cm = { z0: pv.r * SMAX / R7, Sp: [pv.x, pv.y], rot0: pv.rot });
  }
  const g7 = () => 2 * (LV(tLand) - 0.35 * R7 - CW0.y) / (tLand - T0 - 0.08) ** 2;
  const tLand = Math.max(T0 + 0.55, tMoney + 0.22);
  const coinPos = t => {
    const m = matchCam(), dt = Math.max(0, t - T0 - 0.08);
    if (t < tLand) return { x: CW0.x + 14 * (1 - Math.exp(-dt * 2)), y: CW0.y + 0.5 * g7() * dt * dt, rot: m.rot0 + 0.9 * (t - T0) };
    const k = glide(P(t, tLand, tLand + 0.7)), xl = CW0.x + 14 * (1 - Math.exp(-(tLand - T0 - 0.08) * 2));
    return { x: xl, y: LV(t) - 0.35 * R7 + (R7 * 1.6) * k, rot: m.rot0 + 0.9 * (tLand - T0) + 0.25 * k, sink: k };
  };
  const zEnd = t => 1.0 - 0.0045 * Math.max(0, t - T0);
  const camAt = t => {
    const m = matchCam();
    if (t < T0) {                                                   // inside the dive: ride S2's zoom so the two coins coincide
      const pv = prevPivot(t), cp = coinPos(T0), off = 0.5 * R7, z = m.z0 * sDive(t) / SMAX;
      const S = pv ? [pv.x, pv.y] : m.Sp, piv = [cp.x + Math.sin(cp.rot) * off, cp.y - Math.cos(cp.rot) * off];
      return [piv[0] - (S[0] - A[0]) / z, piv[1] - (S[1] - A[1]) / z, z];
    }
    const w = Math.exp(-(t - T0) / TAU), ze = zEnd(t);
    const z = ze * Math.pow(m.z0 / ze, w);
    const u = Math.max(0, Math.min(1, (1 / z - 1 / m.z0) / (1 - 1 / m.z0)));
    const cp = coinPos(Math.max(t, T0)), off = 0.5 * R7;
    const piv = [cp.x + Math.sin(cp.rot) * off, cp.y - Math.cos(cp.rot) * off];
    const S = [lerp(m.Sp[0], A[0], u), lerp(m.Sp[1], A[1], u)], Wf = [lerp(piv[0], F[0], u), lerp(piv[1], F[1], u)];
    return [Wf[0] - (S[0] - A[0]) / z, Wf[1] - (S[1] - A[1]) / z, z];
  };
  const toScr = (c, x, y) => [(x - c[0]) * c[2] + A[0], (y - c[1]) * c[2] + A[1]];
  const setCam = (g, c) => g.setTransform(c[2], 0, 0, c[2], A[0] - c[0] * c[2], A[1] - c[1] * c[2]);

  // ---- drawing helpers (world units, under the camera transform)
  const HI = mix(C.accent, '#FFFFFF', 0.55), MID = mix(C.accent, C.ink, 0.22), LO = mix(C.accent, C.ink, 0.5);
  const STEEL_HI = mix(C.g0, C.steel, 0.9), STEEL = mix(C.g0, C.steel, 0.55), STEEL_LO = mix(C.g2, C.steel, 0.22);
  function txt(g, s, x, y, o) {
    g.save(); g.font = o.font; if (o.stretch) g.fontStretch = o.stretch; g.textAlign = o.align || 'center'; g.textBaseline = 'alphabetic';
    let k = 1; const m = g.measureText(s); if (o.w) k = o.w / m.width;
    g.translate(x, y); g.scale(k, k); g.fillStyle = o.fill; g.globalAlpha *= (o.al ?? 1);
    g.fillText(s, 0, (m.actualBoundingBoxAscent - (m.actualBoundingBoxDescent || 0)) / 2); g.restore();
  }
  // the ₹7 payout coin, drawn exactly as S2 strikes it (so the dive is a match): reeded edge, bead ring, ink face, sheen
  function bigCoin(g, x, y, r, t, rot) {
    g.save(); g.translate(x, y); g.rotate(rot);
    g.beginPath(); g.arc(0, 0, r, 0, 6.283); g.save(); g.clip();
    const b = g.createRadialGradient(-r * 0.38, -r * 0.42, r * 0.05, 0, 0, r * 1.05); b.addColorStop(0, HI); b.addColorStop(0.55, C.accent); b.addColorStop(1, MID);
    g.fillStyle = b; g.fillRect(-r * 1.2, -r * 1.2, r * 2.4, r * 2.4);
    g.lineWidth = Math.max(0.4, r * 0.012);
    for (let i = 0; i < 150; i++) { const a = i / 150 * 6.283; g.strokeStyle = i % 2 ? rgba(C.ink, 0.28) : 'rgba(255,255,255,.35)'; g.beginPath(); g.moveTo(Math.cos(a) * r * 0.93, Math.sin(a) * r * 0.93); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); g.stroke() }
    g.strokeStyle = LO; g.lineWidth = Math.max(0.5, r * 0.018); g.beginPath(); g.arc(0, 0, r * 0.9, 0, 6.283); g.stroke();
    g.fillStyle = rgba(C.ink, 0.35);
    for (let i = 0; i < 64; i++) { const a = i / 64 * 6.283; g.beginPath(); g.arc(Math.cos(a) * r * 0.84, Math.sin(a) * r * 0.84, Math.max(0.3, r * 0.011), 0, 6.283); g.fill() }
    txt(g, DPS, 0, r * 0.1, { font: `800 100px ${AR}`, stretch: 'condensed', w: r * (DPS.length > 2 ? 1.25 : 1.05), fill: C.ink });
    const sx = ((t * 0.55) % 1.6 - 0.3) * 2 * r - r;
    const sh = g.createLinearGradient(sx - r * 0.5, -r, sx + r * 0.5, r); sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(0.5, 'rgba(255,255,255,.32)'); sh.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = sh; g.fillRect(-r * 1.2, -r * 1.2, r * 2.4, r * 2.4);
    g.restore();
    g.strokeStyle = LO; g.lineWidth = Math.max(0.5, r * 0.02); g.beginPath(); g.arc(0, 0, r, 0, 6.283); g.stroke();
    g.restore();
  }
  // a small coin in a flow, flipping as it travels (its width is the cosine of its spin)
  function chip(g, x, y, r, spin, al = 1) {
    const w = r * Math.max(0.22, Math.abs(Math.cos(spin)));
    g.globalAlpha = al;
    g.fillStyle = MID; g.beginPath(); g.ellipse(x, y, w, r, 0, 0, 6.283); g.fill();
    g.fillStyle = C.accent; g.beginPath(); g.ellipse(x - w * 0.12, y - r * 0.1, w * 0.82, r * 0.82, 0, 0, 6.283); g.fill();
    g.fillStyle = HI; g.beginPath(); g.ellipse(x - w * 0.3, y - r * 0.38, w * 0.32, r * 0.22, 0, 0, 6.283); g.fill();
    g.globalAlpha = 1;
  }
  // a coin lying in the heap: seen nearly edge-on from the front, a flat ellipse with a lit top face
  function lying(g, x, y, r, tilt, al) {
    g.globalAlpha = al; g.save(); g.translate(x, y); g.rotate(tilt);
    g.fillStyle = LO; g.beginPath(); g.ellipse(0, r * 0.16, r, r * 0.34, 0, 0, 6.283); g.fill();
    g.fillStyle = C.accent; g.beginPath(); g.ellipse(0, 0, r, r * 0.32, 0, 0, 6.283); g.fill();
    g.fillStyle = HI; g.beginPath(); g.ellipse(-r * 0.25, -r * 0.08, r * 0.45, r * 0.11, 0, 0, 6.283); g.fill();
    g.restore(); g.globalAlpha = 1;
  }
  // a cut-away steel pipe, vertical: cylindrical shading on the walls, a dark open channel the coins travel in
  function pipeV(g, x, y0, y1, w) {
    const gr = g.createLinearGradient(x - w / 2, 0, x + w / 2, 0);
    gr.addColorStop(0, STEEL_LO); gr.addColorStop(0.22, STEEL_HI); gr.addColorStop(0.5, STEEL); gr.addColorStop(1, STEEL_LO);
    g.fillStyle = gr; g.fillRect(x - w / 2, y0, w, y1 - y0);
    const ch = g.createLinearGradient(x - w * 0.3, 0, x + w * 0.3, 0); ch.addColorStop(0, C.g2); ch.addColorStop(0.5, mix(C.g2, C.g0, 0.6)); ch.addColorStop(1, C.g2);
    g.fillStyle = ch; g.fillRect(x - w * 0.3, y0, w * 0.6, y1 - y0);
  }
  function glassV(g, x, y0, y1, w) {
    g.fillStyle = 'rgba(238,241,248,.07)'; g.fillRect(x - w * 0.3, y0, w * 0.6, y1 - y0);
    g.fillStyle = 'rgba(238,241,248,.16)'; g.fillRect(x - w * 0.2, y0, 2.5, y1 - y0);
  }
  function flange(g, x, y, w) {
    const gr = g.createLinearGradient(x - w / 2 - 6, 0, x + w / 2 + 6, 0); gr.addColorStop(0, STEEL_LO); gr.addColorStop(0.25, STEEL_HI); gr.addColorStop(1, STEEL_LO);
    g.fillStyle = gr; g.fillRect(x - w / 2 - 6, y - 7, w + 12, 14);
  }
  // a valve handwheel; `open` 0..1 turns it 1½ times and lights its indicator
  function valve(g, x, y, open, t) {
    const a = open * 9.42;
    g.save(); g.translate(x, y);
    g.fillStyle = STEEL_LO; g.fillRect(-30, -9, 60, 18);
    g.rotate(a); g.strokeStyle = STEEL_HI; g.lineWidth = 6; g.beginPath(); g.arc(0, 0, 21, 0, 6.283); g.stroke();
    g.lineWidth = 4; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(i * 1.571) * 21, Math.sin(i * 1.571) * 21); g.stroke() }
    g.rotate(-a);
    const on = Math.min(1, open * 1.5);
    g.fillStyle = on > 0.05 ? mix(C.g1, C.accent, on) : STEEL_LO; g.beginPath(); g.arc(0, 0, 7, 0, 6.283); g.fill();
    if (on > 0.05) { const gl = g.createRadialGradient(0, 0, 0, 0, 0, 34); gl.addColorStop(0, rgba(C.accent, 0.35 * on)); gl.addColorStop(1, rgba(C.accent, 0)); g.fillStyle = gl; g.beginPath(); g.arc(0, 0, 34, 0, 6.283); g.fill() }
    g.restore();
  }
  // coins on a belt along a vertical path y = ya + s; offset b, visible up to `front`
  function belt(g, x, ya, len, b, front, gap, r, seed, al = 1) {
    const s0 = ((b % gap) + gap) % gap, base = Math.floor(b / gap);
    for (let k = -1, s = s0 - gap; s <= len; k++, s += gap) {
      if (s < 0 || s > front) continue;
      const id = k - base + seed;
      chip(g, x + (hash(id) - 0.5) * 6, ya + s, r, id * 1.7 + s / 15, al);
    }
  }

  // ---- textures drawn once
  let BRUSH = null, BACK = null, ready = false;
  function textures() {
    BRUSH = document.createElement('canvas'); BRUSH.width = 700; BRUSH.height = 520; let g = BRUSH.getContext('2d');
    for (let i = 0; i < 1400; i++) { g.fillStyle = `rgba(238,241,248,${0.015 + 0.035 * hash(i + 5)})`; g.fillRect(hash(i) * 700, hash(i + 77) * 520, 20 + 140 * hash(i + 9), 1) }
    for (let i = 0; i < 600; i++) { g.fillStyle = `rgba(4,6,15,${0.05 + 0.08 * hash(i + 15)})`; g.fillRect(hash(i + 33) * 700, hash(i + 41) * 520, 10 + 90 * hash(i + 3), 1) }
    // the vault hall behind: other funds' vaults (earlier series) receding into the dark, pre-blurred for depth
    BACK = document.createElement('canvas'); BACK.width = 1600; BACK.height = 1500; g = BACK.getContext('2d');
    g.filter = 'blur(7px)';
    for (let row = 0; row < 2; row++) for (let i = 0; i < 6; i++) {
      const w = row ? 230 : 300, h = row ? 260 : 340, x = 40 + i * (w + 40) + row * 120, y = row ? 220 : 520;
      g.fillStyle = mix(C.g1, C.steel, row ? 0.07 : 0.11); g.fillRect(x, y, w, h);
      g.fillStyle = rgba(C.accent, row ? 0.05 : 0.08); g.fillRect(x + w * 0.1, y + h * 0.42, w * 0.8, h * 0.14);
      g.strokeStyle = mix(C.g1, C.steel, 0.2); g.lineWidth = 3; g.strokeRect(x + 8, y + 8, w - 16, h - 16);
    }
    g.filter = 'none';
  }
  let DIG = null;                                                   // odometer geometry, measured once the face is loaded
  function measure(g) {
    g.save(); g.font = `condensed 800 150px ${AR}`; g.fontStretch = 'condensed';
    const wd = g.measureText('0').width, wr = g.measureText('₹').width, wc = g.measureText(',').width, wu = g.measureText(UNIT).width;
    g.restore();
    const chars = [...DIGITS];
    const tot0 = wr + 18 + chars.reduce((s, ch) => s + (ch === ',' ? wc + 4 : wd + 14), 0) + 22 + wu;
    const k = Math.min(1, (M.x1 - M.x0 - 44) / tot0), cell = (wd + 14) * k;   // fit the whole readout inside the plate
    let x = (M.x0 + M.x1) / 2 - tot0 * k / 2;
    const items = [{ kind: 'sym', x, w: wr * k }]; x += (wr + 18) * k;
    let place = chars.filter(ch => ch !== ',').length - 1;
    for (const ch of chars) { if (ch === ',') { items.push({ kind: 'comma', x, w: wc * k }); x += (wc + 4) * k } else { items.push({ kind: 'wheel', x, w: cell, place: place-- }); x += cell } }
    x += 22 * k; items.push({ kind: 'unit', x, w: wu * k });
    DIG = { items, cell, fs: Math.round(150 * k) };
  }
  function init(g) {
    if (!document.fonts || !document.fonts.check(`800 150px ${AR}`)) return false;
    textures(); measure(g);
    return (ready = true);
  }

  let root, cvBG, cvV, cvFee, cvLoan, cvOff, cvToll, cvCoin, L = {};
  const can = (asset) => E.el(`<canvas class="abs" ${asset ? `data-asset="${asset}"` : ''} width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
  const label = (s, fs = 46, ls = 0.1) => E.el(`<div class="abs" style="left:0;top:0;font-family:Inter,sans-serif;font-weight:600;font-size:${fs}px;line-height:1;letter-spacing:${ls}em;color:${C.type};white-space:nowrap;opacity:0;transform-origin:50% 50%">${E.esc(s)}</div>`);

  // ---- the odometer: brass bezel, recessed window, digit wheels rolling with real carry; lands gold
  function odometer(g, t) {
    const lit = P(t, tRaise, tRaise + 0.3), v = VAL * K(t), landK = P(t, tEvery, tEvery + 0.25), glow = Math.exp(-Math.max(0, t - tEvery) / 0.5) * (t >= tEvery ? 1 : 0);
    const vel = VAL * (K(t + 0.01) - K(t - 0.01)) / 0.02;
    // plate
    // the landing is an impact: the plate thumps (≈ +5 %) about its centre as the wheels stop dead
    const thump = 1 + 0.05 * bell(t, tEvery - 0.02, 0.26), pcx = (M.x0 + M.x1) / 2, pcy = (M.y0 + M.y1) / 2;
    g.save(); g.translate(pcx, pcy); g.scale(thump, thump); g.translate(-pcx, -pcy);
    const pg = g.createLinearGradient(0, M.y0 - 8, 0, M.y1 + 8); pg.addColorStop(0, mix(C.accent, C.ink, 0.35)); pg.addColorStop(0.15, mix(C.accent, '#FFFFFF', 0.2)); pg.addColorStop(0.5, MID); pg.addColorStop(1, LO);
    g.fillStyle = pg; g.beginPath(); g.roundRect(M.x0 - 8, M.y0 - 8, M.x1 - M.x0 + 16, M.y1 - M.y0 + 16, 14); g.fill();
    g.fillStyle = C.g2; g.beginPath(); g.roundRect(M.x0 + 6, M.y0 + 6, M.x1 - M.x0 - 12, M.y1 - M.y0 - 12, 8); g.fill();
    const cy = (M.y0 + M.y1) / 2, wh = M.y1 - M.y0 - 26;
    const dcol = landK > 0 ? mix(C.type, C.accent, landK) : (lit > 0 ? mix(C.steel, C.type, lit) : mix(C.g1, C.steel, 0.5));
    g.save(); g.font = `condensed 800 ${DIG.fs}px ${AR}`; g.fontStretch = 'condensed'; g.textBaseline = 'middle'; g.textAlign = 'center';
    const capOff = 0.04 * DIG.fs;
    for (const it of DIG.items) {
      const cx = it.x + it.w / 2;
      if (it.kind === 'sym' || it.kind === 'comma' || it.kind === 'unit') {
        // the comma only once a thousands digit exists (no "₹0,0…" before the money is there)
        const ca = it.kind === 'comma' ? P(v, 990, 1000) : 1;
        g.fillStyle = dcol; g.globalAlpha = (0.1 + 0.9 * Math.max(lit, landK)) * ca;
        g.fillText(it.kind === 'sym' ? '₹' : it.kind === 'comma' ? ',' : UNIT, cx, cy + capOff + (it.kind === 'comma' ? 0.12 * DIG.fs : 0)); g.globalAlpha = 1;
        continue;
      }
      // the wheel: a drum seen through its slot
      const x0 = it.x + 3, w = it.w - 6, y0 = cy - wh / 2;
      g.save(); g.beginPath(); g.rect(x0, y0, w, wh); g.clip();
      const dr = g.createLinearGradient(0, y0, 0, y0 + wh); dr.addColorStop(0, C.g2); dr.addColorStop(0.5, mix(C.g1, C.steel, 0.12)); dr.addColorStop(1, C.g2);
      g.fillStyle = dr; g.fillRect(x0, y0, w, wh);
      const q = v / 10 ** it.place, d = Math.floor(q) % 10;
      let pos = d;
      if (it.place === 0) pos = q % 10; else { const low = v % 10 ** it.place, c0 = 10 ** it.place - 1; if (low > c0) pos = d + (low - c0) }
      // the stop: the low wheels overshoot a quarter-digit and settle (mechanical, ~0.15 s)
      if (t >= tEvery && it.place <= 2) { const dt = t - tEvery; pos += 0.16 * Math.exp(-dt / 0.035) * Math.sin(dt * 60) }
      const speed = Math.abs(vel) / 10 ** it.place;                // digits per second on this wheel
      const blur = Math.min(1, Math.max(0, (speed - 9) / 25));
      const step = wh * 0.86;
      g.fillStyle = dcol;
      if (blur > 0) g.filter = `blur(${(blur * 7).toFixed(1)}px)`;
      for (let k = -1; k <= 1; k++) {
        const dd = ((Math.floor(pos) + k) % 10 + 10) % 10, yy = cy + (k - (pos - Math.floor(pos))) * step;
        if (dd === 0 && v < 10 ** (it.place + 1) - 1) continue;      // a leading zero: the cell stays a blank drum
        g.globalAlpha = (1 - 0.65 * blur) * (0.1 + 0.9 * Math.max(lit, landK));
        g.fillText(String(dd), x0 + w / 2, yy + capOff);
      }
      g.filter = 'none'; g.globalAlpha = 1;
      const sh = g.createLinearGradient(0, y0, 0, y0 + wh); sh.addColorStop(0, 'rgba(4,6,15,.85)'); sh.addColorStop(0.28, 'rgba(4,6,15,0)'); sh.addColorStop(0.72, 'rgba(4,6,15,0)'); sh.addColorStop(1, 'rgba(4,6,15,.85)');
      g.fillStyle = sh; g.fillRect(x0, y0, w, wh);
      g.restore();
      g.strokeStyle = rgba(C.steel, 0.25); g.lineWidth = 2; g.strokeRect(x0, y0, w, wh);
    }
    g.restore();
    g.restore();                                                    // the thump
    // landing: a gold bloom across the window and a sheen sweep, then a slow breathing glow (the hold stays alive)
    if (t >= tEvery) {
      g.save(); g.globalCompositeOperation = 'lighter';
      const br = 0.32 * glow + 0.1 + 0.04 * Math.sin((t - tEvery) * 5.2);
      const bl = g.createRadialGradient((M.x0 + M.x1) / 2, cy, 20, (M.x0 + M.x1) / 2, cy, 380); bl.addColorStop(0, rgba(C.accent, br)); bl.addColorStop(1, rgba(C.accent, 0));
      g.fillStyle = bl; g.fillRect(M.x0 - 120, M.y0 - 120, M.x1 - M.x0 + 240, M.y1 - M.y0 + 240);
      const sx = lerp(M.x0 - 120, M.x1 + 120, line(P(t, tEvery, tEvery + 0.55)));
      const sw = g.createLinearGradient(sx - 90, 0, sx + 90, 0); sw.addColorStop(0, 'rgba(255,255,255,0)'); sw.addColorStop(0.5, `rgba(255,236,190,${0.35 * (1 - P(t, tEvery + 0.4, tEvery + 0.6))})`); sw.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = sw; g.fillRect(M.x0, M.y0, M.x1 - M.x0, M.y1 - M.y0);
      g.restore();
    }
  }

  function drawGround(g, t, c) {
    g.setTransform(1, 0, 0, 1, 0, 0);
    const bg = g.createRadialGradient(478, 640, 60, 478, 860, 1250); bg.addColorStop(0, C.g0); bg.addColorStop(0.5, C.g1); bg.addColorStop(1, C.g2);
    g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
    // the hall of vaults behind (parallax ≈ 0.4)
    const zb = 1 + (c[2] - 1) * 0.35, cb = [F[0] + (c[0] - F[0]) * 0.5, F[1] + (c[1] - F[1]) * 0.5];
    g.setTransform(zb, 0, 0, zb, A[0] - cb[0] * zb, A[1] - cb[1] * zb);
    g.globalAlpha = 0.9; g.drawImage(BACK, -260, 40 + Math.sin(t * 0.3) * 4); g.globalAlpha = 1;
    // floor: a faint polished plane with the assets' light pooled in it
    setCam(g, c);
    const fl = g.createLinearGradient(0, FLOOR, 0, FLOOR + 260); fl.addColorStop(0, mix(C.g0, C.steel, 0.16)); fl.addColorStop(0.04, C.g1); fl.addColorStop(1, C.g2);
    g.fillStyle = fl; g.fillRect(-400, FLOOR, 1900, 900);
    // drifting motes in the hall (ambient life)
    g.fillStyle = 'rgba(238,241,248,.18)';
    for (let i = 0; i < 46; i++) { const x = hash(i) * 1100 - 10, y = ((hash(i + 9) * 1500 + t * (8 + 14 * hash(i + 3))) % 1500) + 120, r = 1 + 2 * hash(i + 21); g.globalAlpha = 0.2 + 0.5 * hash(i + 4); g.beginPath(); g.arc(x + 8 * Math.sin(t * 0.7 + i), y, r, 0, 6.283); g.fill() }
    g.globalAlpha = 1;
  }

  function drawVault(g, t, c) {
    setCam(g, c);
    const lv = LV(t), lamp = [0, 0.09, 0.24].map(d => P(t, tFees + d, tFees + d + 0.06));
    const lampOn = (lamp[0] + lamp[1] + lamp[2]) / 3;
    // contact shadow of the vault on the hall
    const cs = g.createRadialGradient(440, V.y1 + 6, 30, 440, V.y1 + 6, 420); cs.addColorStop(0, 'rgba(4,6,15,.75)'); cs.addColorStop(1, 'rgba(4,6,15,0)');
    g.fillStyle = cs; g.fillRect(V.x0 - 140, V.y1 - 60, V.x1 - V.x0 + 280, 160);
    // investor downcomers (behind the vault roof): committed money waits above the valves
    for (let i = 0; i < 2; i++) pipeV(g, IN[i], IN_TOP - 200, V.y0 + 10, PW);
    // the three drop pipes to the assets
    for (let i = 0; i < 3; i++) pipeV(g, DROP[i].x, V.y1 - 10, DROP[i].y1, PW - 6);
    // vault body: key light from the top-left, brushed steel, bevel, rivets
    const bd = g.createLinearGradient(V.x0, V.y0, V.x1, V.y1); bd.addColorStop(0, mix(C.g0, C.steel, 0.42)); bd.addColorStop(0.45, mix(C.g0, C.steel, 0.24)); bd.addColorStop(1, mix(C.g2, C.steel, 0.12));
    g.fillStyle = bd; g.beginPath(); g.roundRect(V.x0, V.y0, V.x1 - V.x0, V.y1 - V.y0, 22); g.fill();
    g.save(); g.beginPath(); g.roundRect(V.x0, V.y0, V.x1 - V.x0, V.y1 - V.y0, 22); g.clip(); g.globalAlpha = 0.8; g.drawImage(BRUSH, V.x0 - 20, V.y0 - 20); g.globalAlpha = 1; g.restore();
    g.lineWidth = 3; g.strokeStyle = rgba(C.type, 0.28); g.beginPath(); g.moveTo(V.x0 + 4, V.y1 - 30); g.lineTo(V.x0 + 4, V.y0 + 22); g.arcTo(V.x0 + 4, V.y0 + 4, V.x0 + 26, V.y0 + 4, 20); g.lineTo(V.x1 - 30, V.y0 + 4); g.stroke();
    g.strokeStyle = 'rgba(4,6,15,.7)'; g.beginPath(); g.moveTo(V.x1 - 3, V.y0 + 30); g.lineTo(V.x1 - 3, V.y1 - 22); g.arcTo(V.x1 - 3, V.y1 - 3, V.x1 - 26, V.y1 - 3, 20); g.lineTo(V.x0 + 30, V.y1 - 3); g.stroke();
    for (let x = V.x0 + 22; x <= V.x1 - 22; x += 44) for (const y of [V.y0 + 14, V.y1 - 12]) { g.fillStyle = 'rgba(4,6,15,.55)'; g.beginPath(); g.arc(x + 1, y + 1.5, 4.5, 0, 6.283); g.fill(); g.fillStyle = mix(C.g0, C.steel, 0.7); g.beginPath(); g.arc(x, y, 4, 0, 6.283); g.fill() }
    // the cut-away window: back wall, the pool of money, the light inside
    g.save(); g.beginPath(); g.roundRect(WN.x0, WN.y0, WN.x1 - WN.x0, WN.y1 - WN.y0, 10); g.clip();
    const bw = g.createLinearGradient(0, WN.y0, 0, WN.y1); bw.addColorStop(0, C.g2); bw.addColorStop(1, mix(C.g1, C.steel, 0.1));
    g.fillStyle = bw; g.fillRect(WN.x0, WN.y0, WN.x1 - WN.x0, WN.y1 - WN.y0);
    g.strokeStyle = rgba(C.steel, 0.08); g.lineWidth = 2;
    for (let x = WN.x0 + 75; x < WN.x1; x += 150) { g.beginPath(); g.moveTo(x, WN.y0); g.lineTo(x, WN.y1); g.stroke() }
    // the sage light falling through the slot the coin came in by (the ledger world above), fading once the lamps take over
    const shaft = (1 - P(t, tFees + 0.1, tFees + 0.7)) * P(t, T0 - 0.1, T0 + 0.2);
    if (shaft > 0) {
      g.save(); g.globalCompositeOperation = 'lighter';
      const sg = g.createLinearGradient(0, WN.y0, 0, lv); sg.addColorStop(0, rgba(C.sage, 0.22 * shaft)); sg.addColorStop(1, rgba(C.sage, 0.02 * shaft));
      g.fillStyle = sg; g.beginPath(); g.moveTo(SLOT.x - 34, WN.y0); g.lineTo(SLOT.x + 34, WN.y0); g.lineTo(SLOT.x + 120, lv); g.lineTo(SLOT.x - 105, lv); g.closePath(); g.fill();
      g.fillStyle = rgba(C.sage, 0.5 * shaft);
      for (let i = 0; i < 26; i++) { const yy = WN.y0 + ((hash(i + 2) * 240 + t * 22 * (0.5 + hash(i))) % (lv - WN.y0)), sp = (yy - WN.y0) / (lv - WN.y0); const xx = SLOT.x - 30 - 60 * sp + hash(i + 7) * (60 + 160 * sp); g.beginPath(); g.arc(xx, yy, 1.2 + 1.5 * hash(i + 5), 0, 6.283); g.fill() }
      g.restore();
    }
    // lamps on the vault's ceiling: three caged bulbs switch on at "fees" (uneven), throwing cones onto the money
    g.save(); g.globalCompositeOperation = 'lighter';
    [250, 435, 620].forEach((x, i) => {
      if (lamp[i] <= 0) return;
      const fl = 0.92 + 0.08 * Math.sin(t * 13 + i * 2.1);
      const cg = g.createLinearGradient(0, WN.y0, 0, lv); cg.addColorStop(0, rgba(C.accent, 0.2 * lamp[i] * fl)); cg.addColorStop(1, rgba(C.accent, 0.03 * lamp[i]));
      g.fillStyle = cg; g.beginPath(); g.moveTo(x - 14, WN.y0 + 14); g.lineTo(x + 14, WN.y0 + 14); g.lineTo(x + 95, lv); g.lineTo(x - 95, lv); g.closePath(); g.fill();
    });
    g.restore();
    // the pool: a heap of coins whose surface bobs; deeper rows dimmer; it glows (the money lights the vault)
    const pool = g.createLinearGradient(0, lv, 0, WN.y1); pool.addColorStop(0, C.accent); pool.addColorStop(0.18, MID); pool.addColorStop(1, LO);
    g.fillStyle = pool; g.beginPath(); g.moveTo(WN.x0, WN.y1);
    for (let x = WN.x0; x <= WN.x1; x += 12) g.lineTo(x, lv + 5 * Math.sin(x * 0.045 + t * 1.6) + 3 * Math.sin(x * 0.11 - t * 2.3));
    g.lineTo(WN.x1, WN.y1); g.closePath(); g.fill();
    for (let row = 0; row < 7; row++) for (let i = 0; i < 22; i++) {
      const x = WN.x0 + 10 + i * 27.5 + (row % 2) * 13 + (hash(i + row * 31) - 0.5) * 8;
      const y = lv + 6 + row * 22 + 5 * Math.sin(x * 0.045 + t * 1.6) * (row ? 0.3 : 1);
      if (y > WN.y1 + 8) continue;
      lying(g, x, y, 13 - row * 0.5, (hash(i * 7 + row) - 0.5) * 0.5 + (row ? 0 : 0.06 * Math.sin(t * 2 + i)), row ? 0.62 - row * 0.07 : 1);
    }
    g.globalAlpha = 1;
    g.save(); g.globalCompositeOperation = 'lighter';
    const pl = g.createRadialGradient(440, lv, 10, 440, lv, 420); pl.addColorStop(0, rgba(C.accent, 0.16 + 0.14 * lampOn)); pl.addColorStop(1, rgba(C.accent, 0));
    g.fillStyle = pl; g.fillRect(WN.x0, WN.y0, WN.x1 - WN.x0, WN.y1 - WN.y0);
    g.restore();
    // coins falling in from the investor pipes (the end of their belts, inside the vault)
    for (let i = 0; i < 2; i++) {
      const b = look(i ? BR : BL, t), bm = b, len = lv - IN_TOP;
      belt(g, IN[i], IN_TOP, len, b, (VIN_Y - IN_TOP) + bm, 30, 11, i * 97);
    }
    // the coin landing splash ring
    if (t >= tLand && t < tLand + 0.6) { const q = P(t, tLand, tLand + 0.6); g.strokeStyle = `rgba(255,236,190,${0.8 * (1 - q)})`; g.lineWidth = 3; g.beginPath(); g.ellipse(CW0.x + 14, lv, 30 + 120 * q, 6 + 22 * q, 0, 0, 6.283); g.stroke() }
    // the ceiling lamps' cages
    [250, 435, 620].forEach((x, i) => { g.fillStyle = lamp[i] > 0 ? mix(C.g1, HI, lamp[i]) : STEEL_LO; g.beginPath(); g.arc(x, WN.y0 + 6, 11, 0, 3.1416); g.fill(); g.strokeStyle = STEEL; g.lineWidth = 2; g.beginPath(); g.arc(x, WN.y0 + 6, 15, 0, 3.1416); g.stroke() });
    // glass of the cutaway: one cool reflection band drifting
    const rx = WN.x0 + ((t * 40) % 900) - 150;
    const rg = g.createLinearGradient(rx, WN.y0, rx + 160, WN.y1); rg.addColorStop(0, 'rgba(238,241,248,0)'); rg.addColorStop(0.5, 'rgba(238,241,248,.05)'); rg.addColorStop(1, 'rgba(238,241,248,0)');
    g.fillStyle = rg; g.fillRect(WN.x0, WN.y0, WN.x1 - WN.x0, WN.y1 - WN.y0);
    g.restore();
    g.strokeStyle = 'rgba(4,6,15,.9)'; g.lineWidth = 5; g.beginPath(); g.roundRect(WN.x0, WN.y0, WN.x1 - WN.x0, WN.y1 - WN.y0, 10); g.stroke();
    g.strokeStyle = rgba(C.type, 0.18); g.lineWidth = 2; g.beginPath(); g.roundRect(WN.x0 - 4, WN.y0 - 4, WN.x1 - WN.x0 + 8, WN.y1 - WN.y0 + 8, 12); g.stroke();
    // the slot in the roof (lit sage while the shaft lasts)
    g.fillStyle = C.g2; g.beginPath(); g.roundRect(SLOT.x - 40, SLOT.y - 6, 80, 12, 5); g.fill();
    if (shaft > 0) { g.fillStyle = rgba(C.sage, 0.85 * shaft); g.beginPath(); g.roundRect(SLOT.x - 36, SLOT.y - 3, 72, 6, 3); g.fill() }
    // the meter plate (hero readout)
    odometer(g, t);
    // pipe coins + valves (drawn over the pipe bodies; the pipes are cut away so the money shows)
    for (let i = 0; i < 2; i++) {
      const b = look(i ? BR : BL, t);
      g.save(); g.beginPath(); g.rect(IN[i] - PW, IN_TOP - 200, PW * 2, V.y0 + 10 - IN_TOP + 200); g.clip();
      belt(g, IN[i], IN_TOP, V.y0 - IN_TOP + 10, b, (VIN_Y - IN_TOP) + b, 30, 11, i * 97);
      g.restore();
      glassV(g, IN[i], IN_TOP - 200, V.y0, PW);
      flange(g, IN[i], V.y0 - 8, PW);
      const op = i ? heavy(P(t, tBig - 0.05, tBig + 0.4)) : heavy(P(t, tRaise - 0.05, tRaise + 0.4));
      valve(g, IN[i], VIN_Y, op * (1 - 0.6 * P(t, tInv + 0.4, tInv + 0.9)) + 0.15 * callPulse(t), t);
    }
    for (let i = 0; i < 3; i++) {
      const d = DROP[i], b = look(BD[i], t), front = (VD_Y - D_TOP) + look(BDmax[i], t);
      g.save(); g.beginPath(); g.rect(d.x - PW, V.y1, PW * 2, d.y1 - V.y1); g.clip();
      belt(g, d.x, D_TOP, d.y1 - D_TOP, b, front, 26, 10, 300 + i * 41);
      g.restore();
      glassV(g, d.x, V.y1, d.y1, PW - 6);
      flange(g, d.x, V.y1 + 6, PW - 6);
      valve(g, d.x, VD_Y, heavy(P(t, OPEN[i] - 0.06, OPEN[i] + 0.36)), t);
    }
    // the outlet manifold cap under the vault (the base all three drops leave from)
    const mg = g.createLinearGradient(0, V.y1 - 4, 0, V.y1 + 16); mg.addColorStop(0, STEEL_HI); mg.addColorStop(1, STEEL_LO);
    g.fillStyle = mg; g.fillRect(DROP[0].x - 40, V.y1 - 4, DROP[2].x - DROP[0].x + 80, 16);
    // "it" (pacer 18.10): the manifold unlocks — a gold seam runs along it from the middle out, then glows on while deployed
    const sm = line(P(t, tGate, tGate + 0.22)), sg = 0.35 + 0.65 * Math.exp(-Math.max(0, t - tGate) / 0.35);
    if (sm > 0) { const mx = (DROP[0].x + DROP[2].x) / 2, hw = (DROP[2].x - DROP[0].x + 70) / 2 * sm; g.fillStyle = rgba(C.accent, 0.9 * sg); g.fillRect(mx - hw, V.y1 + 3, hw * 2, 3);
      g.save(); g.globalCompositeOperation = 'lighter'; const mgl = g.createLinearGradient(0, V.y1 - 20, 0, V.y1 + 30); mgl.addColorStop(0, rgba(C.accent, 0)); mgl.addColorStop(0.5, rgba(C.accent, 0.25 * sg)); mgl.addColorStop(1, rgba(C.accent, 0)); g.fillStyle = mgl; g.fillRect(mx - hw, V.y1 - 20, hw * 2, 50); g.restore() }
  }

  // the ratchet's phase in teeth: between clicks it creeps (the year passing, the pawl riding up the tooth), on each click
  // it snaps the rest of the tooth; armed on "and", it never stops after the first click (the meter keeps ticking)
  const PREV = CLICKS.map((k, i) => i ? CLICKS[i - 1] : tAnd);
  const phase = t => {
    let f = 0;
    CLICKS.forEach((k, i) => { f += 0.22 * P(t, PREV[i] + 0.1, k) + 0.78 * pop(P(t, k, k + 0.1)) });
    const last = CLICKS[CLICKS.length - 1];
    return f + 0.22 * P(t, last + 0.1, last + 1.1);
  };
  const COIN_G = 4200, COIN_POP = 0.1;
  const coinIn = CLICKS.map(k => k + COIN_POP + Math.sqrt(2 * (FEE.bot - FEE.spout) / COIN_G));   // when each coin drops into EAAA
  function drawFee(g, t, c) {
    setCam(g, c);
    const on = P(t, tFees + 0.3, tFees + 0.5), arm = P(t, tAnd - 0.05, tAnd + 0.15);
    const done = CLICKS.filter(k => t >= k).length, ph = phase(t), creep = ph - Math.floor(ph + 1e-6);
    const last = CLICKS.filter(k => t >= k).pop() ?? -9, hit = t >= last ? Math.exp(-(t - last) / 0.1) : 0;
    const gate = CLICKS.reduce((s, k) => s + bell(t, k - 0.01, 0.2), 0);
    // pushrod: from the ratchet down to the spout's gate; each click yanks it up and the gate with it
    const rx = FEE.x - 26, gl = 24 * Math.min(1, gate), gTop = FEE.spout - 18 - gl;
    g.fillStyle = STEEL; g.fillRect(rx - 4, FEE.wy, 8, gTop - FEE.wy);
    g.fillStyle = STEEL_HI; g.fillRect(rx - 4, FEE.wy, 2, gTop - FEE.wy);
    // the spout from the pool through the vault's flank into the chute, its gate lifting on each click
    g.fillStyle = STEEL_LO; g.fillRect(V.x1 - 4, FEE.spout - 16, FEE.x - 20 - V.x1 + 6, 32);
    g.fillStyle = C.g2; g.fillRect(V.x1 - 4, FEE.spout - 9, FEE.x - 20 - V.x1 + 6, 18);
    g.fillStyle = mix(STEEL, C.accent, 0.5 * Math.min(1, gate)); g.fillRect(rx - 6, gTop, 12, 36);
    // the glass chute
    const tg = g.createLinearGradient(FEE.x - 20, 0, FEE.x + 20, 0); tg.addColorStop(0, 'rgba(143,160,196,.24)'); tg.addColorStop(0.3, 'rgba(238,241,248,.12)'); tg.addColorStop(1, 'rgba(143,160,196,.2)');
    g.fillStyle = C.g2; g.fillRect(FEE.x - 20, FEE.top, 40, FEE.bot - FEE.top);
    // the year's coin: out of the pool along the spout, then down the chute into EAAA's box
    CLICKS.forEach((k, i) => {
      if (t < k || t > coinIn[i] + 0.02) return;
      if (t < k + COIN_POP) { const q = line(P(t, k, k + COIN_POP)); chip(g, lerp(V.x1 - 24, FEE.x, q), FEE.spout, 13, 1.2 + q * 3); return }
      const dt = t - k - COIN_POP, y = Math.min(FEE.bot - 4, FEE.spout + 0.5 * COIN_G * dt * dt);
      chip(g, FEE.x, y, 13, 2.2 + dt * 20);
    });
    g.fillStyle = tg; g.fillRect(FEE.x - 20, FEE.top, 40, FEE.bot - FEE.top);
    g.strokeStyle = rgba(C.steel, 0.55); g.lineWidth = 2; g.strokeRect(FEE.x - 20, FEE.top, 40, FEE.bot - FEE.top);
    // EAAA's strongbox: the manager's own vault, door stamped EAAA; every coin that drops in brightens the stamp
    const got = coinIn.filter(x => t >= x).length, lastIn = coinIn.filter(x => t >= x).pop() ?? -9;
    const flash = t >= lastIn ? Math.exp(-(t - lastIn) / 0.16) : 0, jolt = 3 * flash;
    g.save(); g.translate(0, jolt);
    const cs = g.createRadialGradient(BOX.cx, BOX.y1 + 4, 10, BOX.cx, BOX.y1 + 4, 120); cs.addColorStop(0, 'rgba(4,6,15,.7)'); cs.addColorStop(1, 'rgba(4,6,15,0)');
    g.fillStyle = cs; g.fillRect(BOX.x0 - 60, BOX.y1 - 30, BOX.x1 - BOX.x0 + 120, 80);
    const bb = g.createLinearGradient(BOX.x0, BOX.y0, BOX.x1, BOX.y1); bb.addColorStop(0, mix(C.g0, C.steel, 0.5)); bb.addColorStop(0.5, mix(C.g0, C.steel, 0.28)); bb.addColorStop(1, mix(C.g2, C.steel, 0.14));
    g.fillStyle = bb; g.beginPath(); g.roundRect(BOX.x0, BOX.y0, BOX.x1 - BOX.x0, BOX.y1 - BOX.y0, 12); g.fill();
    g.strokeStyle = rgba(C.type, 0.25); g.lineWidth = 2; g.beginPath(); g.moveTo(BOX.x0 + 3, BOX.y1 - 14); g.lineTo(BOX.x0 + 3, BOX.y0 + 12); g.arcTo(BOX.x0 + 3, BOX.y0 + 3, BOX.x0 + 14, BOX.y0 + 3, 10); g.lineTo(BOX.x1 - 14, BOX.y0 + 3); g.stroke();
    for (const [x, y] of [[BOX.x0 + 10, BOX.y0 + 10], [BOX.x1 - 10, BOX.y0 + 10], [BOX.x0 + 10, BOX.y1 - 10], [BOX.x1 - 10, BOX.y1 - 10]]) { g.fillStyle = mix(C.g0, C.steel, 0.75); g.beginPath(); g.arc(x, y, 3.5, 0, 6.283); g.fill() }
    // the slot the coins drop through (lit as each lands)
    g.fillStyle = C.g2; g.fillRect(BOX.cx - 22, BOX.y0 - 2, 44, 7);
    if (flash > 0.01) { g.fillStyle = rgba(C.accent, 0.9 * flash); g.fillRect(BOX.cx - 20, BOX.y0 - 1, 40, 4) }
    // the round door: bevelled ring, hinge on the left
    g.fillStyle = STEEL_LO; g.fillRect(BOX.x0 + 1, BOX.cy - 22, 8, 12); g.fillRect(BOX.x0 + 1, BOX.cy + 10, 8, 12);
    const dg = g.createRadialGradient(BOX.cx - 14, BOX.cy - 16, 4, BOX.cx, BOX.cy, BOX.r); dg.addColorStop(0, mix(C.g0, C.steel, 0.62)); dg.addColorStop(1, mix(C.g1, C.steel, 0.22));
    g.fillStyle = dg; g.beginPath(); g.arc(BOX.cx, BOX.cy, BOX.r, 0, 6.283); g.fill();
    g.strokeStyle = 'rgba(4,6,15,.65)'; g.lineWidth = 3; g.beginPath(); g.arc(BOX.cx, BOX.cy, BOX.r, 0, 6.283); g.stroke();
    g.strokeStyle = rgba(C.type, 0.2); g.lineWidth = 1.5; g.beginPath(); g.arc(BOX.cx, BOX.cy, BOX.r - 5, 0, 6.283); g.stroke();
    const gold = Math.min(1, 0.3 * on + 0.7 * Math.min(1, got / 3)), stamp = mix(mix(C.steel, C.type, 0.45), C.accent, Math.min(1, gold + 0.35 * flash));
    if (flash > 0.02) { g.save(); g.globalCompositeOperation = 'lighter'; const fg = g.createRadialGradient(BOX.cx, BOX.cy, 4, BOX.cx, BOX.cy, 90); fg.addColorStop(0, rgba(C.accent, 0.4 * flash)); fg.addColorStop(1, rgba(C.accent, 0)); g.fillStyle = fg; g.fillRect(BOX.cx - 90, BOX.cy - 90, 180, 180); g.restore() }
    txt(g, 'EAAA', BOX.cx + 1, BOX.cy + 2, { font: `800 44px ${AR}`, stretch: 'condensed', w: 76, fill: 'rgba(4,6,15,.6)' });
    txt(g, 'EAAA', BOX.cx, BOX.cy, { font: `800 44px ${AR}`, stretch: 'condensed', w: 76, fill: stamp });
    g.restore();
    // the ratchet: twelve teeth, one per year; the pawl rides up a tooth as the year passes and drops on the click
    const ang = -ph * 6.283 / 12 + 0.015 * Math.sin(t * 3) * (1 - arm);
    g.save(); g.translate(FEE.x, FEE.wy);
    const hl = g.createRadialGradient(0, 0, 0, 0, 0, 96); hl.addColorStop(0, rgba(C.accent, 0.14 * on + 0.16 * arm + 0.3 * hit)); hl.addColorStop(1, rgba(C.accent, 0));
    g.fillStyle = hl; g.beginPath(); g.arc(0, 0, 96, 0, 6.283); g.fill();
    g.rotate(ang);
    const wg = g.createLinearGradient(-FEE.wr, -FEE.wr, FEE.wr, FEE.wr); wg.addColorStop(0, STEEL_HI); wg.addColorStop(1, STEEL_LO);
    g.fillStyle = wg; g.beginPath();
    for (let i = 0; i < 12; i++) { const a0 = i / 12 * 6.283, a1 = (i + 0.7) / 12 * 6.283; g.lineTo(Math.cos(a0) * FEE.wr * 0.8, Math.sin(a0) * FEE.wr * 0.8); g.lineTo(Math.cos(a1) * FEE.wr, Math.sin(a1) * FEE.wr) }
    g.closePath(); g.fill();
    g.rotate(-ang);
    // the year hub: Y1 → Y2 → Y3 → Y4, rolled in from below on each click (blank until the first year is charged)
    g.fillStyle = C.g2; g.beginPath(); g.arc(0, 0, 31, 0, 6.283); g.fill();
    g.strokeStyle = mix(C.g1, C.accent, 0.3 + 0.7 * Math.max(arm * 0.4, hit)); g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 31, 0, 6.283); g.stroke();
    g.save(); g.beginPath(); g.arc(0, 0, 29, 0, 6.283); g.clip();
    const roll = done ? land(P(t, last, last + 0.12)) : 0;
    for (const [n, yy] of [[done - 1, -42 * roll], [done, 42 * (1 - roll)]]) {
      if (n < 1) continue;
      txt(g, 'Y' + n, 0, yy, { font: `800 42px ${AR}`, stretch: 'condensed', fill: mix(C.type, C.accent, 0.55 + 0.45 * hit) });
    }
    g.restore();
    // the pawl: pivot up and right, its tip on the wheel's top; lift = the creep, snapping down on each click
    const lift = 11 * creep * arm + 4 * hit * Math.sin((t - last) * 50) * (t >= last ? 1 : 0);
    g.strokeStyle = STEEL_HI; g.lineWidth = 7; g.lineCap = 'round';
    g.beginPath(); g.moveTo(30, -FEE.wr - 22); g.lineTo(4, -FEE.wr + 6 - lift); g.stroke();
    g.fillStyle = STEEL_LO; g.beginPath(); g.arc(30, -FEE.wr - 22, 6, 0, 6.283); g.fill();
    g.restore();
  }

  function drawLoan(g, t, c) {
    setCam(g, c);
    const k = fill(0, t), seal = pop(P(t, tOff - 0.1, tOff + 0.04)), shown = P(t, arrive[0] - 0.05, arrive[0] + 0.2);
    const cx = DROP[0].x, cy = 1118, n = 1 + Math.min(3, Math.floor(k * 3.999));
    // a soft pool of light under the file
    g.save(); g.globalCompositeOperation = 'lighter';
    const pl = g.createRadialGradient(cx, FLOOR, 4, cx, FLOOR, 170); pl.addColorStop(0, rgba(C.accent, 0.12 * k)); pl.addColorStop(1, rgba(C.accent, 0)); g.fillStyle = pl; g.fillRect(cx - 180, FLOOR - 40, 360, 120);
    g.restore();
    for (let i = 0; i < n; i++) {
      const ti = arrive[0] + i * 0.25, d = land(P(t, ti, ti + 0.2)), y = cy - i * 6 - 22 * (1 - d);
      g.save(); g.globalAlpha = shown * (i ? d : 1); g.translate(cx + i * 3, y); g.rotate((-5 + i * 2.4) * Math.PI / 180);
      g.fillStyle = 'rgba(4,6,15,.55)'; g.beginPath(); g.roundRect(-84, -94, 176, 200, 8); g.fill();
      const pg = g.createLinearGradient(-88, -100, 88, 100); pg.addColorStop(0, mix(C.steel, '#FFFFFF', 0.62)); pg.addColorStop(1, mix(C.steel, C.g0, 0.12));
      g.fillStyle = pg; g.beginPath(); g.roundRect(-88, -100, 176, 200, 8); g.fill();
      if (i === n - 1) {
        g.fillStyle = rgba(C.g0, 0.75); g.fillRect(-66, -76, 92, 12);
        for (let r = 0; r < 6; r++) { g.fillStyle = rgba(C.g0, 0.28); g.fillRect(-66, -46 + r * 20, 132 - 30 * hash(r + 3), 7) }
        if (seal > 0) {
          const s = lerp(1.5, 1, seal);
          g.save(); g.translate(46, 64); g.scale(s, s);
          const sg = g.createRadialGradient(-6, -6, 2, 0, 0, 28); sg.addColorStop(0, HI); sg.addColorStop(0.6, C.accent); sg.addColorStop(1, LO);
          g.fillStyle = sg; g.beginPath(); for (let j = 0; j < 14; j++) { const a = j / 14 * 6.283, rr = j % 2 ? 24 : 28; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) } g.closePath(); g.fill();
          txt(g, '₹', 0, 1, { font: `800 30px ${AR}`, fill: C.ink });
          g.restore();
        }
      }
      g.restore();
    }
  }

  function drawOffice(g, t, c) {
    setCam(g, c);
    const kd = line(P(t, arrive[1] - 0.05, arrive[1] + 0.35)), kl = fill(1, t);
    const x0 = 410, x1 = 540, top = 1000, body = 1030;
    g.save(); g.beginPath(); g.rect(x0 - 40, top - 10, x1 - x0 + 80, (FLOOR + 4 - top + 10) * kd); g.clip();
    g.save(); g.globalCompositeOperation = 'lighter';
    const pl = g.createRadialGradient((x0 + x1) / 2, FLOOR, 4, (x0 + x1) / 2, FLOOR, 190); pl.addColorStop(0, rgba(C.accent, 0.16 * kl)); pl.addColorStop(1, rgba(C.accent, 0)); g.fillStyle = pl; g.fillRect(x0 - 160, FLOOR - 60, 450, 140);
    g.restore();
    // crown and glass body (key light from the left)
    g.fillStyle = STEEL; g.beginPath(); g.moveTo(x0 + 18, body); g.lineTo(x0 + 34, top); g.lineTo(x1 - 34, top); g.lineTo(x1 - 18, body); g.closePath(); g.fill();
    const gb = g.createLinearGradient(x0, 0, x1, 0); gb.addColorStop(0, mix(C.g0, C.steel, 0.42)); gb.addColorStop(0.5, mix(C.g0, C.steel, 0.2)); gb.addColorStop(1, mix(C.g2, C.steel, 0.12));
    g.fillStyle = gb; g.fillRect(x0, body, x1 - x0, FLOOR - body);
    const rows = 10, cols = 4, ww = 22, wh = 13, gx = (x1 - x0 - cols * ww) / (cols + 1), gy = (FLOOR - body - 14 - rows * wh) / rows;
    for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) {
      const fromBottom = rows - 1 - r, thr = fromBottom / rows, dark = hash(r * 7 + q * 13 + 2) < 0.06;
      const li = dark ? 0 : P(kl, thr * 0.9, thr * 0.9 + 0.12);
      const x = x0 + gx + q * (ww + gx), y = body + 10 + r * (wh + gy);
      g.fillStyle = li > 0 ? mix(C.g1, mix(C.accent, '#FFFFFF', 0.25), li * (0.85 + 0.15 * Math.sin(t * 2 + r + q))) : mix(C.g2, C.steel, 0.1);
      g.fillRect(x, y, ww, wh);
    }
    g.fillStyle = 'rgba(4,6,15,.35)'; for (let q = 1; q <= cols; q++) g.fillRect(x0 + q * (ww + gx) - gx / 2 - 1, body, 2, FLOOR - body);
    // a reflection sweeping down the glass (it keeps the tower alive while it holds)
    const ry = body + ((t * 70) % 420) - 120, rg = g.createLinearGradient(0, ry, 0, ry + 120); rg.addColorStop(0, 'rgba(238,241,248,0)'); rg.addColorStop(0.5, 'rgba(238,241,248,.09)'); rg.addColorStop(1, 'rgba(238,241,248,0)');
    g.fillStyle = rg; g.fillRect(x0, body, x1 - x0, FLOOR - body);
    g.save(); g.globalCompositeOperation = 'lighter'; const gw = g.createRadialGradient((x0 + x1) / 2, (body + FLOOR) / 2, 10, (x0 + x1) / 2, (body + FLOOR) / 2, 170); gw.addColorStop(0, rgba(C.accent, 0.14 * kl)); gw.addColorStop(1, rgba(C.accent, 0)); g.fillStyle = gw; g.fillRect(x0 - 100, body - 60, x1 - x0 + 200, FLOOR - body + 100); g.restore();
    g.restore();
  }

  function drawToll(g, t, c) {
    setCam(g, c);
    const kd = line(P(t, arrive[2] - 0.04, arrive[2] + 0.3)), kl = fill(2, t), boom = whipL(P(t, tRoads, tRoads + 0.32));
    g.save(); g.beginPath(); g.rect(588, 990, 300, 242); g.clip();
    // road: three lanes running toward us, dashes, the asset's light on the tarmac
    const rd = g.createLinearGradient(0, 1150, 0, 1232); rd.addColorStop(0, mix(C.g1, C.steel, 0.1)); rd.addColorStop(1, C.g2);
    g.fillStyle = rd; g.globalAlpha = kd; g.fillRect(596, 1150, 290, 82); g.globalAlpha = 1;
    const cols = [606, 700, 794, 880];
    // columns drop down from the canopy as it is drawn in (downward), booths on the islands
    for (let i = 0; i < 4; i++) {
      const kc = land(P(t, arrive[2] + 0.08 + i * 0.05, arrive[2] + 0.3 + i * 0.05));
      g.fillStyle = STEEL; g.fillRect(cols[i] - 5, 1066, 10, 102 * kc);
      if (kc > 0.9) { g.fillStyle = mix(C.g0, C.steel, 0.35); g.fillRect(cols[i] - 13, 1118, 26, 48); g.fillStyle = kl > 0.3 ? mix(C.g1, C.accent, 0.7) : STEEL_LO; g.fillRect(cols[i] - 8, 1126, 16, 10) }
    }
    // cars: one waits at each boom; on "roads" the booms lift and the lanes run
    const lanes = [653, 747, 837], per = [0.74, 0.61, 0.83], shown = P(t, arrive[2] + 0.2, arrive[2] + 0.45);
    for (let l = 0; l < 3; l++) {
      const t1 = tRoads + 0.12 + l * 0.17;
      for (let n = 0; n < 12; n++) {
        const ts = t1 + n * per[l]; let q;
        if (n === 0) q = t < ts ? 0 : edge(P(t, ts, ts + 1.0));
        else { if (t < ts) continue; q = P(t, ts, ts + 1.0) }
        if (q >= 1) continue;
        const s = lerp(0.5, 1.3, q), y = lerp(1108, 1250, q * q * 0.6 + q * 0.4), x = lanes[l];
        g.globalAlpha = shown * (n ? Math.min(1, q * 5) : 1);
        g.fillStyle = mix(C.g1, C.steel, 0.3); g.beginPath(); g.roundRect(x - 24 * s, y - 14 * s, 48 * s, 28 * s, 7 * s); g.fill();
        g.fillStyle = mix(C.g2, C.steel, 0.15); g.fillRect(x - 17 * s, y - 11 * s, 34 * s, 9 * s);
        g.save(); g.globalCompositeOperation = 'lighter';
        for (const sx of [-15, 15]) { const hg = g.createRadialGradient(x + sx * s, y + 5 * s, 0, x + sx * s, y + 5 * s, 20 * s); hg.addColorStop(0, `rgba(255,236,190,${0.9})`); hg.addColorStop(0.25, rgba(C.accent, 0.35)); hg.addColorStop(1, rgba(C.accent, 0)); g.fillStyle = hg; g.beginPath(); g.arc(x + sx * s, y + 5 * s, 20 * s, 0, 6.283); g.fill() }
        g.restore();
      }
    }
    g.globalAlpha = 1;
    // boom barriers: striped steel with a gold tip, pivoting up on "roads"
    for (let i = 0; i < 3; i++) {
      if (kd < 0.6) break;
      g.save(); g.translate(cols[i] + 12, 1132); g.rotate(-1.3 * boom);
      for (let j = 0; j < 6; j++) { g.fillStyle = j % 2 ? STEEL_HI : mix(C.g1, C.steel, 0.25); g.fillRect(j * 12, -3.5, 12, 7) }
      g.fillStyle = C.accent; g.beginPath(); g.arc(72, 0, 4.5, 0, 6.283); g.fill();
      g.restore();
    }
    // canopy: drawn outward from where the drop pipe meets it; its underside strip lights gold when funded
    const half = 150 * kd, cx = DROP[2].x - 10;
    const cg = g.createLinearGradient(0, 1040, 0, 1068); cg.addColorStop(0, STEEL_HI); cg.addColorStop(1, STEEL_LO);
    g.fillStyle = cg; g.fillRect(Math.max(596, cx - half), 1040, Math.min(884, cx + half) - Math.max(596, cx - half), 28);
    if (kl > 0) {
      g.fillStyle = rgba(C.accent, 0.85 * kl); g.fillRect(Math.max(596, cx - half), 1066, Math.min(884, cx + half) - Math.max(596, cx - half), 4);
      g.save(); g.globalCompositeOperation = 'lighter'; const ug = g.createLinearGradient(0, 1068, 0, 1170); ug.addColorStop(0, rgba(C.accent, 0.2 * kl)); ug.addColorStop(1, rgba(C.accent, 0)); g.fillStyle = ug; g.fillRect(596, 1068, 288, 102); g.restore();
    }
    g.restore();
  }

  return {
    z: 8,
    win: [T0 - 0.06, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.45, 478, 860, 1.0]],        // the scene camera stays put; the vault is filmed by its own camera (camAt)
    fast: [[T, T0 + 0.32]],
    events: [T, T + 0.14, T0, T0 + 0.35, tLand, tLand + 0.3, tFees, tFees + 0.09, tFees + 0.24, tRaise, tRaise + 0.42, tBig, tBig + 0.38, tInv, tInv + 0.55,
      tPuts, tGate, tLoan, tOff, tToll, tRoads, tRoads + 0.45, tAnd, ...CLICKS.slice(0, 3), tEvery, tRev, ...CLICKS.slice(3), N],
    capModes: [[T0 - 0.05, N + 0.3, 'dark']],
    build() {
      root = E.el('<div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden"></div>');
      cvBG = can(''); cvV = can('fund-vault'); cvLoan = can('loan-file'); cvOff = can('office-tower'); cvToll = can('toll-plaza');
      cvFee = can('fee-meter'); cvCoin = can('payout-coin');
      L.raise = label(p.raiseLabel); L.deploy = label(p.deployLabel, 44, 0.06); L.fee = label(p.feeLabel, 58, 0.08);   // fix loop 1: FEE at cap ≈ 40 px
      root.append(cvBG, cvV, cvLoan, cvOff, cvToll, cvFee, cvCoin, L.raise, L.deploy, L.fee);
      cam.append(root);
      if (document.fonts && document.fonts.load) document.fonts.load(`800 150px ${AR}`);
    },
    always(t) {
      // the dive: S2's whole layer scales into its ₹7 coin (about a point on the coin's face above the numeral);
      // outside the dive it is left exactly as S2 drew it
      const HL = ctx.prev && ctx.prev.layer;
      if (!HL) return;
      if (t >= T && t < T0 + 0.2) {
        const pv = prevPivot(t); if (!pv) return;
        E.css(HL, { transformOrigin: `${pv.x.toFixed(1)}px ${pv.y.toFixed(1)}px`, transform: `scale(${sDive(t).toFixed(4)})` });
      } else if (HL.style.transform) { HL.style.transform = ''; HL.style.transformOrigin = '' }
    },
    render(t) {
      const g0 = cvV.getContext('2d');
      if (!ready && !init(g0)) return;
      const c = camAt(t);
      const show = (el, on) => { el.style.display = on ? 'block' : 'none'; return on };
      const fin = P(t, T0 - 0.05, T0 + 0.03), out = E.eOut(P(t, N - 0.02, N + 0.42));
      E.css(root, { opacity: String(fin * (1 - out)), filter: out > 0 ? `blur(${(out * 14).toFixed(1)}px)` : 'none' });
      for (const cv of [cvBG, cvV, cvLoan, cvOff, cvToll, cvFee, cvCoin]) { const g = cv.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920) }
      drawGround(cvBG.getContext('2d'), t, c);
      drawVault(g0, t, c);
      if (show(cvFee, t >= tFees)) drawFee(cvFee.getContext('2d'), t, c);
      if (show(cvLoan, t >= arrive[0] - 0.05)) drawLoan(cvLoan.getContext('2d'), t, c);
      if (show(cvOff, t >= arrive[1] - 0.05)) drawOffice(cvOff.getContext('2d'), t, c);
      if (show(cvToll, t >= arrive[2] - 0.04)) drawToll(cvToll.getContext('2d'), t, c);
      // the ₹7 coin: falls through the vault, lands on the money and sinks into it (clipped at the pool's surface)
      const cp = coinPos(Math.max(t, T0));
      if (show(cvCoin, !cp.sink || cp.sink < 1)) {
        const g = cvCoin.getContext('2d'); setCam(g, c);
        g.save(); g.beginPath(); g.rect(WN.x0 - 400, WN.y0 - 600, WN.x1 - WN.x0 + 800, LV(t) - WN.y0 + 600 + 4); g.clip();
        bigCoin(g, cp.x, cp.y, R7, t, cp.rot);
        g.restore();
      }
      // labels: stencils on the machine, each written on its step; the step before dims (≤ 3 labels + the readout)
      const place = (el, wx, wy, k, dim) => {
        const s = toScr(c, wx, wy), e = line(k);
        E.css(el, { left: s[0].toFixed(1) + 'px', top: s[1].toFixed(1) + 'px', opacity: String(e * dim), transform: `translate(-50%,-50%) scale(${c[2].toFixed(4)})`, clipPath: `inset(-10px ${((1 - e) * 104).toFixed(1)}% -10px -10px)`, filter: e < 1 ? `blur(${((1 - e) * 3).toFixed(1)}px)` : 'none' });
      };
      // RAISE dims when DEPLOY is written; both clear when FEE is (≤ 5 words with EAAA, the year hub and the readout)
      place(L.raise, SLOT.x, 312, P(t, tRaise, tRaise + 0.26), (1 - 0.45 * glide(P(t, tPuts, tPuts + 0.4))) * (1 - glide(P(t, tAnd, tAnd + 0.3))));
      place(L.deploy, (DROP[0].x + DROP[1].x) / 2, 972, P(t, tPuts, tPuts + 0.26), 1 - glide(P(t, tCharge - 0.1, tCharge + 0.3)));
      place(L.fee, FEE.x - 8, 362, P(t, tCharge, tCharge + 0.2), 1);
    },
    // exit pose for S4: the readout (world px = screen px at rest; zoom ≈ 0.95 by the cut)
    readoutPose(t) { const c = camAt(t), a = toScr(c, M.x0, M.y0), b = toScr(c, M.x1, M.y1); return { x0: a[0], y0: a[1], x1: b[0], y1: b[1], landed: t >= tEvery } },
  };
});
