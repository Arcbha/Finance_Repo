// @shot {"props": ["company", "kicker", "figure", "stake", "sub", "logo"], "anchors": ["in", "bet", "figure", "morph", "stake", "pull", "sub"]}
// CrystalPellet: carousel slide 1 (COLD OPEN · HOOK · signature shot), storyboard FINAL v3.
// One sugar crystal in macro on molasses-black, amber rim light. A glint crosses its top facet on "betting"; on the
// morph its facets round off and its frost clears to glass: it becomes a PLA pellet (one mesh, two shapes: crystal =
// a convex polyhedron, pellet = a superellipsoid, both sampled on the same sphere directions). "plastic" fills amber on
// the frame the pellet's highlight blooms. Then a pull-back: the pellet sits on a heap, white crystals on the left and
// clear pellets on the right (the composition the closing slide returns to).
// Composed for the 4:5 crop: slide (0..1350) = world y 285..1635; text inside slide y 150..1180, x 72..1008.
'use strict';
E.shot('CrystalPellet', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 5;
  const C = { amber: '#F2A93B', amberRGB: '242,169,59', type: '#F7EFE3', typeRGB: '247,239,227', g0: '#2A1810', g1: '#160C07', g2: '#070403' };
  const BAND = 285, sy = y => BAND + y;                                   // slide y → world y
  const out = E.bez(.16, 1, .3, 1), pop = E.bez(.34, 1.4, .64, 1), glide = E.bez(.42, 0, .18, 1), line = E.bez(.25, .8, .25, 1), morphE = E.bez(.55, 0, .25, 1);
  const DISP = "'Clash Display', Archivo, sans-serif"   // the post's headline + numbers face (has ₹); body = Satoshi;
  const figTxt = '₹' + Number(p.figure.value).toLocaleString('en-IN') + ' crore';   // from figures:pla_capex_cr, never typed
  const CANVAS_TOP = 520, CANVAS_H = 1635 - sy(520);                      // the 3D canvas covers slide 520 → the band's foot
  let g, hero, heroGeo, mat, glint, rim, bloom, posC, posP, nC, nP, kick, l1, l2, l3, l4, plasticEl, under, sub, fitted = false;

  // ---------- the two shapes, sampled on the same directions ----------
  const PL = [];                                                           // crystal planes [nx, ny, nz, h]
  const plane = (x, y, z, h) => { const l = Math.hypot(x, y, z); PL.push([x / l, y / l, z / l, h]) };
  plane(0, 1, 0, .29); plane(0, -1, 0, .31); plane(0, 0, 1, .42); plane(0, 0, -1, .41);
  plane(0, 1, 1, .39); plane(0, -1, 1, .41); plane(0, 1, -1, .38); plane(0, -1, -1, .40);
  plane(1, 0, 0, .70); plane(-1, 0, 0, .69);
  plane(1, .62, 0, .60); plane(1, -.55, .08, .63); plane(-1, .5, -.1, .61); plane(-1, -.6, 0, .64);   // monoclinic end faces, a little skew
  plane(1, 0, .55, .66); plane(-1, .1, -.5, .65); plane(1, .3, -.5, .67); plane(-1, 0, .6, .66);
  plane(1, 1, 1, .66); plane(-1, 1, -1, .64); plane(1, -1, -1, .68); plane(-1, -1, 1, .67); plane(1, 1, -1, .65); plane(-1, 1, 1, .66);
  const rC = (x, y, z) => { let r = 9; for (const q of PL) { const d = q[0] * x + q[1] * y + q[2] * z; if (d > 1e-6) r = Math.min(r, q[3] / d) } return r };
  const A = .36, B = .52, NE = 5.2;                                        // pellet: round section A, half-length B, end squareness NE
  const rP = (x, y, z) => Math.pow(Math.pow((y * y + z * z) / (A * A), NE / 2) + Math.pow(Math.abs(x) / B, NE), -1 / NE);
  const nPel = (x, y, z) => {                                              // gradient of the superellipsoid
    const q = (y * y + z * z) / (A * A) + 1e-9, gx = NE * Math.pow(Math.abs(x) / B, NE - 1) * Math.sign(x) / B;
    const gq = (NE / 2) * Math.pow(q, NE / 2 - 1) * 2 / (A * A);
    const v = [gx, gq * y, gq * z], l = Math.hypot(...v) || 1; return [v[0] / l, v[1] / l, v[2] / l];
  };

  function buildHero(T) {
    const base = new T.IcosahedronGeometry(1, 46).toNonIndexed(), src = base.attributes.position.array, n = src.length;
    posC = new Float32Array(n); posP = new Float32Array(n); nC = new Float32Array(n); nP = new Float32Array(n);
    for (let i = 0; i < n; i += 3) {
      const x = src[i], y = src[i + 1], z = src[i + 2], l = Math.hypot(x, y, z), dx = x / l, dy = y / l, dz = z / l;
      const rc = rC(dx, dy, dz), rp = rP(dx, dy, dz);
      posC[i] = dx * rc; posC[i + 1] = dy * rc; posC[i + 2] = dz * rc;
      posP[i] = dx * rp; posP[i + 1] = dy * rp; posP[i + 2] = dz * rp;
      const g2 = nPel(posP[i], posP[i + 1], posP[i + 2]); nP[i] = g2[0]; nP[i + 1] = g2[1]; nP[i + 2] = g2[2];
    }
    for (let i = 0; i < n; i += 9) {                                       // crystal: flat normals per triangle (sharp facets)
      const ax = posC[i + 3] - posC[i], ay = posC[i + 4] - posC[i + 1], az = posC[i + 5] - posC[i + 2];
      const bx = posC[i + 6] - posC[i], by = posC[i + 7] - posC[i + 1], bz = posC[i + 8] - posC[i + 2];
      let cx = ay * bz - az * by, cy = az * bx - ax * bz, cz = ax * by - ay * bx; const l = Math.hypot(cx, cy, cz) || 1; cx /= l; cy /= l; cz /= l;
      for (let k = 0; k < 9; k += 3) { nC[i + k] = cx; nC[i + k + 1] = cy; nC[i + k + 2] = cz }
    }
    heroGeo = new T.BufferGeometry();
    heroGeo.setAttribute('position', new T.BufferAttribute(new Float32Array(posC), 3));
    heroGeo.setAttribute('normal', new T.BufferAttribute(new Float32Array(nC), 3));
    mat = new T.MeshPhysicalMaterial({ color: new T.Color('#FFF7EC'), roughness: .24, metalness: 0, transmission: .3, thickness: .9, ior: 1.52,
      clearcoat: 0, clearcoatRoughness: .08, attenuationColor: new T.Color('#E39A3E'), attenuationDistance: 1.1, envMapIntensity: 1.4, specularIntensity: 1, sheen: 0 });
    hero = new T.Mesh(heroGeo, mat);
    hero.scale.setScalar(.42);
    hero.position.set(0, 2.42, .2);
    g.scene.add(hero);
  }

  // ---------- the heap: crystals on the left, pellets on the right ----------
  const HR = 6.2, HH = 2.25, hgt = r => HH * Math.max(0, 1 - Math.pow(r / HR, 1.35));
  function buildHeap(T) {
    const rnd = E.rng(20261117), m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), s = new T.Vector3(), v = new T.Vector3();
    const cryG = new T.BoxGeometry(1, .62, .74), pelG = new T.CapsuleGeometry(.36, .3, 4, 12);
    const cryM = new T.MeshStandardMaterial({ color: new T.Color('#E6D8C2'), roughness: .34, metalness: 0, envMapIntensity: .8 });
    const pelM = new T.MeshPhysicalMaterial({ color: new T.Color('#F1ECE1'), roughness: .04, metalness: 0, transparent: true, opacity: .62, clearcoat: 1, clearcoatRoughness: .05, envMapIntensity: 2.2 });
    const NC = 2600, NP = 2600, cry = new T.InstancedMesh(cryG, cryM, NC), pel = new T.InstancedMesh(pelG, pelM, NP);
    let ic = 0, ip = 0, guard = 0;
    while ((ic < NC || ip < NP) && guard++ < 40000) {
      const r = HR * Math.sqrt(rnd()), a = rnd() * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r * .9 - .6;
      const side = x + (rnd() - .5) * .5;                                  // a slightly ragged seam down the middle
      const y = hgt(Math.hypot(x, z + .6)) - rnd() * .22;
      if (Math.hypot(x, y - 2.42, z - .2) < .55) continue;                 // leave room for the hero
      const sc = .15 + rnd() * .09;
      e.set(rnd() * 6.3, rnd() * 6.3, rnd() * 6.3); q.setFromEuler(e); v.set(x, y, z);
      if (side < 0 && ic < NC) { s.set(sc, sc, sc); m4.compose(v, q, s); cry.setMatrixAt(ic++, m4) }
      else if (side >= 0 && ip < NP) { s.set(sc * .82, sc * .82, sc * .82); m4.compose(v, q, s); pel.setMatrixAt(ip++, m4) }
    }
    cry.count = ic; pel.count = ip;
    g.scene.add(cry, pel);
  }

  // camera path: a creep that never stops (0 → 7 % by the pull), then the glide back (7 → 100 %): one direction, monotonic
  const CAM0 = [.16, 2.6, 1.32], CAM1 = [0, 4.1, 8.4], TGT0 = [0, 2.5, .2], TGT1 = [0, 1.75, 0];
  const camU = t => t < at.pull ? .07 * E.P(t, T0, at.pull) : .07 + .93 * glide(E.P(t, at.pull, N - .1));

  const txt = (cls, html, top, fs, extra = '') => E.el(`<div class="abs ${cls}" style="left:72px;top:${sy(top)}px;font-family:${DISP};font-weight:600;font-size:${fs}px;line-height:1;letter-spacing:-.005em;color:${C.type};white-space:nowrap;transform-origin:0 50%;z-index:5;${extra}">${html}</div>`);

  return {
    z: 4,
    win: [T0 - .01, N + .5],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],                           // the page holds still; the lens inside carries the motion
    fast: [[at.pull + .15, at.pull + .9]],
    events: [T0, at.bet, at.bet + .5, at.figure, at.figure + .2, at.morph, at.morph + .35, at.stake, at.pull, at.pull + .7, at.sub, N - .4],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="molasses-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;
        background:radial-gradient(ellipse 760px 520px at 560px ${sy(860)}px, rgba(${C.amberRGB},.17), transparent 70%),
        radial-gradient(ellipse 900px 1100px at 540px 960px, ${C.g0}, ${C.g1} 58%, ${C.g2})"></div>`));
      g = E.gl({ parent: layer, z: 2, x: 0, y: sy(CANVAS_TOP), w: 1080, h: CANVAS_H, fov: 30, camera: CAM0, target: TGT0, env: true,
        bloom: { strength: .35, radius: .6, threshold: .9 }, exposure: .82 });
      E.css(g.canvas, { maskImage: 'linear-gradient(to bottom, transparent 0, #000 18%)', webkitMaskImage: 'linear-gradient(to bottom, transparent 0, #000 18%)' });
      g.canvas.dataset.asset = 'crystal-pellet-heap';
      const T = g.THREE;
      g.scene.environmentIntensity = .14;
      g.scene.fog = new T.Fog(new T.Color('#140A06'), 3.2, 15);
      rim = new T.DirectionalLight(new T.Color(C.amber), 5.5); rim.position.set(-1.2, 3.2, -5); g.scene.add(rim);
      const rim2 = new T.SpotLight(new T.Color('#FFB34D'), 9, 9, .5, .7, 1.2); rim2.position.set(1.8, 4.4, -2.2); rim2.target.position.set(0, 2.4, .2); g.scene.add(rim2, rim2.target);
      const key = new T.DirectionalLight(new T.Color('#FFF1DE'), .55); key.position.set(-3, 5, 4); g.scene.add(key);
      glint = new T.PointLight(new T.Color('#FFF4E2'), 0, 3.2, 1.6); g.scene.add(glint);
      bloom = g.passes.find(x => x.strength !== undefined);
      buildHero(T); buildHeap(T);
      // the copy (type ladder: hero 132 · heading 88 · tag 26)
      kick = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;display:flex;align-items:center;gap:20px;z-index:5;opacity:0">
        <div style="background:#fff;border-radius:10px;padding:7px 12px;display:flex"><img data-asset="logo-balrampur" src="${E.asset(p.logo)}" style="height:30px;display:block"></div>
        <div style="font:600 26px Satoshi,Inter,sans-serif;letter-spacing:.12em;color:rgba(${C.typeRGB},.78)">${E.esc(p.kicker)}</div></div>`);
      l1 = txt('', E.esc(p.company), 214, 88);
      l2 = txt('', 'is betting', 316, 88, 'opacity:0');
      l3 = txt('', E.esc(figTxt), 414, 132, 'opacity:0'); l3.dataset.hero = '1';
      under = E.el(`<div class="abs" style="left:72px;top:${sy(556)}px;height:7px;width:10px;border-radius:4px;background:${C.amber};transform-origin:0 50%;transform:scaleX(0);z-index:5;box-shadow:0 0 22px rgba(${C.amberRGB},.55)"></div>`);
      l4 = txt('', `on <span data-asset="plastic-word" style="display:inline-block;transform-origin:20% 60%">${E.esc(p.stake)}</span>.`, 586, 88, 'opacity:0');
      plasticEl = l4.querySelector('span');
      sub = E.el(`<div class="abs" style="left:72px;top:${sy(1112)}px;font:600 44px Satoshi,Inter,sans-serif;color:${C.type};z-index:5;opacity:0;padding:12px 20px 14px;margin-left:-18px;border-radius:14px;background:rgba(22,12,7,.62);backdrop-filter:blur(6px)">${E.esc(p.sub)}</div>`);
      layer.appendChild(E.el(`<div class="abs" style="left:0;top:${sy(1150)}px;width:1080px;height:${1635 - sy(1150) + 40}px;z-index:3;background:linear-gradient(180deg,rgba(7,4,3,0),rgba(7,4,3,.55) 45%,rgba(7,4,3,.82))"></div>`));   // the chrome's foot (spine, Swipe →) reads on the heap
      [kick, l1, l2, l3, under, l4, sub].forEach(el => layer.appendChild(el));
    },
    render(t) {
      if (!fitted && document.fonts && document.fonts.check(`600 88px "Clash Display"`)) {   // every line fits the 936 px column
        for (const el of [l1, l2, l3, l4]) { const w = el.scrollWidth; if (w > 936) el.style.transform = `scale(${936 / w})`; el.dataset.s = w > 936 ? 936 / w : 1 }
        under.style.width = Math.min(936, l3.scrollWidth * (+l3.dataset.s || 1)) + 'px';
        fitted = true;
      }
      const sc = el => +(el.dataset.s || 1);
      // copy
      E.css(kick, { opacity: String(out(E.P(t, T0, T0 + .35))) });
      E.css(l1, { opacity: '1', transform: `scale(${sc(l1)}) translateX(${(1 - out(E.P(t, T0 - .4, T0 + .3))) * -14}px)` });
      const k2 = out(E.P(t, at.bet, at.bet + .38));
      E.css(l2, { opacity: String(k2), transform: `scale(${sc(l2)}) translateX(${(1 - k2) * -46}px)` });
      const k3 = out(E.P(t, at.figure, at.figure + .34));
      E.css(l3, { opacity: String(k3), filter: `blur(${(1 - k3) * 12}px)`, transform: `scale(${sc(l3) * (1.05 - .05 * k3)})` });
      E.css(under, { transform: `scaleX(${line(E.P(t, at.figure + .12, at.figure + .55))})` });
      const k4 = out(E.P(t, at.morph + .28, at.morph + .62));
      E.css(l4, { opacity: String(k4), transform: `scale(${sc(l4)}) translateX(${(1 - k4) * -46}px)` });
      const ks = E.P(t, at.stake, at.stake + .22), kp = E.P(t, at.stake, at.stake + .5);
      E.css(plasticEl, { color: ks > 0 ? `rgb(${C.amberRGB})` : C.type, transform: `scale(${1 + .1 * Math.sin(Math.PI * kp) * (1 - kp * .4)})`,
        textShadow: ks > 0 ? `0 0 ${34 * (1 - kp) + 10}px rgba(${C.amberRGB},${.75 - .45 * kp})` : 'none' });
      const k5 = out(E.P(t, at.sub, at.sub + .4));
      E.css(sub, { opacity: String(k5), transform: `translateX(${(1 - k5) * -40}px)` });
      // the morph: crystal → pellet (one mesh)
      const k = morphE(E.P(t, at.morph, at.stake + .05));
      const pa = heroGeo.attributes.position.array, na = heroGeo.attributes.normal.array;
      for (let i = 0; i < pa.length; i++) pa[i] = posC[i] + (posP[i] - posC[i]) * k;
      for (let i = 0; i < na.length; i += 3) {
        const x = nC[i] + (nP[i] - nC[i]) * k, y = nC[i + 1] + (nP[i + 1] - nC[i + 1]) * k, z = nC[i + 2] + (nP[i + 2] - nC[i + 2]) * k, l = Math.hypot(x, y, z) || 1;
        na[i] = x / l; na[i + 1] = y / l; na[i + 2] = z / l;
      }
      heroGeo.attributes.position.needsUpdate = true; heroGeo.attributes.normal.needsUpdate = true;
      mat.roughness = .24 - .2 * k; mat.transmission = .3 + .65 * k; mat.clearcoat = k;
      const tt = t - T0;
      hero.rotation.set(.32 + .04 * Math.sin(tt * .7), -.55 + tt * .09, .12);
      // the glint across the top facet on "betting"
      const kg = E.P(t, at.bet, at.bet + .9);
      glint.position.set(-1.1 + 2.2 * kg, 3.05, .95); glint.intensity = 2.2 * Math.sin(Math.PI * kg);
      // the bloom of the pellet's highlight on "plastic"
      const kb = E.P(t, at.stake - .05, at.stake + .6);
      if (bloom) bloom.strength = .35 + .55 * Math.sin(Math.PI * Math.min(1, kb * 1.6)) * (1 - kb * .5) * (kb > 0 ? 1 : 0);
      rim.intensity = 5.5 + 3 * Math.sin(Math.PI * kb);
      // the lens: creep, then the pull-back reveal
      const u = camU(t), cp = CAM0.map((a, i) => a + (CAM1[i] - a) * u), ct = TGT0.map((a, i) => a + (TGT1[i] - a) * u);
      g.camera.position.set(...cp); g.camera.lookAt(...ct);
      g.draw(t);
    },
  };
});
