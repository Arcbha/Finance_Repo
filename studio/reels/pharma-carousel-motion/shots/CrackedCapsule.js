// @shot {"props": ["kicker", "head", "accent", "hero", "heroText", "body", "note", "rehook"], "anchors": ["in", "split", "lines", "rehook"]}
// CrackedCapsule: carousel slide 4 (BODY 2 · explainer), a fresh poster (editor 2026-11-19: "remove this slide design, a fresh
// design from the palette of blue, accent red type"). A radiant electric-blue studio (the cover's world, brighter), and one
// glossy red-and-cream capsule — the one drug — that pulls apart into its two shells, the way a capsule really opens, spilling
// its powder: "One drug did the damage." The hero is a red −29% (Dr Reddy's US generic sales, Jul–Sep 2026); then full sentences:
// without Revlimid the rest grew by double digits; what was capped (the quantity) and until when. Ladder: 28 · 44 · 96 · hero 200.
'use strict';
E.shot('CrackedCapsule', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 6;
  const C = { red: '#E02A22', coral: '#FF5A4E', cream: '#FFE7A0', type: '#FFF4D2', navy: '#12318F' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), glide = E.bez(.2, .9, .25, 1), snap = E.bez(.34, 1.45, .64, 1), apart = E.bez(.25, 1.1, .35, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const R = 1, L = 2.6, ANG = 28 * Math.PI / 180;
  let g, T, rig, top, bot, powder, drops, dropBase = [], bokeh, els = {}, M4, Q, V, S, E3;

  function setTexture() {                                                 // brighter electric blue than the cover's set
    const W = 540, H = 675, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    const base = x.createRadialGradient(W * .72, H * .42, 4, W * .62, H * .48, W * 1.05);
    [[0, '#B4D2FF'], [.1, '#6E9CFF'], [.26, '#3A6EF6'], [.45, '#2552DC'], [.66, '#1A3DB4'], [.84, '#10287E'], [1, '#081650']].forEach(([o, k]) => base.addColorStop(o, k));
    x.fillStyle = base; x.fillRect(0, 0, W, H);
    const core = x.createRadialGradient(W * .74, H * .4, 0, W * .74, H * .4, W * .3);
    core.addColorStop(0, 'rgba(240,248,255,.7)'); core.addColorStop(.45, 'rgba(180,212,255,.22)'); core.addColorStop(1, 'rgba(160,200,255,0)');
    x.fillStyle = core; x.fillRect(0, 0, W, H);
    x.save(); x.globalCompositeOperation = 'screen';
    for (const [cx, w, a] of [[.42, 60, .12], [.62, 22, .08], [.9, 36, .07]]) { x.save(); x.translate(W * cx, -60); x.rotate(-.36);
      const g2 = x.createLinearGradient(-w, 0, w, 0); g2.addColorStop(0, 'rgba(255,255,255,0)'); g2.addColorStop(.5, `rgba(225,238,255,${a})`); g2.addColorStop(1, 'rgba(255,255,255,0)');
      x.fillStyle = g2; x.fillRect(-w, 0, w * 2, H * 1.8); x.restore() }
    x.restore();
    const vg = x.createRadialGradient(W * .55, H * .5, W * .42, W * .5, H * .55, W * 1.0); vg.addColorStop(0, 'rgba(2,6,30,0)'); vg.addColorStop(1, 'rgba(2,6,30,.6)');
    x.fillStyle = vg; x.fillRect(0, 0, W, H);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
  }
  function studioEnv() {
    const env = new T.Scene();
    env.add(new T.Mesh(new T.BoxGeometry(40, 40, 40), new T.MeshBasicMaterial({ color: new T.Color('#0B1640'), side: T.BackSide })));
    const panel = (w, h, x, y, z, ry, k, col = '#FFFFFF') => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(col).multiplyScalar(k), side: T.DoubleSide })); m.position.set(x, y, z); m.rotation.set(0, ry, 0); env.add(m) };
    panel(2.2, 26, -9, 2, 4, Math.PI / 2.6, 9); panel(1.0, 26, 9, 1, 3, -Math.PI / 2.4, 7, '#CFE0FF'); panel(14, 4, 0, 11, 2, 0, 3.5); panel(6, 6, 2, -3, 12, Math.PI, 1.6, '#FFE4D6'); panel(20, 3, 0, -9, -4, 0, 2.2, '#4A7BFF');
    const pm = new T.PMREMGenerator(g.renderer); const tex = pm.fromScene(env, .015).texture; pm.dispose(); return tex;
  }
  function shell(colour, sign) {                                          // one half of the capsule: an open shell, its cut sealed with a darker rim
    const geo = new T.CapsuleGeometry(R, L, 40, 128);
    const pos = geo.attributes.position; for (let i = 0; i < pos.count; i++) { if (sign * pos.getY(i) < 0) pos.setY(i, 0) } geo.computeVertexNormals();
    const m = new T.Mesh(geo, new T.MeshPhysicalMaterial({ color: new T.Color(colour), roughness: .12, clearcoat: 1, clearcoatRoughness: .015, envMapIntensity: 1.35, specularIntensity: 1 }));
    const lip = new T.Mesh(new T.TorusGeometry(R * .985, .04, 12, 120).rotateX(Math.PI / 2), new T.MeshStandardMaterial({ color: new T.Color(sign > 0 ? '#9E1A15' : '#D9C27A'), roughness: .4 }));
    const grp = new T.Group(); grp.add(m, lip); return grp;
  }

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .4, at.split, at.split + .3, at.lines, at.lines + .6, at.lines + 1.2, at.rehook],
    build() {
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, fov: 28, camera: [0, 0, 14], target: [0, 0, 0], env: true, exposure: 1.0,
        bloom: { strength: .36, radius: .55, threshold: .86 }, dof: { focus: 14, aperture: .00016, maxblur: .005 }, grain: .045, vignette: [1.0, 1.05], toneMapping: 0 });
      g.canvas.dataset.asset = 'capsule-coming-apart';
      T = g.THREE; M4 = new T.Matrix4(); Q = new T.Quaternion(); V = new T.Vector3(); S = new T.Vector3(); E3 = new T.Euler();
      g.renderer.toneMapping = T.NeutralToneMapping || T.ACESFilmicToneMapping; g.renderer.toneMappingExposure = .95;
      g.camera.near = 4; g.camera.far = 60; g.camera.updateProjectionMatrix();
      bokeh = g.passes.find(q => q.uniforms && q.uniforms.focus);
      g.scene.environment = studioEnv(); g.scene.environmentIntensity = 1.0; g.scene.background = setTexture();
      const key = new T.DirectionalLight(new T.Color('#FFF1D6'), 1.6); key.position.set(-6, 7, 9); g.scene.add(key);
      const rim = new T.DirectionalLight(new T.Color('#DCE8FF'), 3.0); rim.position.set(8, 3, -4); g.scene.add(rim);
      const glow = new T.PointLight(new T.Color('#FF4A3A'), 10, 12, 1.6); glow.position.set(3, -2.5, 3); g.scene.add(glow);
      g.scene.add(new T.HemisphereLight(new T.Color('#E8EEFF'), new T.Color('#1A1D50'), .45));
      rig = new T.Group(); g.scene.add(rig);
      top = shell(C.red, 1); bot = shell(C.cream, -1); rig.add(top, bot);
      rig.rotation.z = -(Math.PI / 2 - ANG);
      // condensation beads on both shells
      const rnd = E.rng(4242), n = 700;
      drops = new T.InstancedMesh(new T.SphereGeometry(1, 18, 12), new T.MeshPhysicalMaterial({ color: new T.Color('#FFFFFF'), roughness: 0, transmission: 1, thickness: .06, ior: 1.33, clearcoat: 1, envMapIntensity: 2.4 }), n);
      for (let i = 0; i < n; i++) {
        const yy = (rnd() * 2 - 1) * (L / 2 + R * .7); if (Math.abs(yy) < .12) { i--; continue }
        const a = (rnd() - .5) * Math.PI * 1.5, rr = Math.abs(yy) > L / 2 ? Math.sqrt(Math.max(0, R * R - Math.pow(Math.abs(yy) - L / 2, 2))) : R;
        dropBase.push([Math.sin(a) * rr, yy, Math.cos(a) * rr, .01 + Math.pow(rnd(), 2.8) * .065, a]);
      }
      rig.add(drops);
      // the powder that spills out of the gap
      const rp = E.rng(77), m = 900, pp = new Float32Array(m * 3), ps = [];
      for (let i = 0; i < m; i++) { const a = rp() * Math.PI * 2, sp = .3 + rp() * 1.8; ps.push([Math.cos(a) * sp, (rp() - .5) * .6, Math.sin(a) * sp * .6, .5 + rp() * .9]) }
      powder = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(pp, 3)), new T.PointsMaterial({ color: new T.Color('#FFF7E8'), size: .055, transparent: true, opacity: 0, depthWrite: false }));
      powder.userData.seed = ps; g.scene.add(powder);
      // the copy
      const add = (html, top, css) => { const e = E.el(`<div class="abs" style="left:72px;top:${sy(top)}px;z-index:6;opacity:0;${css}">${html}</div>`); layer.appendChild(e); return e };
      const sh = 'text-shadow:0 6px 28px rgba(4,12,50,.55)';
      els.kick = add(E.esc(p.kicker), 150, `white-space:nowrap;font:700 28px ${BODY};color:rgba(255,244,210,.86);${sh}`);
      const H = (txt, top) => add(E.esc(txt).replace(E.esc(p.accent), `<span style="color:${C.coral}">${E.esc(p.accent)}</span>`), top, `white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:96px;line-height:1;color:${C.type};${sh}`);
      els.h1 = H(p.head[0], 204); els.h2 = H(p.head[1], 306);
      els.hero = add(E.esc(p.hero), 430, `white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-style:italic;font-size:200px;line-height:.9;color:${C.coral};margin-left:-8px;text-shadow:0 10px 40px rgba(60,0,0,.35)`);
      els.hero.dataset.hero = '1';
      els.ht = add(E.esc(p.heroText), 630, `width:470px;font:700 44px ${BODY};line-height:1.16;color:${C.type};${sh}`);
      els.body = add(E.esc(p.body), 818, `width:936px;font:700 44px ${BODY};line-height:1.16;color:${C.type};${sh}`);
      els.note = add(E.esc(p.note), 948, `width:936px;font:600 44px ${BODY};line-height:1.16;color:rgba(255,244,210,.86);${sh}`);
      els.re = add(E.esc(p.rehook), 1122, `white-space:nowrap;font:800 44px ${BODY};color:${C.coral};${sh}`);
    },
    render(t) {
      const enter = (el, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };
      enter(els.kick, T0 + .05); enter(els.h1, T0 + .2); enter(els.h2, T0 + .35);
      const hk = snap(E.P(t, at.split, at.split + .4));
      E.css(els.hero, { opacity: String(Math.min(1, hk * 1.5)), transform: `scale(${(.82 + .18 * hk).toFixed(4)})`, transformOrigin: '0 60%', filter: `blur(${((1 - Math.min(1, hk)) * 6).toFixed(2)}px)` });
      enter(els.ht, at.split + .35); enter(els.body, at.lines); enter(els.note, at.lines + .6); enter(els.re, at.rehook);
      // the capsule glides in whole, then comes apart: the shells slide off along the axis and tip; powder spills; beads shiver
      const ek = glide(E.P(t, T0, T0 + 1.0)), sp = apart(E.P(t, at.split, at.split + .8)), dir = [Math.cos(ANG), Math.sin(ANG)];
      rig.position.set(1.8 + dir[0] * 8 * (1 - ek), .05 + dir[1] * 8 * (1 - ek) + Math.sin(t * 1.2) * .04, 0);
      rig.rotation.set(.1 * Math.sin(t * .6), -.55 + .3 * E.P(t, T0, N + 1), -(Math.PI / 2 - ANG));
      rig.scale.setScalar(.72);
      top.position.y = .6 * sp; top.rotation.z = .22 * sp; top.rotation.x = .12 * sp;
      bot.position.y = -.6 * sp; bot.rotation.z = -.18 * sp; bot.rotation.x = -.1 * sp;
      const drift = Math.max(0, t - at.split - .8) * .03; top.position.y += drift; bot.position.y -= drift;
      dropBase.forEach((d, i) => {
        const half = d[1] > 0 ? top : bot, sh = t > at.split ? .025 * Math.sin(t * 50 + i) * Math.exp(-(t - at.split) * 3) : 0;
        V.set(d[0] * (1.012 + sh), d[1] + half.position.y, d[2] * (1.012 + sh)); E3.set(0, d[4], 0); Q.setFromEuler(E3); S.set(d[3], d[3] * .82, d[3] * .55);
        M4.compose(V, Q, S); drops.setMatrixAt(i, M4);
      });
      drops.instanceMatrix.needsUpdate = true;
      const pk = E.P(t, at.split + .1, at.split + 2.4), pa = powder.geometry.attributes.position.array;
      powder.userData.seed.forEach((q, i) => { const e = 1 - Math.pow(1 - Math.min(1, pk / q[3]), 3); pa[i * 3] = rig.position.x + q[0] * .9 * e; pa[i * 3 + 1] = rig.position.y + q[1] * e - 1.6 * pk * pk; pa[i * 3 + 2] = .6 + q[2] * e });
      powder.geometry.attributes.position.needsUpdate = true;
      powder.material.opacity = t > at.split ? .9 * (1 - .6 * E.P(t, at.split + 1.2, N)) : 0;
      const u = E.bez(.3, 0, .2, 1)(E.P(t, T0, N + 1));
      g.camera.position.set(-.3 + .3 * u, .2 - .2 * u, 14 - .6 * u); g.camera.lookAt(0, 0, 0);
      if (bokeh) bokeh.uniforms.focus.value = g.camera.position.distanceTo(rig.position);
      g.draw(t);
    },
  };
});
