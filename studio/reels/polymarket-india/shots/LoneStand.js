// @shot {"props": ["slip", "line1", "line2"], "anchors": ["in", "money", "own"]}
// LoneStand — the hook's match cut and reveal: tight on the same phone, held up by one hand, its green bet slip (`slip`)
// the only light. A burn lands over it in two parts (`line1` on `money`, `line2` on `own`); on `own` the camera pulls
// back hard and the stand opens out — row after row of empty seats down to a dark ground. One phone, nobody else.
'use strict';
E.shot('LoneStand', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 2.5;
  const PX = 478, PY = 880, PW = 150, PH = 290;              // the phone (world)
  let g, phone, slip, l1, l2;
  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 830, 1.7], [at.own, 478, 830, 1.64], [at.own + 0.7, 478, 860, 1.05], [N + 0.45, 478, 860, 1.04]],
    fast: [],
    events: [T, at.money, at.own, at.own + 0.45],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      phone = E.el(`<div class="abs" style="left:${PX - PW / 2}px;top:${PY - PH / 2}px;width:${PW}px;height:${PH}px;border-radius:24px;background:#0b0810;box-shadow:inset 0 0 0 2px rgba(255,190,110,.35),0 0 90px rgba(31,191,106,.35),0 0 200px rgba(207,226,255,.18);transform:rotate(-4deg)">
        <div class="abs" style="left:7px;top:7px;right:7px;bottom:7px;border-radius:18px;overflow:hidden;background:radial-gradient(120% 70% at 50% 0%,#1d1630,#0c0916 70%)">
          <img class="abs" src="${E.asset('assets/logo-polymarket.png')}" style="left:14px;top:22px;width:86px;filter:brightness(0) invert(1);opacity:.9">
          <div class="abs" style="left:14px;right:14px;top:62px;height:44px;border-radius:8px;background:rgba(170,150,255,.14)"></div>
          <div class="abs" style="left:14px;right:14px;top:114px;height:30px;border-radius:8px;background:rgba(170,150,255,.1)"></div>
          <div class="slip abs" style="left:10px;right:10px;top:168px;height:66px;border-radius:14px;background:#1fbf6a;box-shadow:0 0 30px rgba(31,191,106,.7);display:flex;align-items:center;justify-content:center;text-align:center;font-size:22px;font-weight:650;line-height:1.05;color:#03210f">${E.esc(p.slip)}</div>
        </div></div>`);
      l1 = E.el(`<div class="abs" style="left:178px;width:600px;top:560px;text-align:center;font-size:46px;font-weight:600;letter-spacing:-.01em;color:#fff6e6;text-shadow:0 0 22px rgba(255,179,71,.65);opacity:0">${E.esc(p.line1)}</div>`);
      l2 = E.el(`<div class="abs" style="left:178px;width:600px;top:618px;text-align:center;font-size:46px;font-weight:650;letter-spacing:-.01em;color:${PAL.sodium};text-shadow:0 0 26px rgba(255,179,71,.8);opacity:0">${E.esc(p.line2)}</div>`);
      cam.append(c, phone, l1, l2);
      slip = phone.querySelector('.slip');
    },
    render(t) {
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      const sky = g.createLinearGradient(0, -160, 0, 2080);
      sky.addColorStop(0, '#05040f'); sky.addColorStop(0.28, '#0d0a24'); sky.addColorStop(0.4, '#151036'); sky.addColorStop(1, '#07051a');
      g.fillStyle = sky; g.fillRect(-120, -160, 1320, 2240);
      // the ground far below: a dark oval, lights off, one dead floodlight mast each side
      g.fillStyle = '#100c26'; g.beginPath(); g.ellipse(540, 470, 700, 120, 0, 0, 6.283); g.fill();
      g.strokeStyle = 'rgba(170,150,255,.10)'; g.lineWidth = 2; g.beginPath(); g.ellipse(540, 470, 430, 72, 0, 0, 6.283); g.stroke();
      [[60, 120], [1020, 140]].forEach(([x, y]) => {
        g.strokeStyle = 'rgba(30,22,52,.95)'; g.lineWidth = 6; g.beginPath(); g.moveTo(x - 10, 560); g.lineTo(x, y + 30); g.moveTo(x + 10, 560); g.lineTo(x, y + 30); g.stroke();
        g.fillStyle = '#120c1c'; g.fillRect(x - 60, y - 24, 120, 54);
        for (let q = 0; q < 5; q++) { g.fillStyle = 'rgba(80,50,40,.45)'; g.fillRect(x - 50 + q * 21, y - 14, 15, 13) }
      });
      // empty seat rows in perspective: far rows small near the ground, near rows big at the foot
      g.globalCompositeOperation = 'lighter';
      const glow = 0.85 + 0.15 * Math.sin(t * 2.3);
      W.bloom(g, PX, PY, 520, PAL.phone, 0.16 * glow); W.bloom(g, PX, PY, 260, '#1fbf6a', 0.16 * glow);
      W.bloom(g, 540, 2050, 900, PAL.rim, 0.22); W.bloom(g, 540, 430, 640, PAL.cool, 0.08);
      g.globalCompositeOperation = 'source-over';
      for (let k = 0; k < 20; k++) {
        const d = k / 19, y = 600 + 1450 * Math.pow(1 - d, 1.7), w = 22 + 120 * Math.pow(1 - d, 1.5), step = w * 1.28;
        const near = Math.max(0, 1 - Math.abs(y - PY) / 900);
        g.fillStyle = `rgba(${18 + 12 * near},${13 + 10 * near},${38 + 18 * near},1)`; g.fillRect(-120, y + w * 0.62, 1320, w * 0.32);   // the concrete step
        for (let x0 = -120 + (k % 2) * step / 2; x0 < 1200; x0 += step) {
          const dx = x0 + w / 2 - PX, lit = Math.max(0, 1 - Math.hypot(dx, (y - PY) * 1.4) / 820);
          g.fillStyle = `rgb(${26 + 40 * lit},${20 + 34 * lit},${52 + 50 * lit})`;
          g.beginPath(); g.roundRect ? g.roundRect(x0, y, w, w * 0.62, w * 0.16) : g.rect(x0, y, w, w * 0.62); g.fill();
          g.fillStyle = `rgba(207,226,255,${0.05 + 0.32 * lit * glow})`; g.fillRect(x0 + w * 0.12, y, w * 0.76, Math.max(1.5, w * 0.05));   // rim of phone light on the seat back
        }
      }
      // the arm holding the phone up, from the foot of the frame
      g.fillStyle = '#05030a'; g.beginPath(); g.moveTo(PX + 40, 2100); g.quadraticCurveTo(PX + 70, 1300, PX + 12, PY + PH / 2 + 30); g.lineTo(PX - 60, PY + PH / 2 + 10); g.quadraticCurveTo(PX - 40, 1300, PX - 110, 2100); g.closePath(); g.fill();
      g.strokeStyle = 'rgba(207,226,255,.18)'; g.lineWidth = 3; g.beginPath(); g.moveTo(PX + 12, PY + PH / 2 + 30); g.quadraticCurveTo(PX + 70, 1300, PX + 40, 2100); g.stroke();
      g.fillStyle = '#07040c'; g.beginPath(); g.ellipse(PX - 18, PY + PH / 2 + 4, 70, 46, -0.2, 0, 6.283); g.fill();   // the hand
      W.motes(g, PX, PY - 200, PX - 380, PX + 380, 1700, t, 40, 77, 0.35);
      const v = g.createRadialGradient(PX, PY, 300, 540, 960, 1300); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(2,1,8,.7)');
      g.fillStyle = v; g.fillRect(-120, -160, 1320, 2240);
      W.xfade(ctx.layer, t, T, N);
      E.css(phone, { transform: `rotate(${-4 + Math.sin(t * 0.9) * 0.8}deg) translateY(${Math.sin(t * 1.3) * 4}px)` });
      E.css(slip, { filter: `brightness(${0.95 + 0.1 * Math.sin(t * 2.3)})` });
      E.blurIn(l1, t, at.money, 0.32, 0);
      E.blurIn(l2, t, at.own, 0.32, 0);
    },
  };
});
