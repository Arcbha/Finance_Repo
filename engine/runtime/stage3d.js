// engine/runtime/stage3d.js — a 3D stage for carousel slides and posters (editor 2026-11-30: "Figure out more ways to do this
// than more SVG"). Real light, real materials, real depth of field: objects that a hand-written SVG can't fake. E-077,
// studio/MEDIA.md § 3D.
//
//   <script type="importmap">{"imports":{"three":"/engine/runtime/vendor/three/three.module.min.js"}}</script>   ← in <head>, first
//   <div id="art" style="position:absolute;inset:0"></div>
//   <script type="module">
//     import { Stage3D } from '/engine/runtime/stage3d.js';           // pages are served from the repo root (poster.py / spacing.py)
//     const s = await Stage3D.create({ el: document.getElementById('art'), palette: window.C,   // colours ONLY from color.json
//                                      camera: { fov: 30, pos: [0, 1.2, 6], look: [0, 0.6, 0] },
//                                      light: 'studio' | 'soft' | 'hard' | { hdri: 'studio/…/assets/x.hdr' },
//                                      dof: { focus: 6, aperture: 0.0006 }, grain: 0.05, ground: 'shadow' | 'none',
//                                      background: C.ground[0] });   // needed with dof/grain/bloom; without them it is transparent
//     await s.model('studio/carousels/<slug>/assets/models-cashregister-01/CashRegister_01_2k.gltf', { scale: 2, pos: [0, 0, 0], rot: [0, -0.5, 0] });
//     s.extrude('M0 0 L100 0 L100 40 Z', { depth: 20, material: 'metal', color: C.accent, scale: 0.01, pos: [-1, 0, 0] });   // any SVG path
//     s.slab([2, 0.06, 1.4], { material: 'paper', color: C.ground[0], pos: [0, 0, 0] });      // boxes, plates, documents, steps
//     window.posterReady = () => s.render();                         // engine/poster.py and the probes wait for it
//   </script>
//
// Materials: metal · brushed · gold-leaf (needs a colour) · glass · paper · plastic · ceramic · rubber · emissive.
// Library models / textures / HDRIs: python3 engine/library.py search models|textures|hdris "<words>" → get … <post>.
// Determinism: no clocks, no randomness — one still frame, rendered when render() is called.

if (!document.querySelector('script[type=importmap]')?.textContent.includes('"three"'))
  throw new Error('stage3d: add <script type="importmap">{"imports":{"three":"/engine/runtime/vendor/three/three.module.min.js"}}</script> to <head>');
const T = (await import(new URL('./vendor/three/entry.js', import.meta.url).href)).default;
const { THREE, X } = T;

const MAT = {
  metal:     c => new THREE.MeshPhysicalMaterial({ color: c, metalness: 1, roughness: 0.22 }),
  brushed:   c => new THREE.MeshPhysicalMaterial({ color: c, metalness: 1, roughness: 0.48 }),
  'gold-leaf': c => new THREE.MeshPhysicalMaterial({ color: c, metalness: 1, roughness: 0.3, clearcoat: 0.6 }),
  glass:     c => new THREE.MeshPhysicalMaterial({ color: c, metalness: 0, roughness: 0.04, transmission: 1, thickness: 0.6, ior: 1.45 }),
  paper:     c => new THREE.MeshPhysicalMaterial({ color: c, metalness: 0, roughness: 0.95, sheen: 0.3 }),
  plastic:   c => new THREE.MeshPhysicalMaterial({ color: c, metalness: 0, roughness: 0.38, clearcoat: 0.4 }),
  ceramic:   c => new THREE.MeshPhysicalMaterial({ color: c, metalness: 0, roughness: 0.18, clearcoat: 1 }),
  rubber:    c => new THREE.MeshPhysicalMaterial({ color: c, metalness: 0, roughness: 0.85 }),
  emissive:  c => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 1.6 }),
};
const col = c => new THREE.Color(c || '#808080');

export const Stage3D = {
  async create(o = {}) {
    const el = o.el || document.body, W = o.width || el.clientWidth || 1080, H = o.height || el.clientHeight || 1350;
    const dpr = o.dpr || Math.min(2, window.devicePixelRatio || 1);
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: o.transparent !== false, preserveDrawingBuffer: true });
    renderer.setPixelRatio(dpr); renderer.setSize(W, H);
    renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = o.exposure || 1;
    if (o.transparent !== false) renderer.setClearColor(0x000000, 0);                   // the page's own ground shows through
    renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.VSMShadowMap;
    el.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const cam = new THREE.PerspectiveCamera(o.camera?.fov || 30, W / H, 0.05, 200);
    cam.position.set(...(o.camera?.pos || [0, 1.2, 6])); cam.lookAt(new THREE.Vector3(...(o.camera?.look || [0, 0.6, 0])));
    const pmrem = new THREE.PMREMGenerator(renderer);
    const light = o.light || 'studio';
    if (light.hdri) {
      // RGBELoader is not vendored yet: an hdri falls back to the studio room environment
      const { RGBELoader } = await import(new URL('./vendor/three/addons/loaders/RGBELoader.js', import.meta.url).href).catch(() => ({}));
      if (RGBELoader) { const tex = await new RGBELoader().loadAsync('/' + light.hdri); scene.environment = pmrem.fromEquirectangular(tex).texture; }
    }
    if (!scene.environment) scene.environment = pmrem.fromScene(new X.RoomEnvironment(), 0.04).texture;
    const key = new THREE.DirectionalLight(0xffffff, light === 'hard' ? 3.2 : light === 'soft' ? 1.2 : 2.2);
    key.position.set(...(o.key || [3, 6, 4])); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = light === 'hard' ? 2 : 10;
    Object.assign(key.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 }); scene.add(key);
    const rim = new THREE.DirectionalLight(0xffffff, 0.8); rim.position.set(-4, 3, -5); scene.add(rim);
    if ((o.ground || 'shadow') === 'shadow') {
      const g = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.ShadowMaterial({ opacity: o.shadow ?? 0.28 }));
      g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
    }
    if (o.background) scene.background = col(o.background);
    const rt = new THREE.WebGLRenderTarget(W * dpr, H * dpr, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, samples: 4 });
    const composer = new X.EffectComposer(renderer, rt); composer.setPixelRatio(dpr); composer.setSize(W, H);
    composer.addPass(new X.RenderPass(scene, cam));
    if (o.dof) composer.addPass(new X.BokehPass(scene, cam, { focus: o.dof.focus ?? 6, aperture: o.dof.aperture ?? 0.0005, maxblur: o.dof.maxblur ?? 0.008 }));
    if (o.bloom) composer.addPass(new X.UnrealBloomPass(new THREE.Vector2(W, H), o.bloom, 0.5, 0.85));
    if (o.grain) composer.addPass(new X.FilmPass(o.grain, false));
    composer.addPass(new X.OutputPass());
    const place = (obj, p = {}) => {
      if (p.scale) obj.scale.setScalar(p.scale);
      if (p.pos) obj.position.set(...p.pos);
      if (p.rot) obj.rotation.set(...p.rot);
      obj.traverse(m => { if (m.isMesh) { m.castShadow = p.shadow !== false; m.receiveShadow = true; } });
      scene.add(obj); return obj;
    };
    const mat = (p = {}) => (MAT[p.material || 'plastic'] || MAT.plastic)(col(p.color));
    const pending = [];
    const api = {
      THREE, scene, camera: cam, renderer,
      async model(path, p = {}) {
        const job = new X.GLTFLoader().loadAsync(path.startsWith('/') || path.startsWith('http') ? path : '/' + path).then(g => {
          if (p.color || p.material) g.scene.traverse(m => { if (m.isMesh) m.material = mat(p); });
          return place(g.scene, p);
        });
        pending.push(job); return job;
      },
      extrude(d, p = {}) {            // an SVG path → a solid with bevels (₹ sign, a ticket outline, a building profile, a chart line)
        const shapes = new X.SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${d}"/></svg>`).paths.flatMap(q => X.SVGLoader.createShapes(q));
        const geo = new THREE.ExtrudeGeometry(shapes, { depth: p.depth ?? 20, bevelEnabled: true, bevelThickness: p.bevel ?? 2, bevelSize: p.bevel ?? 2, bevelSegments: 4 });
        geo.center(); geo.rotateX(Math.PI);                    // SVG y points down
        return place(new THREE.Mesh(geo, mat(p)), { scale: 0.01, ...p });
      },
      slab(size, p = {}) { return place(new THREE.Mesh(new X.RoundedBoxGeometry(...size, 4, p.radius ?? 0.02), mat(p)), p); },
      mesh(geometry, p = {}) { return place(new THREE.Mesh(geometry, mat(p)), p); },
      texture(path, repeat = [1, 1]) {
        const t = new THREE.TextureLoader().load('/' + path); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
        t.colorSpace = THREE.SRGBColorSpace; return t;
      },
      async render() {                 // post passes write an opaque frame: with dof/grain/bloom pass `background` (a color.json token)
        await Promise.all(pending);
        if (o.dof || o.grain || o.bloom) composer.render(); else renderer.render(scene, cam);
        window.stage3dRendered = true; return true;
      },
    };
    return api;
  },
};
window.Stage3D = Stage3D;
