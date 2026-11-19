// @shot {"props": ["lead", "head", "print", "sub", "cta", "badge"], "anchors": ["in", "type", "badge", "squeeze"]}
// PillPoster: carousel slide 1, the COVER, as a product-hero poster (editor 2026-11-19: "like the sample Red Bull poster, with a
// pill instead of Red Bull, the lemons colour aesthetic, not flat 2D"). One oversized glossy capsule — poster red and butter cream,
// "Made in India" printed on it like a brand mark, beaded with condensation — cuts diagonally through the frame and off two edges,
// lit like a studio product shot (cream key, cool rim, a red glow underneath) on a deep royal-navy set with a light beam and a few
// out-of-focus pills for depth. The claim sits top left in big cream type; on "squeezing" the capsule's waist pinches.
// Learned from the reference's grammar (oversized crop, a diagonal hero object, asymmetry, a scale jump), not copied.
'use strict';
E.shot('PillPoster', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 5.2;
  const C = { navy: '#12318F', red: '#DA3B37', cream: '#FBEBA6', creamRGB: '251,235,166', type: '#FFF4D2' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), glide = E.bez(.2, .9, .25, 1), pinchE = E.bez(.6, 0, .25, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const R = 1, L = 3.2, ANG = 52 * Math.PI / 180;                        // capsule radius, straight length, diagonal angle (world, y up)
  let g, T, X, cap, capGeo, capBase, seam, drops, dropBase = [], minis = [], bokeh, els = {}, M4, Q, V, S, E3;

  function setTexture() {                                                 // the navy studio, painted into the 3D scene (post passes drop CSS behind)
    const W = 540, H = 675, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    const base = x.createRadialGradient(W * .6, H * .48, 20, W * .55, H * .5, W * .95);
    [[0, '#2A52CF'], [.35, '#1A40B0'], [.62, '#10308F'], [.85, '#0A2270'], [1, '#06174F']].forEach(([o, k]) => base.addColorStop(o, k));
    x.fillStyle = base; x.fillRect(0, 0, W, H);
    const glow = x.createRadialGradient(W * .74, H * .64, 10, W * .74, H * .64, W * .55);
    glow.addColorStop(0, 'rgba(218,59,55,.42)'); glow.addColorStop(.5, 'rgba(218,59,55,.14)'); glow.addColorStop(1, 'rgba(218,59,55,0)');
    x.fillStyle = glow; x.fillRect(0, 0, W, H);
    x.save(); x.translate(W * .18, -40); x.rotate(-.5);
    const beam = x.createLinearGradient(0, 0, 180, 0); beam.addColorStop(0, 'rgba(255,244,210,0)'); beam.addColorStop(.5, 'rgba(255,244,210,.16)'); beam.addColorStop(1, 'rgba(255,244,210,0)');
    x.fillStyle = beam; x.fillRect(0, 0, 180, H * 1.6); x.restore();
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
  }

  function capTexture() {
    const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const x = c.getContext('2d');
    x.fillStyle = C.red; x.fillRect(0, 0, 2048, 512);                     // v ≥ .5: the top half, red
    x.fillStyle = C.cream; x.fillRect(0, 512, 2048, 512);                 // v < .5: the bottom half, butter cream
    const sh = x.createLinearGradient(0, 470, 0, 560); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(.5, 'rgba(0,0,0,.18)'); sh.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = sh; x.fillRect(0, 470, 2048, 90);
    // the print, running along the axis on the cream half (facing the camera after rotateY(−π/2))
    x.save(); x.translate(1024, 662); x.rotate(-Math.PI / 2); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = C.navy;
    x.font = "italic 900 116px Fraunces, serif"; x.fillText(p.print[1], 0, 34);
    x.font = "800 46px Satoshi, Inter, sans-serif"; x.fillText(p.print[0], 0, -62);
    x.restore();
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 16; return t;
  }

  function buildCapsule() {
    capGeo = new T.CapsuleGeometry(R, L, 48, 160);
    capGeo.rotateY(-Math.PI / 2);
    capBase = Float32Array.from(capGeo.attributes.position.array);
    cap = new T.Group(); g.scene.add(cap);
    const body = new T.Mesh(capGeo, new T.MeshPhysicalMaterial({ map: capTexture(), roughness: .22, clearcoat: 1, clearcoatRoughness: .05, envMapIntensity: .8, sheen: .35, sheenColor: new T.Color('#FFFFFF') }));
    cap.add(body);
    seam = new T.Mesh(new T.TorusGeometry(R * 1.003, .025, 12, 160).rotateX(Math.PI / 2), new T.MeshStandardMaterial({ color: new T.Color('#E8D9A0'), metalness: .4, roughness: .3 }));
    cap.add(seam);
    // condensation: hundreds of tiny glossy beads on the surface (kept off the pinched waist)
    const rnd = E.rng(19112026), n = 520;
    drops = new T.InstancedMesh(new T.SphereGeometry(1, 16, 10), new T.MeshPhysicalMaterial({ color: new T.Color('#FFFFFF'), roughness: .0, clearcoat: 1, transparent: true, opacity: .34, envMapIntensity: 3.4, ior: 1.33, depthWrite: false }), n);
    for (let i = 0; i < n; i++) {
      const yy = (rnd() * 2 - 1) * (L / 2 + R * .7); if (Math.abs(yy) < .45) { i--; continue }
      const a = (rnd() - .5) * Math.PI * 1.25, rr = Math.abs(yy) > L / 2 ? Math.sqrt(Math.max(0, R * R - Math.pow(Math.abs(yy) - L / 2, 2))) : R;
      const s = .014 + Math.pow(rnd(), 2.4) * .055;
      dropBase.push([Math.sin(a) * rr, yy, Math.cos(a) * rr, s, a]);
    }
    cap.add(drops);
    cap.rotation.z = -(Math.PI / 2 - ANG);
  }

  function pinch(k) {                                                     // the squeeze: the waist pinches in, the halves bulge a touch
    const a = capGeo.attributes.position.array;
    for (let i = 0; i < a.length; i += 3) {
      const y = capBase[i + 1], f = 1 - k * .2 * Math.exp(-Math.pow(y / .55, 2)) + k * .035 * (1 - Math.exp(-Math.pow(y / .9, 2)));
      a[i] = capBase[i] * f; a[i + 2] = capBase[i + 2] * f;
    }
    capGeo.attributes.position.needsUpdate = true; capGeo.computeVertexNormals();
    seam.scale.set(1 - k * .2, 1, 1 - k * .2);
  }

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .4, at.type, at.type + .4, at.squeeze, at.squeeze + .4, N - .6],
    build() {
      // the set: deep royal navy, a light beam from the upper left, a red glow where the capsule sits
      layer.appendChild(E.el(`<div class="abs" data-asset="navy-studio" style="left:0;top:0;width:1080px;height:1920px;z-index:0;
        background:radial-gradient(ellipse 620px 640px at 780px ${sy(900)}px, rgba(218,59,55,.36), rgba(218,59,55,0) 70%),
        radial-gradient(ellipse 900px 900px at 640px ${sy(640)}px, #2448C2, #163AA6 38%, #0E2B86 62%, #081B5E 100%)"></div>`));
      layer.appendChild(E.el(`<div class="abs" data-asset="light-beam" style="left:0;top:${BAND}px;width:1080px;height:1350px;z-index:0;
        background:linear-gradient(118deg, rgba(255,255,255,0) 18%, rgba(255,244,210,.13) 30%, rgba(255,255,255,0) 44%, rgba(255,244,210,.07) 52%, rgba(255,255,255,0) 62%)"></div>`));
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, fov: 28, camera: [0, 0, 14], target: [0, 0, 0], env: true, exposure: 1.0,
        bloom: { strength: .18, radius: .45, threshold: .95 }, dof: { focus: 14, aperture: .00018, maxblur: .005 }, grain: .05, toneMapping: 0 });
      g.canvas.dataset.asset = 'hero-capsule';
      T = g.THREE; X = g.X; g.renderer.toneMapping = T.NeutralToneMapping || T.ACESFilmicToneMapping; g.renderer.toneMappingExposure = .95; M4 = new T.Matrix4(); Q = new T.Quaternion(); V = new T.Vector3(); S = new T.Vector3(); E3 = new T.Euler();
      g.camera.near = 4; g.camera.far = 60; g.camera.updateProjectionMatrix();
      bokeh = g.passes.find(q => q.uniforms && q.uniforms.focus);
      g.scene.environmentIntensity = .6; g.scene.background = setTexture();
      const key = new T.DirectionalLight(new T.Color('#FFF1D6'), 2.1); key.position.set(-6, 7, 9); g.scene.add(key);
      const rim = new T.DirectionalLight(new T.Color('#BCD2FF'), 1.8); rim.position.set(8, 3, -4); g.scene.add(rim);
      const glow = new T.PointLight(new T.Color('#FF4A3A'), 14, 14, 1.6); glow.position.set(2.5, -4, 3); g.scene.add(glow);
      g.scene.add(new T.HemisphereLight(new T.Color('#E8EEFF'), new T.Color('#1A1D50'), .45));
      buildCapsule();
      // a few out-of-focus pills: two in front (soft, large), three far behind
      const mini = new T.CapsuleGeometry(.32, .7, 16, 48); mini.rotateY(-Math.PI / 2);
      [[-3.1, -3.9, 4.2, .8, 'red'], [-5.6, -.4, -8, -.3, 'cream'], [5.4, 6.4, -10, .4, 'red'], [-1.6, -7.2, -6, 1.2, 'cream']].forEach(([x, y, z, rz, c]) => {
        const m = new T.Mesh(mini, new T.MeshPhysicalMaterial({ color: new T.Color(c === 'red' ? C.red : C.cream), roughness: .2, clearcoat: 1, envMapIntensity: 1.1 }));
        m.position.set(x, y, z); m.rotation.set(.4, .3, rz); m.userData.base = [x, y, z, rz]; g.scene.add(m); minis.push(m);
      });
      // the copy, poster anatomy (COVER-PLAYBOOK §6): a lead-in that names the subject (body 44, bold), ONE dominant headline
      // (hero 150, heavy italic, tight leading), supporting copy (body 44), a gap, then the action pill (tag 28); the key number
      // rides on a sticker badge touching the capsule (heading 96 + tag 28).
      const shadow = 'text-shadow:0 8px 34px rgba(4,12,50,.55)';
      els.lead = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;z-index:6;opacity:0;white-space:nowrap;font:800 44px ${BODY};color:${C.cream};${shadow}">${E.esc(p.lead)}</div>`);
      els.head = E.el(`<div class="abs" style="left:66px;top:${sy(206)}px;z-index:6;opacity:0;font-family:${HEAD};${HVAR};font-weight:900;font-style:italic;font-size:150px;line-height:.9;color:${C.type};${shadow}">
        <span data-asset="squeeze-word" style="display:inline-block;transform-origin:0 70%;color:${C.type}">${E.esc(p.head[0])}</span><br>${E.esc(p.head[1])}<br>${E.esc(p.head[2])}</div>`);
      els.sq = els.head.querySelector('[data-asset="squeeze-word"]');
      els.sub = E.el(`<div class="abs" style="left:72px;top:${sy(636)}px;width:500px;z-index:6;opacity:0;font:700 44px ${BODY};line-height:1.16;color:${C.type};${shadow}">${E.esc(p.sub)}</div>`);
      els.cta = E.el(`<div class="abs" data-asset="cta-pill" style="left:72px;top:${sy(862)}px;z-index:6;opacity:0;white-space:nowrap;font:800 28px ${BODY};color:${C.navy};background:${C.cream};border-radius:40px;padding:16px 30px 18px;box-shadow:0 14px 30px rgba(4,12,50,.4)">${E.esc(p.cta)}</div>`);
      els.badge = E.el(`<div class="abs" data-asset="share-badge" style="left:236px;top:${sy(972)}px;width:270px;height:270px;z-index:6;opacity:0;border-radius:50%;background:${C.red};color:${C.type};
        display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;box-shadow:0 22px 46px rgba(4,12,50,.5), inset 0 0 0 6px rgba(255,244,210,.18);transform-origin:50% 50%">
        <div style="font-family:${HEAD};${HVAR};font-weight:900;font-size:96px;line-height:.9">${E.esc(p.badge[0])}</div>
        <div style="font:800 28px ${BODY};line-height:1.1;margin-top:8px;width:200px">${E.esc(p.badge[1])}</div></div>`);
      [els.lead, els.head, els.sub, els.cta, els.badge].forEach(e => layer.appendChild(e));
    },
    render(t) {
      const enter = (el, t0, dur = .5) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 9}px)` }) };
      enter(els.lead, at.type); enter(els.head, at.type + .15, .55); enter(els.sub, at.type + .6); enter(els.cta, at.type + .85);
      const bk = E.bez(.34, 1.5, .64, 1)(E.P(t, at.badge, at.badge + .45));                // the sticker slaps on, one overshoot
      E.css(els.badge, { opacity: String(Math.min(1, bk * 2)), transform: `rotate(${(-8 + 12 * (1 - Math.min(1, bk))).toFixed(2)}deg) scale(${(.4 + .6 * bk).toFixed(3)})` });
      const pk = pinchE(E.P(t, at.squeeze, at.squeeze + .55)), wob = t > at.squeeze ? Math.exp(-(t - at.squeeze - .55) * 6) * Math.sin((t - at.squeeze) * 30) * .04 * (t > at.squeeze + .55 ? 1 : 0) : 0;
      els.sq.style.transform = `scaleX(${(1 - .12 * pk).toFixed(4)})`;
      pinch(pk + wob);
      // the capsule glides in along its own axis from the lower right, then floats and turns slowly (the print ends facing us)
      const ek = glide(E.P(t, T0, T0 + 1.15)), dir = [Math.cos(ANG), Math.sin(ANG)];
      const cx = 1.85 + dir[0] * 9 * (1 - ek), cy = -1.3 + dir[1] * 9 * (1 - ek) + Math.sin(t * 1.3) * .05;
      cap.position.set(cx, cy, 0);
      cap.rotation.set(.08 * Math.sin(t * .7), -.75 + .72 * E.bez(.3, 0, .2, 1)(E.P(t, T0, N + .6)), -(Math.PI / 2 - ANG) + .03 * Math.sin(t * .9));
      cap.scale.setScalar(1.3);
      // beads follow the surface; a few shiver on the squeeze
      dropBase.forEach((d, i) => {
        const sh = pk > 0 && Math.abs(d[1]) < 1.4 ? (1 - Math.min(1, Math.abs(d[1]) / 1.4)) * .03 * Math.sin(t * 60 + i) * Math.exp(-Math.max(0, t - at.squeeze) * 3) : 0;
        V.set(d[0] * (1.012 + sh), d[1], d[2] * (1.012 + sh)); E3.set(0, d[4], 0); Q.setFromEuler(E3); S.set(d[3], d[3] * .82, d[3] * .55);
        M4.compose(V, Q, S); drops.setMatrixAt(i, M4);
      });
      drops.instanceMatrix.needsUpdate = true;
      minis.forEach((m, k) => { const b = m.userData.base; m.position.set(b[0] + Math.sin(t * .4 + k) * .12, b[1] + Math.cos(t * .5 + k) * .1, b[2]); m.rotation.z = b[3] + t * .06 * (k % 2 ? 1 : -1) });
      const u = E.bez(.3, 0, .2, 1)(E.P(t, T0, N + 1));
      g.camera.position.set(-.3 + .3 * u, .2 - .2 * u, 14 - .6 * u); g.camera.lookAt(0, 0, 0);
      if (bokeh) bokeh.uniforms.focus.value = g.camera.position.distanceTo(cap.position);
      g.draw(t);
    },
  };
});
