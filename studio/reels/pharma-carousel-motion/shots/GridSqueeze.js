// @shot {"props": ["head", "stake", "pre", "jawLabel", "share", "shareLabel"], "anchors": ["in", "fill", "jaws", "contact", "crush"]}
// GridSqueeze: carousel slide 1, the COVER (HOOK · signature), concept C chosen by the editor (2026-11-18) after the lathe
// chuck and the capsule "did not explain the context". The context IS the picture: 100 glossy generic pills in a 10×10 grid,
// and 61 of them light up saffron one by one (61 of every 100 US generic pills are made in India). Then three cream jaws
// stamped "US buyer" close in from the left, the right and below and squash the grid: the pills jam together, tilt, a few
// pop out; the stake word "squeezing" (132 px) is squeezed with them. Near-black print ground, constructivist blocks.
// Orthographic camera in slide px (1 world unit = 1 px), so the 2D jaws meet the 3D pills exactly.
'use strict';
E.shot('GridSqueeze', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 5.2;
  const C = { saf: '#FF7A1A', safRGB: '255,122,26', type: '#F3EBDD', typeRGB: '243,235,221', ink: '#0B0A0C' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), glide = E.bez(.55, 0, .12, 1), crushE = E.bez(.6, 0, .85, .55), settle = E.bez(.2, .9, .3, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const NS = 10, CX = 540, CY = 830, P0 = 52;                              // grid centre (slide px) and pitch before the squeeze
  const SHARE = Math.round(p.share.value);                                 // figures:india_us_generic_share_pct → 61, never typed
  const wx = x => x - 540, wy = y => 675 - y;
  let g, T, pills, seeds = [], M4, Q, V, S, E3, jaws = [], tags = [], els = {};

  const pitch = t => {                                                      // the squeeze: x from the side jaws, y from below
    const c = crushE(E.P(t, at.contact, at.crush)), h = settle(E.P(t, at.crush, at.crush + .5));
    return { x: P0 - 15 * c - 2 * h, y: P0 - 10 * c - 1.5 * h, c, h };
  };

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, at.fill, at.fill + .5, at.fill + 1, at.jaws, at.contact, at.crush, at.crush + .4, N - .6],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="print-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:linear-gradient(180deg,#151416,#121113 45%,#0F0E10)"></div>`));
      // the field behind the grid: a faint saffron square (India's share lives here)
      els.field = E.el(`<div class="abs" data-asset="share-field" style="left:${CX - 290}px;top:${sy(CY - 290)}px;width:580px;height:580px;z-index:1;background:rgba(${C.safRGB},.1);opacity:0"></div>`);
      layer.appendChild(els.field);
      g = E.gl({ parent: layer, z: 2, x: 0, y: BAND, w: 1080, h: 1350, ortho: true, camera: [0, 0, 1000], target: [0, 0, 0], env: true, exposure: 1.0 });
      g.canvas.dataset.asset = 'pill-grid';
      T = g.THREE; M4 = new T.Matrix4(); Q = new T.Quaternion(); V = new T.Vector3(); S = new T.Vector3(); E3 = new T.Euler();
      g.scene.environmentIntensity = .7;
      const key = new T.DirectionalLight(new T.Color('#FFFFFF'), 2.6); key.position.set(-300, 500, 800); g.scene.add(key);
      const rim = new T.DirectionalLight(new T.Color('#FFD2A8'), 1.2); rim.position.set(400, -300, 300); g.scene.add(rim);
      g.scene.add(new T.HemisphereLight(new T.Color('#FFFFFF'), new T.Color('#2A1A10'), .5));
      const geo = new T.CapsuleGeometry(11, 18, 8, 24); geo.rotateZ(Math.PI / 2);
      const mat = new T.MeshPhysicalMaterial({ color: new T.Color('#FFFFFF'), roughness: .25, clearcoat: 1, clearcoatRoughness: .08, envMapIntensity: 1.0 });
      pills = new T.InstancedMesh(geo, mat, NS * NS);
      const rnd = E.rng(6161);
      for (let k = 0; k < NS * NS; k++) seeds.push({ r: Math.floor(k / NS), c: k % NS, a: rnd() * 2 - 1, b: rnd() * 2 - 1, z: rnd(), pop: rnd() < .07 && (k % NS === 0 || k % NS === NS - 1 || k >= 90), dir: rnd() * Math.PI * 2 });
      g.scene.add(pills);
      // copy: the claim (cover playbook: the stake line 132 px), the context label above the grid
      const L = (html, top, fs, w = 900) => { const e = E.el(`<div class="abs" style="left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:${w};font-size:${fs}px;line-height:1;color:${C.type}">${html}</div>`); layer.appendChild(e); return e };
      els.l1 = L(E.esc(p.head[0]), 128, 100);
      els.l2 = L(`${E.esc(p.pre)} <span data-asset="squeeze-word" style="display:inline-block;transform-origin:0 70%;color:${C.saf}">${E.esc(p.stake)}</span>`, 230, 132);
      els.sq = els.l2.querySelector('span');
      els.l3 = L(E.esc(p.head[1]), 374, 100);
      els.label = E.el(`<div class="abs" style="left:0;width:1080px;top:${sy(CY - 325)}px;z-index:6;opacity:0;text-align:center;font:800 30px ${BODY};color:${C.saf};white-space:nowrap">
        <span style="font-family:${HEAD};${HVAR};font-weight:900;font-size:36px">${SHARE}</span> ${E.esc(p.shareLabel)}</div>`);
      layer.appendChild(els.label);
      // the jaws: flat cream blocks with serrations; upright "US buyer" on each
      const J = [{ side: 'L', w: 200, h: 140 }, { side: 'R', w: 200, h: 140 }, { side: 'B', w: 170, h: 130 }];
      J.forEach(j => {
        const e = E.el(`<div class="abs" data-asset="buyer-jaw" style="left:0;top:${BAND}px;width:${j.w}px;height:${j.h}px;z-index:3;opacity:0">
          <div style="position:absolute;inset:0;background:${C.type};box-shadow:9px 9px 0 ${C.ink}"></div>
          <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:800 31px ${BODY};color:${C.ink};white-space:nowrap">${E.esc(p.jawLabel)}</div>
          ${[0, 1, 2, 3].map(r => j.side === 'B' ? `<div style="position:absolute;top:${8 + r * 9}px;left:10px;right:10px;height:4px;background:${C.ink};opacity:.0"></div>` : '').join('')}</div>`);
        e.dataset.side = j.side; e.dataset.w = j.w; e.dataset.h = j.h; layer.appendChild(e); jaws.push(e);
      });
      layer.appendChild(E.el(`<svg class="abs" width="1080" height="1920" style="left:0;top:0;z-index:7;pointer-events:none;mix-blend-mode:overlay;opacity:.2"><filter id="grg"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1920" filter="url(#grg)"/></svg>`));
    },
    render(t) {
      const enter = (el, t0, dur = .5) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 9}px)` }) };
      enter(els.l1, T0 + .1); enter(els.l2, T0 + .28); enter(els.l3, T0 + .46);
      E.css(els.label, { opacity: String(out(E.P(t, at.fill + .9, at.fill + 1.3))) });
      const pt = pitch(t);
      els.sq.style.transform = `scaleX(${(1 - .14 * pt.c + .08 * pt.h).toFixed(4)})`;
      // the share field shrinks with the grid
      const fw = pt.x * NS + 40, fh = pt.y * NS + 40;
      E.css(els.field, { opacity: String(out(E.P(t, at.fill, at.fill + .6))), left: (CX - fw / 2).toFixed(1) + 'px', top: (BAND + CY - fh / 2).toFixed(1) + 'px', width: fw.toFixed(1) + 'px', height: fh.toFixed(1) + 'px' });
      // pills: appear (a quick cascade), 61 light saffron in reading order, then the squeeze jams and tilts them
      const col = new T.Color(), grey = new T.Color('#57534F'), saf = new T.Color(C.saf);
      seeds.forEach((s, k) => {
        const app = out(E.P(t, T0 + .05 + (s.r + s.c) * .018, T0 + .35 + (s.r + s.c) * .018));
        const lit = k < SHARE ? out(E.P(t, at.fill + k * .014, at.fill + .12 + k * .014)) : 0;
        col.copy(grey).lerp(saf, lit); pills.setColorAt(k, col);
        let x = CX + (s.c - (NS - 1) / 2) * pt.x, y = CY + (s.r - (NS - 1) / 2) * pt.y;
        const jam = pt.c, rot = jam * .5 * s.a + pt.h * .25 * s.b + .035 * Math.sin(t * 2.2 + k * .7) * app;
        x += jam * 3 * s.b; y += jam * 2.5 * s.a;
        let sc = app;
        if (s.pop && t > at.crush) { const q = E.P(t, at.crush, at.crush + .9); x += Math.cos(s.dir) * 140 * out(q); y += Math.sin(s.dir) * 140 * out(q) + 260 * q * q; sc *= 1 - E.P(t, at.crush + .5, at.crush + .9) }
        E3.set(0, 0, rot + (s.pop && t > at.crush ? E.P(t, at.crush, at.crush + .9) * 6 * s.a : 0)); Q.setFromEuler(E3);
        V.set(wx(x), wy(y), s.z * 4); S.set(sc * (1 - .12 * jam), sc, sc); M4.compose(V, Q, S); pills.setMatrixAt(k, M4);
      });
      pills.instanceMatrix.needsUpdate = true; if (pills.instanceColor) pills.instanceColor.needsUpdate = true;
      // the jaws ride in to the grid's edges, then press with the squeeze
      const halfW = pt.x * NS / 2 + 10, halfH = pt.y * NS / 2 + 10;
      jaws.forEach((e, k) => {
        const w = +e.dataset.w, h = +e.dataset.h, inK = glide(E.P(t, at.jaws + k * .12, at.contact));
        let x, y;
        if (e.dataset.side === 'L') { const tx = CX - halfW - w; x = -w - 40 + (tx + w + 40) * inK; y = CY - h / 2 }
        else if (e.dataset.side === 'R') { const tx = CX + halfW; x = 1120 + (tx - 1120) * inK; y = CY - h / 2 }
        else { const ty = CY + halfH; x = CX - w / 2; y = 1400 + (ty - 1400) * inK }
        E.css(e, { opacity: String(Math.min(1, inK * 3)), transform: `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)` });
      });
      g.draw(t);
    },
  };
});
