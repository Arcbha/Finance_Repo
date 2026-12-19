// @shot {"props": ["lead", "head", "print", "cta"], "anchors": ["in", "type", "squeeze"]}
// PillPoster: carousel slide 1, the COVER, as a product-hero poster (editor 2026-11-19 "like the sample Red Bull poster, with a pill";
// v2 2026-11-21 after the editor's "why is ours not the same aesthetic" review, COVER-PLAYBOOK §6 product-hero rules):
// - the hero first: ONE real two-piece gelatin capsule (short wide cap over a long body, rolled lip), ≥ 40 % of the frame,
//   three-quarter view with its dome toward the lens (perspective, not a side-on silhouette), cut by the bottom edge only,
//   its print "Made in India" whole and wrapped around the body like a brand mark;
// - tone on tone: the set is the cap's own royal blue (lit behind the cap, darkest behind the type); cream body; red used ONCE (the print);
// - three text groups, ≤ 12 words: lead-in · headline (heavy italic sans, sentence case, ~1 word a line) · a small action pill. No badge, no sub line;
// - the squeeze is visible in the still: the word SQUEEZED is set compressed.
'use strict';
E.shot('PillPoster', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 5.2;
  const C = { navy: '#0F2A86', blue: '#2452E0', red: '#E3322B', cream: '#FBE9B7', type: '#FFF7E6' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), glide = E.bez(.2, .9, .25, 1), sqE = E.bez(.6, 0, .25, 1);
  const HEAD = "'Inter Tight', 'Satoshi', Inter, sans-serif", BODY = "Satoshi, Inter, sans-serif";
  // capsule (world units, axis = local +y): body R 1, cylinder 4 → y −3…3; cap R 1.055 from its edge at y 0.2 to its pole at 3.3
  const R = 1, LB = 4, RC = 1.055, EDGE = .2, CTOP = 3.3;
  let g, T, cap, bodyTex, bodyCanvas, printed = false, els = {};

  function setTexture() {                                                 // the set: royal blue, lit behind the cap, dark behind the type
    const W = 540, H = 675, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    const base = x.createRadialGradient(W * .74, H * .34, 4, W * .66, H * .42, W * 1.1);
    [[0, '#A9C8FF'], [.08, '#6A98FF'], [.22, '#3567F2'], [.42, '#1E47CF'], [.64, '#13309F'], [.84, '#0A1D6A'], [1, '#040C3A']].forEach(([o, k]) => base.addColorStop(o, k));
    x.fillStyle = base; x.fillRect(0, 0, W, H);
    const core = x.createRadialGradient(W * .78, H * .3, 0, W * .78, H * .3, W * .34);
    core.addColorStop(0, 'rgba(235,244,255,.7)'); core.addColorStop(.45, 'rgba(160,198,255,.22)'); core.addColorStop(1, 'rgba(150,190,255,0)');
    x.fillStyle = core; x.fillRect(0, 0, W, H);
    x.save(); x.globalCompositeOperation = 'screen';                       // two soft beams across the set
    for (const [cx, w, a] of [[.62, 60, .1], [.9, 34, .07]]) { x.save(); x.translate(W * cx, -60); x.rotate(.36);
      const g2 = x.createLinearGradient(-w, 0, w, 0); g2.addColorStop(0, 'rgba(255,255,255,0)'); g2.addColorStop(.5, `rgba(215,232,255,${a})`); g2.addColorStop(1, 'rgba(255,255,255,0)');
      x.fillStyle = g2; x.fillRect(-w, 0, w * 2, H * 1.8); x.restore() }
    x.restore();
    const dark = x.createRadialGradient(W * .12, H * .3, 0, W * .12, H * .3, W * .98);   // the type sits on the darkest part of the set
    dark.addColorStop(0, 'rgba(3,8,40,.62)'); dark.addColorStop(.6, 'rgba(3,8,40,.3)'); dark.addColorStop(1, 'rgba(3,8,40,0)'); x.fillStyle = dark; x.fillRect(0, 0, W, H);
    const vg = x.createRadialGradient(W * .6, H * .45, W * .5, W * .55, H * .5, W * 1.05); vg.addColorStop(0, 'rgba(2,6,30,0)'); vg.addColorStop(1, 'rgba(2,6,30,.5)');
    x.fillStyle = vg; x.fillRect(0, 0, W, H);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
  }

  function studioEnv() {                                                  // product-shot studio for reflections: long softboxes + a blue set
    const env = new T.Scene();
    env.add(new T.Mesh(new T.BoxGeometry(40, 40, 40), new T.MeshBasicMaterial({ color: new T.Color('#0A1648'), side: T.BackSide })));
    const panel = (w, h, x, y, z, ry, rz, k, col = '#FFFFFF') => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(col).multiplyScalar(k), side: T.DoubleSide }));
      m.position.set(x, y, z); m.rotation.set(0, ry, rz); env.add(m) };
    panel(2.4, 26, -9, 2, 5, Math.PI / 2.6, 0, 7);                          // long key strip, left
    panel(1.2, 26, 9, 1, 2, -Math.PI / 2.3, 0, 9, '#D6E4FF');                // hard rim strip, right
    panel(12, 3, 0, 11, 3, 0, 0, 3);                                        // overhead softbox
    panel(6, 5, 1, -2, 13, Math.PI, 0, 1.0, '#FFF2E2');                     // low warm fill in front
    panel(22, 4, 0, -9, -3, 0, 0, 2.4, '#3D6BFF');                          // blue bounce from the set
    const pm = new T.PMREMGenerator(g.renderer); const tex = pm.fromScene(env, .02).texture; pm.dispose(); return tex;
  }

  // a lathe profile sampled at equal arc length, so the texture's v is proportional to distance along the surface
  function profile(pts, n) {
    const seg = []; let L = 0;
    for (let i = 1; i < pts.length; i++) { const d = pts[i].distanceTo(pts[i - 1]); seg.push(d); L += d }
    const outp = []; for (let k = 0; k <= n; k++) { let s = L * k / n, i = 0; while (i < seg.length - 1 && s > seg[i]) { s -= seg[i]; i++ }
      outp.push(pts[i].clone().lerp(pts[i + 1], Math.min(1, s / seg[i]))) }
    return { pts: outp, L };
  }
  const arc = (cx, cy, r, a0, a1, n) => Array.from({ length: n + 1 }, (_, i) => { const a = a0 + (a1 - a0) * i / n; return new T.Vector2(cx + r * Math.cos(a), cy + r * Math.sin(a)) });

  let BODY_L = 1;
  function bodyGeo() {                                                    // closed capsule body: pole −3 … pole +3
    const h = LB / 2, pts = [new T.Vector2(0, -h - R), ...arc(0, -h, R, -Math.PI / 2, 0, 40).slice(1), ...arc(0, h, R, 0, Math.PI / 2, 40)];
    pts[pts.length - 1].x = 0; const pr = profile(pts, 420); BODY_L = pr.L;
    return new T.LatheGeometry(pr.pts, 160);
  }
  function capGeo() {                                                     // open cap: rolled edge at y EDGE, cylinder, dome to the pole
    const top = CTOP - RC, pts = [new T.Vector2(RC, EDGE), new T.Vector2(RC, top), ...arc(0, top, RC, 0, Math.PI / 2, 48).slice(1)];
    pts[pts.length - 1].x = 0; return new T.LatheGeometry(profile(pts, 300).pts, 160);
  }
  const vBody = y => { const h = LB / 2; return (y <= -h ? (Math.PI / 2) * R : (Math.PI / 2) * R + Math.min(y, h) + h) / BODY_L };

  function paintBody(withPrint) {                                         // cream body; the print in red, wrapped round the front
    const Wc = 2048, Hc = Math.round(2048 * BODY_L / (2 * Math.PI * R)), x = bodyCanvas.getContext('2d');
    bodyCanvas.width = Wc; bodyCanvas.height = Hc;
    x.fillStyle = C.cream; x.fillRect(0, 0, Wc, Hc);
    const yc = y => (1 - vBody(y)) * Hc;
    const sh = x.createLinearGradient(0, yc(EDGE + .02), 0, yc(EDGE - .28));  // the cap's contact shadow just under its edge
    sh.addColorStop(0, 'rgba(60,40,10,.38)'); sh.addColorStop(1, 'rgba(60,40,10,0)'); x.fillStyle = sh; x.fillRect(0, yc(EDGE + .02), Wc, yc(EDGE - .28) - yc(EDGE + .02));
    if (withPrint) {
      x.save(); x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = C.red;
      x.font = `italic 900 104px ${HEAD}`; x.fillText(p.print[0], Wc / 2, yc(-.5));
      x.font = `italic 900 236px ${HEAD}`; x.fillText(p.print[1], Wc / 2, yc(-1.4));
      x.restore();
    }
    bodyTex.needsUpdate = true;
  }

  function buildCapsule() {
    cap = new T.Group(); g.scene.add(cap);
    bodyCanvas = document.createElement('canvas'); bodyTex = new T.CanvasTexture(bodyCanvas); bodyTex.colorSpace = T.SRGBColorSpace; bodyTex.anisotropy = 16;
    paintBody(false);
    const gel = o => new T.MeshPhysicalMaterial({ roughness: .16, clearcoat: 1, clearcoatRoughness: .03, envMapIntensity: 1.25, specularIntensity: .9, sheen: .15, sheenColor: new T.Color('#FFFFFF'), ...o });
    const body = new T.Mesh(bodyGeo(), gel({ map: bodyTex })); body.rotation.y = Math.PI; cap.add(body);      // u = .5 (the print) faces the lens
    const capMat = gel({ color: new T.Color(C.blue), roughness: .12, envMapIntensity: 1.5 });
    cap.add(new T.Mesh(capGeo(), capMat));
    const lip = new T.Mesh(new T.TorusGeometry(RC - .02, .032, 16, 160).rotateX(Math.PI / 2), capMat); lip.position.y = EDGE; cap.add(lip);
  }

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .4, at.type, at.type + .4, at.squeeze, at.squeeze + .4, N - .6],
    build() {
      document.fonts.load(`italic 900 100px 'Inter Tight'`);                // the print is painted on the first frame after fonts are ready
      layer.appendChild(E.el(`<div class="abs" data-asset="blue-studio" style="left:0;top:0;width:1080px;height:1920px;z-index:0;
        background:radial-gradient(ellipse 900px 900px at 760px ${sy(460)}px, #2C5AE6, #1A41C4 36%, #0F2D92 62%, #071A5C 100%)"></div>`));
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, fov: 30, camera: [0, 0, 13], target: [0, 0, 0], env: true, exposure: 1.0,
        bloom: { strength: .14, radius: .4, threshold: .95 }, grain: .035, vignette: [1.0, .9], toneMapping: 0 });
      g.canvas.dataset.asset = 'hero-capsule';
      T = g.THREE; g.renderer.toneMapping = T.NeutralToneMapping || T.ACESFilmicToneMapping; g.renderer.toneMappingExposure = 1.0;
      g.camera.near = 4; g.camera.far = 60; g.camera.updateProjectionMatrix();
      g.scene.environment = studioEnv(); g.scene.environmentIntensity = 1.0; g.scene.background = setTexture();
      const key = new T.DirectionalLight(new T.Color('#FFF1DC'), 1.5); key.position.set(-7, 6, 9); g.scene.add(key);
      const rim = new T.DirectionalLight(new T.Color('#DDE9FF'), 3.4); rim.position.set(7, 5, -5); g.scene.add(rim);
      g.scene.add(new T.HemisphereLight(new T.Color('#E6EDFF'), new T.Color('#16205A'), .4));
      buildCapsule();
      // copy: three groups, ≤ 12 words (COVER-PLAYBOOK §6): lead-in (body 42) · ONE headline (hero, heavy italic caps) · gap · action pill
      const shadow = 'text-shadow:0 8px 30px rgba(3,10,46,.55)';
      els.lead = E.el(`<div class="abs" style="left:76px;top:${sy(132)}px;z-index:6;opacity:0;white-space:nowrap;font:700 42px ${BODY};color:${C.type};${shadow}">${E.esc(p.lead)}</div>`);
      els.head = E.el(`<div class="abs" style="left:70px;top:${sy(196)}px;z-index:6;opacity:0;font-family:${HEAD};font-weight:900;font-style:italic;font-size:164px;line-height:.9;color:${C.type};${shadow}">
        <span data-asset="squeeze-word" style="display:inline-block;transform-origin:0 70%">${E.esc(p.head[0])}</span><br>${E.esc(p.head[1])}<br>${E.esc(p.head[2])}</div>`);
      els.sq = els.head.querySelector('[data-asset="squeeze-word"]');
      els.cta = E.el(`<div class="abs" data-asset="cta-pill" style="left:76px;top:${sy(1150)}px;z-index:6;opacity:0;white-space:nowrap;font:800 30px ${BODY};color:${C.navy};background:${C.type};border-radius:40px;padding:16px 32px 18px;box-shadow:0 14px 30px rgba(3,10,46,.4)">${E.esc(p.cta)}</div>`);
      [els.lead, els.head, els.cta].forEach(e => layer.appendChild(e));
    },
    render(t) {
      if (!printed && document.fonts.check(`italic 900 100px 'Inter Tight'`)) { paintBody(true); printed = true }
      const enter = (el, t0, dur = .5) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 9}px)` }) };
      enter(els.lead, at.type); enter(els.head, at.type + .15, .55); enter(els.cta, at.type + .85);
      const sk = sqE(E.P(t, at.squeeze, at.squeeze + .5));                 // SQUEEZED gets squeezed, and stays squeezed (the still shows it)
      els.sq.style.transform = `scaleX(${(1 - .4 * sk).toFixed(4)})`;
      // the capsule glides in along its own axis from below, then floats; three-quarter view, dome toward the lens
      const ek = glide(E.P(t, T0, T0 + 1.15));
      const lean = -.4, tip = .5;                                           // lean: top to the right · tip: top toward the camera
      cap.rotation.set(tip + .02 * Math.sin(t * .8), -.35 + .12 * E.bez(.3, 0, .2, 1)(E.P(t, T0, N + .6)), lean + .015 * Math.sin(t * .9), 'ZXY');
      const ax = new T.Vector3(0, 1, 0).applyEuler(cap.rotation);
      cap.position.set(1.3 - ax.x * 9 * (1 - ek), -.9 - ax.y * 9 * (1 - ek) + Math.sin(t * 1.3) * .04, 0);
      cap.scale.setScalar(1.1);
      const u = E.bez(.3, 0, .2, 1)(E.P(t, T0, N + 1));
      g.camera.position.set(-.2 + .2 * u, .15 - .15 * u, 13 - .4 * u); g.camera.lookAt(0, 0, 0);
      g.draw(t);
    },
  };
});
