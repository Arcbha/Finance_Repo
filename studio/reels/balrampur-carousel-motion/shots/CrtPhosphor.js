// @shot {"props": ["kicker", "photo", "crop", "subs", "sugarTag", "acidTag"], "anchors": ["in", "dots", "bugs", "sub1", "acid", "sub2", "roll"]}
// CrtPhosphor: carousel slide 3, THE WILD SLIDE (editor 2026-11-17: merge the CRT reference's amber dot-matrix and the
// Pink Phosphor reference's glowing line-scribbles into one never-seen look, as a pattern interruption).
// Teaches step 1 of how PLA is made: ferment. A CRT powers on; a real photo of sugar pouring into a clay katori resolves
// as an amber dot-matrix (sugar = amber, the carousel's thread). Pink phosphor scribbles (the bacteria: each a bundle of
// parallel glowing lines) roam the bowl, and every sugar dot they cross turns pink (lactic acid). Mono HUD tags label
// SUGAR, then LACTIC ACID. An interference band rolls through, then a still read.
// Composed for the 4:5 crop: slide (0..1350) = world y 285..1635; text inside slide y 150..1180, x 72..1008.
'use strict';
E.shot('CrtPhosphor', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, END = T0 + 5.5;
  const C = { bg: '#050304', amber: [255, 178, 63], pink: [255, 46, 154], type: '#F7EFE3', typeRGB: '247,239,227' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1);
  const DISP = 'Archivo, Inter, sans-serif', MONO = "'JetBrains Mono', monospace";
  const SX = 40, SY = sy(412), SW = 1000, SH = 640, PITCH = 9, COLS = Math.floor(SW / PITCH), ROWS = Math.floor(SH / PITCH);
  let scr, cv, gl, g, gg, img, kick, l1, l2, s1, s2, tagS, tagA, sampled = null, tc = null;
  // the bacteria: Lissajous wanderers over the bowl (screen coords), pure functions of time
  const BOWL = { x: SX + 419, y: SY + 474, rx: 200, ry: 48 };
  const BUGS = [0, 1, 2, 3, 4].map(j => ({ a: 1.3 + j * .37, b: 1.9 + j * .29, ph: j * 1.7, ps: j * 2.3, s: .85 + (j % 3) * .12 }));
  const bugAt = (j, tau) => { const b = BUGS[j]; return [BOWL.x + BOWL.rx * 1.05 * Math.sin(b.a * tau + b.ph) * b.s, BOWL.y + BOWL.ry * 1.6 * Math.sin(b.b * tau + b.ps) * b.s - 10] };
  const B0 = () => at.bugs, B1 = () => at.acid + .5, RCONV = 46;

  function sample() {                                                      // the photo → a luminance grid (once, after decode)
    if (!img.complete || !img.naturalWidth) return false;
    const o = document.createElement('canvas'); o.width = COLS; o.height = ROWS;
    const x = o.getContext('2d'), [cx, cy, cw, ch] = p.crop;
    x.drawImage(img, cx, cy, cw, ch, 0, 0, COLS, ROWS);
    const d = x.getImageData(0, 0, COLS, ROWS).data;
    sampled = new Float32Array(COLS * ROWS);
    for (let i = 0; i < COLS * ROWS; i++) { const L = (.299 * d[i * 4] + .587 * d[i * 4 + 1] + .114 * d[i * 4 + 2]) / 255; sampled[i] = Math.pow(Math.max(0, Math.min(1, (L - .04) / .86)), .8) }
    // when each dot turns pink: the first moment a bacterium passes within RCONV (sampled every 20 ms)
    tc = new Float32Array(COLS * ROWS).fill(1e9);
    for (let tau = B0(); tau <= B1(); tau += .02) for (let j = 0; j < BUGS.length; j++) {
      const [bx, by] = bugAt(j, tau - T0);
      const c0 = Math.max(0, Math.floor((bx - SX - RCONV) / PITCH)), c1 = Math.min(COLS - 1, Math.ceil((bx - SX + RCONV) / PITCH));
      const r0 = Math.max(0, Math.floor((by - SY - RCONV) / PITCH)), r1 = Math.min(ROWS - 1, Math.ceil((by - SY + RCONV) / PITCH));
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
        const dx = SX + c * PITCH + PITCH / 2 - bx, dy = SY + r * PITCH + PITCH / 2 - by;
        if (dx * dx + dy * dy < RCONV * RCONV && tc[r * COLS + c] > tau) tc[r * COLS + c] = tau;
      }
    }
    return true;
  }

  return {
    z: 7,
    win: [T0 - .02, END + .5],
    keys: [[T0, 478, 860, 1], [END, 478, 860, 1]],
    fast: [],
    events: [T0, T0 + .3, at.dots, at.dots + .6, at.bugs, at.sub1, at.bugs + .9, at.acid, at.sub2, at.roll, at.roll + .5, END - .5],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="crt-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:radial-gradient(ellipse 820px 900px at 540px ${sy(720)}px,#120A0C,${C.bg} 72%)"></div>`));
      img = E.el(`<img data-asset="photo-sugarpour" src="${E.asset(p.photo)}" style="position:absolute;width:1px;height:1px;opacity:0;left:0;top:0">`);
      layer.appendChild(img);
      // the screen: dots canvas + a blurred copy screened on top (phosphor bloom), scanlines, a rounded CRT mask
      scr = E.el(`<div class="abs" data-asset="crt-screen" style="left:${SX}px;top:${SY}px;width:${SW}px;height:${SH}px;z-index:2;border-radius:46px;overflow:hidden;transform-origin:50% 50%;
        box-shadow:inset 0 0 120px rgba(0,0,0,.9),0 0 0 2px rgba(255,178,63,.08)"></div>`);
      cv = E.el(`<canvas width="${SW}" height="${SH}" style="position:absolute;left:0;top:0;width:${SW}px;height:${SH}px"></canvas>`);
      gl = E.el(`<canvas width="${SW / 2}" height="${SH / 2}" style="position:absolute;left:0;top:0;width:${SW}px;height:${SH}px;filter:blur(7px) brightness(1.5);mix-blend-mode:screen;opacity:.9"></canvas>`);
      scr.appendChild(cv); scr.appendChild(gl);
      scr.appendChild(E.el(`<div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.34) 0 2px,transparent 2px 4px);mix-blend-mode:multiply"></div>`));
      scr.appendChild(E.el(`<div style="position:absolute;inset:0;background:radial-gradient(ellipse 70% 75% at 50% 50%,transparent 60%,rgba(0,0,0,.65))"></div>`));
      layer.appendChild(scr);
      g = cv.getContext('2d'); gg = gl.getContext('2d');
      kick = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;font:500 24px ${MONO};letter-spacing:.08em;color:rgb(${C.amber});z-index:5;opacity:0;text-shadow:0 0 12px rgba(${C.amber},.6)">${E.esc(p.kicker)}</div>`);
      l1 = E.el(`<div class="abs" style="left:72px;top:${sy(196)}px;font-family:${DISP};font-weight:800;font-stretch:112%;font-size:88px;line-height:1;color:${C.type};z-index:5;white-space:nowrap;opacity:0">Step 1: <span data-asset="ferment-word" style="color:rgb(${C.pink});text-shadow:0 0 22px rgba(${C.pink},.75),0 0 4px rgba(${C.pink},.9)">ferment</span></div>`);
      l2 = E.el(`<div class="abs" style="left:72px;top:${sy(298)}px;font-family:${DISP};font-weight:800;font-stretch:112%;font-size:88px;line-height:1;color:${C.type};z-index:5;white-space:nowrap;opacity:0">the sugar.</div>`);
      const subEl = txt => { const el = E.el(`<div class="abs" style="left:72px;width:936px;top:${sy(1080)}px;font:650 46px Inter,sans-serif;line-height:1.15;color:${C.type};z-index:5"></div>`);
        el._w = txt.split(' ').map(w => { const s = E.el(`<span style="display:inline-block;margin-right:.26em;opacity:0">${E.esc(w)}</span>`); el.appendChild(s); return s }); return el };
      s1 = subEl(p.subs[0]); s2 = subEl(p.subs[1]);
      const tag = (txt, col) => E.el(`<div class="abs" style="font:500 24px ${MONO};letter-spacing:.1em;color:rgb(${col});z-index:6;opacity:0;white-space:nowrap;text-shadow:0 0 10px rgba(${col},.7)">${E.esc(txt)}</div>`);
      tagS = tag(p.sugarTag, C.amber); tagA = tag(p.acidTag, C.pink);
      [kick, l1, l2, s1, s2, tagS, tagA].forEach(el => layer.appendChild(el));
    },
    render(t) {
      if (!sampled && !sample()) return;
      const tt = t - T0;
      // copy
      E.css(kick, { opacity: String(out(E.P(t, T0 + .15, T0 + .5))) });
      const k1 = out(E.P(t, T0 + .25, T0 + .65)), k2 = out(E.P(t, T0 + .5, T0 + .9));
      E.css(l1, { opacity: String(k1), transform: `translateX(${(1 - k1) * -40}px)` });
      E.css(l2, { opacity: String(k2), transform: `translateX(${(1 - k2) * -40}px)` });
      const swap = E.P(t, at.sub2 - .18, at.sub2);
      s1._w.forEach((w, i) => { const k = out(E.P(t, at.sub1 + i * .085, at.sub1 + i * .085 + .22)) * (1 - swap); E.css(w, { opacity: String(k), transform: `translateX(${(1 - Math.min(1, k + swap)) * -10}px)` }) });
      s2._w.forEach((w, i) => { const k = out(E.P(t, at.sub2 + i * .085, at.sub2 + i * .085 + .22)); E.css(w, { opacity: String(k), transform: `translateX(${(1 - k) * -10}px)` }) });
      const ks = out(E.P(t, at.dots + .5, at.dots + .8)) * (1 - E.P(t, at.acid - .2, at.acid));
      E.css(tagS, { left: (BOWL.x - 70) + 'px', top: (BOWL.y - 128) + 'px', opacity: String(ks) });
      const ka = out(E.P(t, at.acid, at.acid + .3));
      E.css(tagA, { left: (BOWL.x - 110) + 'px', top: (BOWL.y - 128) + 'px', opacity: String(ka) });
      // power-on: a bright line opens into the screen
      const kon = E.P(t, T0, T0 + .34), open = E.bez(.7, 0, .2, 1)(kon);
      E.css(scr, { transform: `scaleY(${.008 + .992 * open}) scaleX(${.92 + .08 * Math.min(1, kon * 3)})`, filter: `brightness(${1 + 2.2 * (1 - open)})` });
      // the dot matrix
      g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#060304'; g.fillRect(0, 0, SW, SH);
      const rollY = (E.P(t, at.roll, at.roll + .6)) * (SH + 160) - 80, inRoll = t > at.roll && t < at.roll + .6;
      const flick = .93 + .07 * Math.sin(tt * 47) * Math.sin(tt * 13);
      for (let r = 0; r < ROWS; r++) {
        const appear = at.dots + .7 * r / ROWS, ka2 = E.P(t, appear, appear + .12);
        if (ka2 <= 0) continue;
        const dyRoll = inRoll ? Math.max(0, 1 - Math.abs(r * PITCH - rollY) / 40) : 0;
        for (let c = 0; c < COLS; c++) {
          const i = r * COLS + c, L = sampled[i]; if (L < .04) continue;
          const kp = E.P(t, tc[i], tc[i] + .35), col = kp > 0 ? C.amber.map((a, q) => a + (C.pink[q] - a) * kp) : C.amber;
          const rad = (.8 + 2.7 * L) * ka2 * (1 + .5 * Math.sin(Math.PI * Math.min(1, kp)) * (kp > 0 && kp < 1 ? 1 : 0));
          const x = c * PITCH + PITCH / 2 + dyRoll * 14 * Math.sin(r * 1.7 + tt * 30), y = r * PITCH + PITCH / 2;
          g.fillStyle = `rgba(${col[0] | 0},${col[1] | 0},${col[2] | 0},${(.45 + .55 * L) * flick})`;
          g.beginPath(); g.arc(x, y, rad, 0, 6.283); g.fill();
        }
      }
      // the bacteria: bundles of parallel pink phosphor lines along each wanderer's last 0.7 s
      const kb = E.P(t, at.bugs, at.bugs + .3) * (1 - E.P(t, B1() + .2, B1() + .7));
      if (kb > 0) {
        g.lineCap = 'round'; g.lineJoin = 'round';
        for (let j = 0; j < BUGS.length; j++) {
          const tail = [];
          for (let s = 0; s <= 28; s++) { const tau = Math.max(B0(), t - .7 + .7 * s / 28) - T0; tail.push(bugAt(j, tau)) }
          for (let lane = -2; lane <= 2; lane++) {
            g.beginPath();
            tail.forEach((q, s) => {
              const nx = s ? -(q[1] - tail[s - 1][1]) : 0, ny = s ? q[0] - tail[s - 1][0] : 1, l = Math.hypot(nx, ny) || 1, off = lane * 9;
              const X = q[0] - SX + nx / l * off, Y = q[1] - SY + ny / l * off; s ? g.lineTo(X, Y) : g.moveTo(X, Y);
            });
            g.strokeStyle = `rgba(${C.pink},${kb * (.95 - Math.abs(lane) * .2)})`; g.lineWidth = 2.2; g.stroke();
          }
        }
      }
      // the interference band
      if (inRoll) { const gr = g.createLinearGradient(0, rollY - 50, 0, rollY + 50); gr.addColorStop(0, 'rgba(255,240,220,0)'); gr.addColorStop(.5, 'rgba(255,240,220,.16)'); gr.addColorStop(1, 'rgba(255,240,220,0)'); g.fillStyle = gr; g.fillRect(0, rollY - 50, SW, 100) }
      gg.setTransform(.5, 0, 0, .5, 0, 0); gg.clearRect(0, 0, SW, SH); gg.drawImage(cv, 0, 0);
    },
  };
});
