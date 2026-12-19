// Engine libraries (2026-11-15, editor's "20 GitHub repos" post) — opt-in per reel with shotlist.libs: ["three", "gsap", "lottie"].
// Every helper here keeps the engine's one law: a frame is a pure function of t (render.py seeks, samples motion blur
// between frames and renders chunks in parallel, so nothing may depend on wall-clock time or on the previous frame).
//   E.gl({...})        three.js scene + camera + post (bloom · depth of field · film grain · RGB shift · vignette), drawn at t
//   E.gsapTL()         a paused GSAP timeline in reel seconds; E.seek(tl, t) — SplitText · MorphSVG · DrawSVG · MotionPath · CustomEase
//   E.lottie(el, key)  a Lottie animation (preloaded JSON) shown at frame t
//   E.spring(cfg)      a physical spring (stiffness/damping/mass, Motion-style) as a pure easing; E.springEase → {ease, dur}
//   E.rng(seed)        seeded random (mulberry32) — the only randomness a shot may use
//   E.emitter(cfg)     deterministic particles: every particle's position is a closed-form function of t (three.quarks' job, seekable)
'use strict';
(() => {
  const VENDOR = new URL('vendor/', document.currentScript.src).href;
  const addScript = src => new Promise((ok, bad) => {
    const s = document.createElement('script'); s.src = src; s.onload = ok;
    s.onerror = () => bad(new Error('library failed to load: ' + src)); document.head.appendChild(s);
  });
  E.libs = {}; E.data = {};

  // main.js calls this before reel-local shots load: libraries first, then preloaded files (shotlist.preload {key: "assets/…"})
  E.loadLibs = async (libs = [], preload = {}, reel = '') => {
    for (const name of libs) {
      if (name === 'three') {
        const m = (await import(VENDOR + 'three/entry.js')).default;
        E.libs.three = m; window.THREE = m.THREE; window.THREEX = m.X;
      } else if (name === 'gsap') {
        await addScript(VENDOR + 'gsap/gsap.min.js');
        for (const p of ['CustomEase', 'CustomWiggle', 'CustomBounce', 'SplitText', 'MorphSVGPlugin', 'DrawSVGPlugin', 'MotionPathPlugin', 'Flip', 'TextPlugin', 'ScrambleTextPlugin'])
          await addScript(VENDOR + `gsap/${p}.min.js`);
        const g = window.gsap;
        g.registerPlugin(...['CustomEase', 'CustomWiggle', 'CustomBounce', 'SplitText', 'MorphSVGPlugin', 'DrawSVGPlugin', 'MotionPathPlugin', 'Flip', 'TextPlugin', 'ScrambleTextPlugin'].map(k => window[k]).filter(Boolean));
        // the wall clock never drives a tween: shots only build paused timelines and seek them (E.seek); the ticker may wake, but a
        // paused timeline never moves with it
        g.ticker.lagSmoothing(0); g.ticker.sleep(); g.config({ force3D: false });
        E.libs.gsap = g;
      } else if (name === 'lottie') {
        await addScript(VENDOR + 'lottie/lottie_svg.min.js');
        E.libs.lottie = window.lottie;
      } else throw new Error(`unknown library "${name}" — engine libraries are three, gsap, lottie`);
    }
    for (const [key, path] of Object.entries(preload)) {
      const url = reel + '/' + path, r = await fetch(url, { cache: 'no-store' });
      if (!r.ok) throw new Error('preload failed: ' + path);
      if (/\.(glb|gltf)$/i.test(path)) {
        if (!E.libs.three) throw new Error(`preload ${path}: a model needs libs: ["three"]`);
        const buf = await r.arrayBuffer();
        E.data[key] = await new Promise((ok, bad) => new THREEX.GLTFLoader().parse(buf, url.replace(/[^/]*$/, ''), ok, bad));
      } else if (/\.typeface\.json$/i.test(path)) {
        E.data[key] = new THREEX.FontLoader().parse(await r.json());
      } else if (/\.json$/i.test(path)) E.data[key] = await r.json();
      else E.data[key] = await r.text();                     // .svg and anything else: text
    }
  };

  // ── randomness ───────────────────────────────────────────────────────────────────────────────────────────────────
  E.rng = (seed = 1) => { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 } };

  // ── springs (motiondivision/ai-kit css-spring, as closed form) ───────────────────────────────────────────────────
  // x(s) for s seconds after release: 0 → 1 with the spring's own overshoot. damping/(2·√(stiffness·mass)) < 1 overshoots.
  E.spring = ({ stiffness = 170, damping = 26, mass = 1, velocity = 0 } = {}) => {
    const w0 = Math.sqrt(stiffness / mass), z = damping / (2 * Math.sqrt(stiffness * mass)), v = -velocity;
    if (z < 1) { const wd = w0 * Math.sqrt(1 - z * z); return s => s <= 0 ? 0 : 1 - Math.exp(-z * w0 * s) * (Math.cos(wd * s) + ((z * w0 + v) / wd) * Math.sin(wd * s)) }
    if (z === 1) return s => s <= 0 ? 0 : 1 - Math.exp(-w0 * s) * (1 + (w0 + v) * s);
    const r1 = -w0 * (z - Math.sqrt(z * z - 1)), r2 = -w0 * (z + Math.sqrt(z * z - 1)), c2 = (v - r1) / (r2 - r1), c1 = 1 - c2;
    return s => s <= 0 ? 0 : 1 - (c1 * Math.exp(r1 * s) + c2 * Math.exp(r2 * s));
  };
  // the spring as an easing over its own settle time (|1 − x| < 0.2 % from then on): { ease(u 0..1), dur seconds, overshoot }
  E.springEase = cfg => {
    const f = E.spring(cfg); let dur = 0, peak = 0;
    for (let s = 0; s < 10; s += 1 / 240) { const x = f(s); peak = Math.max(peak, x); if (Math.abs(1 - x) > 0.002) dur = s }
    dur = Math.max(dur, 1 / 25);
    return { ease: u => u <= 0 ? 0 : u >= 1 ? 1 : f(u * dur), dur: +dur.toFixed(3), overshoot: +(peak - 1).toFixed(3) };
  };

  // ── particles: closed-form, so any t can be drawn without simulating the frames before it ───────────────────────
  // emitter({seed, n, from:[t0,t1], life, origin:[x,y,z], speed:[lo,hi], spread (rad), dir:[x,y,z], gravity:[x,y,z], drag})
  // → t => [{x,y,z,age,k,i,r}] for the particles alive at t (k = age/life 0..1, r = the particle's own random 0..1)
  E.emitter = ({ seed = 7, n = 200, from = [0, 1], life = 1.2, origin = [0, 0, 0], speed = [200, 600], spread = Math.PI / 6,
    dir = [0, -1, 0], gravity = [0, 900, 0], drag = 1.2 } = {}) => {
    const R = E.rng(seed), L = Math.hypot(...dir) || 1, d = dir.map(c => c / L);
    const up = Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    const cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const u = cr(d, up), w = cr(d, u);
    const P = Array.from({ length: n }, (_, i) => {
      const born = from[0] + (from[1] - from[0]) * (i / Math.max(1, n - 1)) + (R() - 0.5) * 0.02, th = R() * 2 * Math.PI, ph = Math.acos(1 - R() * (1 - Math.cos(spread)));
      const sp = speed[0] + (speed[1] - speed[0]) * R(), s = Math.sin(ph), c = Math.cos(ph);
      const v = [0, 1, 2].map(j => sp * (d[j] * c + s * (Math.cos(th) * u[j] + Math.sin(th) * w[j])));
      return { born, v, life: life * (0.7 + 0.6 * R()), r: R() };
    });
    return t => {
      const out = [];
      P.forEach((p, i) => {
        const a = t - p.born; if (a < 0 || a > p.life) return;
        const e = drag > 0 ? (1 - Math.exp(-drag * a)) / drag : a;           // velocity decays exp(−drag·age)
        const q = [0, 1, 2].map(j => origin[j] + p.v[j] * e + 0.5 * gravity[j] * a * a);
        out.push({ x: q[0], y: q[1], z: q[2], age: a, k: a / p.life, i, r: p.r });
      });
      return out;
    };
  };

  // ── three.js ─────────────────────────────────────────────────────────────────────────────────────────────────────
  // const g = E.gl({ parent: ctx.layer, z: 3, fov: 35, camera: [0, 0, 10], bloom: {strength: .8, radius: .4, threshold: .7},
  //                  dof: {focus: 10, aperture: .002, maxblur: .006}, grain: .25, rgbShift: .0015, vignette: [1.1, 1.2], env: true });
  // g.scene.add(mesh) in build; in render(t): move things from t, then g.draw(t). g.canvas is a 1080×1920 element of the stage.
  E.gl = (o = {}) => {
    if (!E.libs.three) throw new Error('E.gl needs shotlist.libs: ["three"]');
    const T = THREE, X = THREEX, w = o.w || 1080, h = o.h || 1920;
    const renderer = new T.WebGLRenderer({ antialias: true, alpha: o.alpha !== false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(o.dpr || window.devicePixelRatio || 1); renderer.setSize(w, h, false);
    renderer.toneMapping = o.toneMapping ?? T.ACESFilmicToneMapping; renderer.toneMappingExposure = o.exposure ?? 1;
    renderer.setClearColor(0x000000, o.alpha === false ? 1 : 0);
    const canvas = renderer.domElement;
    E.css(canvas, { position: 'absolute', left: (o.x || 0) + 'px', top: (o.y || 0) + 'px', width: w + 'px', height: h + 'px', zIndex: String(o.z ?? 2), pointerEvents: 'none' });
    (o.parent || E.$('stage')).appendChild(canvas);
    const scene = new T.Scene();
    const camera = o.ortho ? new T.OrthographicCamera(-w / 2, w / 2, h / 2, -h / 2, 0.1, 10000) : new T.PerspectiveCamera(o.fov || 35, w / h, 0.05, 5000);
    camera.position.set(...(o.camera || [0, 0, 10])); camera.lookAt(...(o.target || [0, 0, 0]));
    if (o.env) { const pm = new T.PMREMGenerator(renderer); scene.environment = pm.fromScene(new X.RoomEnvironment(), 0.04).texture }
    const passes = [];
    let composer = null, film = null;
    if (o.bloom || o.dof || o.grain || o.rgbShift || o.vignette || o.pixel) {
      composer = new X.EffectComposer(renderer); composer.setPixelRatio(o.dpr || window.devicePixelRatio || 1); composer.setSize(w, h);
      composer.addPass(o.pixel ? new X.RenderPixelatedPass(o.pixel, scene, camera) : new X.RenderPass(scene, camera));
      if (o.dof) passes.push(new X.BokehPass(scene, camera, { focus: o.dof.focus ?? 10, aperture: o.dof.aperture ?? 0.002, maxblur: o.dof.maxblur ?? 0.006 }));
      if (o.bloom) passes.push(new X.UnrealBloomPass(new T.Vector2(w, h), o.bloom.strength ?? 0.8, o.bloom.radius ?? 0.4, o.bloom.threshold ?? 0.7));
      if (o.rgbShift) { const p = new X.ShaderPass(X.RGBShiftShader); p.uniforms.amount.value = o.rgbShift; passes.push(p) }
      if (o.grain) { film = new X.FilmPass(o.grain, false); passes.push(film) }
      if (o.vignette) { const p = new X.ShaderPass(X.VignetteShader); p.uniforms.offset.value = o.vignette[0]; p.uniforms.darkness.value = o.vignette[1]; passes.push(p) }
      passes.forEach(p => composer.addPass(p)); composer.addPass(new X.OutputPass());
    }
    const g = { THREE: T, X, renderer, scene, camera, canvas, composer, passes, show: on => E.show(canvas, on) };
    // grain is seeded by t (FilmPass otherwise accumulates frame deltas), so the same t always gives the same grain
    g.draw = t => { if (film) film.uniforms.time.value = t * 1.7 % 100; composer ? composer.render(0) : renderer.render(scene, camera) };
    return g;
  };

  // ── GSAP ─────────────────────────────────────────────────────────────────────────────────────────────────────────
  // const tl = E.gsapTL(); tl.to(el, {x: 200, duration: .5, ease: 'expo.out'}, v.at)  — positions are reel seconds
  // render(t) { E.seek(tl, t) }. Never gsap.to/from/fromTo/delayedCall (they'd run on the sleeping wall clock; compile rejects them).
  E.gsapTL = (vars = {}) => { if (!E.libs.gsap) throw new Error('E.gsapTL needs shotlist.libs: ["gsap"]'); return E.libs.gsap.timeline({ ...vars, paused: true }) };
  E.seek = (tl, t) => tl.time(Math.max(0, Math.min(t, tl.duration())), true);
  // a named CustomEase from a bezier or SVG path: E.ease('land', 'M0,0 C0.22,1 0.36,1 1,1') → usable as ease: 'land'
  E.ease = (name, path) => E.libs.gsap.parseEase(CustomEase.create(name, path));

  // ── Lottie ───────────────────────────────────────────────────────────────────────────────────────────────────────
  // shotlist.preload {"coin": "assets/coin.json"}; const L = E.lottie(el, 'coin'); render(t) { L.at(t - t0) } (seconds into the clip)
  E.lottie = (el, key, { speed = 1, loop = false } = {}) => {
    if (!E.libs.lottie) throw new Error('E.lottie needs shotlist.libs: ["lottie"]');
    const data = E.data[key]; if (!data) throw new Error(`E.lottie: "${key}" is not in shotlist.preload`);
    const anim = E.libs.lottie.loadAnimation({ container: el, renderer: 'svg', loop: false, autoplay: false, animationData: JSON.parse(JSON.stringify(data)),
      rendererSettings: { preserveAspectRatio: 'xMidYMid meet', progressiveLoad: false } });
    const fr = data.fr || 30, n = (data.op - data.ip) || 1;
    return { anim, frames: n, dur: n / fr, at: s => { let f = Math.max(0, s * speed * fr); f = loop ? f % n : Math.min(f, n - 0.001); anim.goToAndStop(f, true) } };
  };
})();
