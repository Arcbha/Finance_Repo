// Hall kit — the reel's world: the cold aisle of an AI datacentre at night, in one-point perspective. Server racks line
// both walls, every server's status LEDs glow (your IT stocks: green), the polished floor reflects them as streaks,
// fluorescent tubes run down the ceiling, haze hangs at the vanishing point. One motivated light source: a rotating
// red warning beacon at the far end of the aisle (the bond market's alarm). The palette is graded from the theme's
// own gain / loss / ink tokens: teal-green darkness that the alarm floods red; on the payoff the aisle splits (left
// wall red, right wall green) and a line of light runs down the floor to the viewer's feet.
// E.hall.draw(g, t, s) paints the sharp set (the signature); E.hall.soft(g, t, s) the same set out of focus (bokeh
// backplate for the other shots and the reel background). Every pixel is a pure function of t and s.
'use strict';
(() => {
  const VX = 540, VY = 760, F = 980;
  const FLOOR = -1.3, TOP = 0.92, CEIL = 1.75, A = 1.0, PITCH = 0.64, FAR = 24;
  const hash = (a, b = 0) => { const x = Math.sin(a * 127.1 + b * 311.7 + 17.3) * 43758.5453; return x - Math.floor(x) };
  const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  const rgba = (c, al) => `rgba(${c.map(v => Math.round(Math.max(0, Math.min(255, v)))).join(',')},${Math.max(0, Math.min(1, al)).toFixed(3)})`;
  const proj = (X, Y, Z) => [VX + F * X / Z, VY - F * Y / Z];
  let C = null, noise = null;
  const pal = () => C || (C = { gain: E.rgb('gainRGB'), loss: E.rgb('lossRGB'), ink: E.rgb('inkRGB'), acc: E.rgb('accentRGB'), blk: E.rgb('shadowRGB') });
  const sprites = {};
  const sprite = (key, c) => {
    if (sprites[key]) return sprites[key];
    const s = document.createElement('canvas'); s.width = s.height = 64; const q = s.getContext('2d');
    const r = q.createRadialGradient(32, 32, 0, 32, 32, 32);
    r.addColorStop(0, rgba(mix(c, [255, 255, 255], .7), 1)); r.addColorStop(.14, rgba(c, 1)); r.addColorStop(.42, rgba(c, .3)); r.addColorStop(1, rgba(c, 0));
    q.fillStyle = r; q.fillRect(0, 0, 64, 64); return sprites[key] = s;
  };
  const quad = (g, pts, fill) => { g.fillStyle = fill; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill() };

  // story marks from the timeline (signature anchors): when the alarm fires, when the aisle splits
  let M = null;
  const marks = () => {
    if (M) return M;
    const sh = (E.tl.shots || []).filter(s => s.type === 'AlarmHall');
    const a = sh.find(s => (s.props || {}).mode === 'alarm'), b = sh.find(s => (s.props || {}).mode === 'split');
    return M = { quake: a && a.at.quake != null ? a.at.quake : 1e9, split: b ? b.at.in : 1e9 };
  };
  const state = t => { const m = marks(); return { alarm: E.eOut(E.P(t, m.quake - 0.05, m.quake + 0.5)), split: E.P(t, m.split - 0.35, m.split + 0.05), quake: m.quake, splitAt: m.split } };
  // the light the scene throws on the title type: [r,g,b] (calm green → alarm red; split: red left, green right)
  const light = (t, side = 0) => {
    pal(); const s = state(t), calm = mix(C.gain, C.ink, .2);
    const base = mix(calm, C.loss, s.alarm);
    return s.split > 0 ? mix(base, side > 0 ? calm : C.loss, s.split) : base;
  };

  function draw(g, t, s) {
    pal();
    const al = s.alarm || 0, sp = s.split || 0, soft = !!s.soft;
    const calmH = mix(C.gain, C.ink, .22), redH = C.loss;
    const hzL = mix(mix(calmH, redH, al), redH, sp), hzR = mix(mix(calmH, redH, al), calmH, sp), hz = mix(hzL, hzR, .5);
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    // tinted darkness, brightest at the horizon
    const bg = g.createLinearGradient(0, 0, 0, 1920);
    bg.addColorStop(0, rgba(mix(C.blk, hz, .05), 1)); bg.addColorStop(.25, rgba(mix(C.blk, hz, .1), 1));
    bg.addColorStop(VY / 1920, rgba(mix(C.blk, hz, .26), 1)); bg.addColorStop(.62, rgba(mix(C.blk, hz, .13), 1)); bg.addColorStop(1, rgba(mix(C.blk, hz, .06), 1));
    g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
    if (sp > 0) {
      const l = g.createLinearGradient(0, 0, 1080, 0);
      l.addColorStop(0, rgba(redH, .2 * sp)); l.addColorStop(.48, rgba(redH, .04 * sp)); l.addColorStop(.52, rgba(calmH, .04 * sp)); l.addColorStop(1, rgba(calmH, .16 * sp));
      g.fillStyle = l; g.fillRect(0, 0, 1080, 1920);
    }
    const cam = s.cam || 0, off = ((cam % PITCH) + PITCH) % PITCH, base = Math.floor(cam / PITCH);
    // floor tiles: rails converging on the vanishing point + cross joints that pass under the camera
    g.lineWidth = soft ? 2 : 1.4;
    for (let X = -A; X <= A + 1e-6; X += A / 3) {
      const [x0, y0] = proj(X, FLOOR, 0.3), [x1, y1] = proj(X, FLOOR, FAR);
      g.strokeStyle = rgba(hz, .16); g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
    }
    const toff = ((cam % 0.6) + 0.6) % 0.6;
    for (let j = 0; j < 40; j++) {
      const Z = j * 0.6 - toff + 0.4; if (Z < 0.3) continue;
      const [x0, y] = proj(-A, FLOOR, Z), [x1] = proj(A, FLOOR, Z);
      g.strokeStyle = rgba(hz, .14 * Math.exp(-Z / 10)); g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke();
    }
    // ceiling tubes (cold light; the alarm cuts them)
    const lt = s.lights ?? 1, tube = mix(C.ink, calmH, .35), tof = ((cam % 1.3) + 1.3) % 1.3;
    if (lt > 0.01) for (const X of [-0.42, 0.42]) for (let j = 0; j < 20; j++) {
      const Z0 = j * 1.3 - tof + 0.5, Z1 = Z0 + 0.85; if (Z1 < 0.4) continue;
      const z0 = Math.max(0.35, Z0), fk = Math.exp(-Z0 / 9);
      quad(g, [proj(X - 0.05, CEIL, z0), proj(X + 0.05, CEIL, z0), proj(X + 0.05, CEIL, Z1), proj(X - 0.05, CEIL, Z1)], rgba(tube, lt * (.35 + .6 * fk)));
      quad(g, [proj(X - 0.3, CEIL, z0), proj(X + 0.3, CEIL, z0), proj(X + 0.3, CEIL, Z1), proj(X - 0.3, CEIL, Z1)], rgba(tube, lt * .07 * fk));
    }
    // cable trays above the racks
    for (const sd of [-1, 1]) {
      const [x0, y0] = proj(sd * 0.82, 1.22, 0.35), [x1, y1] = proj(sd * 0.82, 1.22, FAR);
      g.strokeStyle = rgba(mix(C.blk, hz, .35), 1); g.lineWidth = soft ? 10 : 7; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
    }
    // racks, far to near, both walls
    const leds = [], metal = mix(C.blk, C.ink, .07), U = 12, uh = (TOP - FLOOR - 0.18) / U;
    for (let k = Math.ceil(FAR / PITCH); k >= 0; k--) {
      const Z0 = k * PITCH - off + 0.3, Z1 = Z0 + PITCH * .93; if (Z1 < 0.3) continue;
      const z0 = Math.max(Z0, 0.3), wid = base + k, fk = 1 - Math.exp(-Z0 / 7);
      for (const sd of [-1, 1]) {
        const X = sd * A, hzw = sd < 0 ? hzL : hzR;
        const red = sp > 0.5 ? sd < 0 : Z0 > (s.front ?? 1e9);
        const face = mix(metal, hzw, .1 + fk * .42);
        quad(g, [proj(X, FLOOR, z0), proj(X, TOP, z0), proj(X, TOP, Z1), proj(X, FLOOR, Z1)], rgba(face, 1));
        // rack door glass: the lit interior glows faintly in the LED colour
        const ledc = red ? C.loss : C.gain;
        quad(g, [proj(X, FLOOR + .1, z0 + .03), proj(X, TOP - .04, z0 + .03), proj(X, TOP - .04, Z1 - .03), proj(X, FLOOR + .1, Z1 - .03)], rgba(ledc, .05 + .05 * (1 - fk)));
        // server units
        g.strokeStyle = rgba(C.blk, .5); g.lineWidth = Math.max(1, 2.4 / z0);
        g.beginPath();
        for (let u = 0; u <= U; u++) { const Y = FLOOR + 0.12 + u * uh, [a, b] = proj(X, Y, z0), [c, d] = proj(X, Y, Z1); g.moveTo(a, b); g.lineTo(c, d) }
        g.stroke();
        // lit leading edge of the rack post
        const [ex0, ey0] = proj(X, FLOOR, z0), [ex1, ey1] = proj(X, TOP, z0);
        g.strokeStyle = rgba(mix(hzw, C.ink, .3), .3 * (1 - fk) + .06); g.lineWidth = Math.max(1, 7 / z0);
        g.beginPath(); g.moveTo(ex0, ey0); g.lineTo(ex1, ey1); g.stroke();
        // status LEDs (two per unit near, one far); a few blink
        const per = Z0 < 12 ? 2 : 1;
        for (let u = 0; u < U; u++) for (let j = 0; j < per; j++) {
          const h = hash(wid * 37 + u * 3 + j, sd + 2); if (h < 0.22) continue;
          const Zl = Z0 + 0.07 + j * 0.06; if (Zl < 0.32) continue;
          if (h > 0.86 && Math.sin(t * (5 + h * 9) + h * 40) < -0.3) continue;
          const Y = FLOOR + 0.12 + u * uh + uh * .55, [x, y] = proj(X, Y, Zl);
          const col = red ? 'r' : (h > 0.95 ? 'a' : 'g'), r = Math.max(1.6, (soft ? 70 : 30) / Zl);
          leds.push([x, y, r, col, 1]);
          const [rx, ry] = proj(X, 2 * FLOOR - Y, Zl); leds.push([rx, ry, r, col, -1]);
        }
      }
    }
    // the far wall: a dark end with a doorway of haze
    g.globalCompositeOperation = 'lighter';
    const spr = { g: sprite('g', C.gain), r: sprite('r', C.loss), a: sprite('a', C.acc), w: sprite('w', mix(C.ink, C.loss, .15)) };
    for (const [x, y, r, c, refl] of leds) {
      if (x < -80 || x > 1160 || y < -80 || y > 2000) continue;
      if (refl > 0) { g.globalAlpha = 1; g.drawImage(spr[c], x - r, y - r, 2 * r, 2 * r) }
      else { g.globalAlpha = .26; g.drawImage(spr[c], x - r, y - r * 3, 2 * r, 6 * r) }
    }
    g.globalAlpha = 1;
    // haze at the vanishing point
    const hzg = g.createRadialGradient(VX, VY, 10, VX, VY, 820);
    hzg.addColorStop(0, rgba(mix(hz, C.ink, .25), .42 * (s.haze ?? 1))); hzg.addColorStop(.35, rgba(hz, .14 * (s.haze ?? 1))); hzg.addColorStop(1, rgba(hz, 0));
    g.fillStyle = hzg; g.fillRect(0, 0, 1080, 1920);
    // the beacon: one motivated light at the end of the aisle
    const bz = Math.max(2, (s.beaconZ ?? 17) - cam), [bx, by] = proj(0, 1.25, bz), bi = s.beacon ?? 0;
    if (bi > 0.01) {
      const halo = g.createRadialGradient(bx, by, 0, bx, by, 520);
      halo.addColorStop(0, rgba(C.loss, .55 * bi)); halo.addColorStop(.25, rgba(C.loss, .16 * bi)); halo.addColorStop(1, rgba(C.loss, 0));
      g.fillStyle = halo; g.fillRect(0, 0, 1080, 1920);
      g.drawImage(spr.w, bx - 40, by - 40, 80, 80);
      if (s.spin != null) for (const ang of [s.spin, s.spin + Math.PI]) {
        const dx = Math.sin(ang), face = Math.max(0, Math.cos(ang));
        let k = bi * (.3 + .7 * Math.abs(dx)); if (sp > .5 && dx > 0) k *= .12;
        const ex = bx + dx * 1700, ey = by + 220 + 700 * face, w = 70 + 520 * face;
        const nx = -(ey - by), ny = ex - bx, nl = Math.hypot(nx, ny) || 1;
        const bm = g.createLinearGradient(bx, by, ex, ey); bm.addColorStop(0, rgba(C.loss, .5 * k)); bm.addColorStop(1, rgba(C.loss, 0));
        quad(g, [[bx, by], [ex + nx / nl * w, ey + ny / nl * w], [ex - nx / nl * w, ey - ny / nl * w]], bm);
        const fl = Math.pow(face, 5) * bi * (sp > .5 ? .45 : 1);
        if (fl > .01) { g.fillStyle = rgba(C.loss, .2 * fl); g.fillRect(0, 0, 1080, 1920) }
      }
    }
    // the side line: light running down the floor from the far end to the viewer
    const ln = s.line || 0;
    if (ln > 0) {
      const Zn = E.lerp(18, 0.32, ln);
      for (const [w, a, c] of [[0.09, .22, C.ink], [0.016, .95, mix(C.ink, [255, 255, 255], .5)]]) {
        const gr = g.createLinearGradient(0, proj(0, FLOOR, 18)[1], 0, Math.min(2400, proj(0, FLOOR, Zn)[1]));
        gr.addColorStop(0, rgba(c, a * .3)); gr.addColorStop(1, rgba(c, a));
        quad(g, [proj(-w, FLOOR, 18), proj(w, FLOOR, 18), proj(w, FLOOR, Zn), proj(-w, FLOOR, Zn)], gr);
      }
    }
    // the payoff: both lights fall on the viewer's side of the floor
    const yu = s.you || 0;
    if (yu > 0) for (const [x, c] of [[250, C.loss], [830, C.gain]]) {
      const r = g.createRadialGradient(x, 1920, 0, x, 1920, 900); r.addColorStop(0, rgba(c, .34 * yu)); r.addColorStop(1, rgba(c, 0));
      g.fillStyle = r; g.fillRect(0, 0, 1080, 1920);
    }
    g.globalCompositeOperation = 'source-over';
    // vignette + grain (sharp set only; the soft plate is upscaled)
    const vg = g.createRadialGradient(540, 860, 380, 540, 900, 1250);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, rgba(C.blk, .72));
    g.fillStyle = vg; g.fillRect(0, 0, 1080, 1920);
    if (!soft) grain(g, t, .05);
  }

  function grain(g, t, a) {
    if (!noise) {
      noise = document.createElement('canvas'); noise.width = noise.height = 256; const q = noise.getContext('2d'), im = q.createImageData(256, 256);
      for (let i = 0; i < 256 * 256; i++) { const v = Math.floor(hash(i, 9) * 255); im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255 }
      q.putImageData(im, 0, 0);
    }
    const f = Math.floor(t * 25), ox = Math.floor(hash(f, 1) * 256), oy = Math.floor(hash(f, 2) * 256);
    g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'overlay'; g.translate(-ox, -oy);
    g.fillStyle = g.createPattern(noise, 'repeat'); g.fillRect(0, 0, 1080 + 256, 1920 + 256); g.restore();
  }

  // out of focus: paint at 1/6 scale and upscale twice (bilinear) — LEDs become bokeh, the haze a soft glow
  let q6 = null, q3 = null;
  function soft(g, t, s) {
    if (!q6) {
      q6 = document.createElement('canvas'); q6.width = 180; q6.height = 320;
      q3 = document.createElement('canvas'); q3.width = 360; q3.height = 640;
    }
    const a = q6.getContext('2d'); a.setTransform(1 / 6, 0, 0, 1 / 6, 0, 0); draw(a, t, { ...s, soft: true });
    const b = q3.getContext('2d'); b.imageSmoothingQuality = 'high'; b.clearRect(0, 0, 360, 640); b.drawImage(q6, 0, 0, 360, 640);
    g.imageSmoothingQuality = 'high'; g.drawImage(q3, 0, 0, 1080, 1920);
    grain(g, t, .05);
  }

  E.hall = { draw, soft, state, light, proj, mix, rgba, hash, VX, VY, F, FLOOR, TOP, CEIL, A };
})();
