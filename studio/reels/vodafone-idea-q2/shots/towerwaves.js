// Texture: towerwaves — the colour field becomes a radio field. A lattice mast stands at the foot of the frame and
// sends signal arcs upward; the arcs tighten (density) as the figure lands, the sweep brightens them, spot pulses the
// mast. Same contract as engine/runtime/objects/chip.js inside(g, t, a), a = {arrive, sweep, spot, density} in 0..1.
'use strict';
E.object('towerwaves', {
  inside(g, t, a) {
    const [c0, c1, c2] = E.T.cellsBg;
    const bg = g.createRadialGradient(478, 1500, 60, 478, 1300, 1700);
    bg.addColorStop(0, c0); bg.addColorStop(0.5, c1); bg.addColorStop(1, c2);
    g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
    const cells = E.T.cells, MX = 478, MY = 1560;                  // mast tip
    const gap = E.lerp(120, 64, a.density), speed = 46;
    const front = E.lerp(0, 2200, a.sweep);                         // sweep: arcs light up as the front passes
    g.lineCap = 'round';
    for (let k = 0; k < 40; k++) {
      const r = ((t * speed) % gap) + k * gap;
      if (r < 30 || r > 2100) continue;
      let al = 0.07 + 0.22 * Math.exp(-Math.pow((front - r) / 260, 2)) + (r < front ? 0.06 : 0);
      al += a.arrive * 0.18 + a.spot * 0.3 * Math.exp(-Math.pow(r / 500, 2));
      al *= 1 - E.clamp((r - 1500) / 600);                          // fade at the far edge
      g.strokeStyle = `rgba(${cells},${E.clamp(al, 0, 0.8)})`;
      g.lineWidth = E.lerp(3, 7, E.clamp(r / 1600));
      g.beginPath(); g.arc(MX, MY, r, Math.PI * 1.12, Math.PI * 1.88); g.stroke();
    }
    // the mast: lattice legs + cross braces + three antenna panels
    g.strokeStyle = `rgba(${cells},${0.55 + 0.3 * a.spot})`; g.lineWidth = 3;
    const base = 1920, half = 70;
    g.beginPath(); g.moveTo(MX - half, base); g.lineTo(MX - 10, MY + 20); g.moveTo(MX + half, base); g.lineTo(MX + 10, MY + 20); g.stroke();
    g.lineWidth = 2;
    for (let i = 0; i < 6; i++) {
      const y0 = MY + 20 + i * 60, y1 = y0 + 60, w0 = E.lerp(10, half, (y0 - MY - 20) / (base - MY - 20)), w1 = E.lerp(10, half, (y1 - MY - 20) / (base - MY - 20));
      g.beginPath(); g.moveTo(MX - w0, y0); g.lineTo(MX + w1, y1); g.moveTo(MX + w0, y0); g.lineTo(MX - w1, y1); g.stroke();
    }
    g.fillStyle = `rgba(${cells},${0.6 + 0.3 * a.spot})`;
    for (const ox of [-26, 0, 26]) { g.beginPath(); g.roundRect(MX + ox - 7, MY - 30, 14, 46, 4); g.fill() }
    g.beginPath(); g.arc(MX, MY - 40, 6 + 4 * a.spot, 0, Math.PI * 2); g.fill();
  },
});
