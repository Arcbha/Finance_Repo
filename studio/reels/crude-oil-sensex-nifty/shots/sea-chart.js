// sea-chart — reel background (shotlist "background": "sea-chart"): the A-roll sits on a nautical chart.
// Cool-white canvas, a faint lat/long graticule with + marks at the crossings, and bathymetric isobaths
// (closed depth contours round three deeps) that breathe and drift slowly. Pure function of t.
'use strict';
E.background('sea-chart', {
  build(el) {
    const c = E.T.canvas || ['#fbfcfe', '#eef0f5', '#e3e6ee'];
    el.style.background = `radial-gradient(120% 80% at 50% 38%, ${c[0]} 0%, ${c[1]} 55%, ${c[2]} 100%)`;
    const cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>`);
    el.appendChild(cv);
    el._g = cv.getContext('2d');
  },
  render(el, t) {
    const g = el._g; if (!g) return;
    const [r, gg, b] = (E.T.accentRGB || '10,92,255').split(',').map(Number);
    const ink = `${r},${gg},${b}`;
    g.clearRect(0, 0, 1080, 1920);
    // graticule: 180 px cells, drifting down 5 px/s
    const off = (t * 5) % 180;
    g.lineWidth = 1;
    g.strokeStyle = `rgba(${ink},.07)`;
    g.beginPath();
    for (let x = 90; x <= 1080; x += 180) { g.moveTo(x, 0); g.lineTo(x, 1920) }
    for (let y = -180 + off; y <= 1920; y += 180) { g.moveTo(0, y); g.lineTo(1080, y) }
    g.stroke();
    g.strokeStyle = `rgba(${ink},.16)`;
    g.beginPath();
    for (let x = 90; x <= 1080; x += 180) for (let y = -180 + off; y <= 1920; y += 180) { g.moveTo(x - 7, y); g.lineTo(x + 7, y); g.moveTo(x, y - 7); g.lineTo(x, y + 7) }
    g.stroke();
    // isobaths: closed wobbly contours round three deeps, slow breathing + drift
    const deeps = [[230, 520, 1.0, 0.3], [880, 1180, 1.25, 2.1], [360, 1640, 0.9, 4.2]];
    deeps.forEach(([cx, cy, sc, ph], d) => {
      const x0 = cx + Math.sin(t * 0.11 + ph) * 18, y0 = cy + Math.cos(t * 0.09 + ph) * 14 + t * 3;
      for (let k = 1; k <= 7; k++) {
        const R = (58 + k * 52) * sc * (1 + 0.025 * Math.sin(t * 0.5 + k + ph));
        g.strokeStyle = `rgba(${ink},${(0.085 - k * 0.007).toFixed(3)})`;
        g.lineWidth = k === 4 ? 1.6 : 1;
        g.beginPath();
        for (let s = 0; s <= 96; s++) {
          const th = (s / 96) * Math.PI * 2;
          const rr = R * (1 + 0.09 * Math.sin(3 * th + ph + k * 0.35) + 0.05 * Math.sin(5 * th - ph * 1.7 + d) + 0.03 * Math.sin(2 * th + t * 0.07));
          const px = x0 + Math.cos(th) * rr * 1.18, py = y0 + Math.sin(th) * rr * 0.86;
          s ? g.lineTo(px, py) : g.moveTo(px, py);
        }
        g.closePath(); g.stroke();
      }
    });
  },
});
