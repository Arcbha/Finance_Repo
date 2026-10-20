// pin-drop — colour-field texture (FieldFigure "texture": "pin-drop").
// The marigold field becomes a city map seen from above: street grid in deep ochre ink, and Blinkit-style dark-store
// pins that drop onto it one by one, each with its 10-minute delivery radius ring. density 0→1 doubles the pins
// (the 250 new stores land); spot pulses every ring as a figure lands. The centre band stays clear for the figure.
'use strict';
(() => {
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const PINS = [];
  for (let i = 0; PINS.length < 96 && i < 600; i++) {
    const x = 60 + H(i) * 960, y = 160 + H(i + 1000) * 1240;
    if (y > 470 && y < 1080 && x > 110 && x < 860) continue;          // keep the figure's band clear
    PINS.push([x, y, H(i + 2000)]);
  }
  E.object('pin-drop', {
    inside(g, t, a) {
      const T = E.T, c = E.rgb('cells').join(','), ink = E.rgb('onFieldRGB').join(',');
      const lg = g.createLinearGradient(0, 0, 1080, 1920);
      lg.addColorStop(0, T.field[2]); lg.addColorStop(.5, T.field[1]); lg.addColorStop(1, T.field[0]);
      g.fillStyle = lg; g.fillRect(0, 0, 1080, 1920);
      const off = a.arrive * 120;                                       // map settles down as the field arrives
      g.save(); g.translate(0, -off + Math.sin(t * .2) * 4);
      // street grid: main roads + lanes
      g.strokeStyle = `rgba(${c},.16)`; g.lineWidth = 3;
      for (let x = 30; x < 1080; x += 96) { g.beginPath(); g.moveTo(x, -200); g.lineTo(x + 40, 2100); g.stroke() }
      for (let y = 40; y < 2000; y += 88) { g.beginPath(); g.moveTo(-50, y); g.lineTo(1130, y - 30); g.stroke() }
      g.strokeStyle = `rgba(${c},.26)`; g.lineWidth = 12;
      g.beginPath(); g.moveTo(-40, 1300); g.bezierCurveTo(300, 1180, 700, 1260, 1120, 980); g.stroke();
      g.beginPath(); g.moveTo(800, -40); g.bezierCurveTo(760, 500, 900, 900, 840, 1960); g.stroke();
      // pins: base half always there, the rest arrive with density
      const shown = Math.round(PINS.length * (.45 + .55 * E.clamp(a.density)));
      PINS.forEach(([x, y, r], i) => {
        if (i >= shown + 6) return;
        const born = i < PINS.length * .45 ? E.P(a.sweep, r * .7, r * .7 + .3) : E.P(shown - i, 0, 6);
        if (born <= 0) return;
        const drop = E.eBack(born), ring = 46 + 30 * r;
        g.strokeStyle = `rgba(${c},${(.18 + .35 * a.spot) * born})`; g.lineWidth = 2;
        g.beginPath(); g.arc(x, y, ring * (1 + .25 * a.spot), 0, Math.PI * 2); g.stroke();
        const py = y - (1 - drop) * 60;
        g.fillStyle = `rgba(${ink},${.82 * Math.min(1, born * 2)})`;
        g.beginPath(); g.arc(x, py - 22, 13, Math.PI * .85, Math.PI * 2.15); g.lineTo(x, py); g.closePath(); g.fill();
        g.fillStyle = T.field[2]; g.beginPath(); g.arc(x, py - 23, 5, 0, Math.PI * 2); g.fill();
      });
      g.restore();
    },
  });
})();
