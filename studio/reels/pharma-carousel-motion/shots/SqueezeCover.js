// @shot {"props": ["head", "stake", "pre", "jawLabel", "print"], "anchors": ["in", "jaws", "contact", "crack"]}
// SqueezeCover: carousel slide 1, the COVER (HOOK · signature): cover playbook × Constructivism (editor 2026-11-18; the poster
// grammar learned from the 50-design-styles reference, never copied). v4: the editor found the lathe chuck "not making sense",
// so the metaphor is now literal: ONE big glossy capsule ("Made in India") inside one giant deep-saffron circle (India), and
// three flat cream jaws, each stamped "US buyer", slide in from three sides and press. The capsule and the circle both pinch
// out of round; the capsule cracks and puffs powder. The claim is huge: "squeezing" 204 px on a diagonal black band, itself
// squeezed by the press; "Three US buyers" top, "India's drugmakers." on a black bar at the foot.
'use strict';
E.shot('SqueezeCover', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 5.2;
  const C = { saf: '#FF7A1A', safRGB: '255,122,26', type: '#F3EBDD', typeRGB: '243,235,221', ink: '#0B0A0C' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), glide = E.bez(.55, 0, .12, 1), press = E.bez(.6, 0, .9, .6), settle = E.bez(.2, .9, .3, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const CX = 610, CY = 800;                                                // slide px: the capsule's centre = the circle's centre
  const TILT = 18 * Math.PI / 180;                                         // the capsule lies on the poster's rising diagonal
  const JAW = [190, -20, 90].map(d => d * Math.PI / 180);                  // screen angles (y down): left, right, bottom
  const CR = 1.35, CL = 3.3;                                               // capsule radius and straight length (world units)
  let printEl, g, T, cap, capGeo, capBase, puff, halves = [], circ, jaws = [], tags = [], l1, l0, l3, band, sqzEl, crackEl, upx;

  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  // world (y up) ↔ screen angle: screen = −world
  const pinchW = th => JAW.reduce((q, a) => q + Math.exp(-Math.pow(wrap(th + a) / .5, 2)), 0);

  function capTexture() {                                                  // two-tone shell + "Made in India" along the axis
    const c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const x = c.getContext('2d');
    x.fillStyle = '#F2EADB'; x.fillRect(0, 512, 2048, 512);                // v < .5 → bottom half (cream)
    x.fillStyle = '#1F1D22'; x.fillRect(0, 0, 2048, 512);                  // v ≥ .5 → top half (charcoal)
    x.fillStyle = '#C9BFAE'; x.fillRect(0, 506, 2048, 12);                 // the seam
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
  }

  function buildCapsule() {
    capGeo = new T.CapsuleGeometry(CR, CL, 24, 96);
    capGeo.rotateY(-Math.PI / 2);                                           // the print (u = .5) turns toward the camera
    capGeo.rotateZ(-Math.PI / 2 + TILT);                                    // axis along the rising diagonal
    capBase = Float32Array.from(capGeo.attributes.position.array);
    cap = new T.Mesh(capGeo, new T.MeshPhysicalMaterial({ map: capTexture(), roughness: .22, clearcoat: 1, clearcoatRoughness: .06, envMapIntensity: 1.1, sheen: .3, sheenColor: new T.Color('#FFFFFF') }));
    g.scene.add(cap);
    const rnd = E.rng(5150), m = 220, pp = new Float32Array(m * 3), ps = [];
    for (let i = 0; i < m; i++) { const a = rnd() * Math.PI * 2, sp = .5 + rnd() * 2.2; ps.push([Math.cos(a) * sp, Math.sin(a) * sp, rnd() * 1.6 + .3, .45 + rnd() * .7]) }
    puff = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(pp, 3)),
      new T.PointsMaterial({ color: new T.Color('#FFF6E8'), size: .09, transparent: true, opacity: 0, depthWrite: false }));
    puff.userData.seed = ps; g.scene.add(puff);
  }

  function warp(s) {                                                        // pinch in at the jaws, bulge between them
    const a = capGeo.attributes.position.array;
    for (let i = 0; i < a.length; i += 3) {
      const x = capBase[i], y = capBase[i + 1], r = Math.hypot(x, y), th = Math.atan2(y, x), pn = pinchW(th);
      const k = 1 - s * .16 * pn + s * .05 * (1 - Math.min(1, pn));
      a[i] = x * k; a[i + 1] = y * k; a[i + 2] = capBase[i + 2] * (1 + s * .12 * (1 - Math.min(1, pn)));
    }
    capGeo.attributes.position.needsUpdate = true; capGeo.computeVertexNormals();
  }

  // the capsule's silhouette as an ellipse in slide px (for where each jaw touches)
  const contact = th => { const a = (CR + CL / 2) * upx, b = CR * upx, f = th + TILT; return a * b / Math.hypot(b * Math.cos(f), a * Math.sin(f)) };

  const line = (html, top, fs, extra = '') => E.el(`<div class="abs" style="left:72px;top:${sy(top)}px;font-family:${HEAD};${HVAR};font-weight:900;font-size:${fs}px;line-height:1;color:${C.type};white-space:nowrap;z-index:6;opacity:0;${extra}">${html}</div>`);
  const enter = (el, t, t0, dur = .5) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 10}px)` }) };

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .4, T0 + .8, at.jaws, at.jaws + .7, at.contact, at.crack, at.crack + .4, N - .6],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="print-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:linear-gradient(180deg,#151416,#121113 45%,#0F0E10)"></div>`));
      const svg = E.el(`<svg class="abs" width="1080" height="1350" viewBox="0 0 1080 1350" style="left:0;top:${BAND}px;z-index:1;overflow:visible"><path data-asset="saffron-circle" fill="${C.saf}"/></svg>`);
      layer.appendChild(svg); circ = svg.querySelector('path');
      const FOV = 30, DIST = 26;
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, fov: FOV, camera: [0, 0, DIST], target: [0, 0, 0], env: true, exposure: 1.0 });
      g.canvas.dataset.asset = 'squeezed-capsule';
      T = g.THREE; g.camera.near = 10; g.camera.far = 60; g.camera.updateProjectionMatrix();
      upx = 675 / (DIST * Math.tan(FOV / 2 * Math.PI / 180));              // slide px per world unit on z = 0
      // place the capsule at (CX, CY) by shifting the camera (the scene origin stays the capsule's centre)
      g.camera.position.set(-(CX - 540) / upx, (CY - 675) / upx, DIST); g.camera.lookAt(-(CX - 540) / upx, (CY - 675) / upx, 0);
      g.scene.environmentIntensity = .55;
      const key = new T.DirectionalLight(new T.Color('#FFFFFF'), 3.2); key.position.set(-6, 9, 12); g.scene.add(key);
      const rim = new T.DirectionalLight(new T.Color('#FFD2A8'), 2.2); rim.position.set(7, -3, -4); g.scene.add(rim);
      g.scene.add(new T.HemisphereLight(new T.Color('#FFFFFF'), new T.Color('#3A2412'), .55));
      buildCapsule();
      // the crack (drawn over the capsule on the hit), and the three jaws: flat cream blocks, each stamped "US buyer"
      const svgJ = E.el(`<svg class="abs" width="1080" height="1350" viewBox="0 0 1080 1350" style="left:0;top:${BAND}px;z-index:3;overflow:visible">
        <path data-asset="crack" fill="none" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>`);
      layer.appendChild(svgJ); crackEl = svgJ.querySelector('path');
      for (let k = 0; k < 3; k++) {
        const j = E.el(`<div class="abs" data-asset="buyer-jaw" style="left:0;top:${BAND}px;width:300px;height:132px;z-index:3;transform-origin:0 50%;opacity:0">
          <div style="position:absolute;inset:0;background:${C.type};box-shadow:10px 10px 0 ${C.ink}"></div>
          ${[0, 1, 2, 3, 4].map(r => `<div style="position:absolute;left:${10 + r * 13}px;top:10px;bottom:10px;width:5px;background:${C.ink};opacity:.85"></div>`).join('')}
          </div>`);
        layer.appendChild(j); jaws.push(j);
        const tg = E.el(`<div class="abs" data-asset="buyer-tag" style="left:0;top:0;z-index:6;opacity:0;white-space:nowrap;font:800 32px ${BODY};color:${C.type};background:${C.ink};border:3px solid ${C.type};padding:6px 16px 8px">${E.esc(p.jawLabel)}</div>`);
        layer.appendChild(tg); tags.push(tg);
      }
      // copy (cover playbook): the claim huge
      const [h1, h3] = p.head;
      l1 = line(E.esc(h1), 150, 112);
      l0 = line(E.esc(p.pre), 290, 60, 'font-weight:800');
      band = E.el(`<div class="abs" data-asset="diagonal-band" style="left:-60px;top:${sy(372)}px;width:1260px;height:236px;z-index:5;transform-origin:0 50%;transform:rotate(-12deg) scaleX(0);background:${C.ink}">
        <div style="position:absolute;left:150px;top:6px;font-family:${HEAD};${HVAR};font-weight:900;font-size:204px;line-height:1.05;color:${C.type};white-space:nowrap"><span data-asset="squeeze-word" style="display:inline-block;transform-origin:0 70%">${E.esc(p.stake)}</span></div>
        <div style="position:absolute;left:150px;right:120px;bottom:12px;height:5px;background:${C.saf}"></div></div>`);
      sqzEl = band.querySelector('span');
      layer.appendChild(E.el(`<div class="abs" data-asset="foot-bar" style="left:0;top:${sy(1092)}px;width:1080px;height:150px;z-index:5;background:${C.ink}"></div>`));
      l3 = line(E.esc(h3), 1112, 100);
      layer.appendChild(E.el(`<svg class="abs" width="1080" height="1920" style="left:0;top:0;z-index:7;pointer-events:none;mix-blend-mode:overlay;opacity:.22"><filter id="grc"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1920" filter="url(#grc)"/></svg>`));
      printEl = E.el(`<div class="abs" data-asset="capsule-print" style="left:0;top:0;z-index:2;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:800;font-size:36px;line-height:1;color:#D9560A;transform-origin:50% 50%">${E.esc(p.print)}</div>`);
      layer.appendChild(printEl);
      [l1, l0, band, l3].forEach(el => layer.appendChild(el));
    },
    render(t) {
      enter(l1, t, T0 + .15); enter(l0, t, T0 + .35); enter(l3, t, T0 + .55);
      const grip = press(E.P(t, at.contact, at.crack)), hit = E.P(t, at.crack, at.crack + .45), cracked = t >= at.crack;
      const bk = E.bez(.7, 0, .2, 1)(E.P(t, at.contact - .55, at.contact - .05));
      band.style.transform = `rotate(-12deg) scaleX(${bk.toFixed(4)})`; band.firstElementChild.style.opacity = String(E.P(t, at.contact - .25, at.contact - .05));
      sqzEl.style.transform = `scaleX(${(1 - .12 * grip + .07 * settle(hit)).toFixed(4)})`;
      const ck = out(E.P(t, at.crack - .05, at.crack + .25));
      sqzEl.style.color = `rgb(${Math.round(243 + 12 * ck)},${Math.round(235 - 113 * ck)},${Math.round(221 - 195 * ck)})`;
      // the capsule: a slow drift + turn (ambient), pinched by the press, a tremor on the hit
      const drift = E.P(t, T0, N + 3), trem = cracked ? Math.exp(-(t - at.crack) * 9) * Math.sin((t - at.crack) * 70) * .04 : 0;
      cap.rotation.set(.12 * Math.sin(t * .6), -.22 + .3 * drift, trem);
      warp(grip * (1 + .15 * settle(hit)));
      { const d = 168 * (1 - grip * .05), px = CX - Math.cos(TILT) * d, py = CY + Math.sin(TILT) * d, w = printEl.offsetWidth || 250;   // on the cream half, along the tilt
        E.css(printEl, { transform: `translate(${(px - w / 2).toFixed(1)}px, ${(BAND + py - 20).toFixed(1)}px) rotate(${(-TILT * 180 / Math.PI).toFixed(2)}deg) scaleX(${(1 - .08 * grip).toFixed(3)})`, opacity: String(out(E.P(t, T0 + .3, T0 + .8))) }) }
      // the circle: wipes in, then pinched by the same jaws
      const ci = E.bez(.2, 1.25, .4, 1)(E.P(t, T0, T0 + .6)), R = 400 * (.55 + .45 * ci);
      const pin = th => JAW.reduce((q, a) => q + Math.exp(-Math.pow(wrap(th - a) / .4, 2)), 0);
      let d = ''; for (let k = 0; k <= 160; k++) { const th = k / 160 * Math.PI * 2, rr = R * (1 - grip * .08 * pin(th) + grip * .02 * (1 - pin(th))); d += (k ? 'L' : 'M') + (CX + Math.cos(th) * rr).toFixed(1) + ' ' + (CY + Math.sin(th) * rr).toFixed(1) }
      circ.setAttribute('d', d + 'Z'); circ.style.opacity = String(Math.min(1, ci * 2));
      // the jaws: slide in along their angle from beyond the frame, touch the capsule, press
      JAW.forEach((a, k) => {
        const touch = contact(-a) + 6, far = 760, inK = glide(E.P(t, at.jaws + k * .12, at.contact)), dist = far + (touch - far) * inK - 26 * grip;
        const x = CX + Math.cos(a) * dist, y = CY + Math.sin(a) * dist, deg = a * 180 / Math.PI;
        // the block's inner edge sits on the contact point; it points back out along its angle; the label stays upright
        E.css(jaws[k], { opacity: String(Math.min(1, inK * 3)), transform: `translate(${x.toFixed(1)}px, ${(y - 66).toFixed(1)}px) rotate(${deg.toFixed(2)}deg)` });
        // the upright tag rides beside its jaw, kept inside the layout grid (x 72–1008, above the foot bar)
        const td = dist + 170, tw = 170, th2 = 54;
        let tx = CX + Math.cos(a) * td - tw / 2 + (Math.abs(Math.sin(a)) > .9 ? 150 : 0), ty = CY + Math.sin(a) * td - th2 / 2 - (Math.abs(Math.cos(a)) > .9 ? 110 : 0);
        tx = Math.max(72, Math.min(1008 - tw, tx)); ty = Math.max(640, Math.min(1080 - th2, ty));
        E.css(tags[k], { opacity: String(out(E.P(t, at.contact - .3 + k * .08, at.contact + .1 + k * .08))), transform: `translate(${tx.toFixed(1)}px, ${(BAND + ty).toFixed(1)}px)` });
      });
      // the crack line across the capsule on the hit, and the powder
      const cpath = [[-.5, .9], [-.15, .35], [-.4, .05], [.05, -.3], [-.12, -.75]].map(([u, v]) => { const xx = CX + (u * Math.cos(-TILT) - v * Math.sin(-TILT)) * CR * upx * .9, yy = CY + (u * Math.sin(-TILT) + v * Math.cos(-TILT)) * CR * upx * .9; return xx.toFixed(1) + ' ' + yy.toFixed(1) });
      crackEl.setAttribute('d', 'M' + cpath.join(' L')); crackEl.setAttribute('stroke-dashoffset', String(1 - out(E.P(t, at.crack, at.crack + .22))));
      const pk = E.P(t, at.crack, at.crack + 1.8), pa = puff.geometry.attributes.position.array;
      puff.userData.seed.forEach((q, i) => { const e = 1 - Math.pow(1 - Math.min(1, pk / q[3]), 3); pa[i * 3] = q[0] * e; pa[i * 3 + 1] = q[1] * e * .8 - .7 * pk * pk; pa[i * 3 + 2] = CR + q[2] * e });
      puff.geometry.attributes.position.needsUpdate = true;
      puff.material.opacity = cracked ? .9 * (1 - E.P(t, at.crack + .4, at.crack + 2)) : 0;
      g.draw(t);
    },
  };
});
