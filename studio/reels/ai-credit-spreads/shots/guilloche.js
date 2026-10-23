// Background "guilloche" — the reel sits on a bond certificate: faint engraved rosettes (hypotrochoid rings, the
// anti-forgery lathe pattern of printed bonds) and a wavy security border, turning very slowly. Pure function of t.
'use strict';
E.background('guilloche', {
  build(el) {
    const c = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>`);
    el.appendChild(c); el._g = c.getContext('2d');
  },
  render(el, t) {
    const g = el._g; if (!g) return;
    const [r, gg, b] = E.rgb('inkRGB'), ink = a => `rgba(${r},${gg},${b},${a})`;
    g.clearRect(0, 0, 1080, 1920);
    // paper tone: soft radial from the theme canvas
    const bg = g.createRadialGradient(540, 730, 80, 540, 900, 1300);
    bg.addColorStop(0, E.T.canvas ? E.T.canvas[0] : '#f6f2e8'); bg.addColorStop(.6, E.T.canvas ? E.T.canvas[1] : '#eee7d8'); bg.addColorStop(1, E.T.canvas ? E.T.canvas[2] : '#e2d9c6');
    g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
    // rosettes: R, r, d hypotrochoids, each turning a few degrees across the reel
    const ros = [[540, 860, 520, 0.055, 7, 0.27, 0.035], [540, 860, 360, -0.04, 11, 0.31, 0.04], [910, 1700, 300, 0.06, 9, 0.24, 0.03], [150, 260, 260, -0.05, 13, 0.29, 0.03]];
    g.lineWidth = 1.1;
    for (const [cx, cy, R, w, k, d, a] of ros) {
      const rot = t * w;
      for (let layer = 0; layer < 3; layer++) {
        const RR = R * (1 - layer * 0.11), ph = layer * 0.37 + rot;
        g.strokeStyle = ink(a * (1 - layer * 0.22)); g.beginPath();
        for (let s = 0; s <= 1440; s++) {
          const th = s / 1440 * Math.PI * 2;
          const rr = RR * (1 - d + d * Math.cos(k * th + ph * 3));
          const x = cx + rr * Math.cos(th + ph), y = cy + rr * Math.sin(th + ph);
          s ? g.lineTo(x, y) : g.moveTo(x, y);
        }
        g.stroke();
      }
    }
    // security border: two interlaced sine bands down each side, drifting slowly
    g.lineWidth = 1;
    for (const side of [34, 1046]) for (let j = 0; j < 4; j++) {
      g.strokeStyle = ink(0.05); g.beginPath();
      for (let y = 0; y <= 1920; y += 6) {
        const x = side + Math.sin(y / 38 + j * 1.57 + t * 0.35) * 14 * (side < 540 ? 1 : -1);
        y ? g.lineTo(x, y) : g.moveTo(x, y);
      }
      g.stroke();
    }
  },
});
