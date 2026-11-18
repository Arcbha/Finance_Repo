// @shot {"props": ["kicker", "photo", "crop", "head1", "head2", "subs", "sugarTag", "acidTag", "fy26", "revenue", "estTag"], "anchors": ["in", "dots", "bugs", "sub1", "acid", "sub2", "step2", "chain", "pellets", "worth", "roll"]}
// CrtPhosphor: carousel slide 4 (BODY 2: how sugar becomes plastic), THE WILD SLIDE (editor 2026-11-17: merge the CRT
// reference's amber dot-matrix and the Pink Phosphor reference's glowing line-scribbles into one never-seen look).
// v5 (editor: "step one is coming very nicely, step 2 looks totally different"): BOTH steps live on this one screen, so the
// lesson is one look. Step 1: a real photo of sugar pouring into a clay katori resolves as an amber dot-matrix; pink phosphor
// scribbles (bacteria) turn the sugar dots pink (lactic acid, the acid that sours dahi). Step 2: a CRT glitch swaps the
// heading; the pink acid dots fly into rows of linked beads (long chains = plastic), the chains snap into glowing pellets,
// and the pellets become a dot-matrix readout: FY26 sales vs the plant's ≈ ₹2,000 Cr a year (a third). Then an
// interference band and a still read. Type: the post's headline face (Clash Display) for heading + numbers, Satoshi for
// subtitles, JetBrains Mono only for HUD tags (the style face).
// Composed for the 4:5 crop: slide (0..1350) = world y 285..1635; text inside slide y 150..1180, x 72..1008.
'use strict';
E.shot('CrtPhosphor', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, END = T0 + 7.5, INTRO = at.dots - .35;   // the intro (power-on, heading, dots) finishes before T0: the slide opens on Step 1 (editor 2026-11-18)
  const C = { bg: '#050304', amber: [255, 178, 63], pink: [255, 46, 154], white: [255, 236, 214], type: '#F7EFE3', typeRGB: '247,239,227' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), fly = E.bez(.55, 0, .2, 1), snap = E.bez(.3, 1.3, .5, 1);
  const DISP = "'Clash Display', Archivo, sans-serif", MONO = "'JetBrains Mono', monospace", BODY = 'Satoshi, Inter, sans-serif';
  const SX = 40, SY = sy(444), SW = 1000, SH = 600, PITCH = 9, COLS = Math.floor(SW / PITCH), ROWS = Math.floor(SH / PITCH);
  const crore = f => '₹' + Number(f.value).toLocaleString('en-IN') + ' CR';
  let scr, cv, gl, g, gg, img, kick, h1, h2, subs = [], tagS, tagA, lab1, lab2, lab3, sampled = null, tc = null, beads = null;
  const BOWL = { x: SX + 419, y: SY + 474, rx: 200, ry: 48 };
  const BUGS = [0, 1, 2, 3, 4].map(j => ({ a: 1.3 + j * .37, b: 1.9 + j * .29, ph: j * 1.7, ps: j * 2.3, s: .85 + (j % 3) * .12 }));
  const bugAt = (j, tau) => { const b = BUGS[j]; return [BOWL.x + BOWL.rx * 1.05 * Math.sin(b.a * tau + b.ph) * b.s, BOWL.y + BOWL.ry * 1.6 * Math.sin(b.b * tau + b.ps) * b.s - 10] };
  const B0 = () => at.bugs, B1 = () => at.acid + .35, RCONV = 46;
  const CH_ROWS = 5, CH_Y0 = 150, CH_DY = 70, CH_X0 = 110, CH_DX = 18, PER_ROW = 44, PER_PELLET = 6;   // step 2 chains (screen coords)
  const BAR_X = 90, BAR_W = 760, BAR1_Y = 250, BAR2_Y = 430;                                          // the readout (screen coords)

  function sample() {                                                      // the photo → a luminance grid (once, after decode)
    if (!img.complete || !img.naturalWidth) return false;
    const o = document.createElement('canvas'); o.width = COLS; o.height = ROWS;
    const x = o.getContext('2d'), [cx, cy, cw, ch] = p.crop;
    x.drawImage(img, cx, cy, cw, ch, 0, 0, COLS, ROWS);
    const d = x.getImageData(0, 0, COLS, ROWS).data;
    sampled = new Float32Array(COLS * ROWS);
    for (let i = 0; i < COLS * ROWS; i++) { const L = (.299 * d[i * 4] + .587 * d[i * 4 + 1] + .114 * d[i * 4 + 2]) / 255; sampled[i] = Math.pow(Math.max(0, Math.min(1, (L - .04) / .86)), .8) }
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
    const pinks = []; for (let i = 0; i < COLS * ROWS; i++) if (tc[i] < 1e9 && sampled[i] > .04) pinks.push(i);
    const need = CH_ROWS * PER_ROW, step = Math.max(1, pinks.length / need);
    beads = [];
    for (let k = 0; k < need && Math.floor(k * step) < pinks.length; k++) {
      const i = pinks[Math.floor(k * step)], row = Math.floor(k / PER_ROW), col = k % PER_ROW;
      beads.push({ x0: (i % COLS) * PITCH + PITCH / 2, y0: Math.floor(i / COLS) * PITCH + PITCH / 2, tx: CH_X0 + col * CH_DX, ty: CH_Y0 + row * CH_DY,
        row, col, h: ((k * 7919) % 97) / 97, pel: Math.floor(col / PER_PELLET) });
    }
    return true;
  }

  return {
    z: 10,                                                                    // above the ban slide (z 9), so its tail never shows here
    win: [T0 - .02, END + .5],
    keys: [[T0, 478, 860, 1], [END, 478, 860, 1]],
    fast: [[at.step2 - .04, at.step2 + .12]],
    events: [T0, T0 + .3, at.dots, at.dots + .6, at.bugs, at.sub1, at.bugs + .7, at.acid, at.sub2, at.step2, at.chain, at.chain + .6, at.pellets, at.worth, at.worth + .5, at.roll, END - .5],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="crt-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:radial-gradient(ellipse 820px 900px at 540px ${sy(720)}px,#120A0C,${C.bg} 72%)"></div>`));
      img = E.el(`<img data-asset="photo-sugarpour" src="${E.asset(p.photo)}" style="position:absolute;width:1px;height:1px;opacity:0;left:0;top:0">`);
      layer.appendChild(img);
      scr = E.el(`<div class="abs" data-asset="crt-screen" style="left:${SX}px;top:${SY}px;width:${SW}px;height:${SH}px;z-index:2;border-radius:46px;overflow:hidden;transform-origin:50% 50%;
        box-shadow:inset 0 0 120px rgba(0,0,0,.9),0 0 0 2px rgba(255,178,63,.08)"></div>`);
      cv = E.el(`<canvas width="${SW}" height="${SH}" style="position:absolute;left:0;top:0;width:${SW}px;height:${SH}px"></canvas>`);
      gl = E.el(`<canvas width="${SW / 2}" height="${SH / 2}" style="position:absolute;left:0;top:0;width:${SW}px;height:${SH}px;filter:blur(7px) brightness(1.5);mix-blend-mode:screen;opacity:.9"></canvas>`);
      scr.appendChild(cv); scr.appendChild(gl);
      const lab = (html, x, y) => { const el = E.el(`<div style="position:absolute;left:${x}px;top:${y}px;white-space:nowrap;opacity:0">${html}</div>`); scr.appendChild(el); return el };
      lab1 = lab(`<span style="font:500 24px ${MONO};letter-spacing:.1em;color:rgb(${C.amber})">FY26 SALES</span>&nbsp;&nbsp;<span style="font:600 44px ${DISP};color:rgb(${C.amber});text-shadow:0 0 14px rgba(${C.amber},.6)">${crore(p.fy26)}</span>`, BAR_X, BAR1_Y - 70);
      lab2 = lab(`<span style="font:500 24px ${MONO};letter-spacing:.1em;color:rgb(${C.pink})">THE PLASTIC PLANT</span>&nbsp;&nbsp;<span style="font:600 44px ${DISP};color:rgb(${C.white});text-shadow:0 0 16px rgba(${C.pink},.75)">≈ ${crore(p.revenue)} / YR</span>`, BAR_X, BAR2_Y - 70);
      lab3 = lab(`<span style="font:500 22px ${MONO};letter-spacing:.08em;color:rgba(${C.typeRGB},.7)">${E.esc(p.estTag.toUpperCase())} · ≈ A THIRD MORE</span>`, BAR_X, BAR2_Y + 64);
      scr.appendChild(E.el(`<div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.34) 0 2px,transparent 2px 4px);mix-blend-mode:multiply"></div>`));
      scr.appendChild(E.el(`<div style="position:absolute;inset:0;background:radial-gradient(ellipse 70% 75% at 50% 50%,transparent 60%,rgba(0,0,0,.65))"></div>`));
      layer.appendChild(scr);
      g = cv.getContext('2d'); gg = gl.getContext('2d');
      kick = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;font:500 24px ${MONO};letter-spacing:.08em;color:rgb(${C.amber});z-index:5;opacity:0;text-shadow:0 0 12px rgba(${C.amber},.6)">${E.esc(p.kicker)}</div>`);
      const head = (lines, accent) => lines.map((line, i) => E.el(`<div class="abs" style="left:72px;top:${sy(214 + i * 102)}px;font-family:${DISP};font-weight:600;font-size:88px;line-height:1;color:${C.type};z-index:5;white-space:nowrap;opacity:0">${
        E.esc(line).replace(accent, `<span style="color:rgb(${C.pink});text-shadow:0 0 22px rgba(${C.pink},.75),0 0 4px rgba(${C.pink},.9)">${accent}</span>`)}</div>`));
      h1 = head(p.head1, 'ferment'); h2 = head(p.head2, 'plastic');
      const subEl = txt => { const el = E.el(`<div class="abs" style="left:72px;width:820px;top:${sy(1068)}px;font:700 46px ${BODY};line-height:1.15;color:${C.type};z-index:5;text-wrap:balance"></div>`);
        el._w = txt.split(' ').map((w, i, all) => { const s = E.el(`<span style="opacity:0">${E.esc(w)}</span>`); el.appendChild(s); if (i < all.length - 1) el.appendChild(document.createTextNode(' ')); return s }); return el };
      subs = p.subs.map(subEl);
      const tag = (txt, col) => E.el(`<div class="abs" style="font:500 24px ${MONO};letter-spacing:.1em;color:rgb(${col});z-index:6;opacity:0;white-space:nowrap;text-shadow:0 0 10px rgba(${col},.7)">${E.esc(txt)}</div>`);
      tagS = tag(p.sugarTag, C.amber); tagA = tag(p.acidTag, C.pink);
      [kick, ...h1, ...h2, ...subs, tagS, tagA].forEach(el => layer.appendChild(el));
    },
    render(t) {
      if (!sampled && !sample()) return;
      const tt = t - T0;
      E.css(kick, { opacity: String(out(E.P(t, INTRO + .15, INTRO + .5))) });
      const sw = E.P(t, at.step2 - .1, at.step2 + .12), jit = sw > 0 && sw < 1 ? Math.sin(tt * 190) * 14 : 0;
      h1.forEach((el, i) => { const k = out(E.P(t, INTRO + .25 + i * .25, INTRO + .65 + i * .25)); E.css(el, { opacity: String(k * (1 - sw)), transform: `translateX(${(1 - k) * -40 + jit}px)` }) });
      h2.forEach(el => E.css(el, { opacity: String(sw), transform: `translateX(${-jit}px)` }));
      const starts = [at.sub1, at.sub2, at.step2 + .15, at.worth + .2], ends = [at.sub2, at.step2, at.worth + .2, 1e9];
      subs.forEach((el, n) => { const off = E.P(t, ends[n] - .16, ends[n]); el._w.forEach((w, i) => E.css(w, { opacity: String(out(E.P(t, starts[n] + i * .075, starts[n] + .2 + i * .075)) * (1 - off)) })) });
      const ks = out(E.P(t, at.dots + .5, at.dots + .8)) * (1 - E.P(t, at.acid - .2, at.acid));
      E.css(tagS, { left: (BOWL.x - 70) + 'px', top: (BOWL.y - 128) + 'px', opacity: String(ks) });
      const ka = out(E.P(t, at.acid, at.acid + .3)) * (1 - E.P(t, at.step2 - .2, at.step2));
      E.css(tagA, { left: (BOWL.x - 110) + 'px', top: (BOWL.y - 128) + 'px', opacity: String(ka) });
      const kon = E.P(t, INTRO, INTRO + .34), open = E.bez(.7, 0, .2, 1)(kon);
      E.css(scr, { transform: `scaleY(${.008 + .992 * open}) scaleX(${.92 + .08 * Math.min(1, kon * 3)})`, filter: `brightness(${1 + 2.2 * (1 - open) + (sw > 0 && sw < 1 ? .8 : 0)})` });
      g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#060304'; g.fillRect(0, 0, SW, SH);
      const rollY = (E.P(t, at.roll, at.roll + .6)) * (SH + 160) - 80, inRoll = t > at.roll && t < at.roll + .6;
      const flick = .93 + .07 * Math.sin(tt * 47) * Math.sin(tt * 13);
      const fadeImg = 1 - E.P(t, at.chain, at.chain + .5);
      // STEP 1: the dot matrix (pink where the bacteria passed)
      if (fadeImg > 0) for (let r = 0; r < ROWS; r++) {
        const appear = at.dots + .7 * r / ROWS, ka2 = E.P(t, appear, appear + .12);
        if (ka2 <= 0) continue;
        const dyRoll = inRoll ? Math.max(0, 1 - Math.abs(r * PITCH - rollY) / 40) : 0;
        for (let c = 0; c < COLS; c++) {
          const i = r * COLS + c, L = sampled[i]; if (L < .04) continue;
          const kp = E.P(t, tc[i], tc[i] + .35), col = kp > 0 ? C.amber.map((a, q) => a + (C.pink[q] - a) * kp) : C.amber;
          const rad = (.8 + 2.7 * L) * ka2 * (1 + .5 * Math.sin(Math.PI * Math.min(1, kp)) * (kp > 0 && kp < 1 ? 1 : 0));
          const x = c * PITCH + PITCH / 2 + dyRoll * 14 * Math.sin(r * 1.7 + tt * 30), y = r * PITCH + PITCH / 2;
          g.fillStyle = `rgba(${col[0] | 0},${col[1] | 0},${col[2] | 0},${(.45 + .55 * L) * flick * fadeImg})`;
          g.beginPath(); g.arc(x, y, rad, 0, 6.283); g.fill();
        }
      }
      const kb = E.P(t, at.bugs, at.bugs + .3) * (1 - E.P(t, B1() + .1, B1() + .5));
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
      // STEP 2: acid dots fly into chains (linked beads), the chains snap into pellets, the pellets give way to the readout
      const kch = E.P(t, at.chain, at.chain + 1.0), kpel = snap(E.P(t, at.pellets, at.pellets + .35)), kw = E.P(t, at.worth, at.worth + .9);
      const fadePel = 1 - E.P(t, at.worth - .1, at.worth + .35);
      if (kch > 0 && beads && fadePel > 0) {
        g.lineWidth = 3; g.strokeStyle = `rgba(${C.pink},${.85 * (1 - Math.min(1, kpel)) * fadePel})`;
        for (let k = 1; k < beads.length; k++) {
          const a = beads[k - 1], b = beads[k]; if (a.row !== b.row || (a.pel !== b.pel && kpel > 0)) continue;
          if (fly(E.P(kch, a.h * .5, a.h * .5 + .5)) < .95 || fly(E.P(kch, b.h * .5, b.h * .5 + .5)) < .95) continue;
          g.beginPath(); g.moveTo(a.tx, a.ty); g.lineTo(b.tx, b.ty); g.stroke();
        }
        for (const b of beads) {
          const k = fly(E.P(kch, b.h * .5, b.h * .5 + .5));
          let x = b.x0 + (b.tx - b.x0) * k; const y = b.y0 + (b.ty - b.y0) * k;
          const pc = CH_X0 + (b.pel * PER_PELLET + (PER_PELLET - 1) / 2) * CH_DX;
          x += (pc - x) * Math.min(1, kpel);
          const kk = Math.min(1, kpel), col = C.pink.map((a, q) => a + (C.white[q] - a) * kk);
          g.fillStyle = `rgba(${col[0] | 0},${col[1] | 0},${col[2] | 0},${fadePel * flick})`;
          g.beginPath(); g.arc(x, y, 4.2 + kk * 1.5, 0, 6.283); g.fill();
        }
        if (kpel > .6) for (let r = 0; r < CH_ROWS; r++) for (let q = 0; q < Math.floor(PER_ROW / PER_PELLET); q++) {
          const cx = CH_X0 + (q * PER_PELLET + (PER_PELLET - 1) / 2) * CH_DX, cy = CH_Y0 + r * CH_DY;
          g.save(); g.globalAlpha = Math.min(1, (kpel - .6) / .4) * fadePel; g.translate(cx, cy); g.beginPath(); g.roundRect(-26, -13, 52, 26, 13);
          g.fillStyle = `rgba(${C.white},.92)`; g.fill(); g.strokeStyle = `rgba(${C.pink},.9)`; g.lineWidth = 2.5; g.stroke(); g.restore();
        }
      }
      // the readout: dot-matrix bars on the CRT, FY26 sales full, the plant ≈ a third
      if (kw > 0) {
        const bar = (y, wFrac, col, k) => {
          const n = Math.floor(Math.floor(BAR_W * wFrac / 10) * Math.min(1, k));
          g.fillStyle = `rgba(${col},${.95 * flick})`;
          for (let c = 0; c < n; c++) for (let r = 0; r < 4; r++) { g.beginPath(); g.arc(BAR_X + c * 10 + 5, y + r * 10 + 5, 3.6, 0, 6.283); g.fill() }
        };
        bar(BAR1_Y, 1, C.amber, out(E.P(kw, 0, .55)));
        bar(BAR2_Y, p.revenue.value / p.fy26.value, C.white, out(E.P(kw, .45, .8)));
      }
      E.css(lab1, { opacity: String(out(E.P(kw, .05, .35))) }); E.css(lab2, { opacity: String(out(E.P(kw, .45, .7))) }); E.css(lab3, { opacity: String(out(E.P(kw, .7, 1))) });
      if (inRoll) { const gr = g.createLinearGradient(0, rollY - 50, 0, rollY + 50); gr.addColorStop(0, 'rgba(255,240,220,0)'); gr.addColorStop(.35, 'rgba(255,240,220,.08)'); gr.addColorStop(.5, 'rgba(255,240,220,.16)'); gr.addColorStop(.65, 'rgba(255,240,220,.08)'); gr.addColorStop(1, 'rgba(255,240,220,0)'); g.fillStyle = gr; g.fillRect(0, rollY - 50, SW, 100) }
      gg.setTransform(.5, 0, 0, .5, 0, 0); gg.clearRect(0, 0, SW, SH); gg.drawImage(cv, 0, 0);
    },
  };
});
