// Background: cell-coverage — the reel sits on a network-planning map. A faint flat-top hex grid (one hex = one cell)
// drifts slowly; three tower sites send coverage pings outward, and every hex a ring passes over warms for a moment.
// Calm: low alpha, slow drift, no flicker. Pure function of t.
'use strict';
(() => {
  const R = 46, HW = R * Math.sqrt(3);               // hex radius, flat-top → column step 1.5R, row step √3R
  const SITES = [[250, 520, 0.0], [820, 1080, 1.3], [380, 1640, 2.6]];   // x, y, phase offset (s)
  const PERIOD = 4.2, REACH = 760;
  const hexPath = (g, cx, cy, r) => {
    g.beginPath();
    for (let k = 0; k < 6; k++) { const a = Math.PI / 3 * k; const x = cx + r * Math.cos(a), y = cy + r * Math.sin(a); k ? g.lineTo(x, y) : g.moveTo(x, y) }
    g.closePath();
  };
  E.background('cell-coverage', {
    build(el) {
      el.style.background = 'none';
      const cv = E.el('<canvas width="1080" height="1920" style="position:absolute;inset:0;width:1080px;height:1920px"></canvas>');
      el.appendChild(cv); el._g = cv.getContext('2d');
    },
    render(el, t) {
      const g = el._g, [c0, c1, c2] = E.T.canvas;
      const bg = g.createRadialGradient(540, 730, 60, 540, 730, 1500);
      bg.addColorStop(0, c0); bg.addColorStop(0.55, c1); bg.addColorStop(1, c2);
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      const ink = E.rgb('inkRGB'), acc = E.rgb('accentRGB');
      const dx = (t * 6) % (3 * R), dy = (t * 3.5) % HW;         // slow diagonal drift
      g.lineWidth = 1.4;
      for (let col = -2; col * 1.5 * R < 1080 + 3 * R; col++) {
        for (let row = -2; row * HW < 1920 + 2 * HW; row++) {
          const cx = col * 1.5 * R - dx, cy = row * HW + (col & 1 ? HW / 2 : 0) - dy;
          // coverage pings: a ring of radius rr expands from each site; cells near the ring warm up
          let heat = 0;
          for (const [sx, sy, ph] of SITES) {
            const age = ((t + ph) % PERIOD) / PERIOD, rr = age * REACH, d = Math.hypot(cx - sx, cy - sy);
            heat += Math.exp(-Math.pow((d - rr) / 52, 2)) * (1 - age) * 0.9;
            heat += 0.35 * Math.exp(-Math.pow(d / 70, 2));          // the site's own cell stays lit
          }
          heat = Math.min(heat, 1);
          hexPath(g, cx, cy, R - 3);
          if (heat > 0.04) { g.fillStyle = `rgba(${acc},${0.07 * heat})`; g.fill() }
          g.strokeStyle = `rgba(${ink},${0.045 + 0.06 * heat})`; g.stroke();
        }
      }
      // tower sites: a small mast glyph with a soft pulse
      for (const [sx, sy, ph] of SITES) {
        const x = sx - dx * 0, y = sy;
        const p = 0.5 + 0.5 * Math.sin((t + ph) * 2 * Math.PI / PERIOD);
        g.strokeStyle = `rgba(${acc},${0.22 + 0.12 * p})`; g.lineWidth = 2;
        g.beginPath(); g.moveTo(x - 9, y + 16); g.lineTo(x, y - 14); g.lineTo(x + 9, y + 16); g.moveTo(x - 6, y + 6); g.lineTo(x + 6, y + 6); g.stroke();
        g.fillStyle = `rgba(${acc},${0.35 + 0.2 * p})`; g.beginPath(); g.arc(x, y - 16, 3.5, 0, Math.PI * 2); g.fill();
      }
    },
  });
})();
