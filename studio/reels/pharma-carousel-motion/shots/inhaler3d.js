// inhaler3d: a shared helper (not a shot) for this reel: a recognisable metered-dose asthma inhaler in three.js.
// E.inhaler3D(T, { body, mouth, canister }) → a Group standing on y = 0, mouthpiece pointing −x, about 2.4 wide × 3.6 tall × 1.1 deep.
// Editor 2026-11-18: "what is this L-shaped thing?" — the flat line drawing didn't read; real form + a sentence that names it does.
'use strict';
E.inhaler3D = (T, o = {}) => {
  const g = new T.Group();
  const plastic = c => new T.MeshPhysicalMaterial({ color: new T.Color(c), roughness: .32, clearcoat: .7, clearcoatRoughness: .2, envMapIntensity: .9, sheen: .25, sheenColor: new T.Color('#FFFFFF') });
  // the L-shaped actuator: a rounded profile, extruded and bevelled
  const s = new T.Shape(), r = .22;
  s.moveTo(.6 - r, 0); s.quadraticCurveTo(.6, 0, .6, r);
  s.lineTo(.6, 2.35 - r); s.quadraticCurveTo(.6, 2.35, .6 - r, 2.35);
  s.lineTo(-.6 + r, 2.35); s.quadraticCurveTo(-.6, 2.35, -.6, 2.35 - r);
  s.lineTo(-.6, 1.05 + r); s.quadraticCurveTo(-.6, 1.05, -.6 - r, 1.05);
  s.lineTo(-1.72 + r, 1.05); s.quadraticCurveTo(-1.72, 1.05, -1.72, 1.05 - r);
  s.lineTo(-1.72, r); s.quadraticCurveTo(-1.72, 0, -1.72 + r, 0);
  s.lineTo(.6 - r, 0);
  const body = new T.Mesh(new T.ExtrudeGeometry(s, { depth: .9, bevelEnabled: true, bevelSize: .1, bevelThickness: .12, bevelSegments: 6, curveSegments: 18 }), plastic(o.body || '#2F6FD6'));
  body.position.z = -.45; body.castShadow = true; body.receiveShadow = true; g.add(body);
  // the mouthpiece opening (a dark recess on the −x face) and its lip
  const mouth = new T.Mesh(new T.BoxGeometry(.06, .62, .66), new T.MeshStandardMaterial({ color: new T.Color(o.mouth || '#1A1B1F'), roughness: .8 }));
  mouth.position.set(-1.84, .52, 0); g.add(mouth);
  const lip = new T.Mesh(new T.TorusGeometry(.38, .05, 8, 40).rotateY(Math.PI / 2), plastic(o.body || '#2F6FD6')); lip.scale.set(1, .95, 1); lip.position.set(-1.83, .52, 0); g.add(lip);
  // the dose window on the front face
  const win = new T.Mesh(new T.CircleGeometry(.16, 32), new T.MeshStandardMaterial({ color: new T.Color('#E9EEF2'), roughness: .2, metalness: .1 }));
  win.position.set(0, 1.55, .58); g.add(win);
  const ring = new T.Mesh(new T.TorusGeometry(.17, .03, 8, 32), new T.MeshStandardMaterial({ color: new T.Color('#16171A'), roughness: .5 })); ring.position.copy(win.position); g.add(ring);
  // the aluminium canister, seated in the top of the sleeve
  const alu = new T.MeshStandardMaterial({ color: new T.Color(o.canister || '#C9CDD2'), metalness: .95, roughness: .22, envMapIntensity: 1.3 });
  const can = new T.Mesh(new T.CylinderGeometry(.43, .43, 1.6, 48), alu); can.position.set(0, 2.65, 0); can.castShadow = true; g.add(can);
  const dome = new T.Mesh(new T.SphereGeometry(.43, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2), alu); dome.position.set(0, 3.45, 0); dome.scale.y = .45; g.add(dome);
  const collar = new T.Mesh(new T.TorusGeometry(.44, .05, 10, 48).rotateX(Math.PI / 2), alu); collar.position.set(0, 2.4, 0); g.add(collar);
  g.traverse(m => { if (m.isMesh) { m.castShadow = true } });
  return g;
};
