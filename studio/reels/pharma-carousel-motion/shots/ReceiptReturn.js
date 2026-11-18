// @shot {"props": ["close", "accent", "rows", "brand", "tagline", "follow", "following", "jawLabel"], "anchors": ["in", "jaws", "recoil", "card", "brand", "tick"]}
// ReceiptReturn v2: carousel slide 7, the last slide = THE RECEIPT (cover playbook §3) + the end card, back in the cover's 3D
// world (signature-return): the dark glossy table, the three steel "US buyer" press blocks, and a saffron 3D asthma inhaler
// (E.inhaler3D). The blocks slam in and recoil: they can't squeeze it. Then the camera settles, depth of field softens the
// set, and a frosted-glass receipt card rises over it with the whole story in four full sentences; the Rupee Mechanics
// lockup and a Follow button that ticks to "Following ✓". v2 (editor 2026-11-18): flat → 3D; "Volume was the edge? by whom?",
// "80% what?", "hard to copy what?" → full, specific sentences. Ladder: tag 28 · body 44 · heading 96.
'use strict';
E.shot('ReceiptReturn', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 6;
  const C = { saf: '#FF7A1A', type: '#F3EBDD', typeRGB: '243,235,221', ink: '#0B0A0C' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), slam = E.bez(.6, 0, .9, .4), snap = E.bez(.34, 1.45, .64, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  let g, T, X, inh, jaws = [], bokeh, els = {};

  function labelTex(text) {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d');
    x.fillStyle = '#7B7F86'; x.fillRect(0, 0, 1024, 512);
    const rnd = E.rng(98); for (let i = 0; i < 2200; i++) { x.fillStyle = `rgba(255,255,255,${(rnd() * .06).toFixed(3)})`; x.fillRect(rnd() * 1024, rnd() * 512, 2 + rnd() * 200, 1) }
    x.fillStyle = '#F3EBDD'; x.font = '800 150px Satoshi, Inter, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, 512, 270);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
  }

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, at.jaws, at.recoil, at.recoil + .4, at.card, at.card + .5, at.brand, at.tick],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="print-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:radial-gradient(ellipse 760px 520px at 540px ${sy(640)}px,#2A1A10,#151315 62%,#0E0D0F)"></div>`));
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, fov: 30, camera: [0, 9, 17], target: [0, .8, -1], env: true, exposure: .85,
        bloom: { strength: .2, radius: .5, threshold: .97 }, dof: { focus: 18, aperture: .0004, maxblur: .006 }, grain: .12, vignette: [1.0, 1.05] });
      g.canvas.dataset.asset = 'press-inhaler-3d';
      T = g.THREE; X = g.X; g.camera.near = 6; g.camera.far = 80; g.camera.updateProjectionMatrix();
      g.camera.setViewOffset(1080, 1350, 0, 250, 1080, 1350);              // the set is the picture at the top; the receipt sits below it
      g.renderer.shadowMap.enabled = true; g.renderer.shadowMap.type = T.PCFSoftShadowMap;
      bokeh = g.passes.find(q => q.uniforms && q.uniforms.focus);
      g.scene.environmentIntensity = .35;
      const key = new T.DirectionalLight(new T.Color('#FFF3E6'), 2.6); key.position.set(-7, 14, 6); key.castShadow = true;
      key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 40 }); key.shadow.radius = 6; g.scene.add(key);
      const spill = new T.PointLight(new T.Color(C.saf), 2.5, 12, 1.6); spill.position.set(0, 2.5, 1); g.scene.add(spill);
      g.scene.add(new T.HemisphereLight(new T.Color('#FFFFFF'), new T.Color('#1A1210'), .35));
      const table = new T.Mesh(new T.PlaneGeometry(60, 60), new T.MeshPhysicalMaterial({ color: new T.Color('#1B1817'), roughness: .38, clearcoat: .8, clearcoatRoughness: .25, envMapIntensity: .6 }));
      table.rotation.x = -Math.PI / 2; table.receiveShadow = true; g.scene.add(table);
      inh = E.inhaler3D(T, { body: C.saf, canister: '#D3D6DA' }); inh.position.set(.4, 0, 0); inh.rotation.y = -.55; inh.scale.setScalar(1.15); g.scene.add(inh);
      const steel = new T.MeshStandardMaterial({ color: new T.Color('#9EA3AA'), metalness: .9, roughness: .32, envMapIntensity: 1.2 });
      const top = new T.MeshStandardMaterial({ map: labelTex(p.jawLabel), metalness: .55, roughness: .45 });
      [{ a: Math.PI, w: 3.0, d: 2.6 }, { a: 0, w: 3.0, d: 2.6 }, { a: Math.PI / 2, w: 3.6, d: 2.2 }].forEach(j => {
        const m = new T.Mesh(new X.RoundedBoxGeometry(j.w, 1.2, j.d, 4, .1), [steel, steel, top, steel, steel, steel]);
        m.castShadow = true; m.receiveShadow = true; m.userData = j; g.scene.add(m); jaws.push(m);
      });
      const add = (html, css) => { const e = E.el(`<div class="abs" style="${css}">${html}</div>`); layer.appendChild(e); return e };
      const H = (txt, top) => add(E.esc(txt).replace(E.esc(p.accent), `<span style="color:${C.saf}">${E.esc(p.accent)}</span>`), `left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:96px;line-height:1;color:${C.type};text-shadow:0 6px 30px rgba(0,0,0,.55)`);
      els.l1 = H(p.close[0], 150); els.l1.style.display = 'none'; els.l2 = els.l1;
      // the receipt: a frosted-glass card rising over the set, four full sentences
      const rows = [p.close.join(' ')].concat(p.rows).map((r, i) => `<div style="display:flex;gap:18px;align-items:baseline;padding:13px 0;border-top:2px dashed rgba(243,235,221,.22)"><span style="color:${C.saf};font-size:28px">●</span><span style="color:${i ? C.type : C.saf}">${E.esc(r)}</span></div>`).join('');
      els.card = add(`<div data-asset="receipt" style="font:700 44px ${BODY};line-height:1.16;color:${C.type}">${rows}</div>`,
        `left:60px;top:${sy(470)}px;width:960px;box-sizing:border-box;padding:6px 32px 18px;z-index:5;opacity:0;border-radius:26px;background:rgba(22,20,23,.62);
         backdrop-filter:blur(18px) saturate(1.2);-webkit-backdrop-filter:blur(18px) saturate(1.2);border:1.5px solid rgba(243,235,221,.18);box-shadow:0 30px 70px rgba(0,0,0,.5)`);
      els.brand = add(`<span>${E.esc(p.brand[0])} </span><span style="color:${C.saf}">${E.esc(p.brand[1])}</span>`, `left:72px;top:${sy(1066)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:44px;line-height:1;color:${C.type}`);
      els.tag = add(E.esc(p.tagline), `left:72px;top:${sy(1122)}px;z-index:6;opacity:0;white-space:nowrap;font:600 28px ${BODY};line-height:1.1;color:rgba(${C.typeRGB},.82)`);
      els.follow = add(`<span data-a>${E.esc(p.follow)}</span><span data-b style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;opacity:0">${E.esc(p.following)}</span>`,
        `left:808px;top:${sy(1072)}px;width:200px;height:72px;z-index:6;opacity:0;border-radius:36px;display:flex;align-items:center;justify-content:center;font:800 28px ${BODY};background:${C.saf};color:${C.ink};white-space:nowrap`);
      layer.appendChild(E.el(`<svg class="abs" width="1080" height="1920" style="left:0;top:0;z-index:7;pointer-events:none;mix-blend-mode:overlay;opacity:.18"><filter id="grr2"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="11"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1920" filter="url(#grr2)"/></svg>`));
    },
    render(t) {
      const enter = (el, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };
      // the press: slam in, hit the inhaler, recoil on a damped spring (it won't be squeezed); the inhaler only shudders
      jaws.forEach((m, k) => {
        const j = m.userData, inK = slam(E.P(t, at.jaws + k * .08, at.recoil));
        const rec = t > at.recoil ? .9 * (1 - Math.exp(-(t - at.recoil) * 5) * Math.cos((t - at.recoil) * 14)) : 0;
        const stop = 2.75 + (j.a === Math.PI / 2 ? -.4 : 0), dist = 14 + (stop - 14) * inK + rec;
        m.position.set(Math.cos(j.a) * dist + .4, .6, Math.sin(j.a) * dist * .9);
        m.rotation.y = -j.a;
      });
      const sh = t > at.recoil ? Math.exp(-(t - at.recoil) * 10) * Math.sin((t - at.recoil) * 70) * .05 : 0;
      inh.position.x = .4 + sh; inh.rotation.y = -.55 + .25 * E.P(t, T0, N + 2);
      const u = E.bez(.3, 0, .2, 1)(E.P(t, T0, N + 1));
      g.camera.position.set(-.8 + 1.4 * u, 9 - .8 * u, 17 - 1.5 * u); g.camera.lookAt(.2, .9, -1);
      if (bokeh) { bokeh.uniforms.focus.value = g.camera.position.distanceTo(new T.Vector3(.4, 1.4, 0)); bokeh.uniforms.aperture.value = .0004 + .0026 * out(E.P(t, at.card, at.card + .8)) }
      g.draw(t);
      // the receipt rises; the lockup lands; Follow ticks
      const ck = out(E.P(t, at.card, at.card + .6));
      E.css(els.card, { opacity: String(ck), transform: `translateY(${((1 - ck) * 60).toFixed(1)}px)` });
      enter(els.brand, at.brand); enter(els.tag, at.brand + .15);
      const fk = snap(E.P(t, at.brand + .3, at.brand + .7));
      E.css(els.follow, { opacity: String(Math.min(1, fk * 1.5)), transform: `scale(${(.8 + .2 * fk).toFixed(3)})` });
      const tk = out(E.P(t, at.tick, at.tick + .3));
      els.follow.querySelector('[data-a]').style.opacity = String(1 - tk); els.follow.querySelector('[data-b]').style.opacity = String(tk);
      els.follow.style.background = tk > .5 ? C.type : C.saf;
    },
  };
});
