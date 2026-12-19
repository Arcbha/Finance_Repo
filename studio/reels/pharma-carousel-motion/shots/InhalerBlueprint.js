// @shot {"props": ["kicker", "head", "accent", "hero", "heroText", "objectText", "last"], "anchors": ["in", "draw", "rise", "hero"]}
// InhalerBlueprint v2: carousel slide 5 (BODY 3 · proof; a designed STILL: the companion frame at the window's end is used).
// v2 (editor 2026-11-18: "what is this L-shaped thing?", "so many font sizes", flat): a lit graph-paper desk (light falloff,
// vignette); the inhaler's line drawing sketches in faintly, then the real thing rises out of it: a 3D asthma inhaler
// (E.inhaler3D) in deep drafting teal, an aluminium canister, a soft shadow on the paper, turning slowly. Left: Cipla's 45–50
// planned US filings. Every line a full sentence that names the object. Ladder: tag 28 · body 44 · heading 96 · hero 168.
'use strict';
E.shot('InhalerBlueprint', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 2;
  const C = { paper: '#F3EEE2', grid: '#DDD4C1', gridM: '#CFC4AD', ink: '#1E2B27', inkRGB: '30,43,39', teal: '#0E6B5E' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), drawE = E.bez(.4, 0, .2, 1), riseE = E.bez(.2, 1.2, .4, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  let els = {}, paths = [], g, T, inh;

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, at.draw, at.rise, at.rise + .4, at.hero],
    build() {
      const gp = `repeating-linear-gradient(0deg, ${C.gridM} 0 1.5px, transparent 1.5px 60px), repeating-linear-gradient(90deg, ${C.gridM} 0 1.5px, transparent 1.5px 60px),
        repeating-linear-gradient(0deg, ${C.grid} 0 1px, transparent 1px 12px), repeating-linear-gradient(90deg, ${C.grid} 0 1px, transparent 1px 12px)`;
      layer.appendChild(E.el(`<div class="abs" data-asset="graph-paper" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:${gp},${C.paper};background-position:6px 9px"></div>`));
      // light: a warm pool on the desk, falling off into a deep vignette (depth, not a flat sheet)
      layer.appendChild(E.el(`<div class="abs" style="left:0;top:${BAND}px;width:1080px;height:1350px;z-index:0;
        background:radial-gradient(ellipse 620px 560px at 760px 640px, rgba(255,248,232,.55), rgba(255,248,232,0) 70%),
        radial-gradient(ellipse 760px 900px at 540px 640px, rgba(60,45,25,0) 45%, rgba(60,45,25,.38) 100%)"></div>`));
      const add = (html, css) => { const e = E.el(`<div class="abs" style="${css}">${html}</div>`); layer.appendChild(e); return e };
      els.kick = add(E.esc(p.kicker), `left:72px;top:${sy(150)}px;z-index:6;opacity:0;font:600 28px ${BODY};color:rgba(${C.inkRGB},.75);white-space:nowrap`);
      const H = (txt, top) => add(E.esc(txt).replace(E.esc(p.accent), `<span style="color:${C.teal}">${E.esc(p.accent)}</span>`), `left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:96px;line-height:1;color:${C.ink}`);
      els.h1 = H(p.head[0], 204); els.h2 = H(p.head[1], 306);
      els.hero = add(E.esc(p.hero), `left:64px;top:${sy(436)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:168px;line-height:.9;color:${C.teal}`); els.hero.dataset.hero = '1';
      els.ht = add(E.esc(p.heroText), `left:72px;top:${sy(606)}px;width:450px;z-index:6;opacity:0;font:700 44px ${BODY};line-height:1.16;color:${C.ink}`);
      els.ot = add(E.esc(p.objectText), `left:72px;top:${sy(946)}px;width:936px;z-index:6;opacity:0;font:700 44px ${BODY};line-height:1.16;color:${C.ink}`);
      els.last = add(E.esc(p.last), `left:72px;top:${sy(1070)}px;width:936px;z-index:6;opacity:0;font:700 44px ${BODY};line-height:1.16;color:${C.teal}`);
      // the faint line drawing the object rises out of
      const svg = E.el(`<svg class="abs" data-asset="inhaler-drawing" width="1080" height="1350" viewBox="0 0 1080 1350" style="left:0;top:${BAND}px;z-index:1;overflow:visible;opacity:0">
        <g fill="none" stroke="${C.teal}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" transform="translate(330 70) scale(.62)">
          <path d="M712 600 v-146 a14 14 0 0 1 14 -14 h88 a14 14 0 0 1 14 14 v146"/>
          <path d="M716 600 h108 a26 26 0 0 1 26 26 v248 a26 26 0 0 1 -26 26 h-238 a30 30 0 0 1 -30 -30 v-20 a30 30 0 0 1 30 -30 h104 v-194 a26 26 0 0 1 26 -26 z"/>
          <path d="M556 950 h294 M556 940 v20 M850 940 v20" stroke-width="2"/>
        </g></svg>`);
      layer.appendChild(svg);
      paths = [...svg.querySelectorAll('path')];
      paths.forEach(q => { const L = q.getTotalLength(); q.dataset.len = L; q.style.strokeDasharray = L; q.style.strokeDashoffset = L });
      // the real object: a 3D inhaler on the paper, with a soft shadow
      g = E.gl({ parent: layer, z: 3, x: 0, y: BAND, w: 1080, h: 1350, fov: 26, camera: [0, 4.6, 16], target: [-1.5, .95, 0], env: true, exposure: 1.0 });
      g.canvas.dataset.asset = 'inhaler-3d';
      T = g.THREE; g.renderer.shadowMap.enabled = true; g.renderer.shadowMap.type = T.PCFSoftShadowMap;
      g.scene.environmentIntensity = .7;
      const key = new T.DirectionalLight(new T.Color('#FFF6E8'), 2.6); key.position.set(-5, 9, 7); key.castShadow = true;
      key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 30 }); key.shadow.radius = 8; g.scene.add(key);
      g.scene.add(new T.HemisphereLight(new T.Color('#FFFFFF'), new T.Color('#BFAE90'), .7));
      const floor = new T.Mesh(new T.PlaneGeometry(30, 30), new T.ShadowMaterial({ opacity: .28 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; g.scene.add(floor);
      inh = E.inhaler3D(T, { body: C.teal, canister: '#CBD0D6' }); inh.position.x = .55; g.scene.add(inh);
    },
    render(t) {
      const enter = (el, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };
      enter(els.kick, T0); enter(els.h1, T0 + .1); enter(els.h2, T0 + .2);
      const hk = E.bez(.34, 1.4, .64, 1)(E.P(t, at.hero, at.hero + .4));
      E.css(els.hero, { opacity: String(Math.min(1, hk * 1.5)), transform: `scale(${(.86 + .14 * hk).toFixed(4)})`, transformOrigin: '0 60%', filter: `blur(${((1 - Math.min(1, hk)) * 6).toFixed(2)}px)` });
      enter(els.ht, at.hero + .12); enter(els.ot, at.rise + .5); enter(els.last, at.rise + .7);
      paths.forEach((q, k) => { const L = +q.dataset.len, u = drawE(E.P(t, at.draw + k * .08, at.draw + .5 + k * .08)); q.style.strokeDashoffset = String(L * (1 - u)) });
      const rk = riseE(E.P(t, at.rise, at.rise + .6));
      inh.position.y = -1.2 * (1 - Math.min(1, rk)); inh.scale.setScalar(.66 * (.85 + .15 * Math.min(1, rk)));
      inh.rotation.y = .62 - .3 * E.P(t, at.rise, N + 2);                // a slow turn: three-quarter view, never flat-on
      inh.visible = rk > .01;
      g.draw(t);
    },
  };
});
