// @shot {"props": ["kicker", "hero", "head", "accent", "cyl", "last", "ringLabel", "scale"], "anchors": ["in", "drain", "last"]}
// LabCylinders: carousel slide 2 (LOCK-IN · data, video). Five graduated lab cylinders on a pearl bench, a quiet tech
// lab. Each holds aqua liquid (real refraction, depth-tinted) filled to LAST year's operating margin (a saffron etched
// ring). The liquid drains to THIS year's level, fizzing, the meniscus wobbles and settles; an indigo laser sheet sweeps
// down each cylinder, locks on the meniscus, and a HUD readout snaps in on a leader line. Aurobindo's rises a touch.
// Perspective camera set so 1 world unit ≈ 1 slide px on the z=0 plane; labels follow the projected meniscus.
'use strict';
E.shot('LabCylinders', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 5.2;
  const C = { ink: '#1B1640', inkRGB: '27,22,64', indigo: '#5B4BFF', indigoRGB: '91,75,255', saf: '#FF7A1A', loss: '#E5484D', gain: '#0E9F7E', aqua: '#00B8A9' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), drainE = E.bez(.45, 0, .2, 1), snap = E.bez(.34, 1.4, .64, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const n = p.cyl.length, COL = 936 / n, GH = 336, GR = 50, FOOT = 16, TOP = 630, MAXM = 36;
  const gx = i => 72 + COL * (i + .5);
  const level = m => (GH - FOOT - 22) * (m / MAXM);
  const wx = x => x - 540, wy = y => 675 - y;
  const FOV = 24, DIST = 675 / Math.tan(FOV / 2 * Math.PI / 180);
  let g, T, cyl = [], els = {}, v3;

  function bgTex() {                                                     // a lit lab: light falloff, out-of-focus lab lights, vignette
    const W = 540, H = 675, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    const gr = x.createLinearGradient(0, 0, 0, H);
    [[0, '#F3F0FC'], [.3, '#E4E0F6'], [.55, '#CFCBEC'], [.75, '#BAB6E0'], [1, '#9C97CC']].forEach(([o, k]) => gr.addColorStop(o, k));
    x.fillStyle = gr; x.fillRect(0, 0, W, H);
    const rl = x.createRadialGradient(W * .5, H * .38, 10, W * .5, H * .38, W * .75);
    rl.addColorStop(0, 'rgba(255,255,255,.75)'); rl.addColorStop(.45, 'rgba(255,255,255,.18)'); rl.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = rl; x.fillRect(0, 0, W, H);
    const rnd = E.rng(4321); x.filter = 'blur(10px)';
    for (let i = 0; i < 22; i++) {
      const r = 12 + rnd() * 42, cx = rnd() * W, cy = H * (.08 + rnd() * .5), hue = rnd() < .5 ? '91,75,255' : '0,184,169';
      x.fillStyle = `rgba(${hue},${(.08 + rnd() * .14).toFixed(3)})`; x.beginPath(); x.arc(cx, cy, r, 0, Math.PI * 2); x.fill();
    }
    x.filter = 'none';
    const vg = x.createRadialGradient(W / 2, H * .45, W * .35, W / 2, H * .5, W * .95);
    vg.addColorStop(0, 'rgba(40,30,90,0)'); vg.addColorStop(1, 'rgba(40,30,90,.42)');
    x.fillStyle = vg; x.fillRect(0, 0, W, H);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
  }
  function scaleTex() {                                                    // the printed graduation scale (indigo ink, front half)
    const W = 512, H = 1024, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    x.clearRect(0, 0, W, H); x.strokeStyle = 'rgba(70,58,220,.85)'; x.fillStyle = 'rgba(70,58,220,.9)';
    const y0 = H - (FOOT + 2) / GH * H, y1 = y0 - (GH - FOOT - 22) / GH * H;
    for (let m = 0; m <= MAXM; m += 1) {
      const y = y0 + (y1 - y0) * m / MAXM, major = m % 10 === 0, mid = m % 5 === 0;
      x.lineWidth = major ? 4 : 2; const len = major ? 70 : mid ? 46 : 26;
      x.beginPath(); x.moveTo(W / 2 - len / 2, y); x.lineTo(W / 2 + len / 2, y); x.stroke();
      if (major && m > 0) { x.font = '600 34px Satoshi, Inter, sans-serif'; x.textAlign = 'left'; x.fillText(String(m), W / 2 + 46, y + 12) }
    }
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
  }
  function shadowTex() {
    const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), gr = x.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, 'rgba(30,24,90,.38)'); gr.addColorStop(.4, 'rgba(30,24,90,.18)'); gr.addColorStop(.75, 'rgba(30,24,90,.05)'); gr.addColorStop(1, 'rgba(30,24,90,0)');
    x.fillStyle = gr; x.fillRect(0, 0, 256, 256); return new T.CanvasTexture(c);
  }

  function build1(i, f, sTex, shTex) {
    const grp = new T.Group(); grp.position.set(wx(gx(i)), wy(TOP + GH), 0); g.scene.add(grp);
    const glassM = new T.MeshPhysicalMaterial({ color: new T.Color('#FFFFFF'), roughness: .02, metalness: 0, transparent: true, opacity: .14, clearcoat: 1, clearcoatRoughness: .02,
      envMapIntensity: 1.3, specularIntensity: 1, side: T.DoubleSide, depthWrite: false });
    const wall = new T.Mesh(new T.CylinderGeometry(GR, GR, GH - FOOT, 96, 1, true), glassM); wall.position.y = FOOT + (GH - FOOT) / 2; grp.add(wall);
    const lip = new T.Mesh(new T.TorusGeometry(GR + 1.5, 2.2, 12, 96).rotateX(Math.PI / 2), glassM.clone()); lip.material.opacity = .55; lip.position.y = GH; grp.add(lip);
    const foot = new T.Mesh(new T.CylinderGeometry(GR * 1.55, GR * 1.6, FOOT, 6), new T.MeshPhysicalMaterial({ color: new T.Color('#F4F6FF'), roughness: .05, transparent: true, opacity: .55, clearcoat: 1, envMapIntensity: 2.4 }));
    foot.position.y = FOOT / 2; foot.rotation.y = Math.PI / 6; grp.add(foot);
    const scale = new T.Mesh(new T.CylinderGeometry(GR + .6, GR + .6, GH, 64, 1, true, -Math.PI * .22, Math.PI * .44), new T.MeshBasicMaterial({ map: sTex, transparent: true, depthWrite: false }));
    scale.position.y = GH / 2; scale.rotation.y = Math.PI * .02; grp.add(scale);
    const up = f.fig.value >= f.fig.prev;
    const liqM = new T.ShaderMaterial({                                      // depth-tinted aqua: deep core, bright fresnel edge, slow light bands
      uniforms: { uT: { value: 0 }, deep: { value: new T.Color(up ? '#0A9F7C' : '#0A9A9A') }, mid: { value: new T.Color(up ? '#36D6A6' : '#2FD3C6') }, edge: { value: new T.Color('#C9FFF6') }, uH: { value: 1 } },
      vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ vec4 wp = modelMatrix * vec4(position,1.0); vP = position; vN = normalize(normalMatrix * normal); vV = normalize(-(viewMatrix * wp).xyz); gl_Position = projectionMatrix * viewMatrix * wp; }`,
      fragmentShader: `uniform float uT; uniform vec3 deep; uniform vec3 mid; uniform vec3 edge; varying vec3 vN; varying vec3 vV; varying vec3 vP;
        void main(){ float fr = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 2.2); float h = vP.y + 0.5;
          vec3 c = mix(deep, mid, smoothstep(0.0, 1.0, h * 0.85 + 0.15));
          float band = 0.5 + 0.5 * sin(vP.x * 9.0 + h * 14.0 - uT * 2.4) * sin(vP.z * 7.0 - h * 9.0 + uT * 1.7);
          c += vec3(0.10, 0.16, 0.15) * smoothstep(0.62, 1.0, band);
          c = mix(c, edge, fr * 0.85); c += edge * 0.18 * smoothstep(0.9, 1.0, h);
          gl_FragColor = vec4(c, 1.0);
#include <colorspace_fragment>
}` });
    const liq = new T.Mesh(new T.CylinderGeometry(1, 1, 1, 96), liqM); grp.add(liq);
    const men = new T.Mesh(new T.TorusGeometry(1, .035, 10, 96).rotateX(Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color('#7DF5E8') })); grp.add(men);
    const ring = new T.Mesh(new T.TorusGeometry(GR + 2.6, 1.9, 12, 120).rotateX(Math.PI / 2), new T.MeshStandardMaterial({ color: new T.Color(C.saf), emissive: new T.Color('#FF5A00'), emissiveIntensity: .6, roughness: .3 }));
    ring.position.y = FOOT + level(f.fig.prev); grp.add(ring);
    const laser = new T.Mesh(new T.RingGeometry(GR + 3, GR + 34, 96).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color(C.indigo), transparent: true, opacity: 0, side: T.DoubleSide, depthWrite: false, blending: T.AdditiveBlending }));
    const laserCore = new T.Mesh(new T.TorusGeometry(GR + 2.4, 1.2, 8, 96).rotateX(Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color('#8D80FF'), transparent: true, opacity: 0 }));
    grp.add(laser, laserCore);
    const tab = new T.Mesh(new T.CylinderGeometry(30, 30, 9, 64), new T.MeshStandardMaterial({ color: new T.Color('#FFFFFF'), roughness: .8 }));
    tab.position.set(-3, FOOT + 6, 4); tab.rotation.set(.15, 0, .08); grp.add(tab);
    const NB = 110, bub = new T.InstancedMesh(new T.SphereGeometry(1, 12, 8), new T.MeshStandardMaterial({ color: new T.Color('#FFFFFF'), roughness: .1, emissive: new T.Color('#FFFFFF'), emissiveIntensity: .35 }), NB);
    const rnd = E.rng(7100 + i), seeds = []; for (let b = 0; b < NB; b++) seeds.push([rnd() * 2 - 1, rnd() * 2 - 1, rnd(), .9 + rnd() * 2.6, .45 + rnd() * .6]);
    grp.add(bub);
    const sh = new T.Mesh(new T.PlaneGeometry(GR * 4.2, GR * 1.5), new T.MeshBasicMaterial({ map: shTex, transparent: true, depthWrite: false })); sh.rotation.x = -Math.PI / 2; sh.position.set(18, .4, 8); grp.add(sh);
    cyl.push({ grp, liq, men, laser, laserCore, tab, bub, seeds, f, i });
  }

  const tDrain = i => at.drain + i * .14, tLock = i => tDrain(i) + 1.25;

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .2, at.drain, at.drain + .6, ...p.cyl.map((_, i) => tLock(i)), at.last],
    build() {
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, fov: FOV, camera: [0, 330, DIST], target: [0, 0, 0], env: true, exposure: 1.0, toneMapping: 0 });
      g.canvas.dataset.asset = 'lab-cylinders';
      T = g.THREE; v3 = new T.Vector3();
      g.camera.near = DIST * .55; g.camera.far = DIST * 1.6; g.camera.updateProjectionMatrix();   // tight depth range: no z-fighting at this distance
      g.scene.background = bgTex(); g.scene.environmentIntensity = 1.0;
      const key = new T.DirectionalLight(new T.Color('#FFFFFF'), 2.4); key.position.set(-700, 1100, 900); g.scene.add(key);
      const rim = new T.DirectionalLight(new T.Color('#C9C2FF'), 1.6); rim.position.set(800, 400, -900); g.scene.add(rim);
      g.scene.add(new T.HemisphereLight(new T.Color('#F6F4FF'), new T.Color('#C9CFEA'), 1.0));
      const sTex = scaleTex(), shTex = shadowTex();
      p.cyl.forEach((f, i) => build1(i, f, sTex, shTex));
      // copy
      const add = (html, top, css, left = 72) => { const e = E.el(`<div class="abs" style="left:${left}px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;${css}">${html}</div>`); layer.appendChild(e); return e };
      els.kick = add(E.esc(p.kicker), 150, `font:600 28px ${BODY};color:rgba(${C.inkRGB},.7)`);
      els.hero = add(E.esc(p.hero), 192, `font-family:${HEAD};${HVAR};font-weight:900;font-size:212px;line-height:.88;color:${C.ink};margin-left:-6px`); els.hero.dataset.hero = '1';
      els.h1 = add(E.esc(p.head[0]), 398, `font-family:${HEAD};${HVAR};font-weight:800;font-size:96px;line-height:1.02;color:${C.ink}`);
      els.h2 = add(E.esc(p.head[1]).replace(E.esc(p.accent), `<span style="color:${C.indigo}">${E.esc(p.accent)}</span>`), 496, `font-family:${HEAD};${HVAR};font-weight:800;font-size:96px;line-height:1.02;color:${C.ink}`);
      els.labels = p.cyl.map((f, i) => {
        const up = f.fig.value >= f.fig.prev;
        return add(`<div style="font:700 28px ${BODY};color:rgba(${C.inkRGB},.8)">${E.esc(f.name)}</div>
          <div style="font-family:${HEAD};${HVAR};font-weight:900;font-size:44px;line-height:1.1;color:${up ? C.gain : C.loss}">${f.fig.value}%</div>
          <div style="font:700 28px ${BODY};color:rgba(${C.inkRGB},.62)">was ${f.fig.prev}%</div>`, TOP + GH + 10, `width:${COL}px;text-align:center`, gx(i) - COL / 2);
      });
      // HUD: a lock marker on each meniscus, a dashed base axis, corner brackets
      els.svg = E.el(`<svg class="abs" width="1080" height="1350" viewBox="0 0 1080 1350" style="left:0;top:${BAND}px;z-index:5;overflow:visible"></svg>`); layer.appendChild(els.svg);
      const NS = 'http://www.w3.org/2000/svg', mk = (tag, a) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); els.svg.appendChild(e); return e };
      els.axis = mk('line', { x1: 72, x2: 1008, y1: TOP + GH + 4, y2: TOP + GH + 4, stroke: `rgba(${C.indigoRGB},.35)`, 'stroke-width': 1.5, 'stroke-dasharray': '2 6' });
      els.brackets = [[60, 610, 1], [1020, 610, -1]].map(([x, y, s]) => mk('path', { d: `M${x + s * 24} ${y} H${x} V${y + 24}`, fill: 'none', stroke: `rgba(${C.indigoRGB},.6)`, 'stroke-width': 2 }));
      els.lead = p.cyl.map(() => mk('polyline', { fill: 'none', stroke: C.indigo, 'stroke-width': 1.6, opacity: 0 }));
      els.dot = p.cyl.map(() => mk('circle', { r: 4.5, fill: C.indigo, opacity: 0 }));
      els.tag = add(`<span style="display:inline-block;width:14px;height:3px;background:${C.saf};vertical-align:middle;margin-right:8px;border-radius:2px"></span>${E.esc(p.ringLabel)}`, 0, `font:700 28px ${BODY};color:#C2560B`);
      els.last = add(E.esc(p.last), 1124, `font:700 44px ${BODY};color:${C.ink}`);
    },
    render(t) {
      const enter = (el, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };
      enter(els.kick, T0); enter(els.hero, T0 + .12, .5); enter(els.h1, T0 + .32); enter(els.h2, T0 + .46); enter(els.last, at.last);
      // camera: one slow truck + push (monotonic)
      const u = E.bez(.33, 0, .2, 1)(E.P(t, T0, N + 2));
      g.camera.position.set(-26 + 52 * u, 330 - 40 * u, DIST * (1 - .035 * u)); g.camera.lookAt(-8 + 16 * u, 0, 0); g.camera.updateMatrixWorld();
      const proj = (x, y, z) => { v3.set(x, y, z).project(g.camera); return [(v3.x + 1) * 540, (1 - v3.y) * 675] };
      cyl.forEach(c => {
        const f = c.f.fig, i = c.i, k = drainE(E.P(t, tDrain(i), tDrain(i) + 1.15));
        const m = f.prev + (f.value - f.prev) * k, wob = Math.exp(-Math.max(0, t - tDrain(i) - 1.0) * 4) * Math.sin((t - tDrain(i)) * 13) * (E.P(t, tDrain(i), tDrain(i) + .2));
        const h = Math.max(3, level(m)), r = GR - 3;
        c.liq.scale.set(r, h, r); c.liq.position.y = FOOT + h / 2; c.liq.rotation.z = wob * .012; c.liq.material.uniforms.uT.value = t;
        c.men.scale.set(r, 1, r); c.men.position.y = FOOT + h; c.men.rotation.z = wob * .03;
        c.tab.scale.set(1 - .3 * E.P(t, T0, N + 3), 1, 1 - .3 * E.P(t, T0, N + 3));
        // the laser: sweeps from the rim down to the meniscus, locks with a flash, then fades to a thin locked line
        const ls = E.P(t, tDrain(i) + .85, tLock(i)), y = GH - (GH - FOOT - h) * out(ls);
        const on = t > tDrain(i) + .85 ? 1 : 0, lockF = Math.exp(-Math.max(0, t - tLock(i)) * 6) * (t >= tLock(i) ? 1 : 0);
        c.laser.position.y = y; c.laserCore.position.y = y;
        c.laser.material.opacity = on * (t < tLock(i) ? .22 : .08 + .5 * lockF); c.laserCore.material.opacity = on * (t < tLock(i) ? .9 : .55 + .45 * lockF);
        const M = new T.Matrix4(), q = new T.Quaternion(), s = new T.Vector3(), v = new T.Vector3();
        c.seeds.forEach((b, j) => {
          const life = b[4] * (h / 220 + .45), ph = ((t + b[2] * 7) / life) % 1, yy = FOOT + 9 + ph * (h - 10), rr = b[3] * (.6 + ph * .5) * (yy < FOOT + h - 1 ? 1 : 0);
          const bx = b[0] * r * .82 + Math.sin((t + j) * 5) * 1.6; v.set(bx, yy, Math.sqrt(Math.max(0, r * r - bx * bx)) + .8); s.set(rr, rr, rr); M.compose(v, q, s); c.bub.setMatrixAt(j, M);
        });
        c.bub.instanceMatrix.needsUpdate = true;
        // HUD lock: a dot on the meniscus and a short locked tick out to the scale
        const gp = c.grp.position, [mx, my] = proj(gp.x + r * .72, gp.y + FOOT + h, GR * .5), kk = snap(E.P(t, tLock(i), tLock(i) + .3)), vis = t >= tLock(i) ? 1 : 0;
        const ex = mx + 30, ey = my;
        els.dot[i].setAttribute('cx', mx); els.dot[i].setAttribute('cy', my); els.dot[i].setAttribute('opacity', vis);
        els.lead[i].setAttribute('points', `${mx},${my} ${mx + (ex - mx) * kk},${ey}`); els.lead[i].setAttribute('opacity', vis * .9);
        E.css(els.labels[i], { opacity: String(out(E.P(t, tLock(i) - .1, tLock(i) + .35))) });
        if (i === 0) { const [tx, ty] = proj(gp.x + GR + 6, gp.y + FOOT + level(f.prev), 0); E.css(els.tag, { left: (tx + 4) + 'px', top: (BAND + ty - 13) + 'px', opacity: String(out(E.P(t, at.drain - .3, at.drain + .2))) }) }
      });
      g.draw(t);
    },
  };
});
