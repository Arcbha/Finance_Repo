// background: soil-section — the whole reel sits inside a geological cross-section. Wavy strata bands drift up very
// slowly (the camera is sinking into the ground as the reel goes on), mineral specks and pebble outlines ride the
// bands, and fine root hairs creep down from the top edge in proportion to the reel's progress.
// Pure function of t; seeded hashes only.
'use strict';
(() => {
  const h = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  let g, cv;
  E.background('soil-section', {
    build(el) {
      cv = E.el('<canvas width="1080" height="1920" style="position:absolute;inset:0;width:1080px;height:1920px"></canvas>');
      el.appendChild(cv); g = cv.getContext('2d');
    },
    render(el, t) {
      const [c0, c1, c2] = E.T.canvas, ink = E.rgb('inkRGB'), acc = E.rgb('accentRGB');
      const D = window.DUR || 34, sink = t * 7;                    // strata drift up ~7 px/s
      // warm umber/ochre strata: filled bands, each stepping >= 8% luminance from its neighbour
      const earth = [[46, 30, 20], [74, 50, 30], [52, 34, 22], [88, 62, 34], [60, 40, 24], [80, 55, 30]];
      g.fillStyle = `rgb(${earth[0]})`; g.fillRect(0, 0, 1080, 1920);
      for (let i = 0; i < 12; i++) {
        const j = i + Math.floor(sink / 190), top = -60 + i * 190 - (sink % 190), k = j % earth.length;
        const amp = 14 + h(j) * 22, f = .004 + h(j + 9) * .004, ph = h(j + 3) * 6.28 + t * .05;
        g.beginPath(); g.moveTo(-10, 2000);
        for (let x = -10; x <= 1090; x += 18) g.lineTo(x, top + Math.sin(x * f + ph) * amp + Math.sin(x * f * 2.7 + ph * 1.3) * amp * .35);
        g.lineTo(1090, 2000); g.closePath();
        g.fillStyle = `rgb(${earth[k]})`; g.fill();
      }
      // strata bands: 11 wavy contour lines, each with its own thickness and phase
      for (let i = 0; i < 11; i++) {
        const base = 120 + i * 175 - (sink % 175) + (i % 2 ? 18 : 0);
        const amp = 10 + h(i) * 22, f = .004 + h(i + 9) * .004, ph = h(i + 3) * 6.28 + t * .05;
        g.beginPath();
        for (let x = -10; x <= 1090; x += 18) {
          const y = base + Math.sin(x * f + ph) * amp + Math.sin(x * f * 2.7 + ph * 1.3) * amp * .35;
          x < 0 ? g.moveTo(x, y) : g.lineTo(x, y);
        }
        g.strokeStyle = `rgba(${ink},${.045 + h(i + 21) * .035})`; g.lineWidth = 1.2 + h(i + 5) * 1.6; g.stroke();
      }
      // specks + pebbles riding the bands
      for (let k = 0; k < 140; k++) {
        const x = h(k * 3.1) * 1080, y = ((h(k * 7.7) * 2100 - sink * (0.8 + h(k) * .4)) % 2100 + 2100) % 2100 - 90;
        if (k % 17 === 0) {
          g.beginPath(); g.ellipse(x, y, 10 + h(k + 2) * 16, 6 + h(k + 4) * 8, h(k + 6) * 3, 0, 6.283);
          g.strokeStyle = `rgba(${ink},.07)`; g.lineWidth = 1.4; g.stroke();
        } else {
          g.fillStyle = `rgba(${ink},${.05 + h(k + 11) * .07})`; g.fillRect(x, y, 2 + h(k + 1) * 2, 2 + h(k + 1) * 2);
        }
      }
      // root hairs from the top edge — they reach further down as the reel progresses
      const prog = E.clamp(t / D, 0, 1);
      for (let r = 0; r < 9; r++) {
        const x0 = 60 + r * 120 + h(r + 40) * 60, L = (120 + h(r + 50) * 260) * (0.25 + 0.75 * prog);
        g.beginPath(); g.moveTo(x0, 0);
        for (let y = 0; y <= L; y += 12) g.lineTo(x0 + Math.sin(y * .03 + r) * 9 + y * (h(r + 60) - .5) * .25, y);
        g.strokeStyle = `rgba(${acc},${.06 + .05 * h(r + 70)})`; g.lineWidth = 1.3; g.stroke();
      }
      // a soft vignette keeps the centre calm for the content
      const v = g.createRadialGradient(478, 860, 260, 478, 860, 1250);
      v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.38)');
      g.fillStyle = v; g.fillRect(0, 0, 1080, 1920);
    },
  });
})();
