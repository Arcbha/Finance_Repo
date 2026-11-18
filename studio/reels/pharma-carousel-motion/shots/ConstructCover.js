// @shot {"props": ["head", "stake", "pre"], "anchors": ["in", "jaws", "contact", "crack", "spin"]}
// ConstructCover: carousel slide 1, the COVER (HOOK · signature), cover playbook + Constructivism (editor 2026-11-18, learned from
// the 50-design-styles reference, never copied). Near-black print ground; ONE giant deep-saffron circle (India) bleeds off the
// right edge; inside it a steel three-jaw lathe chuck rendered as a hard black-and-white cutout, a round pill dial in its face
// (6 of 10 tablets saffron). The jaws slide in, grip, and pinch BOTH the dial and the saffron circle out of round; the saffron
// tablet at a jaw cracks. The claim is huge: "squeezing" (200 px) slams in on a diagonal black band and is itself squeezed;
// "Three US buyers" top, "India's drugmakers." on a black bar at the foot. One focal point, contrast ≥ 7, a gap (how? why?).
'use strict';
E.shot('ConstructCover', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 5.2;
  const C = { saf: '#FF7A1A', safRGB: '255,122,26', type: '#F3EBDD', typeRGB: '243,235,221', ground: '#121113' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), glide = E.bez(.5, 0, .14, 1), press = E.bez(.6, 0, .9, .6), settle = E.bez(.2, .9, .3, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
    const JA = [30, 150, 270].map(d => d * Math.PI / 180);                 // jaw directions (two upper diagonals + bottom)
  const PA = k => (18 + 36 * k) * Math.PI / 180;                         // tablet k sits at 18° + 36°k
  const SAF = [2, 1, 0, 9, 8, 7];                                         // the six saffron tablets, in lighting order (90° → 270°)
  const CRACK = 7;                                                        // the tablet at 270°, right on the bottom jaw
  const R_DIAL = 1.55, R_PILL = 1.02, R_OPEN = 3.7, R_GRIP = 1.6, R_SQZ = 1.47;
  let g, T, rig, dial, dialGeo, dialBase, foil, foilGeo, foilBase, jaws = [], pills = [], domes = [], halves = [], dust, puff, flash, bloom;
  let l1, l0, l3, band, sqzEl, circ, v3;

  const wrapA = a => Math.atan2(Math.sin(a), Math.cos(a));
  const pinch = th => JA.reduce((s, a) => s + Math.exp(-Math.pow(wrapA(th - a) / .42, 2)), 0);
  const warpR = (r, th, s) => r * (1 - s * .085 * pinch(th) + s * .028 * (1 - pinch(th)));   // squeezed in at the jaws, bulged between

  function warpGeo(geo, base, s) {
    const a = geo.attributes.position.array;
    for (let i = 0; i < a.length; i += 3) {
      const x = base[i], y = base[i + 1], r = Math.hypot(x, y), th = Math.atan2(y, x), r2 = warpR(r, th, s), k = r > 1e-6 ? r2 / r : 1;
      a[i] = x * k; a[i + 1] = y * k;
    }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
  }

  function buildChuck() {
    const steel = new T.MeshStandardMaterial({ color: new T.Color('#C9C9C9'), metalness: 1, roughness: .3, envMapIntensity: 1.4 });
    const steelDark = new T.MeshStandardMaterial({ color: new T.Color('#5C5C5C'), metalness: 1, roughness: .45, envMapIntensity: .9 });
    const slot = new T.MeshStandardMaterial({ color: new T.Color('#0A1416'), metalness: .6, roughness: .6 });
    const body = new T.Mesh(new T.CylinderGeometry(4.3, 4.3, 1.6, 160, 1).rotateX(Math.PI / 2), steelDark); body.position.z = -.8;
    const face = new T.Mesh(new T.CircleGeometry(4.3, 160), steel); face.position.z = .001;
    rig.add(body, face);
    for (const r of [1.85, 2.6, 3.35, 4.05]) {                            // machined rings on the face
      const ring = new T.Mesh(new T.TorusGeometry(r, .022, 8, 220), steelDark); ring.position.z = .01; rig.add(ring);
    }
    const bevel = new T.Mesh(new T.TorusGeometry(4.3, .09, 16, 220), steel); rig.add(bevel);
    for (const a of JA) {                                                // T-slots the jaws ride in
      const s = new T.Mesh(new T.BoxGeometry(2.9, .62, .08), slot); s.position.set(Math.cos(a) * 2.95, Math.sin(a) * 2.95, .02); s.rotation.z = a; rig.add(s);
    }
    for (let k = 0; k < 3; k++) {                                         // three socket-head bolts between the jaws
      const a = JA[k] + Math.PI / 3, b = new T.Mesh(new T.CylinderGeometry(.2, .2, .12, 40).rotateX(Math.PI / 2), steel);
      b.position.set(Math.cos(a) * 3.3, Math.sin(a) * 3.3, .06); rig.add(b);
      const hex = new T.Mesh(new T.CylinderGeometry(.09, .09, .14, 6).rotateX(Math.PI / 2), slot); hex.position.copy(b.position); hex.position.z = .08; rig.add(hex);
    }
    // jaws: stepped, rounded, serrated on the gripping face; local +x points outward from the centre
    const RB = g.X.RoundedBoxGeometry;
    for (const a of JA) {
      const j = new T.Group();
      const lo = new T.Mesh(new RB(1.7, .86, .5, 4, .06), steel); lo.position.set(.85 + .0, 0, .25);
      const hi = new T.Mesh(new RB(.9, .86, .5, 4, .06), steel); hi.position.set(.45, 0, .72);
      j.add(lo, hi);
      for (let r = 0; r < 6; r++) {                                       // serrations on the inner face
        const s = new T.Mesh(new T.BoxGeometry(.05, .86, .06), steelDark); s.position.set(-.005, 0, .1 + r * .155); s.rotation.y = Math.PI / 4; j.add(s);
      }
      j.rotation.z = a; j.userData.a = a; jaws.push(j); rig.add(j);
    }
  }

  function buildDial() {
    dialGeo = new T.CylinderGeometry(R_DIAL, R_DIAL, .1, 180, 1, false).rotateX(Math.PI / 2); dialGeo.translate(0, 0, .12);
    dialBase = Float32Array.from(dialGeo.attributes.position.array);
    dial = new T.Mesh(dialGeo, new T.MeshPhysicalMaterial({ color: new T.Color('#CFCBC4'), roughness: .42, clearcoat: 1, clearcoatRoughness: .18, sheen: .6, sheenColor: new T.Color('#FFFFFF'), envMapIntensity: .9 }));
    foilGeo = new T.CylinderGeometry(R_DIAL * .985, R_DIAL * .985, .02, 180).rotateX(Math.PI / 2); foilGeo.translate(0, 0, .06);
    foilBase = Float32Array.from(foilGeo.attributes.position.array);
    foil = new T.Mesh(foilGeo, new T.MeshStandardMaterial({ color: new T.Color('#D8DEE0'), metalness: 1, roughness: .2 }));
    const hub = new T.Mesh(new T.CylinderGeometry(.42, .42, .03, 90).rotateX(Math.PI / 2), new T.MeshStandardMaterial({ color: new T.Color('#E7E3DB'), roughness: .55 })); hub.position.z = .185;
    rig.add(dial, foil, hub);
    const domeG = new T.SphereGeometry(.27, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2).rotateX(Math.PI / 2);
    const domeM = new T.MeshPhysicalMaterial({ color: new T.Color('#FFFFFF'), roughness: .06, transmission: 1, thickness: .05, ior: 1.45, clearcoat: 1, envMapIntensity: 1.6, transparent: true, opacity: 1 });
    const tabG = new T.SphereGeometry(.2, 48, 24);
    const halfG = new T.SphereGeometry(.2, 40, 20, 0, Math.PI);
    for (let k = 0; k < 10; k++) {
      const saf = SAF.includes(k);
      const m = new T.MeshPhysicalMaterial({ color: new T.Color(saf ? '#FF7A1A' : '#ECEAE4'), roughness: saf ? .3 : .5, clearcoat: .6, emissive: new T.Color(saf ? '#FF5A00' : '#000000'), emissiveIntensity: 0, envMapIntensity: .8 });
      const pill = new T.Mesh(tabG, m); pill.scale.set(1, 1, .46); rig.add(pill); pills.push(pill);
      const dome = new T.Mesh(domeG, domeM.clone()); dome.scale.set(1, 1, .62); rig.add(dome); domes.push(dome);
    }
    const hm = pills[CRACK].material;                                     // the cracking tablet's two halves
    for (let s = 0; s < 2; s++) { const h = new T.Mesh(halfG, hm); h.scale.set(1, 1, .46); h.visible = false; rig.add(h); halves.push(h) }
  }

  function buildAir() {
    const rnd = E.rng(20261118), n = 220, pos = new Float32Array(n * 3), seed = [];
    for (let i = 0; i < n; i++) seed.push([rnd() * 9 - 4.5, rnd() * 9 - 4.5, rnd() * 3 + .4, rnd(), rnd()]);
    dust = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(pos, 3)),
      new T.PointsMaterial({ color: new T.Color('#F3EBDD'), size: .05, transparent: true, opacity: .45, depthWrite: false }));
    dust.userData.seed = seed; g.scene.add(dust);
    const m = 170, pp = new Float32Array(m * 3), ps = [];
    for (let i = 0; i < m; i++) { const a = rnd() * Math.PI * 2, sp = .6 + rnd() * 1.9; ps.push([Math.cos(a) * sp, Math.sin(a) * sp * .7 + .5, rnd() * 1.4 + .3, .5 + rnd() * .6]) }
    puff = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(pp, 3)),
      new T.PointsMaterial({ color: new T.Color('#FF9A4A'), size: .045, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending }));
    puff.userData.seed = ps; rig.add(puff);
  }

  const CAM0 = [.35, -.9, 33], CAM1 = [.2, -.6, 30.5], TGT = [0, 0, 0];
  const line = (html, top, fs, extra = '') => E.el(`<div class="abs" style="left:72px;top:${sy(top)}px;font-family:${HEAD};${HVAR};font-weight:900;font-size:${fs}px;line-height:1;color:${C.type};white-space:nowrap;z-index:6;opacity:0;${extra}">${html}</div>`);
  const enter = (el, t, t0, dur = .5) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 10}px)` }) };

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .35, T0 + .75, at.jaws, at.contact, at.crack, at.crack + .3, at.spin, N - .5],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="print-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:linear-gradient(180deg,#151416,#121113 45%,#0F0E10)"></div>`));
      // the saffron circle (India): an SVG path so the jaws can pinch it; it follows the chuck's projected centre
      const svgC = E.el(`<svg class="abs" width="1080" height="1350" viewBox="0 0 1080 1350" style="left:0;top:${BAND}px;z-index:1;overflow:visible"><path data-asset="saffron-circle" fill="${C.saf}"/></svg>`);
      layer.appendChild(svgC); circ = svgC.querySelector('path');
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, fov: 30, camera: CAM0, target: TGT, env: true, exposure: .95 });
      g.canvas.dataset.asset = 'chuck-dial-mono';
      T = g.THREE; v3 = new T.Vector3();
      g.camera.near = 15; g.camera.far = 60; g.camera.updateProjectionMatrix();
      g.scene.environmentIntensity = .35;
      rig = new T.Group(); rig.position.set(1.95, -1.05, 0); g.scene.add(rig);
      const key = new T.SpotLight(new T.Color('#FFFFFF'), 900, 80, .32, .6, 1.6); key.position.set(-9, 12, 26); key.target.position.copy(rig.position); g.scene.add(key, key.target);
      const rim = new T.DirectionalLight(new T.Color('#FFFFFF'), 2.6); rim.position.set(8, 6, -2); g.scene.add(rim);
      const rim2 = new T.DirectionalLight(new T.Color('#FFFFFF'), 1.0); rim2.position.set(-8, -6, 4); g.scene.add(rim2);
      g.scene.add(new T.HemisphereLight(new T.Color('#FFFFFF'), new T.Color('#1A1A1A'), .4));
      flash = new T.PointLight(new T.Color('#FF8A3A'), 0, 4, 1.5); rig.add(flash);
      bloom = null;
      buildChuck(); buildDial(); buildAir();
      // copy (cover playbook): the claim huge; "squeezing" 200 px on a diagonal black band; the foot on a black bar
      const [h1, h3] = p.head;
      l1 = line(E.esc(h1), 150, 112);
      l0 = line(E.esc(p.pre), 290, 60, 'font-weight:800');
      band = E.el(`<div class="abs" data-asset="diagonal-band" style="left:-60px;top:${sy(372)}px;width:1260px;height:236px;z-index:5;transform-origin:0 50%;transform:rotate(-12deg) scaleX(0);background:#0B0A0C;box-shadow:0 0 0 3px rgba(243,235,221,.0)">
        <div style="position:absolute;left:150px;top:6px;font-family:${HEAD};${HVAR};font-weight:900;font-size:204px;line-height:1.05;color:${C.type};white-space:nowrap"><span data-asset="squeeze-word" style="display:inline-block;transform-origin:0 70%">${E.esc(p.stake)}</span></div>
        <div style="position:absolute;left:150px;right:120px;bottom:12px;height:5px;background:${C.saf}"></div></div>`);
      sqzEl = band.querySelector('span');
      layer.appendChild(E.el(`<div class="abs" data-asset="foot-bar" style="left:0;top:${sy(1092)}px;width:1080px;height:150px;z-index:5;background:#0B0A0C"></div>`));
      l3 = line(E.esc(h3), 1112, 100);
      layer.appendChild(E.el(`<div class="abs" data-asset="construct-square" style="left:72px;top:${sy(990)}px;width:64px;height:64px;z-index:5;background:${C.type}"></div>`));     // the constructivist square
      layer.appendChild(E.el(`<svg class="abs" width="1080" height="1920" style="left:0;top:0;z-index:7;pointer-events:none;mix-blend-mode:overlay;opacity:.22"><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1920" filter="url(#gr)"/></svg>`));
      [l1, l0, band, l3].forEach(el => layer.appendChild(el));
    },
    render(t) {
      enter(l1, t, T0 + .15); enter(l0, t, T0 + .35); enter(l3, t, T0 + .55);
      const bk = E.bez(.7, 0, .2, 1)(E.P(t, at.contact - .55, at.contact - .05));    // the band whips in along its diagonal, just before the grip
      band.style.transform = `rotate(-12deg) scaleX(${bk.toFixed(4)})`; band.firstElementChild.style.opacity = String(E.P(t, at.contact - .25, at.contact - .05));
      // the stake word: squeezed when the jaws grip, saffron on the crack
      const grip = press(E.P(t, at.contact, at.crack)), hit = E.P(t, at.crack, at.crack + .45);
      const sx = 1 - .12 * grip + .07 * settle(hit);
      sqzEl.style.transform = `scaleX(${sx.toFixed(4)})`;
      const ck = out(E.P(t, at.crack - .05, at.crack + .25));
      sqzEl.style.color = ck > 0 ? `rgb(${Math.round(243 + (255 - 243) * ck)},${Math.round(235 + (122 - 235) * ck)},${Math.round(221 + (26 - 221) * ck)})` : C.type;
      sqzEl.style.textShadow = 'none';
      // camera: one slow push, monotonic
      const u = E.bez(.3, 0, .2, 1)(E.P(t, T0, N));
      g.camera.position.set(...CAM0.map((v, i) => v + (CAM1[i] - v) * u)); g.camera.lookAt(...TGT); g.camera.updateMatrixWorld();
      // the lathe turns once it grips
      const sp = Math.max(0, t - at.spin); rig.rotation.z = -.2 * (sp < .8 ? sp * sp / 1.6 : sp - .4);
      // jaws: slide in, grip, press
      const r = R_OPEN + (R_GRIP - R_OPEN) * glide(E.P(t, at.jaws, at.contact)) + (R_SQZ - R_GRIP) * grip;
      for (const j of jaws) j.position.set(Math.cos(j.userData.a) * r, Math.sin(j.userData.a) * r, 0);
      // the dial squeezes out of round
      const s = grip;
      warpGeo(dialGeo, dialBase, s); warpGeo(foilGeo, foilBase, s);
      for (let k = 0; k < 10; k++) {
        const th = PA(k), rr = warpR(R_PILL, th, s), x = Math.cos(th) * rr, y = Math.sin(th) * rr;
        const near = Math.exp(-Math.pow(wrapA(th - JA.reduce((b, a) => Math.abs(wrapA(th - a)) < Math.abs(wrapA(th - b)) ? a : b)) / .5, 2));
        pills[k].position.set(x, y, .25); pills[k].rotation.z = th; pills[k].rotation.y = s * near * .35 * (k % 2 ? 1 : -1);
        domes[k].position.set(x, y, .17); domes[k].scale.set(1 - .18 * s * near, 1 + .06 * s * near, .62 - .2 * s * near);
        const si = SAF.indexOf(k);
        if (si >= 0) pills[k].material.emissiveIntensity = (out(E.P(t, T0 + .2 + si * .13, T0 + .5 + si * .13))) * (1.05 + .25 * Math.sin(t * 2.1 + k));
      }
      // the crack: the bottom saffron tablet splits, powder puffs, a flash
      const cracked = t >= at.crack;
      pills[CRACK].visible = !cracked;
      const cp = pills[CRACK].position, sep = settle(E.P(t, at.crack, at.crack + .7));
      halves.forEach((h, i) => {
        h.visible = cracked; const sg = i ? 1 : -1;
        h.position.set(cp.x + sg * .09 * sep, cp.y - .02 * sep, .25 + .04 * sep); h.rotation.set(0, sg * .5 * sep, PA(CRACK) + (i ? 0 : Math.PI) + sg * .25 * sep);
      });
      domes[CRACK].scale.z = cracked ? .62 - .34 * sep : domes[CRACK].scale.z;
      domes[CRACK].material.opacity = cracked ? 1 - .5 * sep : 1;
      const pk = E.P(t, at.crack, at.crack + 1.6), pa = puff.geometry.attributes.position.array;
      puff.userData.seed.forEach((q, i) => {
        const e = 1 - Math.pow(1 - Math.min(1, pk / q[3]), 3);
        pa[i * 3] = cp.x + q[0] * .55 * e; pa[i * 3 + 1] = cp.y + q[1] * .38 * e - .5 * pk * pk; pa[i * 3 + 2] = .3 + q[2] * .5 * e;
      });
      puff.geometry.attributes.position.needsUpdate = true;
      puff.material.opacity = cracked ? .95 * (1 - E.P(t, at.crack + .3, at.crack + 1.8)) : 0;
      flash.position.set(cp.x, cp.y, .9); flash.intensity = cracked ? 9 * Math.exp(-(t - at.crack) * 5) : 0;
      if (bloom) bloom.strength = .5 + (cracked ? .5 * Math.exp(-(t - at.crack) * 3.5) : 0);
      // ambient dust drifting through the cyan rim light (never stops)
      const da = dust.geometry.attributes.position.array;
      dust.userData.seed.forEach((q, i) => { da[i * 3] = q[0] + Math.sin(t * .35 + q[3] * 9) * .25; da[i * 3 + 1] = 4.5 - ((4.5 - q[1] + t * .1) % 9); da[i * 3 + 2] = q[2] });
      dust.geometry.attributes.position.needsUpdate = true;
      // the saffron circle: centred on the chuck's projected centre, wipes in, then pinched by the jaws (screen angles)
      const P = (x, y) => { v3.set(x, y, 0); rig.localToWorld(v3); v3.project(g.camera); return [(v3.x + 1) * 540, (1 - v3.y) * 675] };
      rig.updateMatrixWorld();
      const [ccx, ccy] = P(0, 0), [ex, ey] = P(4.3, 0), R0 = Math.hypot(ex - ccx, ey - ccy) * 1.22;
      const ci = E.bez(.2, 1.25, .4, 1)(E.P(t, T0, T0 + .6)), R = R0 * (.55 + .45 * ci);
      const jawsS = JA.map(a => -(a + rig.rotation.z));
      const pin = th => jawsS.reduce((q, a) => q + Math.exp(-Math.pow(Math.atan2(Math.sin(th - a), Math.cos(th - a)) / .38, 2)), 0);
      let d = ''; for (let k = 0; k <= 160; k++) { const th = k / 160 * Math.PI * 2, rr = R * (1 - grip * .075 * pin(th) + grip * .02 * (1 - pin(th))); d += (k ? 'L' : 'M') + (ccx + Math.cos(th) * rr).toFixed(1) + ' ' + (ccy + Math.sin(th) * rr).toFixed(1) }
      circ.setAttribute('d', d + 'Z'); circ.style.opacity = String(Math.min(1, ci * 2));
      g.draw(t);
    },
  };
});
