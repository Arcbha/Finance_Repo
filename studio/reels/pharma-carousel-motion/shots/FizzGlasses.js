// @shot {"props": ["kicker", "hero", "head", "accent", "glasses", "last", "ringLabel"], "anchors": ["in", "pour", "last"]}
// FizzGlasses: carousel slide 2 (LOCK-IN · data, a designed STILL; the companion frame at the end of the window is used).
// Five tall glasses of fizzing water on a lilac-to-peach studio sweep: an effervescent tablet dissolves at the foot of
// each, and the liquid level IS the company's operating margin (Jul–Sep 2026). A saffron ring on each glass marks where
// the level stood a year earlier. Four glasses sit below their ring; Aurobindo's sits just above it.
// Orthographic camera in CSS pixels (1 unit = 1 px of the slide), so labels sit exactly under their glass.
'use strict';
E.shot('FizzGlasses', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 2.2;
  const C = { ink: '#25142F', inkRGB: '37,20,47', coral: '#E2453B', saf: '#FF9A2E', mint: '#7EDFC9' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), fill = E.bez(.3, .0, .2, 1);
  const HEAD = "'Bricolage Grotesque', Archivo, sans-serif", BODY = "Satoshi, Inter, sans-serif";
  const n = p.glasses.length, COL = 936 / n, GH = 360, GR = 58, BASE = 20, TOP = 628;  // glass height, radius; slide y of the rims
  const MAXM = 36;                                                         // margin % that would fill the glass to the brim
  const gx = i => 72 + COL * (i + .5);                                     // slide x of glass i
  const level = m => (GH - BASE - 26) * (m / MAXM);                        // px of liquid above the glass floor
  const W2 = 540, H2 = 675, wx = x => x - W2, wy = y => H2 - y;            // slide px → world
  let g, T, glasses = [], els = []; const U = {};

  function sweep() {                                                       // the studio backdrop as a screen-space texture
    const c = document.createElement('canvas'); c.width = 8; c.height = 1350; const x = c.getContext('2d');
    const gr = x.createLinearGradient(0, 0, 0, 1350);
    [[0, '#E9E2FA'], [.28, '#EFE6F8'], [.52, '#F7EBF0'], [.72, '#FCEADF'], [.86, '#F8DFD0'], [1, '#F1D3C3']].forEach(([o, c2]) => gr.addColorStop(o, c2));
    x.fillStyle = gr; x.fillRect(0, 0, 8, 1350);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
  }
  function shadowTex() {
    const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
    const gr = x.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, 'rgba(60,30,70,.42)'); gr.addColorStop(.45, 'rgba(60,30,70,.2)'); gr.addColorStop(.75, 'rgba(60,30,70,.06)'); gr.addColorStop(1, 'rgba(60,30,70,0)');
    x.fillStyle = gr; x.fillRect(0, 0, 256, 256); const t = new T.CanvasTexture(c); return t;
  }

  function buildGlass(i, f) {
    const grp = new T.Group(); grp.position.set(wx(gx(i)), wy(TOP + GH), 0);   // origin = glass floor centre (bottom outside)
    const prof = [];                                                        // lathe profile: outer wall up, rim, inner wall down, thick base
    const ro = GR, rb = GR * .9, ri = GR - 4;
    prof.push(new T.Vector2(.01, 0), new T.Vector2(rb, 0), new T.Vector2(rb + 2, 3));
    for (let k = 0; k <= 10; k++) { const h = 3 + (GH - 3) * k / 10; prof.push(new T.Vector2(rb + (ro - rb) * k / 10, h)) }
    prof.push(new T.Vector2(ro - 2, GH + 1.5), new T.Vector2(ri, GH));
    for (let k = 10; k >= 0; k--) { const h = BASE + (GH - BASE) * k / 10; prof.push(new T.Vector2(ri * .9 + (ri - ri * .9) * k / 10, h)) }
    prof.push(new T.Vector2(.01, BASE));
    const glass = new T.Mesh(new T.LatheGeometry(prof, 120), new T.MeshPhysicalMaterial({ color: new T.Color('#FFFFFF'), roughness: .02, transmission: 1, thickness: 6, ior: 1.5,
      specularIntensity: 1, clearcoat: 1, clearcoatRoughness: .02, envMapIntensity: 2.2, side: T.DoubleSide, attenuationColor: new T.Color('#EAF7FF'), attenuationDistance: 400 }));
    grp.add(glass);
    const liqMat = new T.MeshPhysicalMaterial({ color: new T.Color(f.fig.value >= f.fig.prev ? '#7FE3BE' : '#8FE3D8'), roughness: .14, transmission: 0, clearcoat: 1, sheen: .5, sheenColor: new T.Color('#E8FFF9'),
      emissive: new T.Color('#1E9C8E'), emissiveIntensity: .08, envMapIntensity: 1.1 });
    const liq = new T.Mesh(new T.CylinderGeometry(1, 1, 1, 96, 1, false), liqMat); grp.add(liq);
    const men = new T.Mesh(new T.CircleGeometry(1, 96).rotateX(-Math.PI / 2), new T.MeshPhysicalMaterial({ color: new T.Color('#BFF5EA'), roughness: .1, envMapIntensity: 1.5 }));
    grp.add(men);
    const foam = new T.Mesh(new T.TorusGeometry(1, .06, 8, 96).rotateX(Math.PI / 2), new T.MeshStandardMaterial({ color: new T.Color('#FFFFFF'), roughness: .9 }));
    grp.add(foam);
    // the year-earlier level: a saffron band around the glass
    const ring = new T.Mesh(new T.TorusGeometry(ro + 3.2, 2.6, 12, 120).rotateX(Math.PI / 2), new T.MeshStandardMaterial({ color: new T.Color(C.saf), emissive: new T.Color('#FF8A1F'), emissiveIntensity: .55, roughness: .35 }));
    ring.position.y = BASE + level(f.fig.prev); grp.add(ring);
    // the tablet, dissolving, and its bubbles
    const tab = new T.Mesh(new T.CylinderGeometry(34, 34, 11, 64), new T.MeshStandardMaterial({ color: new T.Color('#FBFAF6'), roughness: .85 }));
    tab.position.set(-4, BASE + 7, 6); tab.rotation.set(.18, 0, .1); grp.add(tab);
    const NB = 150, bub = new T.InstancedMesh(new T.SphereGeometry(1, 12, 8), new T.MeshStandardMaterial({ color: new T.Color('#FFFFFF'), roughness: .15, emissive: new T.Color('#FFFFFF'), emissiveIntensity: .25 }), NB);
    const rnd = E.rng(4000 + i), seeds = [];
    for (let b = 0; b < NB; b++) seeds.push([rnd() * 2 - 1, rnd() * 2 - 1, rnd(), 1.2 + rnd() * 3.4, .35 + rnd() * .5]);
    grp.add(bub);
    const sh = new T.Mesh(new T.PlaneGeometry(GR * 3.2, GR * 1.1), new T.MeshBasicMaterial({ map: shadowTex(), transparent: true, depthWrite: false }));
    sh.rotation.x = -Math.PI / 2; sh.position.set(14, .5, 10); grp.add(sh);
    g.scene.add(grp);
    glasses.push({ grp, liq, men, foam, tab, bub, seeds, f, ri });
  }

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, at.pour, at.pour + .6, at.last],
    build() {
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, ortho: true, camera: [0, 150, 2000], target: [0, 0, 0], env: true, exposure: 1.0, toneMapping: 0 });
      g.canvas.dataset.asset = 'fizz-glasses';
      T = g.THREE;
      // the ortho camera, tilted ~4°: rims read as thin ellipses; re-centre so slide px map 1:1 at the glass rims
      g.camera.position.set(0, 140, 2000); g.camera.lookAt(0, 0, 0); g.camera.updateMatrixWorld();
      g.scene.background = sweep();
      g.scene.environmentIntensity = .9;
      const key = new T.DirectionalLight(new T.Color('#FFFFFF'), 2.2); key.position.set(-600, 900, 900); g.scene.add(key);
      const back = new T.DirectionalLight(new T.Color('#FFD9C2'), 1.4); back.position.set(500, 300, -800); g.scene.add(back);
      g.scene.add(new T.HemisphereLight(new T.Color('#F3ECFF'), new T.Color('#F2D2C0'), 1.1));
      p.glasses.forEach((f, i) => buildGlass(i, f));
      // copy
      const txt = (html, top, css) => { const e = E.el(`<div class="abs" style="left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;${css}">${html}</div>`); layer.appendChild(e); els.push(e); return e };
      U.kick = txt(E.esc(p.kicker), 150, `font:600 30px ${BODY};color:rgba(${C.inkRGB},.72)`);
      U.hero = txt(E.esc(p.hero), 196, `font-family:${HEAD};font-weight:800;font-size:220px;line-height:.86;color:${C.ink};margin-left:-8px`);
      U.hero.dataset.hero = '1';
      U.h1 = txt(E.esc(p.head[0]), 400, `font-family:${HEAD};font-weight:700;font-size:88px;line-height:1;color:${C.ink}`);
      U.h2 = txt(E.esc(p.head[1]).replace(E.esc(p.accent), `<span style="color:${C.coral}">${E.esc(p.accent)}</span>`), 502, `font-family:${HEAD};font-weight:700;font-size:88px;line-height:1;color:${C.ink}`);
      U.labels = p.glasses.map((f, i) => {
        const up = f.fig.value >= f.fig.prev;
        const e = E.el(`<div class="abs" style="left:${gx(i) - COL / 2}px;width:${COL}px;top:${sy(TOP + GH + 14)}px;text-align:center;z-index:6;opacity:0">
          <div style="font:700 24px ${BODY};color:rgba(${C.inkRGB},.78)">${E.esc(f.name)}</div>
          <div style="font-family:${HEAD};font-weight:800;font-size:36px;line-height:1.1;color:${up ? '#178A6B' : C.coral};margin-top:2px">${f.fig.value}%</div>
          <div style="font-family:${HEAD};font-weight:600;font-size:22px;line-height:1.1;color:rgba(${C.inkRGB},.55)">was ${f.fig.prev}%</div></div>`);
        layer.appendChild(e); return e;
      });
      U.tag = E.el(`<div class="abs" style="left:${gx(0) + GR + 14}px;top:${sy(TOP + GH - BASE - level(p.glasses[0].fig.prev) - 32)}px;z-index:6;opacity:0;font:700 22px ${BODY};color:#C9670C;white-space:nowrap">${E.esc(p.ringLabel)}</div>`);
      layer.appendChild(U.tag);
      U.last = txt(E.esc(p.last), 1118, `font:700 44px ${BODY};color:${C.ink}`);
    },
    render(t) {
      const enter = (el, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };
      enter(U.kick, T0); enter(U.hero, T0 + .15, .5); enter(U.h1, T0 + .35); enter(U.h2, T0 + .5); enter(U.last, at.last);
      U.labels.forEach((e, i) => { const k = out(E.P(t, at.pour + .1 + i * .07, at.pour + .55 + i * .07)); E.css(e, { opacity: String(k) }) });
      E.css(U.tag, { opacity: String(out(E.P(t, at.pour + .2, at.pour + .6))) });
      glasses.forEach((G, i) => {
        const f = G.f.fig, k = fill(E.P(t, at.pour + i * .06, at.pour + 1.0 + i * .06));
        const m = f.prev + (f.value - f.prev) * k;                           // the level settles from last year's to this year's
        const h = Math.max(4, level(m) + Math.sin(t * 3 + i) * .6), r = G.ri * .9 + 1.5;
        G.liq.scale.set(r, h, r); G.liq.position.y = BASE + h / 2;
        G.men.scale.set(r, 1, r); G.men.position.y = BASE + h + .3;
        G.foam.scale.set(r - 1, 1, r - 1); G.foam.position.y = BASE + h + .6;
        const ds = 1 - .35 * E.P(t, T0, N + 3); G.tab.scale.set(ds, 1, ds);
        const M = new T.Matrix4(), q = new T.Quaternion(), s = new T.Vector3(), v = new T.Vector3();
        G.seeds.forEach((b, j) => {                                          // bubbles rise from the tablet: a pure function of t
          const life = b[4] * (h / 260 + .4), ph = ((t + b[2] * 7) / life) % 1, yy = BASE + 10 + ph * (h - 12);
          const wob = Math.sin((t + j) * 6) * 2;
          const bx = b[0] * r * .86 + wob; v.set(bx, yy, Math.sqrt(Math.max(0, r * r - bx * bx)) + 1.2);
          const rr = b[3] * (.55 + ph * .45) * (yy < BASE + h ? 1 : 0);
          s.set(rr, rr, rr); M.compose(v, q, s); G.bub.setMatrixAt(j, M);
        });
        G.bub.instanceMatrix.needsUpdate = true;
      });
      g.draw(t);
    },
  };
});
