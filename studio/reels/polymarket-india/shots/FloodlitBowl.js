// @shot {"props": ["phase", "screen"], "optional": ["screenSub", "logo", "lines"], "anchors": ["in", "board", "cut"], "optionalAnchors": ["cuts", "lines"]}
// cuts (lit phase): one anchor per tower bank, killed in that order — far left, far right, near left, near right.
// lit phase: screenSub burns under the struck line once the last bank dies.
// cuts (dark phase): extra waves of phone light across the stands, one per anchor.
// lines (dark phase): screen lines, one anchor each — line 0 alone, then line 1 replaces it and line 2 stacks under line 1.
// FloodlitBowl — signature set piece: a cricket ground at night seen from the upper tier. Four floodlight towers throw
// cones through haze onto the oval; the stands are a constellation of crowd and phone screens; a giant screen hangs
// over the far stand. phase "lit": lights on, the camera pushes in; on `cut` the towers die bank by bank and the screen
// strikes its line through — the phones stay lit. phase "dark": the bowl is dark, only the phones glow (a wave of them
// on `cut`), the screen relights on `board` with its line; the stage pull (moves) makes it a reveal.
'use strict';
E.shot('FloodlitBowl', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4, dark0 = p.phase === 'dark';
  const CX = 540, CY = 1240, RX = 560, RY = 210;           // the oval (ground) in perspective
  // crowd: points on the stand ring between the oval and the outer rim (far stand above, near stand below the frame)
  const crowd = [];
  for (let i = 0; i < 2600; i++) {
    const th = H(i * 3.1) * 6.283, r = 1.08 + Math.pow(H(i * 7.7), 0.8) * 0.95;
    const x = CX + Math.cos(th) * RX * r * 1.12, y = CY + Math.sin(th) * RY * r * (Math.sin(th) > 0 ? 2.6 : 1.55) - (r - 1) * 120;
    if (y < 700 || x < -20 || x > 1100) continue;
    const near = E.clamp((y - 900) / 900, 0, 1);
    crowd.push({ x, y, s: 1.8 + near * 3.8, ph: H(i * 5.3) > (dark0 ? 0.45 : 0.6), seed: i });
  }
  const towers = [   // [base x, bank x, bank y, scale, floor span]
    [40, 70, 300, 1.25, [260, 980]], [1040, 1010, 300, 1.25, [100, 820]],
    [250, 260, 640, 0.7, [380, 900]], [830, 820, 640, 0.7, [180, 700]],
  ];
  const order = [2, 3, 0, 1], cl = at.cuts && at.cuts.length ? at.cuts : null;
  const cutAt = k => cl ? cl[Math.min(cl.length - 1, order.indexOf(k))] : at.cut + k * 0.14;   // banks die one by one on their words
  const lastCut = cl ? Math.max(...cl) : at.cut + 0.42;
  let g, scr, txt, sub, strike, logo, rows = [];
  const LN = dark0 && p.lines && at.lines ? p.lines.map((s_, i) => [s_, at.lines[i]]) : null;
  const sx = 478, sy = 760;                                  // the giant screen (world coords)
  return {
    win: [T - 0.05, N + 0.45],
    keys: LN ? [[T, 478, 1000, 1.45], [LN[1][1], 478, 990, 1.4], [N, 486, 900, 1.0]] : dark0 ? [[T, 470, 1480, 1.75], [T + (N - T) * 0.55, 478, 1180, 1.22], [N, 486, 900, 1.0]] : [[T, 440, 920, 1.0], [N, 500, 820, 1.12]],
    fast: [],
    events: [T, at.board, at.cut, ...(cl || []), ...(dark0 ? [] : [lastCut + 0.3, lastCut + 0.4]), ...(LN ? LN.map(l => l[1]) : [])],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' });
      c.width = 1320; c.height = 2240; g = c.getContext('2d');
      scr = E.el(`<div class="abs" style="left:${sx - 260}px;top:${sy - 150}px;width:520px;height:300px;border-radius:14px;background:#06040c;border:6px solid #1b1424;box-shadow:0 0 0 2px rgba(255,179,71,.18),0 30px 80px rgba(0,0,0,.7);overflow:hidden">
        <div class="abs" style="left:0;top:0;right:0;bottom:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.035) 0 2px,rgba(0,0,0,0) 2px 5px)"></div></div>`);
      logo = E.el(`<img class="abs" src="${E.asset(p.logo || 'assets/logo-polymarket.png')}" style="left:120px;top:58px;width:280px;filter:brightness(0) invert(1)">`);
      txt = E.el(`<div class="abs" style="left:0;width:520px;top:150px;text-align:center;font-size:46px;font-weight:600;letter-spacing:-.01em;color:#fff6e6">${E.esc(p.screen)}</div>`);
      sub = E.el(`<div class="abs" style="left:0;width:520px;top:214px;text-align:center;font-size:26px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:${PAL.sodium}">${E.esc(p.screenSub || '')}</div>`);
      strike = E.el(`<div class="abs" style="left:70px;top:176px;width:380px;height:5px;border-radius:3px;background:${PAL.sodium};transform-origin:0 50%;transform:scaleX(0)"></div>`);
      scr.append(logo, txt, sub, strike);
      if (LN) {
        E.css(logo, { left: '175px', top: '26px', width: '170px' }); E.css(txt, { display: 'none' });
        rows = LN.map(([s_], i) => { const r = E.el(`<div class="abs" style="left:0;width:520px;top:${i === 0 ? 140 : i === 1 ? 110 : 180}px;text-align:center;font-size:${i === 0 ? 40 : 44}px;font-weight:${i === 2 ? 650 : 600};letter-spacing:-.01em;color:${i === 2 ? PAL.sodium : '#fff6e6'};opacity:0">${E.esc(s_)}</div>`); scr.append(r); return r });
      }
      cam.append(c, scr);
    },
    render(t) {
      const ox = 120, oy = 160;                               // canvas offset (world → canvas)
      g.setTransform(1, 0, 0, 1, ox, oy);
      g.globalCompositeOperation = 'source-over';
      // per tower light level 0..1
      const lv = towers.map((_, k) => dark0 ? (k >= 2 ? 0.16 : 0) : 1 - E.P(t, cutAt(k), cutAt(k) + 0.1) * (0.92 + 0.08 * (k % 2)));
      const flick = k => (t > cutAt(k) - 0.18 && t < cutAt(k) ? 0.55 + 0.45 * Math.sin(t * 90 + k) : 1);
      const L = lv.reduce((a, b) => a + b, 0) / 4;
      // sky + far haze
      const sky = g.createLinearGradient(0, -160, 0, 2080);
      sky.addColorStop(0, PAL.night0); sky.addColorStop(0.32, PAL.night1); sky.addColorStop(0.55, L > 0.5 ? '#40308a' : PAL.night2); sky.addColorStop(1, '#120c34');
      g.fillStyle = sky; g.fillRect(-ox, -oy, 1320, 2240);
      // the oval: grass under sodium light, mown bands, the pitch strip
      g.save(); g.beginPath(); g.ellipse(CX, CY, RX, RY, 0, 0, 6.283); g.clip();
      const gr = g.createRadialGradient(CX, CY - 30, 40, CX, CY, RX);
      gr.addColorStop(0, `rgb(${Math.round(E.lerp(30, 86, L))},${Math.round(E.lerp(26, 112, L))},${Math.round(E.lerp(70, 128, L))})`);
      gr.addColorStop(1, `rgb(${Math.round(E.lerp(18, 44, L))},${Math.round(E.lerp(14, 44, L))},${Math.round(E.lerp(50, 96, L))})`);
      g.fillStyle = gr; g.fillRect(CX - RX, CY - RY, RX * 2, RY * 2);
      for (let b = -6; b <= 6; b += 2) { g.fillStyle = `rgba(255,230,170,${0.035 * L})`; g.fillRect(CX + b * 48 - 24, CY - RY, 48, RY * 2) }
      g.restore();
      g.fillStyle = `rgba(240,214,160,${0.25 + 0.6 * L})`;
      g.beginPath(); g.moveTo(CX - 26, CY - 70); g.lineTo(CX + 26, CY - 70); g.lineTo(CX + 34, CY + 70); g.lineTo(CX - 34, CY + 70); g.closePath(); g.fill();
      g.strokeStyle = `rgba(255,240,210,${0.12 + 0.3 * L})`; g.lineWidth = 2; g.beginPath(); g.ellipse(CX, CY, RX * 0.62, RY * 0.62, 0, 0, 6.283); g.stroke();
      // stands: tier lines
      for (let k = 0; k < 9; k++) {
        const r = 1.1 + k * 0.1; g.strokeStyle = `rgba(${Math.round(90 + 60 * L)},${Math.round(60 + 40 * L)},${Math.round(110 + 20 * L)},${0.22 - k * 0.012})`; g.lineWidth = 1.5 + k * 0.4;
        g.beginPath(); g.ellipse(CX, CY - (r - 1) * 120, RX * r * 1.12, RY * r * 1.55, 0, 3.2, 6.22); g.stroke();
      }
      // crowd + phones
      g.globalCompositeOperation = 'lighter';
      const wv0 = [at.cut, ...(cl || [])].filter(w => t >= w - 0.1).pop(), wave = dark0 && wv0 !== undefined ? E.P(t, wv0 - 0.1, wv0 + 1.2) : 0;   // dark: cuts = extra phone waves
      for (const d of crowd) {
        if (d.ph) {
          const tw = 0.4 + 0.6 * Math.sin(t * (2.2 + H(d.seed) * 4.5) + d.seed) ** 2;
          const wv = dark0 ? Math.max(0, 1 - Math.abs((d.x / 1080) - wave * 1.3 + 0.15) * 5) : 0;
          const a = Math.min(1, (dark0 ? 0.9 + 0.4 * wv : 0.55 + 0.45 * (1 - L)) * tw);
          g.fillStyle = W.rgba(H(d.seed * 9) > 0.82 ? PAL.sodiumHi : PAL.phone, a);
          g.fillRect(d.x, d.y, d.s * (dark0 ? 1.5 : 1.2), d.s * (dark0 ? 2 : 1.6));
          if (d.s > 3.2 || (dark0 && H(d.seed * 2) > 0.7)) W.bloom(g, d.x, d.y, d.s * 6, H(d.seed * 9) > 0.5 ? PAL.phone : PAL.sodium, a * (dark0 ? 0.3 : 0.18));
        } else if (L > 0.02) {
          g.fillStyle = `rgba(190,190,255,${0.45 * L * (0.6 + H(d.seed) * 0.4)})`; g.fillRect(d.x, d.y, d.s, d.s);
        }
      }
      g.globalCompositeOperation = 'lighter';
      W.bloom(g, CX, CY - RY - 60, 900, PAL.rim, 0.4 + 0.12 * (1 - L)); W.bloom(g, CX + Math.sin(t * 0.7) * 260, CY + 300, 600, PAL.cool, 0.18);
      W.bloom(g, 478, 760, 560, PAL.sodium, dark0 ? 0.3 + 0.25 * E.eOut(E.P(t, at.board, at.board + 0.5)) : 0.18 * L);
      if (dark0) W.bloom(g, 478, 760, 200, PAL.hot, 0.35);
      // towers: lattice mast, bank of lamps, bloom, cone, motes
      towers.forEach(([bx, x, y, s, [f0, f1]], k) => {
        const l = lv[k] * flick(k);
        g.globalCompositeOperation = 'source-over';
        g.strokeStyle = `rgba(${Math.round(30 + 50 * L)},${Math.round(22 + 30 * L)},${Math.round(44 + 30 * L)},.95)`; g.lineWidth = 7 * s;
        g.beginPath(); g.moveTo(bx - 14 * s, 1500); g.lineTo(x, y + 40 * s); g.moveTo(bx + 14 * s, 1500); g.lineTo(x, y + 40 * s); g.stroke();
        g.lineWidth = 1.5 * s; for (let j = 0; j < 14; j++) { const u = j / 14, yy = y + 40 * s + (1500 - y) * u; g.beginPath(); g.moveTo(E.lerp(x, bx - 14 * s, u), yy); g.lineTo(E.lerp(x, bx + 14 * s, u + 0.07), yy + 40); g.stroke() }
        g.fillStyle = '#120c1c'; g.fillRect(x - 70 * s, y - 34 * s, 140 * s, 74 * s);
        g.globalCompositeOperation = 'lighter';
        for (let r = 0; r < 3; r++) for (let q = 0; q < 6; q++) {
          const lx = x - 58 * s + q * 23 * s, ly = y - 24 * s + r * 22 * s;
          g.fillStyle = l > 0.05 ? W.rgba(PAL.hot, 0.25 + 0.75 * l) : 'rgba(80,50,40,.5)'; g.fillRect(lx, ly, 17 * s, 15 * s);
        }
        if (l > 0.01) {
          W.bloom(g, x, y, 300 * s, PAL.sodium, 0.36 * l); W.bloom(g, x, y, 120 * s, PAL.hot, 0.65 * l);
          W.cone(g, x, y, f0, f1, CY + RY * 0.6, PAL.phone, 0.16 * l);
          W.motes(g, x, y, f0, f1, CY + RY * 0.6, t, 40, 40 + k * 97, 0.6 * l);
        }
      });
      g.globalCompositeOperation = 'source-over';
      // depth: the near stand's dark lip at the foot + vignette
      const lip = g.createLinearGradient(0, 1500, 0, 2080); lip.addColorStop(0, 'rgba(6,3,12,0)'); lip.addColorStop(1, 'rgba(6,3,12,.9)');
      g.fillStyle = lip; g.fillRect(-ox, 1500, 1320, 600);
      // the near stand: rows of heads in silhouette, phones held up — the constellation in the foreground
      for (let r = 0; r < 6; r++) {
        const ry0 = 1560 + r * 115, hr0 = 22 + r * 7, step = 64 + r * 16;
        for (let x0 = -100 + (r % 2) * step / 2; x0 < 1200; x0 += step) {
          const id = r * 97 + Math.round(x0), sway = Math.sin(t * 1.3 + id) * 4;
          const x = x0 + (H(id * 2.3) - 0.5) * step * 0.7, ry = ry0 + (H(id * 4.1) - 0.5) * 34, hr = hr0 * (0.78 + H(id * 6.7) * 0.45);
          g.fillStyle = '#07040f'; g.beginPath(); g.ellipse(x + sway, ry, hr, hr * 1.15, 0, 0, 6.283); g.fill();
          g.fillRect(x + sway - hr * 1.6, ry + hr * 0.8, hr * 3.2, 140);
          const hasP = H(id * 1.7) > (dark0 ? 0.42 : 0.68);
          if (hasP) {
            const px = x + sway + (H(id) - 0.5) * hr * 2.2, py = ry - hr * (1.4 + H(id * 3) * 0.8), pw = 10 + r * 3.2, phh = pw * 1.75;
            const tw = 0.75 + 0.25 * Math.sin(t * (2 + H(id) * 3) + id);
            g.globalCompositeOperation = 'lighter';
            W.bloom(g, px, py, pw * 4.5, H(id * 5) > 0.75 ? PAL.sodium : PAL.phone, (dark0 ? 0.55 : 0.35) * tw);
            g.fillStyle = W.rgba(PAL.phone, (dark0 ? 0.95 : 0.8) * tw); g.fillRect(px - pw / 2, py - phh / 2, pw, phh);
            g.globalCompositeOperation = 'source-over';
          } else {
            g.strokeStyle = W.rgba(dark0 ? PAL.cool : PAL.sodium, dark0 ? 0.25 : 0.4 * L + 0.1); g.lineWidth = 2;
            g.beginPath(); g.ellipse(x + sway, ry, hr, hr * 1.15, 0, 3.6, 5.8); g.stroke();
          }
        }
      }
      const v = g.createRadialGradient(500, 900, 420, 540, 960, 1300); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(4,2,16,.55)');
      g.fillStyle = v; g.fillRect(-ox, -oy, 1320, 2240);
      // the screen: lit → struck through on cut (lit phase); dark → relights on board (dark phase)
      const on = dark0 ? 0.5 + 0.5 * E.eOut(E.P(t, at.board - 0.08, at.board + 0.35)) * (t < at.board + 0.12 ? 0.6 + 0.4 * Math.sin(t * 70) : 1) : 1;
      const off = dark0 ? 0 : E.P(t, lastCut + 0.3, lastCut + 0.58);
      W.xfade(ctx.layer, t, T, N);
      const ent = E.eOut(E.P(t, T - 0.05, T + 0.45));
      E.css(scr, { opacity: ent, filter: `blur(${(1 - ent) * 12}px)` });
      E.css(logo, { opacity: (dark0 ? on : 1 - off * 0.7) });
      E.css(txt, { opacity: dark0 ? on : 1 - off * 0.55, textShadow: `0 0 18px rgba(255,179,71,${0.5 * (dark0 ? on : 1 - off)})` });
      E.css(sub, { opacity: LN ? 0 : dark0 ? E.eOut(E.P(t, at.board + 0.3, at.board + 0.6)) : E.eOut(E.P(t, lastCut + 0.35, lastCut + 0.65)) });
      rows.forEach((r, i) => {                                // the screen's lines: scan on at their word (LED wipe), line 0 gives way to line 1
        const k = E.eOut(E.P(t, LN[i][1] - 0.04, LN[i][1] + 0.3)), gone = i === 0 && LN[1] ? E.P(t, LN[1][1] - 0.12, LN[1][1] + 0.05) : 0;
        E.css(r, { opacity: k * (1 - gone), clipPath: `inset(0 ${(1 - k) * 100}% 0 0)`, textShadow: `0 0 ${18 + 16 * Math.sin(Math.PI * E.P(t, LN[i][1], LN[i][1] + 0.5))}px rgba(255,179,71,.6)` });
      });
      E.css(strike, { transform: `scaleX(${dark0 ? 0 : E.eOut(E.P(t, lastCut + 0.3, lastCut + 0.6))})` });
      E.css(scr, { boxShadow: `0 0 0 2px rgba(255,179,71,${0.18 * (dark0 ? on : 1)}),0 0 ${60 * (dark0 ? on : 1 - off * 0.6)}px rgba(255,179,71,${0.35 * (dark0 ? on : 1 - off * 0.6)}),0 30px 80px rgba(0,0,0,.7)` });
    },
  };
});
