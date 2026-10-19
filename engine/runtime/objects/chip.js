// Object: chip — hero package with pins + die, and the inside-the-die texture (canvas) for InsideObject.
'use strict';
E.object('chip', {
  // 200×200 hero; the caller positions/scales the wrapper. sheen(x) moves the highlight band.
  hero(uid) {
    const w = E.el(`<div class="abs" style="left:0;top:0;width:200px;height:200px;margin:-100px 0 0 -100px">
    <svg width="200" height="200" viewBox="0 0 220 220" style="overflow:visible;filter:drop-shadow(0 26px 30px rgba(10,20,60,.35))">
      <defs>
        <linearGradient id="${uid}pk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#323a55"/><stop offset=".55" stop-color="#151a2c"/><stop offset="1" stop-color="#0b0e1a"/></linearGradient>
        <linearGradient id="${uid}pin" x1="0" x2="1"><stop offset="0" stop-color="#e9d38b"/><stop offset=".5" stop-color="#b99636"/><stop offset="1" stop-color="#f5e3a5"/></linearGradient>
        <linearGradient id="${uid}die" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5d8bff"/><stop offset=".5" stop-color="#1c46e8"/><stop offset="1" stop-color="#0a1f8f"/></linearGradient>
        <pattern id="${uid}grid" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="none"/><rect x="1" y="1" width="6" height="6" rx="1.2" fill="rgba(170,200,255,.22)"/></pattern>
        <linearGradient id="${uid}sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
        <clipPath id="${uid}pkc"><rect x="22" y="22" width="176" height="176" rx="24"/></clipPath>
      </defs>
      <g class="pins"></g>
      <rect x="22" y="22" width="176" height="176" rx="24" fill="url(#${uid}pk)" stroke="#47507a" stroke-width="1.2"/>
      <rect x="24" y="23" width="172" height="40" rx="22" fill="#fff" opacity=".07"/>
      <rect x="62" y="62" width="96" height="96" rx="10" fill="url(#${uid}die)"/>
      <rect x="62" y="62" width="96" height="96" rx="10" fill="url(#${uid}grid)"/>
      <rect x="62" y="62" width="96" height="96" rx="10" fill="none" stroke="rgba(190,210,255,.55)" stroke-width="1"/>
      <g clip-path="url(#${uid}pkc)"><rect class="sheen" x="-120" y="-40" width="70" height="320" fill="url(#${uid}sh)" transform="rotate(25 110 110)"/></g>
    </svg></div>`);
    const g = w.querySelector('.pins');
    for (let i = 0; i < 8; i++) for (const x of [6, 200]) {
      const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
      r.setAttribute('x', x); r.setAttribute('y', 40 + i * 19); r.setAttribute('width', 14); r.setAttribute('height', 9); r.setAttribute('rx', 2); r.setAttribute('fill', `url(#${uid}pin)`); g.appendChild(r);
    }
    const sh = w.querySelector('.sheen');
    return { el: w, sheen: x => sh.setAttribute('x', x), diveTarget: [478, 800] };
  },
  // inside the die: cells, a production sweep, then the cells shrink. a = {arrive, sweep, spot, density} in 0..1
  inside(g, t, a) {
    const bg = g.createRadialGradient(478, 860, 80, 478, 860, 1300); const [c0, c1, c2] = E.T.cellsBg; bg.addColorStop(0, c0); bg.addColorStop(.55, c1); bg.addColorStop(1, c2);
    g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
    const s = E.lerp(64, 30, a.density), gap = s * 0.14, off = (t * 18) % s;
    const f = E.lerp(-500, 2700, a.sweep);
    for (let y = -s + ((860 - off) % s) - s; y < 1920 + s; y += s) for (let x = -s + (478 % s) - s; x < 1080 + s; x += s) {
      const d = x * .6 + (1920 - y) * .8; let al = .09 + (d < f ? .16 : 0) + .5 * Math.exp(-Math.pow((f - d) / 240, 2)) * (f > -400 && f < 2700 ? 1 : 0);
      const r = Math.hypot(x + s / 2 - 478, y + s / 2 - 760); al += a.spot * .45 * Math.exp(-Math.pow(r / 420, 2)) + a.arrive * .25;
      g.fillStyle = `rgba(${E.T.cells},${E.clamp(al, 0, .85)})`; const w = s - gap;
      g.beginPath(); g.roundRect(x + gap / 2, y + gap / 2, w, w, w * .18); g.fill();
    }
  },
});
