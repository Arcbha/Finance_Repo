// @shot {"props": ["tag", "question", "yes", "no"], "anchors": ["in", "hit", "ask", "yes", "no"], "optionalAnchors": ["logo"]}
// StandsPoll — the CTA as the ground's giant LED screen, close, over the dark stands. The question scans onto the LED
// face line by line on `in`; on `hit` a sodium underline sweeps under it; the two answer buttons drop in on `ask`; on `yes` the YES button lights sodium and the
// left half of the stands flares amber (a wave of phones), on `no` NO lights white-blue and the right half answers.
'use strict';
E.shot('StandsPoll', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.5;
  const SX = 120, SW = 720, SY = 330, SH = 660;              // the screen (world)
  const dots = [];
  for (let i = 0; i < 1500; i++) {                           // the stands below: rows in perspective
    const r = Math.pow(H(i * 2.3), 0.7), y = 1060 + r * 980, x = -100 + H(i * 9.1) * 1280;
    dots.push({ x, y, s: 1.4 + r * 4.2, on: H(i * 4.7) > 0.35, seed: i });
  }
  let g, scr, q, tag, by, bn, ul, lg;
  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 780, 1.0], [N, 478, 760, 1.05]],
    fast: [],
    events: [T, at.hit, at.ask, at.yes, at.no, ...(at.logo ? [at.logo] : [])],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      const btn = (cls, txt, x) => `<div class="${cls} abs" style="left:${x}px;top:${SH - 210}px;width:300px;height:140px;border-radius:26px;display:flex;align-items:center;justify-content:center;font-size:64px;font-weight:650;letter-spacing:.04em;opacity:0">${E.esc(txt)}</div>`;
      scr = E.el(`<div class="abs" style="left:${SX}px;top:${SY}px;width:${SW}px;height:${SH}px;border-radius:18px;background:#06040c;border:8px solid #1b1424;box-shadow:0 0 0 2px rgba(255,179,71,.22),0 40px 120px rgba(0,0,0,.8),0 0 160px rgba(111,140,255,.18);overflow:hidden">
        <div class="abs" style="left:0;top:0;right:0;bottom:0;background:radial-gradient(circle,rgba(255,255,255,.06) 1.5px,rgba(0,0,0,0) 2px) 0 0/8px 8px"></div>
        <div class="tag abs" style="left:44px;top:40px;padding:8px 18px;border-radius:999px;background:rgba(255,179,71,.16);color:${PAL.sodium};font-size:26px;font-weight:650;letter-spacing:.14em;text-transform:uppercase;opacity:0">${E.esc(p.tag)}</div>
        <div class="q abs" style="left:44px;right:44px;top:120px;font-size:62px;font-weight:650;line-height:1.08;letter-spacing:-.025em;color:#fff6e6;text-shadow:0 0 22px rgba(255,200,140,.45)">${E.esc(p.question)}</div>
        <div class="ul abs" style="left:44px;top:${SH - 262}px;width:${SW - 104}px;height:8px;border-radius:4px;background:${PAL.sodium};box-shadow:0 0 24px rgba(255,179,71,.8);transform-origin:0 50%;transform:scaleX(0)"></div>
        <img class="lg abs" src="${E.asset('assets/logo-polymarket.png')}" style="right:44px;top:40px;width:170px;filter:brightness(0) invert(1);opacity:0">
        ${btn('by', p.yes, 30)}${btn('bn', p.no, SW - 346)}
      </div>`);
      cam.append(c, scr);
      q = scr.querySelector('.q'); tag = scr.querySelector('.tag'); by = scr.querySelector('.by'); bn = scr.querySelector('.bn'); ul = scr.querySelector('.ul'); lg = scr.querySelector('.lg');
    },
    render(t) {
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      const sky = g.createLinearGradient(0, -160, 0, 2080);
      sky.addColorStop(0, '#0b0a24'); sky.addColorStop(0.45, '#1c1650'); sky.addColorStop(0.7, '#160f3a'); sky.addColorStop(1, '#07051a');
      g.fillStyle = sky; g.fillRect(-120, -160, 1320, 2240);
      g.globalCompositeOperation = 'lighter';
      const ky = E.P(t, at.yes, at.yes + 0.6), kn = E.P(t, at.no, at.no + 0.6);
      W.bloom(g, 480, 660, 760, PAL.cool, 0.16);                                  // the screen's own spill
      W.bloom(g, -40, 120, 560, PAL.sodium, 0.34); W.bloom(g, 1120, 160, 600, PAL.rim, 0.4);       // floodlight towers off-frame
      W.cone(g, -40, 120, 300, 900, 1900, PAL.sodium, 0.07); W.cone(g, 1120, 160, 160, 760, 1900, PAL.phone, 0.08);
      W.motes(g, -40, 120, 300, 900, 1900, t, 50, 41, 0.45);
      g.globalCompositeOperation = 'source-over';                                    // the screen's steel truss
      g.fillStyle = '#120d22'; g.fillRect(SX + 150, SY + SH, 26, 260); g.fillRect(SX + SW - 176, SY + SH, 26, 260); g.fillRect(SX + 60, SY - 40, SW - 120, 18);
      g.globalCompositeOperation = 'lighter';
      W.bloom(g, 160, 1500, 700, PAL.sodium, 0.32 * E.eOut(ky));
      W.bloom(g, 880, 1500, 700, PAL.phone, 0.3 * E.eOut(kn));
      W.bloom(g, 540, 2050, 900, PAL.rim, 0.34);
      for (const d of dots) {
        const left = d.x < 540, wave = left ? E.P(t, at.yes + (d.x + 100) / 640 * 0.35, at.yes + (d.x + 100) / 640 * 0.35 + 0.6)
          : E.P(t, at.no + (d.x - 540) / 640 * 0.35, at.no + (d.x - 540) / 640 * 0.35 + 0.6);
        const tw = 0.25 + 0.3 * Math.sin(t * (0.9 + H(d.seed) * 1.8) + d.seed) ** 2;
        const a = (d.on ? tw : tw * 0.35) + 0.6 * wave;
        g.fillStyle = W.rgba(wave > 0 ? (left ? PAL.sodiumHi : PAL.phone) : (H(d.seed * 3) > 0.7 ? PAL.sodiumHi : PAL.phone), Math.min(1, a));
        g.fillRect(d.x, d.y + Math.sin(t * 1.2 + d.seed) * 2, d.s, d.s * 1.4);
      }
      g.globalCompositeOperation = 'source-over';
      // the near stand: rows of people in silhouette, rim-lit by their half's answer — the poll reads as a crowd
      for (let r = 0; r < 4; r++) {
        const ry0 = 1470 + r * 120, hr0 = 24 + r * 8, step = 70 + r * 18;
        for (let x0 = -100 + (r % 2) * step / 2; x0 < 1200; x0 += step) {
          const id = r * 131 + Math.round(x0), x = x0 + (H(id * 2.1) - 0.5) * step * 0.6, ry = ry0 + (H(id * 3.7) - 0.5) * 30;
          const hr = hr0 * (0.8 + H(id * 5.3) * 0.4), sway = Math.sin(t * 1.4 + id) * 3, left = x < 540;
          const w = left ? E.eOut(E.P(t, at.yes + (x + 100) / 640 * 0.35, at.yes + (x + 100) / 640 * 0.35 + 0.6)) : E.eOut(E.P(t, at.no + (x - 540) / 640 * 0.35, at.no + (x - 540) / 640 * 0.35 + 0.6));
          g.fillStyle = '#06040d'; g.beginPath(); g.ellipse(x + sway, ry, hr, hr * 1.15, 0, 0, 6.283); g.fill();
          g.fillRect(x + sway - hr * 1.7, ry + hr * 0.85, hr * 3.4, 160);
          g.strokeStyle = W.rgba(left ? PAL.sodiumHi : PAL.phone, 0.15 + 0.65 * w); g.lineWidth = 2.5;
          g.beginPath(); g.ellipse(x + sway, ry, hr, hr * 1.15, 0, 3.5, 5.9); g.stroke();
          if (w > 0.05 && H(id * 1.9) > 0.45) {                    // a raised phone lights with the answer
            const px = x + sway + (H(id) - 0.5) * hr * 2, py = ry - hr * 1.9, pw = 12 + r * 3;
            g.globalCompositeOperation = 'lighter';
            W.bloom(g, px, py, pw * 4, left ? PAL.sodium : PAL.phone, 0.5 * w);
            g.fillStyle = W.rgba(left ? PAL.sodiumHi : PAL.phone, 0.95 * w); g.fillRect(px - pw / 2, py - pw * 0.9, pw, pw * 1.8);
            g.globalCompositeOperation = 'source-over';
          }
        }
      }
      W.xfade(ctx.layer, t, T, N);
      E.blurIn(tag, t, T + 0.05, 0.3, 0);
      if (at.logo) { const k = E.eOut(E.P(t, at.logo - 0.05, at.logo + 0.3)); E.css(lg, { opacity: 0.9 * k, filter: `brightness(0) invert(1) drop-shadow(0 0 ${18 * Math.sin(Math.PI * E.P(t, at.logo, at.logo + 0.6))}px rgba(255,179,71,.9))` }) }
      const sc = E.eOut(E.P(t, T, T + 0.55));                                     // LED scan, top to bottom
      E.css(q, { clipPath: `inset(0 0 ${(1 - sc) * 100}% 0)`, opacity: Math.min(1, sc * 3) });
      E.css(ul, { transform: `scaleX(${E.eOut(E.P(t, at.hit - 0.05, at.hit + 0.45))})` });
      [[by, at.yes, PAL.sodium, '#2a1203', 'rgba(255,179,71,.8)'], [bn, at.no, '#c3cdf5', '#0b0a24', 'rgba(170,190,255,.8)']].forEach(([b, w, bg, fg, glow]) => {
        const k = E.eOut(E.P(t, at.ask, at.ask + 0.35)), lit = E.eOut(E.P(t, w - 0.04, w + 0.45));
        const pulse = lit > 0 ? 1 + 0.06 * Math.sin(Math.PI * E.P(t, w - 0.04, w + 0.25)) : 1;
        E.css(b, { opacity: k, transform: `translateY(${(1 - k) * -40}px) scale(${pulse})`,
          background: lit > 0.5 ? bg : 'rgba(170,150,255,.16)', color: lit > 0.5 ? fg : '#e8e2ff',
          boxShadow: lit > 0 ? `0 0 ${60 * lit}px ${glow}` : 'inset 0 0 0 2px rgba(255,255,255,.18)' });
      });
    },
  };
});
