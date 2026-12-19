// @shot {"props": ["head", "stake", "pre", "jawLabel", "share", "shareLabel"], "anchors": ["in", "fill", "jaws", "contact", "crush"]}
// GridSqueeze v2: carousel slide 1, the COVER (HOOK · signature), concept C chosen by the editor (2026-11-18); v1 was "too flat
// and simple to be visually striking", so this is a cinematic 3D set: a camera looking down at ~35° onto a dark glossy table,
// real shadows, depth of field, a saffron light spill, grain. 100 two-tone glossy capsules lie in a 10×10 grid; 61 of them
// light saffron with a glow (61 of every 100 US generic pills are made in India). Three heavy steel press blocks, "US buyer"
// painted on their tops, slide in over the table from the left, the right and the front, and squeeze: the pills jam, ride up
// and pile at the back, a few burst into the air and tumble, dust puffs, the camera jolts once. The claim sits above, 132 px.
'use strict';
E.shot('GridSqueeze', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 5.2;
  const C = { saf: '#FF7A1A', safRGB: '255,122,26', type: '#F3EBDD', typeRGB: '243,235,221' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), glide = E.bez(.55, 0, .12, 1), crushE = E.bez(.6, 0, .85, .55), settle = E.bez(.2, .9, .3, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const NS = 10, P0 = 1.0, SHARE = Math.round(p.share.value);
  const ZB = -(NS - 1) / 2 * P0 - .6;                                      // the back edge the front jaw pushes the pills toward
  let g, T, X, pillsA, pillsB, seeds = [], jaws = [], dust, bokeh, bloom, M4, Q, V, S, E3, els = {};

  function labelTex(text) {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d');
    x.fillStyle = '#7B7F86'; x.fillRect(0, 0, 1024, 512);
    const rnd = E.rng(99);
    for (let i = 0; i < 2200; i++) { x.fillStyle = `rgba(255,255,255,${(rnd() * .06).toFixed(3)})`; x.fillRect(rnd() * 1024, rnd() * 512, 2 + rnd() * 200, 1) }   // brushed steel
    x.fillStyle = '#F3EBDD'; x.font = '800 150px Satoshi, Inter, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, 512, 270);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
  }

  const layout = t => {                                                     // the squeeze: x from both side jaws, z toward the back
    const c = crushE(E.P(t, at.contact, at.crush)), h = settle(E.P(t, at.crush, at.crush + .6));
    return { c, h, px: P0 * (1 - .3 * c - .03 * h), pz: 1 - .34 * c - .03 * h };
  };

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, at.fill, at.fill + .5, at.fill + 1, at.jaws, at.contact, at.crush, at.crush + .4, N - .6],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="print-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:radial-gradient(ellipse 760px 520px at 540px ${sy(900)}px,#2A1A10,#151315 62%,#0E0D0F)"></div>`));
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, fov: 30, camera: [0, 19, 25], target: [0, 0, -5.2], env: true, exposure: .78,
        bloom: { strength: .3, radius: .5, threshold: .95 }, dof: { focus: 31, aperture: .0009, maxblur: .004 }, grain: .12, vignette: [1.0, 1.05] });
      g.canvas.dataset.asset = 'pill-table-3d';
      T = g.THREE; X = g.X; M4 = new T.Matrix4(); Q = new T.Quaternion(); V = new T.Vector3(); S = new T.Vector3(); E3 = new T.Euler();
      g.camera.near = 8; g.camera.far = 90; g.camera.updateProjectionMatrix();
      g.renderer.shadowMap.enabled = true; g.renderer.shadowMap.type = T.PCFSoftShadowMap;
      bloom = g.passes.find(q => q.strength !== undefined); bokeh = g.passes.find(q => q.uniforms && q.uniforms.focus);
      g.scene.environmentIntensity = .3;
      const key = new T.DirectionalLight(new T.Color('#FFF3E6'), 2.4); key.position.set(-7, 14, 6); key.castShadow = true;
      key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 40 }); key.shadow.radius = 6; key.shadow.bias = -.0005;
      g.scene.add(key);
      const spill = new T.PointLight(new T.Color(C.saf), 0, 16, 1.6); spill.position.set(0, 2.2, -.5); g.scene.add(spill); els.spill = spill;
      const rim = new T.DirectionalLight(new T.Color('#BFD3FF'), .9); rim.position.set(6, 5, -10); g.scene.add(rim);
      g.scene.add(new T.HemisphereLight(new T.Color('#FFFFFF'), new T.Color('#1A1210'), .35));
      const table = new T.Mesh(new T.PlaneGeometry(60, 60), new T.MeshPhysicalMaterial({ color: new T.Color('#1B1817'), roughness: .38, clearcoat: .8, clearcoatRoughness: .25, envMapIntensity: .6 }));
      table.rotation.x = -Math.PI / 2; table.receiveShadow = true; g.scene.add(table);
      // capsules: two halves as two instanced meshes (each half its own colour)
      const half = new T.CapsuleGeometry(.25, .44, 10, 28); half.rotateZ(Math.PI / 2);
      const cut = (geo, sign) => { const pos = geo.attributes.position; for (let i = 0; i < pos.count; i++) { if (sign * pos.getX(i) < 0) pos.setX(i, 0) } geo.computeVertexNormals(); return geo };
      const gA = cut(half.clone(), -1), gB = cut(half.clone(), 1);
      const mk = geo => { const m = new T.InstancedMesh(geo, new T.MeshPhysicalMaterial({ color: new T.Color('#FFFFFF'), roughness: .2, clearcoat: 1, clearcoatRoughness: .05, envMapIntensity: 1.1, sheen: .3, sheenColor: new T.Color('#FFFFFF') }), NS * NS); m.castShadow = true; m.receiveShadow = true; g.scene.add(m); return m };
      pillsA = mk(gA); pillsB = mk(gB);
      const rnd = E.rng(6161);
      for (let k = 0; k < NS * NS; k++) {
        const r = Math.floor(k / NS), c = k % NS;
        seeds.push({ r, c, yaw: (rnd() - .5) * .35, a: rnd() * 2 - 1, b: rnd() * 2 - 1, pile: rnd(), pop: [3, 6, 14, 22, 47, 55, 71, 88].includes(k), dx: rnd() * 2 - 1, dz: rnd() * 2 - 1, spin: rnd() * 2 - 1 });
      }
      // the three press blocks (steel, the label painted on top)
      const steel = new T.MeshStandardMaterial({ color: new T.Color('#9EA3AA'), metalness: .9, roughness: .32, envMapIntensity: 1.2 });
      const top = new T.MeshStandardMaterial({ map: labelTex(p.jawLabel), metalness: .55, roughness: .45 });
      [{ side: 'L', w: 3.2, d: 4.2 }, { side: 'R', w: 3.2, d: 4.2 }, { side: 'F', w: 4.6, d: 2.6 }].forEach(j => {
        const m = new T.Mesh(new X.RoundedBoxGeometry(j.w, 1.2, j.d, 4, .1), [steel, steel, top, steel, steel, steel]);
        m.castShadow = true; m.receiveShadow = true; m.userData = j; g.scene.add(m); jaws.push(m);
      });
      // dust
      const rd = E.rng(77), n = 260, dp = new Float32Array(n * 3), ds = [];
      for (let i = 0; i < n; i++) ds.push([rd() * 2 - 1, rd(), rd() * 2 - 1, .4 + rd() * .8]);
      dust = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(dp, 3)), new T.PointsMaterial({ color: new T.Color('#F3E6D2'), size: .06, transparent: true, opacity: 0, depthWrite: false }));
      dust.userData.seed = ds; g.scene.add(dust);
      // copy
      const L = (html, top, fs) => { const e = E.el(`<div class="abs" style="left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:${fs}px;line-height:1;color:${C.type};text-shadow:0 6px 30px rgba(0,0,0,.55)">${html}</div>`); layer.appendChild(e); return e };
      els.l1 = L(E.esc(p.head[0]), 128, 96);
      els.l2 = L(`${E.esc(p.pre)} <span data-asset="squeeze-word" style="display:inline-block;transform-origin:0 70%;color:${C.saf}">${E.esc(p.stake)}</span>`, 230, 132);
      els.sq = els.l2.querySelector('span');
      els.l3 = L(E.esc(p.head[1]), 374, 96);
      els.label = E.el(`<div class="abs" style="left:72px;top:${sy(500)}px;z-index:6;opacity:0;white-space:nowrap;font:800 28px ${BODY};color:${C.saf}">${E.esc(p.shareLabel[0])} <span style="font-family:${HEAD};${HVAR};font-weight:900">${SHARE}</span> ${E.esc(p.shareLabel[1])}</div>`);
      layer.appendChild(els.label);
    },
    render(t) {
      const enter = (el, t0, dur = .5) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 9}px)` }) };
      enter(els.l1, T0 + .1); enter(els.l2, T0 + .28); enter(els.l3, T0 + .46);
      E.css(els.label, { opacity: String(out(E.P(t, at.fill + .9, at.fill + 1.3))) });
      const L = layout(t), hit = t >= at.crush;
      els.sq.style.transform = `scaleX(${(1 - .14 * L.c + .08 * L.h).toFixed(4)})`;
      const u = E.bez(.3, 0, .2, 1)(E.P(t, T0, N + 1)), jolt = hit ? Math.exp(-(t - at.crush) * 8) * Math.sin((t - at.crush) * 55) * .07 : 0;
      g.camera.position.set(-.8 + 1.6 * u + jolt, 19 - 1.2 * u + jolt * .6, 25 - 2.2 * u); g.camera.lookAt(0, 0, -5.2);
      if (bokeh) bokeh.uniforms.focus.value = g.camera.position.distanceTo(new T.Vector3(0, 0, -.5));
      const ca = new T.Color(), cb = new T.Color(), greyA = new T.Color('#4E4B48'), greyB = new T.Color('#B9B3AA'), safA = new T.Color('#FF5E00'), safB = new T.Color('#FFE2C2');
      seeds.forEach((s, k) => {
        const app = out(E.P(t, T0 + .05 + (s.r + s.c) * .016, T0 + .4 + (s.r + s.c) * .016));
        const lit = k < SHARE ? out(E.P(t, at.fill + k * .013, at.fill + .14 + k * .013)) : 0;
        ca.copy(greyA).lerp(safA, lit); cb.copy(greyB).lerp(safB, lit);
        pillsA.setColorAt(k, ca); pillsB.setColorAt(k, cb);
        let x = (s.c - (NS - 1) / 2) * L.px, z0 = (s.r - (NS - 1) / 2) * P0, z = ZB + (z0 - ZB) * L.pz, y = .25;
        const jam = L.c; let rx = jam * .5 * s.a, rz = jam * .35 * s.b, ry = s.yaw + jam * .6 * s.b;
        y += jam * (.15 + .55 * s.pile * (1 - s.r / NS)) * (s.r < 4 ? 1 : .3);
        x += jam * .12 * s.dx; z += jam * .1 * s.dz;
        ry += .04 * Math.sin(t * 2 + k) * app;
        let sc = app;
        if (s.pop && hit) { const q = E.P(t, at.crush, at.crush + 1.2); x += s.dx * 2.4 * out(q); z += s.dz * 1.6 * out(q) - .6 * q; y += Math.max(0, 4.2 * q - 4.4 * q * q); rx += s.spin * 9 * q; rz += s.spin * 6 * q }
        E3.set(rx, ry, rz); Q.setFromEuler(E3); V.set(x, y, z); S.set(sc, sc, sc); M4.compose(V, Q, S);
        pillsA.setMatrixAt(k, M4); pillsB.setMatrixAt(k, M4);
      });
      [pillsA, pillsB].forEach(m => { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true });
      els.spill.intensity = 3 * out(E.P(t, at.fill, at.fill + 1.2)) + (hit ? 8 * Math.exp(-(t - at.crush) * 4) : 0);
      if (bloom) bloom.strength = .45 + (hit ? .4 * Math.exp(-(t - at.crush) * 3) : 0);
      const hx = (NS - 1) / 2 * L.px + .45, frontZ = ZB + ((NS - 1) / 2 * P0 - ZB) * L.pz + .45;
      jaws.forEach((m, k) => {
        const j = m.userData, inK = glide(E.P(t, at.jaws + k * .12, at.contact));
        if (j.side === 'L') m.position.set(-14 + (-hx - j.w / 2 + 14) * inK, .6, -.4);
        else if (j.side === 'R') m.position.set(14 + (hx + j.w / 2 - 14) * inK, .6, -.4);
        else m.position.set(0, .6, 14 + (frontZ + j.d / 2 - 14) * inK);
      });
      const dk = E.P(t, at.crush, at.crush + 1.6), da = dust.geometry.attributes.position.array;
      dust.userData.seed.forEach((q, i) => { const e = 1 - Math.pow(1 - Math.min(1, dk / q[3]), 3); da[i * 3] = q[0] * 5 * e; da[i * 3 + 1] = .2 + q[1] * 1.6 * e; da[i * 3 + 2] = -1 + q[2] * 3.5 * e });
      dust.geometry.attributes.position.needsUpdate = true; dust.material.opacity = hit ? .7 * (1 - E.P(t, at.crush + .5, at.crush + 1.8)) : 0;
      g.draw(t);
    },
  };
});
