// @shot {"props": ["company", "name", "ticker", "figure", "stake"], "optional": ["kinetic", "aroll"], "anchors": ["in", "name", "alt", "declared", "figure", "figEnd", "stake", "stakeEnd"]}
// ShadowShow — S1 hook in a SHADOW-THEATRE language (studio/design-languages.json "shadow-theatre"): the 140% headline is
// a shadow, much bigger than the thing that casts it. A backlit marigold cloth in a petrol-black theatre, one oil lamp behind
// it. Every word is a leather puppet (Fraunces Black at a sturdy optical size, pierced lamp-holes, riveted joints, sticks) and lives only as its
// shadow: carried from the lamp to the cloth it shrinks from a vast soft haze to a hard edge (the leader is depth, nothing
// travels across the frame). EAAA is pressed on the cloth at frame 0, its three A's nod on "Alternatives", it is drawn back
// into a soft giant on "declared"; 140% arrives out of depth and lands whole on "one", then swells as it is pulled toward
// the lamp (the hype); DIVIDEND is smacked flat against the cloth (the one whole-word impact: the cloth bellies, rings of
// lamplight run out, every shadow on the cloth shivers); exit: the lamp draws back, shadows tighten toward true size, the hot
// core opens into an even pale wash. Exit pose for the explainer: mod.pose140(t) / mod.el140 (notes.md "S1 exit pose").
// Shadow physics: lamp at distance D behind the cloth, a puppet at z in front of the lamp → shadow scale m = D/(D-z),
// shadow centre = L + (P-L)·m, penumbra blur ∝ (m-1).
// Money cue (critic loop 1): on "declared" a pierced leather ₹ coin is swung past the lamp (its giant shadow eclipses the core,
// the flame gutters twice, 0.15 s apart) and lands sharp under the stage by ~2.0 s: the 140% is of rupees. No figure on it.
'use strict';
E.shot('ShadowShow', ctx => {
  const { props: p, at, cam } = ctx;
  const N = ctx.next ? ctx.next.at.in : at.stakeEnd + 0.15;
  // tokens from color.json (hook): ground #0A2E2E -> #061C1D -> #020A0B · accent #FFB627 (the lit cloth, the coin-gold
  // thread) · type #F6F1E4 (lamp core, billing). counter #D2465E is the explainer's; not used in the hook.
  const C = { g0: '#0A2E2E', g1: '#061C1D', g2: '#020A0B', accent: '#FFB627', type: '#F6F1E4',
    g0RGB: '10,46,46', g1RGB: '6,28,29', g2RGB: '2,10,11', accentRGB: '255,182,39', typeRGB: '246,241,228' };
  // curves (studio/easing-library.json): glide-settle (contact), snap-land (out of depth onto the cloth), heavy-stop (drawn
  // back), quick-standard (nods), accel-push (the smack into the cloth), impact-pop (the cloth's belly), line-slide (billing)
  const glide = E.bez(.2, 0, 0, 1), land = E.bez(.08, .55, .2, 1), heavy = E.bez(.65, 0, .3, 1), quick = E.bez(.4, 0, .2, 1);
  const accel = E.bez(.32, 0, .67, 0), pop = E.bez(.34, 1.3, .64, 1), line = E.bez(.25, .8, .25, 1);
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const FR = 'Fraunces, "DM Serif Display", Georgia, serif';
  const S = { x0: 40, y0: 352, x1: 1040, y1: 1214 };              // the cloth screen (world px)
  const LAMP = { x: 586, y: 690 };                                  // the oil lamp behind the cloth, right of centre
  const KB = 22;                                                    // penumbra: blur px per unit of (m - 1)
  const FIG = String(p.figure.display);                             // "140%" from figures:dividend_pct_face — never typed
  const T_DIV = at.stake, T_EXIT0 = Math.min(at.stakeEnd - 0.13, N - 0.28), T_EXIT1 = N + 0.02;

  // flame: stepped noise, one new target every 0.07–0.13 s, eased between (a change on every step, never a strobe)
  const steps = [0]; for (let i = 0; steps[i] < 8; i++) steps.push(steps[i] + 0.07 + 0.06 * hash(i * 3.1 + 9));
  const flame = (t, ch) => {
    let i = 0; while (i < steps.length - 2 && steps[i + 1] <= t) i++;
    const k = E.clamp((t - steps[i]) / (steps[i + 1] - steps[i]), 0, 1), s = k * k * (3 - 2 * k);
    return E.lerp(hash(i * 7.7 + ch * 31), hash((i + 1) * 7.7 + ch * 31), s);
  };
  const decay = (t, t0, tau) => t < t0 ? 0 : Math.exp(-(t - t0) / tau);
  // the flame gutters: a 0.02 s duck and a ~0.055 s recovery (the flicker pair on "declared", a small one mid-swell)
  const pulse = (t, t0) => t < t0 - 0.02 ? 0 : t < t0 ? (t - t0 + 0.02) / 0.02 : Math.exp(-(t - t0) / 0.055);
  const T_C = at.declared, T_CL = at.declared + 0.15;               // coin eclipse peak · coin lands sharp
  const COIN = { x: 478, y: 1106, d: 180 };                          // its rest spot on the cloth, under DIVIDEND
  const gutter = t => 0.42 * pulse(t, T_C) + 0.34 * pulse(t, T_CL) + 0.16 * pulse(t, at.figure + 0.5);

  let cloth, box, rods, heads, bill, tick, ready = false;
  const PUP = {};

  // one leather piece: the glyph filled in shadow-black, a chain of pierced lamp-holes down the middle of every stroke (the
  // tooling of a leather shadow puppet), a rivet ring at its pin. Drawn at a small font size and scaled up, so Fraunces'
  // optical size stays sturdy (no display hairlines to vanish in the penumbra).
  const OPS = 20;
  function cutPiece(txt, fs, holeR, seed, pin) {
    const k = fs / OPS, font = `900 ${OPS}px ${FR}`;
    const mg = document.createElement('canvas').getContext('2d'); mg.font = font;
    const mt = mg.measureText(txt), pad = 8;
    const asc = mt.actualBoundingBoxAscent * k, desc = Math.max(0, mt.actualBoundingBoxDescent) * k, l = mt.actualBoundingBoxLeft * k, r = mt.actualBoundingBoxRight * k;
    const w = Math.ceil(l + r + pad * 2), h = Math.ceil(asc + desc + pad * 2);
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    const g = cv.getContext('2d'); g.font = font; g.fillStyle = C.g2;
    g.setTransform(k, 0, 0, k, pad + l, pad + asc); g.fillText(txt, 0, 0); g.setTransform(1, 0, 0, 1, 0, 0);
    const d = g.getImageData(0, 0, w, h).data, A = (x, y) => (x < 0 || y < 0 || x >= w || y >= h) ? 0 : d[((y | 0) * w + (x | 0)) * 4 + 3];
    // depth of every inside point (largest ring that stays inside), then holes greedily along the deepest line of each stroke
    const R0 = holeR + fs * 0.028, cand = [];
    for (let y = pad; y < h - pad; y += 4) for (let x = pad; x < w - pad; x += 4) {
      if (A(x, y) < 250) continue;
      let dep = 0;
      for (let rr = R0; rr < fs * 0.2; rr += 3) {
        let ok = true; for (let q = 0; q < 16 && ok; q++) { const a = q / 16 * 6.283; if (A(x + Math.cos(a) * rr, y + Math.sin(a) * rr) < 250) ok = false }
        if (!ok) break; dep = rr;
      }
      if (dep >= R0) cand.push([x, y, dep]);
    }
    cand.sort((a, b) => b[2] - a[2] || a[1] - b[1] || a[0] - b[0]);
    const holes = [], gap = holeR * 3.4;
    for (const c of cand) if (holes.every(o => (o[0] - c[0]) ** 2 + (o[1] - c[1]) ** 2 > gap * gap)) holes.push(c);
    const px = pad + l + (pin ? pin[0] * (l + r) : 0), py = pad + asc * (pin ? pin[1] : 1);
    g.globalCompositeOperation = 'destination-out';
    holes.forEach(([x, y], i) => { if (pin && (x - px) ** 2 + (y - py) ** 2 < (fs * 0.09) ** 2) return; g.beginPath(); g.arc(x, y, holeR * (hash(i + seed) > 0.42 ? 1 : 0.55), 0, 6.283); g.fill() });
    if (pin) { g.beginPath(); g.arc(px, py, fs * 0.032, 0, 6.283); g.fill(); g.globalCompositeOperation = 'source-over'; g.fillStyle = C.g2; g.beginPath(); g.arc(px, py, fs * 0.016, 0, 6.283); g.fill() }
    g.globalCompositeOperation = 'source-over';
    return { cv, w, h, ox: pad + l, oy: pad + asc, adv: mt.width * k, asc, px, py };
  }

  // a puppet = pieces on one baseline, drawn into its own canvas each frame (joints rotate), shown as a shadow by CSS
  function makePuppet(id, parts, width, fs0, holeR, rodsAt) {
    const mg = document.createElement('canvas').getContext('2d'); mg.font = `900 ${OPS}px ${FR}`;
    const full = parts.map(q => q.t).join(''), fs = OPS * width / mg.measureText(full).width, k = fs / OPS;
    let x = 0; const pieces = parts.map((q, i) => { const pc = cutPiece(q.t, fs, holeR, i * 13 + id.length, q.pin); pc.x = x; x += mg.measureText(q.t).width * k; return pc });
    const asc = Math.max(...pieces.map(q => q.asc)), pad = 46;
    const W = Math.ceil(x + pad * 2), H = Math.ceil(asc * 1.04 + pad * 2);
    const el = E.el(`<canvas class="abs" data-asset="puppet-${id}" width="${W}" height="${H}" style="left:0;top:0;width:${W}px;height:${H}px;transform-origin:50% 50%;opacity:0;will-change:transform,filter"></canvas>`);
    return { id, el, g: el.getContext('2d'), W, H, pad, base: pad + asc, pieces, fs, rodsAt, asc };
  }
  function drawPuppet(P, rots) {
    const g = P.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, P.W, P.H);
    P.pieces.forEach((pc, i) => {
      g.save(); g.translate(P.pad + pc.x - pc.ox + pc.px, P.base - pc.oy + pc.py); g.rotate(rots[i] || 0);
      g.drawImage(pc.cv, -pc.px, -pc.py); g.restore();
    });
  }
  // the ₹ coin: a leather disc, a ring of lamp-holes inside the rim, the ₹ cut clean through (lamplight shows it), a pin at its
  // foot for the stick. Drawn once; the flight is CSS (scale = shadow size, blur = penumbra) like the word puppets.
  function makeCoin(d) {
    const pad = 46, W = Math.ceil(d + pad * 2), r = d / 2, c = W / 2;
    const el = E.el(`<canvas class="abs" data-asset="puppet-rupee-coin" width="${W}" height="${W}" style="left:0;top:0;width:${W}px;height:${W}px;transform-origin:50% 50%;opacity:0;will-change:transform,filter"></canvas>`);
    const g = el.getContext('2d');
    g.fillStyle = C.g2; g.beginPath(); g.arc(c, c, r, 0, 6.283); g.fill();
    g.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283; g.beginPath(); g.arc(c + Math.cos(a) * r * 0.86, c + Math.sin(a) * r * 0.86, i % 2 ? 2.6 : 4.2, 0, 6.283); g.fill() }
    // ₹: two bars, the shoulder, the leg (unit box ±0.5, scaled to 0.98 r)
    const u = r * 0.98, X = v => c + v * u, Y = v => c + 0.02 * u + v * u;
    g.lineWidth = u * 0.13; g.lineCap = 'butt'; g.lineJoin = 'miter';
    g.beginPath(); g.moveTo(X(-0.3), Y(-0.42)); g.lineTo(X(0.32), Y(-0.42));
    g.moveTo(X(-0.3), Y(-0.19)); g.lineTo(X(0.32), Y(-0.19));
    g.moveTo(X(-0.12), Y(-0.42)); g.bezierCurveTo(X(0.27), Y(-0.42), X(0.27), Y(0.03), X(-0.12), Y(0.03)); g.lineTo(X(-0.3), Y(0.03));
    g.lineTo(X(0.2), Y(0.47)); g.stroke();
    g.beginPath(); g.arc(c, c + r * 0.86, r * 0.07, 0, 6.283); g.fill();
    g.globalCompositeOperation = 'source-over'; g.fillStyle = C.g2; g.beginPath(); g.arc(c, c + r * 0.86, r * 0.035, 0, 6.283); g.fill();
    return { id: 'coin', el, g, W, H: W, pad, asc: d, rodsAt: [0.5], rodY: r * 0.86, jx: 0, jy: 0 };
  }

  // shadow on the cloth of a puppet whose resting (z = 0) centre is (hx, hy): m, blur, opacity, rotation, shiver
  function place(P, hx, hy, m, o, rot, dx, skew, fx) {
    const sx = LAMP.x + (hx - LAMP.x) * m + (1 - m) * P.jx + (dx || 0), sy = LAMP.y + (hy - LAMP.y) * m + (1 - m) * P.jy;
    const b = Math.min(36, KB * Math.max(0, m - 1));
    E.css(P.el, { opacity: String(o), filter: b > 0.15 ? `blur(${b.toFixed(2)}px)` : 'none',
      transform: `translate(${(sx - P.W / 2 - S.x0).toFixed(2)}px,${(sy - P.H / 2 - S.y0).toFixed(2)}px) rotate(${rot || 0}rad) skewX(${skew || 0}deg) scale(${(m * (fx || 1)).toFixed(4)},${m.toFixed(4)})` });
    P.state = { sx, sy, m, b, o, rot: rot || 0 };
  }

  function init() {
    if (!document.fonts || !document.fonts.check(`900 200px ${FR}`)) return false;
    PUP.eaaa = makePuppet('eaaa', [{ t: 'E' }, { t: 'A', pin: [0.16, 0.9] }, { t: 'A', pin: [0.16, 0.9] }, { t: 'A', pin: [0.16, 0.9] }], 700, 300, 6, [0.16, 0.84]);
    const f = FIG.match(/^(.*?)(%?)$/);
    PUP.fig = makePuppet('figure', f[2] ? [{ t: f[1] }, { t: '%', pin: [0.24, 0.16] }] : [{ t: FIG }], 660, 300, 6, [0.3, 0.86]);
    PUP.div = makePuppet('dividend', [{ t: String(p.stake) }], 780, 200, 4.5, [0.2, 0.74]);
    PUP.coin = makeCoin(COIN.d);
    for (const P of Object.values(PUP)) { P.jx = 0; P.jy = 0; box.appendChild(P.el) }
    box.appendChild(rods);
    return (ready = true);
  }

  // cloth weave + the audience row are drawn once
  function weave() {
    const cv = document.createElement('canvas'); cv.width = 1000; cv.height = 862; const g = cv.getContext('2d');
    for (let y = 0; y < 862; y += 3) { g.fillStyle = `rgba(${C.g2RGB},${0.035 + 0.03 * hash(y)})`; g.fillRect(0, y, 1000, 1) }
    for (let x = 0; x < 1000; x += 3) { g.fillStyle = `rgba(${C.g2RGB},${0.025 + 0.025 * hash(x + 99)})`; g.fillRect(x, 0, 1, 862) }
    for (let i = 0; i < 1600; i++) { g.fillStyle = `rgba(${C.typeRGB},${0.05 * hash(i + 5)})`; g.fillRect(hash(i) * 1000, hash(i + 77) * 862, 2, 1) }
    // two slack folds toward the lower ties
    const f1 = g.createLinearGradient(0, 862, 260, 560); f1.addColorStop(0, `rgba(${C.g2RGB},.20)`); f1.addColorStop(1, `rgba(${C.g2RGB},0)`);
    g.fillStyle = f1; g.beginPath(); g.moveTo(0, 862); g.lineTo(0, 700); g.lineTo(240, 862); g.fill();
    const f2 = g.createLinearGradient(1000, 862, 740, 560); f2.addColorStop(0, `rgba(${C.g2RGB},.20)`); f2.addColorStop(1, `rgba(${C.g2RGB},0)`);
    g.fillStyle = f2; g.beginPath(); g.moveTo(1000, 862); g.lineTo(1000, 700); g.lineTo(760, 862); g.fill();
    return cv;
  }
  let WEAVE;

  function drawWorld(t, lampK, exitK) {
    const g = cloth.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    const fl = flame(t, 1), lx = LAMP.x + (flame(t, 2) - 0.5) * 7, ly = LAMP.y + (flame(t, 3) - 0.5) * 11;
    // theatre: petrol falloff to true black corners, the cloth's spill on the walls and the floor
    const bg = g.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, C.g1); bg.addColorStop(0.45, C.g0); bg.addColorStop(1, C.g2);
    g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
    const spill = g.createRadialGradient(540, 783, 200, 540, 783, 1150);
    spill.addColorStop(0, `rgba(${C.accentRGB},${(0.20 + 0.05 * fl) * (1 - 0.6 * exitK)})`); spill.addColorStop(1, `rgba(${C.accentRGB},0)`);
    g.fillStyle = spill; g.fillRect(0, 0, 1080, 1920);
    const vig = g.createRadialGradient(540, 860, 520, 540, 860, 1250); vig.addColorStop(0, `rgba(${C.g2RGB},0)`); vig.addColorStop(1, `rgba(${C.g2RGB},${0.85 + 0.12 * exitK})`);
    g.fillStyle = vig; g.fillRect(0, 0, 1080, 1920);
    // floor: the glow that escapes under the cloth, and its smear on the boards
    const fy = S.y1 + 16, fg = g.createRadialGradient(LAMP.x, fy, 10, LAMP.x, fy, 640);
    fg.addColorStop(0, `rgba(${C.accentRGB},${(0.42 + 0.1 * fl) * (1 - 0.5 * exitK)})`); fg.addColorStop(0.35, `rgba(${C.accentRGB},${0.12 * (1 - 0.5 * exitK)})`); fg.addColorStop(1, `rgba(${C.accentRGB},0)`);
    g.save(); g.translate(0, fy); g.scale(1, 0.32); g.translate(0, -fy); g.fillStyle = fg; g.fillRect(0, fy - 700, 1080, 1400); g.restore();
    // the cloth itself
    g.save(); g.beginPath(); g.rect(S.x0, S.y0, S.x1 - S.x0, S.y1 - S.y0); g.clip();
    g.fillStyle = C.accent; g.fillRect(S.x0, S.y0, S.x1 - S.x0, S.y1 - S.y0);
    const R = 820 * (1 + 0.85 * lampK);
    const core = g.createRadialGradient(lx, ly, 0, lx, ly, R * 0.34);
    const ca = (0.85 + 0.07 * fl) * (1 - 0.55 * lampK);
    core.addColorStop(0, `rgba(${C.typeRGB},${ca})`); core.addColorStop(0.35, `rgba(${C.typeRGB},${ca * 0.5})`); core.addColorStop(1, `rgba(${C.typeRGB},0)`);
    g.fillStyle = core; g.fillRect(S.x0, S.y0, S.x1 - S.x0, S.y1 - S.y0);
    const fall = g.createRadialGradient(lx, ly, R * 0.3, lx, ly, R);
    const fa = (0.86 - 0.08 * fl) * (1 - 0.62 * lampK);
    fall.addColorStop(0, `rgba(${C.g2RGB},0)`); fall.addColorStop(0.55, `rgba(${C.g0RGB},${fa * 0.45})`); fall.addColorStop(1, `rgba(${C.g2RGB},${fa})`);
    g.fillStyle = fall; g.fillRect(S.x0, S.y0, S.x1 - S.x0, S.y1 - S.y0);
    if (lampK > 0) { g.fillStyle = `rgba(${C.typeRGB},${0.26 * lampK})`; g.fillRect(S.x0, S.y0, S.x1 - S.x0, S.y1 - S.y0) }   // the even pale wash
    const gu = gutter(t); if (gu > 0.004) { g.fillStyle = `rgba(${C.g1RGB},${gu.toFixed(3)})`; g.fillRect(S.x0, S.y0, S.x1 - S.x0, S.y1 - S.y0) }   // the flame ducks
    // the cloth catches the hits: a bright belly at the point of contact, rings of lamplight running out through the weave
    for (const h of HITS) {
      const dt = t - h.t; if (dt < 0 || dt > 0.7) continue;
      const bell = h.amp * 0.55 * decay(t, h.t, 0.11);
      if (bell > 0.005) { const bl = g.createRadialGradient(h.x, h.y, 0, h.x, h.y, 330); bl.addColorStop(0, `rgba(${C.typeRGB},${bell})`); bl.addColorStop(1, `rgba(${C.typeRGB},0)`); g.fillStyle = bl; g.fillRect(S.x0, S.y0, 1000, 862) }
      for (let k = 0; k < 3; k++) {
        const rr = 2000 * Math.pow(Math.max(0, dt - k * 0.06), 0.8); if (rr < 8) continue;
        const a = h.amp * 0.42 * decay(t, h.t + k * 0.06, 0.2);
        if (a < 0.01) continue;
        const ring = g.createRadialGradient(h.x, h.y, Math.max(0, rr - 70), h.x, h.y, rr + 40);
        ring.addColorStop(0, `rgba(${C.g2RGB},0)`); ring.addColorStop(0.45, `rgba(${C.g2RGB},${a * 0.5})`); ring.addColorStop(0.7, `rgba(${C.typeRGB},${a})`); ring.addColorStop(1, `rgba(${C.typeRGB},0)`);
        g.fillStyle = ring; g.fillRect(S.x0, S.y0, 1000, 862);
      }
    }
    g.globalAlpha = 0.9; g.drawImage(WEAVE, S.x0, S.y0); g.globalAlpha = 1;
    g.restore();
    // frame: lashed bamboo posts and a dark valance, lit on their inner edge by the cloth
    g.fillStyle = C.g2; g.fillRect(S.x0 - 22, S.y0 - 30, 22, 1000); g.fillRect(S.x1, S.y0 - 30, 22, 1000);
    g.fillRect(S.x0 - 22, S.y0 - 30, S.x1 - S.x0 + 44, 30); g.fillRect(S.x0 - 22, S.y1, S.x1 - S.x0 + 44, 14);
    g.fillStyle = `rgba(${C.accentRGB},${0.34 * (1 - 0.5 * exitK)})`;
    g.fillRect(S.x0 - 3, S.y0, 3, S.y1 - S.y0); g.fillRect(S.x1, S.y0, 3, S.y1 - S.y0); g.fillRect(S.x0, S.y1, S.x1 - S.x0, 3);
    for (let i = 0; i < 8; i++) {                                    // the ties that hold the cloth to the posts
      const yy = S.y0 + 50 + i * 112; g.strokeStyle = C.g2; g.lineWidth = 3;
      g.beginPath(); g.moveTo(S.x0 - 14, yy); g.lineTo(S.x0 + 9, yy + 7); g.stroke(); g.beginPath(); g.moveTo(S.x1 + 14, yy); g.lineTo(S.x1 - 9, yy + 7); g.stroke();
    }
  }

  const HITS = [];
  return {
    z: 6,
    win: [-1e9, N + 0.4],
    // one push from frame 0, a short step forward with the smack on DIVIDEND, zoom never reverses (studio/CAMERA.md)
    keys: [[0, 478, 860, 1.0], [T_DIV - 0.02, 478, 860, 1.045], [T_DIV + 0.07, 478, 860, 1.072], [N, 478, 860, 1.085]],
    fast: [],
    events: [0, at.name, 0.4, at.alt, at.alt + 0.08, at.alt + 0.16, T_C - 0.1, T_C, T_CL, at.figure - 0.16, at.figure, at.figure + 0.3, at.figure + 0.5, T_DIV - 0.07, T_DIV, T_DIV + 0.2, T_EXIT0, N],
    capModes: [[0, N + 0.40, 'dark']],   // the turn: the theatre stays dark around the closing coin rim; the ledger paper floods out from the landed coin and owns the caption band from N + 0.40 (explainer-director, fix loop 1)
    build() {
      cloth = E.el(`<canvas class="abs" data-asset="lamp-cloth" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
      box = E.el(`<div class="abs" style="left:${S.x0}px;top:${S.y0}px;width:${S.x1 - S.x0}px;height:${S.y1 - S.y0}px;overflow:hidden"></div>`);
      rods = E.el(`<canvas class="abs" width="${S.x1 - S.x0}" height="${S.y1 - S.y0}" style="left:0;top:0;width:${S.x1 - S.x0}px;height:${S.y1 - S.y0}px"></canvas>`);
      // the company, billed above the stage
      bill = E.el(`<div class="abs" style="left:70px;top:254px;width:817px;text-align:center;font-family:Inter,sans-serif;font-weight:600;font-size:34px;letter-spacing:.2em;line-height:1;color:${C.type};white-space:nowrap">${E.esc(p.name)}</div>`);
      tick = E.el(`<div class="abs" style="left:70px;top:298px;width:817px;text-align:center;font-family:Inter,sans-serif;font-weight:600;font-size:24px;letter-spacing:.26em;line-height:1;color:${C.accent};white-space:nowrap">${E.esc(p.ticker)}</div>`);
      // a row of heads in front of the stage (near, so soft and dark, rimmed by the cloth's light)
      heads = E.el(`<canvas class="abs" data-asset="audience-row" width="1180" height="420" style="left:-50px;top:1560px;width:1180px;height:420px;filter:blur(7px)"></canvas>`);
      const hg = heads.getContext('2d');
      [[90, 250, 1.0], [300, 205, 1.12], [520, 262, 0.94], [740, 214, 1.08], [960, 240, 1.0], [1130, 228, 1.05]].forEach(([x, y, s]) => {
        hg.fillStyle = `rgba(${C.accentRGB},.22)`; hg.beginPath(); hg.ellipse(x, y - 5, 64 * s, 82 * s, 0, 0, 6.283); hg.fill();
        hg.fillStyle = C.g2; hg.beginPath(); hg.ellipse(x, y + 4, 64 * s, 82 * s, 0, 0, 6.283); hg.fill();
        hg.beginPath(); hg.ellipse(x, y + 210 * s, 170 * s, 120 * s, 0, 0, 6.283); hg.fill();
      });
      const loader = E.el(`<div class="abs" style="left:-2000px;top:0;font-family:${FR};font-weight:900;font-size:40px;opacity:0">${E.esc(FIG)}</div>`);
      if (document.fonts && document.fonts.load) document.fonts.load(`900 200px ${FR}`);
      WEAVE = weave();
      cam.append(cloth, box, bill, tick, heads, loader);
      HITS.push({ t: T_CL, x: COIN.x, y: COIN.y, amp: 0.3 }, { t: at.figure, x: 498, y: 610, amp: 0.32 }, { t: T_DIV, x: 478, y: 940, amp: 1 });
    },
    render(t) {
      if (!ready && !init()) return;
      const lampK = heavy(E.P(t, T_EXIT0, T_EXIT1)), exitK = lampK;
      const D = 1 + 0.55 * lampK;                                     // the lamp is drawn back from the cloth
      const mAt = (m0) => { const z = 1 - 1 / m0; return D / (D - z) };   // a puppet held at m0 (D = 1), seen with the lamp at D
      drawWorld(t, lampK, exitK);
      const jx = (flame(t, 2) - 0.5) * 7, jy = (flame(t, 3) - 0.5) * 11;
      for (const P of Object.values(PUP)) { P.jx = jx; P.jy = jy }
      const shiver = (t0, amp) => amp * 7 * decay(t, t0, 0.12) * Math.sin(6.283 * 13 * Math.max(0, t - t0));

      // --- EAAA: pressed onto the cloth at frame 0, named, nods, then drawn back into a soft giant on "declared"
      const E1 = PUP.eaaa;
      const press = glide(E.P(t, -0.22, 0.4)), back = heavy(E.P(t, at.declared, at.declared + 0.46));
      let mE = E.lerp(1.2, 1, press) + 0.55 * back;
      const sway = -0.04 * decay(t, at.name, 0.25) * Math.sin(6.283 * 1.7 * Math.max(0, t - at.name));
      const nod = i => { const t0 = at.alt + 0.08 * i; return -0.16 * (quick(E.P(t, t0, t0 + 0.1)) - glide(E.P(t, t0 + 0.1, t0 + 0.32))) };
      drawPuppet(E1, [0, nod(0), nod(1), nod(2)]);
      const oE = (0.95 - 0.45 * back - 0.3 * glide(E.P(t, at.figure, at.figure + 0.4))) * (1 - E.P(t, T_EXIT0, T_EXIT1));
      place(E1, 478, 640, mAt(mE), oE, sway, back < 0.02 ? shiver(at.figure, 0.2) : 0, 0);

      // --- 140%: out of the lamp's haze, whole, onto the cloth on "one"; swells toward the lamp (the hype); jolts on the smack
      const F = PUP.fig, tf = at.figure;
      const arrive = land(E.P(t, tf - 0.17, tf)), swell = quick(E.P(t, tf + 0.14, Math.min(at.figEnd, T_DIV) - 0.02));
      const jolt = 0.075 * decay(t, T_DIV, 0.1) * (t >= T_DIV ? 1 : 0);
      const mF0 = (t < tf ? E.lerp(3.1, 1, arrive) : 1 + 0.22 * swell) + jolt;
      const swing = (F.pieces.length > 1) ? (0.12 * decay(t, tf, 0.32) * Math.sin(6.283 * 2.3 * Math.max(0, t - tf)) - 0.1 * decay(t, tf + 0.3, 0.22) * Math.sin(6.283 * 2.8 * Math.max(0, t - tf - 0.3)) + 0.17 * decay(t, T_DIV, 0.3) * Math.sin(6.283 * 2.6 * Math.max(0, t - T_DIV))) : 0;
      drawPuppet(F, [0, swing]);
      const oF = t < tf - 0.17 ? 0 : E.lerp(0.42, 0.97, arrive);
      place(F, 498, 610, mAt(mF0), oF, 0, t < tf + 0.14 ? shiver(tf, 0.35) : 0, 0);

      // --- DIVIDEND: smacked flat against the cloth from behind (whole on its first frame), the cloth bellies, it shivers
      const V = PUP.div, smack = accel(E.P(t, T_DIV - 0.07, T_DIV));
      const belly = t >= T_DIV ? 0.05 * (1 - pop(E.P(t, T_DIV, T_DIV + 0.16))) : 0;
      const mV = (t < T_DIV ? E.lerp(1.5, 1, smack) : 1) + belly;
      drawPuppet(V, [0]);
      place(V, 478, 940, mV, t < T_DIV - 0.07 ? 0 : E.lerp(0.8, 0.97, smack), 0, shiver(T_DIV, 1), shiver(T_DIV, 1) * 0.18);

      // --- the ₹ coin: swung in close to the lamp on "declared" (a giant soft shadow eclipses the hot core: the flame gutters),
      // then carried onto the cloth and sharp 0.15 s later under the stage; it sways on its stick, shivers with every hit
      const K = PUP.coin, cIn = glide(E.P(t, T_C - 0.1, T_C)), cLand = land(E.P(t, T_C, T_CL));
      const mC = t < T_C ? E.lerp(4.2, 3.0, cIn) : E.lerp(3.0, 1, cLand);
      const hx = E.lerp(586, COIN.x, cLand), hy = E.lerp(735, COIN.y, cLand);
      const oC = t < T_C - 0.1 ? 0 : t < T_C ? E.lerp(0.55, 0.88, cIn) : E.lerp(0.88, 0.97, cLand);
      const rotC = 0.07 * decay(t, T_CL, 0.35) * Math.sin(6.283 * 2.2 * Math.max(0, t - T_CL)) + 0.018 * Math.sin(t * 2.1) + 0.05 * decay(t, T_DIV + 0.04, 0.22) * Math.sin(6.283 * 3 * Math.max(0, t - T_DIV - 0.04));
      const flip = t < T_CL ? 0.55 + 0.45 * Math.abs(Math.cos(6.2832 * E.P(t, T_C - 0.1, T_CL))) : 1;   // turns on its stick in flight
      place(K, hx, hy, mC, oC, rotC, shiver(at.figure, 0.25) + shiver(T_DIV + 0.04, 0.8), 0, flip);

      // --- the puppeteers' sticks: from each joint down past the cloth's foot, softer as they lean away toward the hands
      const rg = rods.getContext('2d'); rg.setTransform(1, 0, 0, 1, 0, 0); rg.clearRect(0, 0, rods.width, rods.height);
      for (const P of [E1, F, V, K]) {
        const st = P.state; if (!st || st.o < 0.03) continue;
        for (let j = 0; j < P.rodsAt.length; j++) {
          const ux = (P.rodsAt[j] - 0.5) * (P.W - P.pad * 2), uy = P.rodY != null ? P.rodY : P.asc * 0.1;
          const c = Math.cos(st.rot), s = Math.sin(st.rot);
          const ax = st.sx + (c * ux - s * uy) * st.m - S.x0, ay = st.sy + (s * ux + c * uy) * st.m - S.y0;
          const lean = (P.rodsAt.length < 2 ? 0.06 : j ? 0.16 : -0.1) + 0.02 * Math.sin(t * 1.3 + j), bx = ax + lean * (S.y1 - S.y0 + 40 - ay), by = S.y1 - S.y0 + 40;
          rg.filter = `blur(${(1.2 + st.b * 0.6).toFixed(1)}px)`;
          rg.fillStyle = `rgba(${C.g2RGB},${0.9 * st.o})`;
          const w0 = 3.2 * st.m, w1 = 9 * st.m;
          rg.beginPath(); rg.moveTo(ax - w0, ay); rg.lineTo(ax + w0, ay); rg.lineTo(bx + w1, by); rg.lineTo(bx - w1, by); rg.closePath(); rg.fill();
        }
      }
      rg.filter = 'none';

      // --- billing: in by 0.3 s, dims a touch as the theatre sinks at the exit
      const bK = line(E.P(t, -0.14, 0.24)), tK = line(E.P(t, 0.04, 0.36));
      E.css(bill, { opacity: String(bK * (1 - 0.35 * exitK)), filter: `blur(${((1 - bK) * 8).toFixed(1)}px)`, transform: `translateY(${((1 - bK) * -14).toFixed(1)}px)` });
      E.css(tick, { opacity: String(tK * (1 - 0.35 * exitK)), filter: `blur(${((1 - tK) * 6).toFixed(1)}px)` });
      E.css(heads, { transform: `translateX(${(Math.sin(t * 0.9) * 4).toFixed(1)}px)`, opacity: String(1 - 0.2 * exitK) });
    },
    // the exit pose for the explainer-director: the 140% puppet's shadow (canvas element + its box in world px at time t)
    get el140() { return PUP.fig && PUP.fig.el },
    get elCoin() { return PUP.coin && PUP.coin.el },
    coinPose(t) { const st = PUP.coin && PUP.coin.state; return st ? { x: st.sx, y: st.sy, r: COIN.d / 2 * st.m, rot: st.rot, blur: st.b, opacity: st.o } : null },
    pose140(t) {
      const st = PUP.fig && PUP.fig.state; if (!st) return null;
      return { cx: st.sx, cy: st.sy, w: (PUP.fig.W - PUP.fig.pad * 2) * st.m, h: PUP.fig.asc * st.m, scale: st.m, blur: st.b, opacity: st.o, font: `900 ${PUP.fig.fs.toFixed(1)}px Fraunces`, color: C.g2 };
    },
  };
});
