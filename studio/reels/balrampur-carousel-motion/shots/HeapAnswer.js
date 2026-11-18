// @shot {"props": ["kicker", "millTag", "millFig", "millLabel", "plasticTag", "plasticFig", "plasticLabel", "capex", "closing", "cta"], "anchors": ["in", "warm", "mill", "plastic", "bar", "date", "close", "cta"]}
// HeapAnswer: carousel slide 6 (CLOSING + CTA, the end card), slot `signature-return`: slide 1's heap comes back, same
// material and light. It answers the meme slide's question ("So what is the 39% really paying for?") with two sourced numbers:
// the sugar half warms amber (THE MILL · ₹102 Cr profit last quarter); the pellet half stays glass-cold (THE PLASTIC · ₹2,400 Cr
// spent, a bar at 78 % of the ₹3,080 Cr plant, first sales Jan–Mar 2027); one pellet on top holds a faint glint (the cliffhanger).
// Then the closing line and the CTA. Type: Clash Display (numbers, has ₹) + Satoshi (everything else).
// Composed for the 4:5 crop: slide (0..1350) = world y 285..1635; text inside slide y 150..1180, x 72..1008.
'use strict';
E.shot('HeapAnswer', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, END = T0 + 8;
  const C = { amber: '#F2A93B', amberRGB: '242,169,59', type: '#F7EFE3', typeRGB: '247,239,227', cold: '#D6DEE6', slate: '#7E93A6', slateRGB: '126,147,166', g0: '#2A1810', g1: '#160C07', g2: '#070403' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), fill = E.bez(.45, 0, .2, 1);
  const DISP = "'Clash Display', Archivo, sans-serif", BODY = 'Satoshi, Inter, sans-serif';
  const CANVAS_TOP = 470, CANVAS_H = 1635 - sy(470);
  const fig = f => '₹' + Number(f.value).toLocaleString('en-IN', { maximumFractionDigits: 0 }) + ' Cr';
  const pct = p.plasticFig.value / p.capex.value;                          // 2,400 / 3,080 = 78 % (computed, never typed)
  let g, cryM, pelM, warmL, glint, kick, colL, colR, track, bar, close, cta, closeW = [];
  const HR = 6.2, HH = 2.25, hgt = r => HH * Math.max(0, 1 - Math.pow(r / HR, 1.35));
  function buildHeap(T) {                                                  // identical to slide 1's heap (same seed, same shapes)
    const rnd = E.rng(20261117), m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), s = new T.Vector3(), v = new T.Vector3();
    const cryG = new T.BoxGeometry(1, .62, .74), pelG = new T.CapsuleGeometry(.36, .3, 4, 12);
    cryM = new T.MeshStandardMaterial({ color: new T.Color('#E6D8C2'), roughness: .34, metalness: 0, envMapIntensity: .8, emissive: new T.Color(C.amber), emissiveIntensity: 0 });
    pelM = new T.MeshPhysicalMaterial({ color: new T.Color('#E9EEF2'), roughness: .04, metalness: 0, transparent: true, opacity: .58, clearcoat: 1, clearcoatRoughness: .05, envMapIntensity: 2.0 });
    const NC = 2600, NP = 2600, cry = new T.InstancedMesh(cryG, cryM, NC), pel = new T.InstancedMesh(pelG, pelM, NP);
    let ic = 0, ip = 0, guard = 0;
    while ((ic < NC || ip < NP) && guard++ < 40000) {
      const r = HR * Math.sqrt(rnd()), a = rnd() * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r * .9 - .6;
      const side = x + (rnd() - .5) * .5, y = hgt(Math.hypot(x, z + .6)) - rnd() * .22;
      if (Math.hypot(x, y - 2.42, z - .2) < .55) continue;
      const sc = .15 + rnd() * .09;
      e.set(rnd() * 6.3, rnd() * 6.3, rnd() * 6.3); q.setFromEuler(e); v.set(x, y, z);
      if (side < 0 && ic < NC) { s.set(sc, sc, sc); m4.compose(v, q, s); cry.setMatrixAt(ic++, m4) }
      else if (side >= 0 && ip < NP) { s.set(sc * .82, sc * .82, sc * .82); m4.compose(v, q, s); pel.setMatrixAt(ip++, m4) }
    }
    cry.count = ic; pel.count = ip; g.scene.add(cry, pel);
    const hero = new T.Mesh(new T.CapsuleGeometry(.36, .3, 8, 24), new T.MeshPhysicalMaterial({ color: new T.Color('#FFF7EC'), roughness: .04, transmission: .95, thickness: .9, ior: 1.52,
      clearcoat: 1, attenuationColor: new T.Color('#E39A3E'), attenuationDistance: 1.1 }));
    hero.scale.setScalar(.42); hero.rotation.set(.32, -.1, Math.PI / 2 + .12); hero.position.set(0, 2.42, .2); g.scene.add(hero);
  }
  const CAM0 = [0, 4.2, 9.4], CAM1 = [0, 4.05, 8.9], TGT = [0, 1.7, 0];

  return {
    z: 12,
    win: [T0 - .02, END + .5],
    keys: [[T0, 478, 860, 1], [END, 478, 860, 1]],
    fast: [],
    events: [T0, T0 + .3, at.warm, at.mill, at.mill + .3, at.plastic, at.bar, at.bar + .6, at.date, at.close, at.cta, END - 1.5],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="molasses-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;
        background:radial-gradient(ellipse 760px 520px at 560px ${sy(860)}px, rgba(${C.amberRGB},.12), transparent 70%),radial-gradient(ellipse 900px 1100px at 540px 960px, ${C.g0}, ${C.g1} 58%, ${C.g2})"></div>`));
      g = E.gl({ parent: layer, z: 2, x: 0, y: sy(CANVAS_TOP), w: 1080, h: CANVAS_H, fov: 30, camera: CAM0, target: TGT, env: true, bloom: { strength: .35, radius: .6, threshold: .9 }, exposure: .82 });
      E.css(g.canvas, { maskImage: 'linear-gradient(to bottom, transparent 0, #000 20%)', webkitMaskImage: 'linear-gradient(to bottom, transparent 0, #000 20%)' });
      g.canvas.dataset.asset = 'crystal-pellet-heap';
      const T = g.THREE;
      g.scene.environmentIntensity = .14; g.scene.fog = new T.Fog(new T.Color('#140A06'), 3.2, 15);
      const rim = new T.DirectionalLight(new T.Color(C.amber), 4.5); rim.position.set(-1.2, 3.2, -5); g.scene.add(rim);
      const key = new T.DirectionalLight(new T.Color('#FFF1DE'), .5); key.position.set(-3, 5, 4); g.scene.add(key);
      const cool = new T.DirectionalLight(new T.Color('#9FB4C8'), .6); cool.position.set(4, 4, 3); g.scene.add(cool);
      warmL = new T.PointLight(new T.Color(C.amber), 0, 9, 1.4); warmL.position.set(-3, 3.2, 2.2); g.scene.add(warmL);
      glint = new T.PointLight(new T.Color('#FFF2DC'), 0, 2.2, 1.5); glint.position.set(.3, 3.1, .9); g.scene.add(glint);
      buildHeap(T);
      layer.appendChild(E.el(`<div class="abs" style="left:0;top:${sy(930)}px;width:1080px;height:${1635 - sy(930) + 40}px;z-index:3;background:linear-gradient(180deg,rgba(7,4,3,0),rgba(7,4,3,.7) 40%,rgba(7,4,3,.9))"></div>`));
      kick = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;font:700 26px ${BODY};letter-spacing:.12em;color:rgba(${C.typeRGB},.78);z-index:5;opacity:0">${E.esc(p.kicker)}</div>`);
      const col = (x, tag, f, label, color, tagCol) => E.el(`<div class="abs" style="left:${x}px;top:${sy(214)}px;width:440px;z-index:5;opacity:0">
        <div style="font:700 24px ${BODY};letter-spacing:.14em;color:${tagCol}">${E.esc(tag)}</div>
        <div data-fig style="font:600 88px ${DISP};line-height:.95;letter-spacing:-.01em;margin-top:12px;white-space:nowrap;${color}">${E.esc(fig(f))}</div>
        <div style="font:600 30px ${BODY};line-height:1.25;color:rgba(${C.typeRGB},.8);margin-top:14px;text-wrap:balance">${E.esc(label).replace(/(\w{3}–\w{3} \d{4})/g, '<span style="white-space:nowrap">$1</span>')}</div></div>`);
      colL = col(72, p.millTag, p.millFig, p.millLabel, `background:linear-gradient(180deg,#FFD089 0%,#F6B24D 32%,#E7962C 64%,#C9771A 100%);-webkit-background-clip:text;background-clip:text;color:transparent`, `rgb(${C.amberRGB})`);
      colR = col(568, p.plasticTag, p.plasticFig, p.plasticLabel, `background:linear-gradient(180deg,#F3F6F9 0%,#DCE3EA 34%,#C3CED8 68%,#A9B7C4 100%);-webkit-background-clip:text;background-clip:text;color:transparent`, C.cold);
      track = E.el(`<div class="abs" style="left:568px;top:${sy(452)}px;width:440px;height:12px;border-radius:6px;background:rgba(${C.slateRGB},.32);z-index:5;opacity:0"></div>`);
      bar = E.el(`<div class="abs" style="left:568px;top:${sy(452)}px;width:${440 * pct}px;height:12px;border-radius:6px;background:linear-gradient(90deg,#C9771A,#E7962C 40%,#F6B24D 75%,#FFD089);transform-origin:0 50%;transform:scaleX(0);z-index:6;box-shadow:0 0 16px rgba(${C.amberRGB},.5)"></div>`);
      const capTag = E.el(`<div style="position:absolute;right:0;top:20px;font:500 24px ${DISP};color:rgba(${C.typeRGB},.7);white-space:nowrap">${Math.round(pct * 100)}% of the ${E.esc(fig(p.capex))} plant</div>`);
      track.appendChild(capTag);
      close = E.el(`<div class="abs" style="left:72px;width:840px;top:${sy(1000)}px;font:800 48px ${BODY};line-height:1.12;color:${C.type};z-index:5;text-wrap:balance"></div>`);
      // one sentence per line (break on meaning, never mid-sentence)
      closeW = []; p.closing.split(/(?<=\.)\s+/).forEach((sent, li) => { if (li) close.appendChild(document.createElement('br'));
        sent.split(' ').forEach((w, i, all) => { const s = E.el(`<span style="opacity:0">${E.esc(w)}</span>`); close.appendChild(s); if (i < all.length - 1) close.appendChild(document.createTextNode(' ')); closeW.push(s) }) });
      cta = E.el(`<div class="abs" style="left:72px;top:${sy(1124)}px;padding:12px 24px;border-radius:999px;border:2px solid rgba(${C.amberRGB},.8);font:700 30px ${BODY};color:rgb(${C.amberRGB});z-index:5;opacity:0;white-space:nowrap">${E.esc(p.cta)}</div>`);
      [kick, colL, colR, track, bar, close, cta].forEach(el => layer.appendChild(el));
    },
    render(t) {
      E.css(kick, { opacity: String(out(E.P(t, T0 + .2, T0 + .5))) });
      const kl = out(E.P(t, at.mill, at.mill + .35)), kr = out(E.P(t, at.plastic, at.plastic + .35));
      E.css(colL, { opacity: String(kl), transform: `translateX(${(1 - kl) * -40}px)` });
      E.css(colR, { opacity: String(kr), transform: `translateX(${(1 - kr) * -40}px)` });
      for (const c of [colL, colR]) { const f = c.querySelector('[data-fig]'); if (f && !f.dataset.fit && f.scrollWidth > 0) { if (f.scrollWidth > 440) f.style.transform = `scale(${440 / f.scrollWidth})`, f.style.transformOrigin = '0 50%'; f.dataset.fit = 1 } }
      E.css(track, { opacity: String(out(E.P(t, at.bar - .1, at.bar + .2))) });
      E.css(bar, { transform: `scaleX(${fill(E.P(t, at.bar, at.bar + .8))})` });
      closeW.forEach((w, i) => E.css(w, { opacity: String(out(E.P(t, at.close + i * .07, at.close + .2 + i * .07))) }));
      const kc = out(E.P(t, at.cta, at.cta + .4));
      E.css(cta, { opacity: String(kc), transform: `translateX(${(1 - kc) * -40}px)` });
      // the light: the sugar half warms (the mill earns), the pellet half stays cold; one pellet holds a glint
      const kw = E.P(t, at.warm, at.warm + 1.2);
      cryM.emissiveIntensity = .28 * kw; warmL.intensity = 26 * kw;
      const kg = E.P(t, at.date, at.date + .6);
      glint.intensity = kg * (1.6 + .5 * Math.sin((t - T0) * 2.4));
      const u = E.bez(.3, 0, .3, 1)(E.P(t, T0, END)), cp = CAM0.map((a, i) => a + (CAM1[i] - a) * u);
      g.camera.position.set(...cp); g.camera.lookAt(...TGT);
      g.draw(t);
    },
  };
});
