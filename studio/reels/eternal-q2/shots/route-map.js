// route-map — reel background (shotlist "background": "route-map").
// A newsprint street map seen from above: two arterial roads, a rotated block grid, a ring road, a few park blocks.
// A dotted delivery route runs from a dark-store pin (lower left) to a home pin (upper right); the route draws
// itself across the whole reel and a rider dot travels it — the reel IS the order in transit (the open loop:
// results "arrive" on Wednesday). Everything is a pure function of t; the map drifts a few px for life.
'use strict';
(() => {
  const H = n => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x) };
  // route in map space (polyline along streets)
  const ROUTE = [[150, 1660], [150, 1380], [420, 1380], [420, 1010], [700, 1010], [700, 640], [930, 640], [930, 330]];
  const segLen = ROUTE.slice(1).map((p, i) => Math.hypot(p[0] - ROUTE[i][0], p[1] - ROUTE[i][1]));
  const total = segLen.reduce((a, b) => a + b, 0);
  const at = d => { let i = 0; while (i < segLen.length - 1 && d > segLen[i]) { d -= segLen[i]; i++ }
    const k = Math.min(1, d / segLen[i]), a = ROUTE[i], b = ROUTE[i + 1]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k] };
  let cv, g;
  E.background('route-map', {
    build(el) {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;inset:0"></canvas>`); el.appendChild(cv); g = cv.getContext('2d');
    },
    render(el, t) {
      const T = E.T, ink = E.rgb('inkRGB'), acc = E.rgb('accentRGB'), dur = (E.tl && E.tl.duration) || 30;
      const rg = g.createRadialGradient(540, 730, 60, 540, 730, 1500);
      rg.addColorStop(0, T.canvas[0]); rg.addColorStop(.55, T.canvas[1]); rg.addColorStop(1, T.canvas[2]);
      g.fillStyle = rg; g.fillRect(0, 0, 1080, 1920);
      const dx = Math.sin(t * .11) * 6, dy = -t * 1.2;                     // slow drift
      g.save(); g.translate(dx, dy % 1920 === 0 ? 0 : dy);
      const I = a => `rgba(${ink[0]},${ink[1]},${ink[2]},${a})`;
      // park blocks (soft tint)
      for (let i = 0; i < 7; i++) { g.fillStyle = `rgba(${E.rgb('gainRGB').join(',')},.045)`; g.fillRect(60 + H(i) * 880, 120 + H(i + 9) * 1700, 90 + H(i + 3) * 120, 70 + H(i + 5) * 110) }
      // block grid rotated 14°
      g.save(); g.translate(540, 960); g.rotate(-14 * Math.PI / 180);
      g.strokeStyle = I(.055); g.lineWidth = 2;
      for (let x = -1200; x <= 1200; x += 118) { g.beginPath(); g.moveTo(x + H(x) * 20, -1300); g.lineTo(x, 1300); g.stroke() }
      for (let y = -1300; y <= 1300; y += 104) { g.beginPath(); g.moveTo(-1200, y); g.lineTo(1200, y + H(y) * 24); g.stroke() }
      g.restore();
      // arterials + ring road
      g.strokeStyle = I(.085); g.lineWidth = 14; g.lineCap = 'round';
      g.beginPath(); g.moveTo(-40, 1520); g.bezierCurveTo(300, 1300, 620, 1180, 1120, 820); g.stroke();
      g.beginPath(); g.moveTo(260, -40); g.bezierCurveTo(330, 600, 520, 1100, 560, 1980); g.stroke();
      g.lineWidth = 6; g.strokeStyle = I(.06); g.beginPath(); g.ellipse(540, 960, 470, 690, .2, 0, Math.PI * 2); g.stroke();
      // the route: drawn up to progress, dotted, accent
      const prog = E.clamp(t / dur), D = total * (.08 + .92 * prog);
      g.setLineDash([2, 16]); g.lineWidth = 8; g.strokeStyle = `rgba(${acc.join(',')},.55)`; g.beginPath();
      let d = 0; g.moveTo(...ROUTE[0]);
      for (let i = 0; i < segLen.length; i++) { if (d + segLen[i] <= D) { g.lineTo(...ROUTE[i + 1]); d += segLen[i] } else { g.lineTo(...at(D)); break } }
      g.stroke(); g.setLineDash([]);
      // undrawn remainder: faint ink dots
      g.setLineDash([2, 18]); g.lineWidth = 5; g.strokeStyle = I(.12); g.beginPath(); g.moveTo(...at(D));
      d = 0; for (let i = 0; i < segLen.length; i++) { d += segLen[i]; if (d > D) g.lineTo(...ROUTE[i + 1]) } g.stroke(); g.setLineDash([]);
      // pins: store (square) and home (circle)
      const pin = (x, y, sq) => { g.fillStyle = I(.22); g.beginPath(); sq ? g.rect(x - 15, y - 15, 30, 30) : g.arc(x, y, 16, 0, Math.PI * 2); g.fill();
        g.fillStyle = T.canvas[0]; g.beginPath(); g.arc(x, y, 6, 0, Math.PI * 2); g.fill() };
      pin(...ROUTE[0], true); pin(...ROUTE[ROUTE.length - 1], false);
      // rider dot with a soft halo
      const [rx, ry] = at(D), pulse = .5 + .5 * Math.sin(t * 3.1);
      g.fillStyle = `rgba(${acc.join(',')},${.16 + .1 * pulse})`; g.beginPath(); g.arc(rx, ry, 30 + 8 * pulse, 0, Math.PI * 2); g.fill();
      g.fillStyle = `rgba(${acc.join(',')},.9)`; g.beginPath(); g.arc(rx, ry, 12, 0, Math.PI * 2); g.fill();
      g.restore();
    },
  });
})();
