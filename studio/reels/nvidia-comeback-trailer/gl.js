// Real 3D for the comeback reel: two chart scenes (glass ribbon on a reflective floor, light pool at the head,
// depth of field, bloom) and the hero chip for the end card. Every frame is a pure function of the inputs.
import * as THREE from 'three';
import { EffectComposer } from '../../../engine/runtime/vendor/three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from '../../../engine/runtime/vendor/three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from '../../../engine/runtime/vendor/three/addons/postprocessing/UnrealBloomPass.js';
import { BokehPass } from '../../../engine/runtime/vendor/three/addons/postprocessing/BokehPass.js';
import { OutputPass } from '../../../engine/runtime/vendor/three/addons/postprocessing/OutputPass.js';
import { RoundedBoxGeometry } from '../../../engine/runtime/vendor/three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from '../../../engine/runtime/vendor/three/addons/environments/RoomEnvironment.js';

const W = 1080, H = 1920;
function stage({ bloom = [0.6, 0.5, 0.7], dof = true, env = false, exposure = 1, fov = 34 } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = exposure;
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setClearColor(0x000000, 1);
  const canvas = renderer.domElement; Object.assign(canvas.style, { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px' });
  const scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0x000000, 0.055);
  const camera = new THREE.PerspectiveCamera(fov, W / H, 0.05, 200);
  if (env) { const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55 }
  const composer = new EffectComposer(renderer); composer.setPixelRatio(1); composer.setSize(W, H);
  composer.addPass(new RenderPass(scene, camera));
  const bokeh = dof ? new BokehPass(scene, camera, { focus: 8, aperture: 0.0009, maxblur: 0.007 }) : null; if (bokeh) composer.addPass(bokeh);
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), ...bloom));
  composer.addPass(new OutputPass());
  const project = v => { const p = v.clone().project(camera); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z < 1] };
  return { renderer, canvas, scene, camera, composer, bokeh, project };
}
function look(s, pos, target, rollDeg = 0) {
  const c = s.camera; c.position.set(...pos);
  const r = rollDeg * Math.PI / 180; c.up.set(Math.sin(r), Math.cos(r), 0); c.lookAt(...target); c.updateMatrixWorld();
  if (s.bokeh) s.bokeh.uniforms.focus.value = c.position.distanceTo(new THREE.Vector3(...target));
}

// ── chart pieces ───────────────────────────────────────────────────────────────────────────────────────────────
const curtainMat = (hex, a) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false,
  uniforms: { c: { value: new THREE.Color(hex) }, a: { value: a } },
  vertexShader: 'attribute float h; varying float vh; void main(){ vh=h; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: 'uniform vec3 c; uniform float a; varying float vh; void main(){ gl_FragColor=vec4(c, a*pow(vh,2.4)); }',
});
function curtainGeo(pts) {
  const pos = [], h = [], idx = [];
  pts.forEach(([x, y], i) => { pos.push(x, y, 0, x, 0, 0); h.push(1, 0); if (i) { const a = (i - 1) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2) } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('h', new THREE.Float32BufferAttribute(h, 1)); g.setIndex(idx); return g;
}
function tubeGeo(pts, r) {
  if (pts.length < 2) return null;
  const path = new THREE.CurvePath(); for (let i = 1; i < pts.length; i++) path.add(new THREE.LineCurve3(new THREE.Vector3(pts[i - 1][0], pts[i - 1][1], 0), new THREE.Vector3(pts[i][0], pts[i][1], 0)));
  return new THREE.TubeGeometry(path, Math.max(8, (pts.length - 1) * 6), r, 10, false);
}
function floorAndGrid(scene) {
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: 0x07090a, roughness: 0.32, metalness: 0.35, transparent: true, opacity: 0.84 }));
  floor.rotation.x = -Math.PI / 2; scene.add(floor);
  const grid = new THREE.GridHelper(60, 120, 0xffffff, 0xffffff); grid.material.transparent = true; grid.material.opacity = 0.07; grid.position.y = 0.002; scene.add(grid);
  scene.add(new THREE.AmbientLight(0xffffff, 0.12));
  const key = new THREE.DirectionalLight(0xffffff, 0.35); key.position.set(-4, 8, 6); scene.add(key);
}
// a polyline drawn up to progress: tube (the line) + curtain (the area) + their mirror under the floor + a lit head
function series(scene, { color, core = 0xffffff, curtain, alpha = 0.32, radius = 0.032, light = 5 }) {
  const grp = new THREE.Group(), mir = new THREE.Group(); mir.scale.y = -1; scene.add(grp, mir);
  const tubeMat = new THREE.MeshBasicMaterial({ color: core }), glowMat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.35 });
  const mirTube = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.22 });
  const cMat = curtainMat(curtain ?? color, alpha), cMir = curtainMat(curtain ?? color, alpha * 0.45);
  const head = new THREE.Mesh(new THREE.SphereGeometry(radius * 2.6, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffffff }));
  const pl = new THREE.PointLight(color, light, 5, 2); scene.add(head, pl);
  let meshes = [];
  return {
    head, set(pts) {
      for (const m of meshes) { m.parent.remove(m); m.geometry.dispose() } meshes = [];
      if (pts.length < 2) { head.visible = pl.visible = false; return }
      const t1 = tubeGeo(pts, radius), t2 = tubeGeo(pts, radius * 2.4), c = curtainGeo(pts);
      const add = (g, geo, mat) => { const m = new THREE.Mesh(geo, mat); g.add(m); meshes.push(m) };
      add(grp, t1, tubeMat); add(grp, t2, glowMat); add(grp, c, cMat);
      add(mir, tubeGeo(pts, radius), mirTube); add(mir, curtainGeo(pts), cMir);
      const [hx, hy] = pts[pts.length - 1]; head.visible = pl.visible = true; head.position.set(hx, hy, 0); pl.position.set(hx, hy * 0.5 + 0.25, 0.6);
    },
  };
}
function dashedV(scene, x, y0, y1, color = 0xffffff, op = 0.5) {
  const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x, y0, 0), new THREE.Vector3(x, y1, 0)]);
  const l = new THREE.Line(g, new THREE.LineDashedMaterial({ color, dashSize: 0.12, gapSize: 0.1, transparent: true, opacity: op })); l.computeLineDistances(); scene.add(l); return l;
}
function dashedH(scene, x0, x1, y, color = 0xffffff, op = 0.45) {
  const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x0, y, 0), new THREE.Vector3(x1, y, 0)]);
  const l = new THREE.Line(g, new THREE.LineDashedMaterial({ color, dashSize: 0.16, gapSize: 0.12, transparent: true, opacity: op })); l.computeLineDistances(); scene.add(l); return l;
}

// ── FALL ─────────────────────────────────────────────────────────────────────────────────────────────────────────
export function makeFall(DAILY, idxResign) {
  const s = stage({ bloom: [0.55, 0.5, 0.72], fov: 38 }); floorAndGrid(s.scene);
  const Y = p => 0.2 + (p - 115) / (250 - 115) * 4.4, X = i => -3.2 + 6.4 * i / (DAILY.length - 1);
  const P = DAILY.map((d, i) => [X(i), Y(d[1]), d[1]]);
  const line = series(s.scene, { color: 0xff9f7a, core: 0xffffff, curtain: 0xff9f7a, alpha: 0.12, light: 1.6 });
  const resign = dashedV(s.scene, X(idxResign), 0, 4.7); resign.material.opacity = 0;
  dashedH(s.scene, -3.4, 3.4, Y(DAILY[0][1]), 0xffffff, 0.25);
  return {
    canvas: s.canvas, P, X, Y,
    render({ pts, cam, target, roll, resignA }) {
      line.set(pts); resign.material.opacity = 0.55 * resignA;
      look(s, cam, target, roll); s.composer.render();
      const pr = v => s.project(new THREE.Vector3(...v));
      return { head: pts.length ? pr([pts[pts.length - 1][0], pts[pts.length - 1][1], 0]) : null, peak: pr([P[0][0], P[0][1], 0]),
        resignTop: pr([X(idxResign), 4.75, 0]), oct: pr([P[0][0], 0, 0.35]), nov: pr([P[P.length - 1][0], 0, 0.35]) };
    },
  };
}

// ── LAUNCH ───────────────────────────────────────────────────────────────────────────────────────────────────────
export function makeRise(RD, RI, FRI) {
  const s = stage({ bloom: [0.7, 0.5, 0.68], fov: 40 }); floorAndGrid(s.scene);
  const Y = p => 0.2 + (p - 118) / (180 - 118) * 4.4;
  const D = RD.map((d, i) => [-3.2 + 2.8 * i / (RD.length - 1), Y(d[1]), d[1]]);
  const I = RI.map((p, i) => [-0.2 + 3.4 * i / (RI.length - 1), Y(p), p]);
  const past = series(s.scene, { color: 0xffffff, core: 0xd8dcd9, curtain: 0xffffff, alpha: 0.08, radius: 0.022, light: 0 });
  past.set(D); past.head.visible = false;
  const up = series(s.scene, { color: 0x6df2a6, core: 0xe9fff0, curtain: 0x6df2a6, alpha: 0.13, radius: 0.032, light: 2.4 });
  dashedH(s.scene, -3.4, 3.4, Y(FRI), 0xffffff, 0.4);
  return {
    canvas: s.canvas, D, I, Y,
    render({ pts, cam, target, roll }) {
      up.set(pts); look(s, cam, target, roll); s.composer.render();
      const pr = v => s.project(new THREE.Vector3(...v));
      const h = pts.length ? pts[pts.length - 1] : D[D.length - 1];
      return { head: pr([h[0], h[1], 0]), fri: pr([-3.1, Y(FRI), 0.05]), end: pr([I[I.length - 1][0], 0, 0.35]) };
    },
  };
}

// ── HERO CHIP ────────────────────────────────────────────────────────────────────────────────────────────────────
function dieTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  g.fillStyle = '#000'; g.fillRect(0, 0, 512, 512);
  let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  g.strokeStyle = 'rgba(109,242,166,.55)'; g.lineWidth = 1;
  for (let i = 0; i < 18; i++) { const y = 16 + i * 27; g.globalAlpha = 0.25 + r() * 0.5; g.beginPath(); g.moveTo(10, y); g.lineTo(502, y); g.stroke() }
  for (let i = 0; i < 9; i++) { const x = 16 + i * 56; g.globalAlpha = 0.25 + r() * 0.4; g.beginPath(); g.moveTo(x, 10); g.lineTo(x, 502); g.stroke() }
  g.globalAlpha = 1; for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(109,242,166,${0.06 + r() * 0.22})`; g.fillRect(12 + Math.floor(r() * 30) * 16, 12 + Math.floor(r() * 30) * 16, 6 + Math.floor(r() * 3) * 5, 3 + Math.floor(r() * 3) * 3) }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export function makeChip() {
  const s = stage({ bloom: [0.4, 0.45, 0.8], env: true, exposure: 1.05, fov: 30 }); s.scene.fog = null;
  const chip = new THREE.Group(); s.scene.add(chip);
  const sub = new THREE.Mesh(new RoundedBoxGeometry(4.4, 0.16, 4.4, 4, 0.06), new THREE.MeshPhysicalMaterial({ color: 0x0b1610, roughness: 0.55, metalness: 0.15, clearcoat: 0.5, clearcoatRoughness: 0.4 }));
  chip.add(sub);
  const ring = new THREE.Mesh(new RoundedBoxGeometry(4.0, 0.1, 4.0, 4, 0.05), new THREE.MeshStandardMaterial({ color: 0xb9bec4, metalness: 1, roughness: 0.22 }));
  ring.position.y = 0.12; chip.add(ring);
  const well = new THREE.Mesh(new RoundedBoxGeometry(3.5, 0.1, 3.5, 4, 0.04), new THREE.MeshStandardMaterial({ color: 0x0a0c0d, metalness: 0.4, roughness: 0.5 }));
  well.position.y = 0.135; chip.add(well);
  const tex = dieTexture();
  const dieMat = new THREE.MeshPhysicalMaterial({ color: 0x0d1013, metalness: 0.5, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.05, emissive: 0x6df2a6, emissiveMap: tex, emissiveIntensity: 0 });
  for (const x of [-0.72, 0.72]) { const d = new THREE.Mesh(new RoundedBoxGeometry(1.3, 0.09, 2.5, 3, 0.02), dieMat); d.position.set(x, 0.2, -0.05); chip.add(d) }
  const hbmMat = new THREE.MeshStandardMaterial({ color: 0x23272b, metalness: 0.7, roughness: 0.3 });
  for (const x of [-1.6, 1.6]) for (const z of [-0.95, -0.32, 0.32, 0.95]) { const m = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.11, 0.52, 2, 0.02), hbmMat); m.position.set(x, 0.2, z); chip.add(m) }
  const gold = new THREE.MeshStandardMaterial({ color: 0xa9b4d0, metalness: 1, roughness: 0.28 });
  for (let i = 0; i < 22; i++) { const u = -1.95 + 3.9 * i / 21; for (const [x, z, ry] of [[u, 2.12, 0], [u, -2.12, 0], [2.12, u, 1], [-2.12, u, 1]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.02, 0.16), gold); p.position.set(x, 0.085, z); p.rotation.y = ry * Math.PI / 2; chip.add(p) } }
  const rim = new THREE.DirectionalLight(0xdff7ff, 3.2); rim.position.set(-3, 2.5, -6); s.scene.add(rim);
  const key = new THREE.SpotLight(0xffffff, 60, 30, 0.5, 0.7, 1.6); key.position.set(3, 7, 5); key.target = chip; s.scene.add(key);
  const accent = new THREE.PointLight(0x6df2a6, 0, 8, 1.6); accent.position.set(0, 1.2, 1.5); s.scene.add(accent);
  s.scene.add(new THREE.AmbientLight(0xffffff, 0.05));
  return {
    canvas: s.canvas,
    render({ rotY, tilt, power, cam, target }) {
      chip.rotation.set(tilt, rotY, 0); dieMat.emissiveIntensity = 0.6 * power; accent.intensity = 4 * power;
      look(s, cam, target, 0); s.composer.render();
    },
  };
}
