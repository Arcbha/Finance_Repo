// epycKit — the product-film kit for this reel (design language: object-film).
// One lit graphite void; real objects built from CSS 3D planes: the AMD EPYC package (substrate, SMD caps, 13 dies, a
// nickel lid with a copper underside), Google's TPU tray (TPU package, HBM stacks, an empty host socket). Light is a
// small model, not a texture: every face is shaded from its rotated normal (key softbox, ice-cyan rim, copper bounce),
// and depth of field blurs each part by its distance from a focus plane the shots rack. Every value is a function of t.
// Also: the reel background `graphite-sweep` and the caption style `etch-line`.
'use strict';
(() => {
  const K = E.EK = {};
  const D = Math.PI / 180;
  // colorist tokens (studio/reels/amd-google-epyc-rally-a/color.json) — the only colours this kit draws with
  const C = K.C = { accent: [76, 217, 255], copper: [194, 102, 58], ink: [232, 238, 242], g0: [5, 7, 10], g1: [16, 24, 32] };
  const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  K.rgba = rgba;
  const root = document.documentElement.style;
  root.setProperty('--ekAccent', 'rgb(76,217,255)'); root.setProperty('--ekCopper', 'rgb(194,102,58)'); root.setProperty('--ekInk', 'rgb(232,238,242)');

  // ---- curves (studio/TRANSITIONS.md): a curve per job, never one global ease
  K.land = E.bez(.08, .55, .2, 1);      // fast-out settle
  K.heavy = E.bez(.65, 0, .3, 1);       // slow start, firm stop (hero, camera)
  K.expo = E.bez(.16, 1, .3, 1);        // expo-out
  K.quint = E.bez(.22, 1, .36, 1);      // quint-out
  K.accel = E.bez(.6, 0, 1, .5);        // accelerating build into the peak
  K.sym = E.bez(.54, 0, .44, 1);        // symmetric camera/orbit move
  K.std = E.bez(.4, 0, .2, 1);          // standard hand-off
  K.out = E.bez(.5, 0, .8, .4);         // exits: ease-in, quick
  K.soft = E.bez(.2, 0, 0, 1);          // scale / opacity companion
  const { P, lerp, clamp } = E;
  K.hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };

  // ---- 3D maths in CSS's frame (x right, y down, z toward the lens)
  const nrm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l] };
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const R = {
    x: (a, v) => { const c = Math.cos(a * D), s = Math.sin(a * D); return [v[0], c * v[1] - s * v[2], s * v[1] + c * v[2]] },
    y: (a, v) => { const c = Math.cos(a * D), s = Math.sin(a * D); return [c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]] },
    z: (a, v) => { const c = Math.cos(a * D), s = Math.sin(a * D); return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]] },
  };
  // chain in CSS order ([['x', rx], ['z', rz]] = "rotateX(rx) rotateZ(rz)"): applied right to left
  const rot = K.rot = (chain, v) => { for (let i = chain.length - 1; i >= 0; i--) v = R[chain[i][0]](chain[i][1], v); return v };

  // ---- light: key softbox high-left-front, ice-cyan rim behind-right, copper bounce from below
  const KEY = nrm([-.42, -.8, .62]), HALF = nrm([KEY[0], KEY[1], KEY[2] + 1]), RIM = nrm([.82, -.4, -.2]), BNC = nrm([.15, 1, .3]);
  const light = (n, o = {}) => {
    const ex = o.ex ?? 1, df = Math.max(0, dot(n, KEY));
    const sp = Math.pow(Math.max(0, dot(n, HALF)), o.pow || 22) * (o.spec ?? .55);
    const rim = Math.max(0, dot(n, RIM)) * (1 - Math.abs(n[2]) * .55) * (o.rim ?? 1);
    const bn = Math.max(0, dot(n, BNC)) * (o.bounce ?? .35);
    return { df, sp, rim, bn, ex };
  };
  const shadeRGB = (base, L) => [0, 1, 2].map(i => Math.min(255, Math.round(
    (base[i] * (.1 + .9 * L.df) + 255 * L.sp + C.copper[i] * L.bn * .5) * L.ex + C.accent[i] * L.rim * (.35 + .65 * L.ex))));
  K.shade = (base, n, o) => { const c = shadeRGB(base, light(n, o)); return `rgb(${c.join(',')})` };
  K.light = light;
  K.HALF = HALF;

  // ---- box from six planes (faces keep backface hidden; z-sorting is the browser's preserve-3d)
  const FACE = 'position:absolute;backface-visibility:hidden;-webkit-backface-visibility:hidden;';
  const G = K.G = 'position:absolute;left:0;top:0;width:0;height:0;transform-style:preserve-3d;';
  const NORM = { t: [0, 0, 1], b: [0, 0, -1], n: [0, -1, 0], s: [0, 1, 0], e: [1, 0, 0], w: [-1, 0, 0] };
  K.group = (asset) => E.el(`<div style="${G}"></div>`);
  K.box = (w, h, d, o = {}) => {
    const g = E.el(`<div style="${G}"></div>`), f = {};
    const mk = (k, W, H, tr, extra = '') => {
      // the outer plane carries the 3D placement; the inner plate carries paint and children
      const e = E.el(`<div style="${FACE}left:${-W / 2}px;top:${-H / 2}px;width:${W}px;height:${H}px;transform:${tr}"><div style="position:absolute;inset:0;${extra}"></div></div>`);
      g.appendChild(e); f[k] = e.firstChild;
    };
    mk('n', w, d, `translateY(${-h / 2}px) translateZ(${d / 2}px) rotateX(90deg)`);
    mk('s', w, d, `translateY(${h / 2}px) translateZ(${d / 2}px) rotateX(-90deg)`);
    mk('e', d, h, `translateX(${w / 2}px) translateZ(${d / 2}px) rotateY(90deg)`);
    mk('w', d, h, `translateX(${-w / 2}px) translateZ(${d / 2}px) rotateY(-90deg)`);
    if (!o.noBottom) mk('b', w, h, `rotateX(180deg)`, o.bottomCss || '');
    mk('t', w, h, `translateZ(${d}px)`, o.topCss || '');
    if (o.topAsset) f.t.setAttribute('data-asset', o.topAsset);
    return { g, f, w, h, d };
  };
  K.shadeSides = (bx, chain, base, o) => {
    for (const k of ['n', 's', 'e', 'w']) bx.f[k].style.background = K.shade(base, rot(chain, NORM[k]), o);
  };
  K.normal = (chain, k) => rot(chain, NORM[k]);
  // Chromium paints no CSS filter inside a preserve-3d tree, so depth of field works at two levels instead: each object
  // lives in its own perspective wrapper that blurs as a whole (K.wrap), and type on a plane softens by a text-shadow halo
  K.blurBox = () => {};
  K.wrap = () => E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;perspective:1700px;perspective-origin:478px 880px"></div>`);
  K.blurWrap = (w, b) => { w.style.filter = b > .2 ? `blur(${b.toFixed(2)}px)` : 'none' };
  K.softText = (el, b, rgb, a = 1) => {
    if (b < .35) { el.style.color = `rgba(${rgb},${a})`; return false }
    E.css(el, { color: `rgba(${rgb},${(a * Math.max(.08, 1 - b / 5)).toFixed(3)})`, textShadow: `0 0 ${(b * 1.3).toFixed(2)}px rgba(${rgb},${a})` }); return true;
  };
  // a softbox reflection band on a flat top face: where the band sits depends on how far the face normal is from the half vector
  K.metal = (base, n, rz, o = {}) => {
    const L = light(n, o), c1 = shadeRGB(base, L), c2 = shadeRGB(base.map(x => x * .55), L);
    let d = [n[0] - HALF[0], n[1] - HALF[1], 0]; d = R.z(-rz, d);
    const u = 50 - d[0] * 170, v = 50 - d[1] * 170, a = (o.gloss ?? .5) * L.ex;
    return `radial-gradient(ellipse 75% 34% at ${u.toFixed(1)}% ${v.toFixed(1)}%, rgba(255,255,255,${a.toFixed(3)}) 0%, rgba(255,255,255,${(a * .35).toFixed(3)}) 38%, rgba(255,255,255,0) 72%),` +
      `repeating-linear-gradient(90deg, rgba(255,255,255,.035) 0 1px, rgba(0,0,0,0) 1px 4px),` +
      `linear-gradient(155deg, rgb(${c1.join(',')}), rgb(${c2.join(',')}))`;
  };
  // depth of field: blur by distance from the focus plane (px in z)
  K.dof = (z, zf, k = .024, max = 9) => Math.min(max, Math.abs(z - zf) * k);
  K.worldZ = (pose, chain, local) => pose.z + rot(chain, local.map(v => v * pose.s))[2];
  K.place = (g, p, extra = '') => {
    g.style.transform = `translate3d(${p.x.toFixed(2)}px,${p.y.toFixed(2)}px,${p.z.toFixed(2)}px) rotateX(${p.rx.toFixed(3)}deg) rotateZ(${p.rz.toFixed(3)}deg) scale3d(${p.s},${p.s},${p.s})${extra}`;
  };
  K.stage = () => E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);

  // =====================================================================================================
  // THE EPYC PACKAGE — substrate 630×650, lid 520×540, IO die + 12 CCDs; engraving on the lid, the figure on its copper underside
  // =====================================================================================================
  const SUB = [630, 650, 16], LID = [520, 540, 20];
  const DIES = [{ id: 'io', x: 0, y: 0, w: 290, h: 150, rise: 150, o: 0 }];
  [-1, 1].forEach((sx, si) => [-205, -123, -41, 41, 123, 205].forEach((y, j) => {
    const n = si * 6 + j; DIES.push({ id: 'ccd' + n, x: sx * 198, y, w: 78, h: 60, rise: 70 + Math.round(K.hash(n + 3) * 70), o: [.03, .07, .08, .12, .15, .19, .05, .1, .13, .14, .2, .23][n] });
  }));
  const CAPS = []; [-1, 1].forEach((sx, si) => [-262, -180, -96, -30, 52, 118, 196, 270].forEach((y, j) => CAPS.push({ x: sx * 289, y: y + (si ? 14 : 0), r: si ? 90 : 90 })));
  [-1, 1].forEach(sy => [-200, -70, 64, 188].forEach(x => CAPS.push({ x: x + (sy > 0 ? 22 : 0), y: sy * 299, r: 0 })));
  K.SUB = SUB; K.LID = LID;

  K.buildPackage = (stage, opt = {}) => {
    const H = { g: E.el(`<div style="${G}"></div>`) };
    const subTop = `background:#1a2420;border-radius:10px;overflow:hidden`;
    H.sub = K.box(SUB[0], SUB[1], SUB[2], { topCss: subTop, topAsset: 'epyc-package', noBottom: true });
    H.g.appendChild(H.sub.g);
    const st = H.sub.f.t;
    // gold land ring + substrate weave, SMD caps on the margin, the seam glow where the lid meets the substrate
    st.appendChild(E.el(`<div class="abs" style="inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 2px,rgba(0,0,0,0) 2px 7px),radial-gradient(120% 90% at 30% 20%,rgba(255,255,255,.05),rgba(0,0,0,0) 60%)"></div>`));
    st.appendChild(E.el(`<div class="abs" style="inset:8px;border-radius:8px;box-shadow:inset 0 0 0 2px rgba(201,160,90,.28)"></div>`));
    H.caps = CAPS.map(c => {
      const e = E.el(`<div class="abs" style="left:${SUB[0] / 2 + c.x - 13}px;top:${SUB[1] / 2 + c.y - 7}px;width:26px;height:14px;transform:rotate(${c.r}deg);border-radius:2px;background:linear-gradient(90deg,#b99a62 0 22%,#2a2d2c 22% 78%,#b99a62 78%)"><div style="position:absolute;inset:-6px;border-radius:6px;background:radial-gradient(closest-side,${rgba(C.accent, .95)},${rgba(C.accent, 0)});opacity:0"></div></div>`);
      st.appendChild(e); return e.firstChild;
    });
    H.seam = E.el(`<div data-asset="seam-light" class="abs" style="left:${(SUB[0] - LID[0]) / 2 - 5}px;top:${(SUB[1] - LID[1]) / 2 - 5}px;width:${LID[0] + 10}px;height:${LID[1] + 10}px;border-radius:20px;opacity:0;border:2px solid ${rgba(C.accent, .95)};box-shadow:0 0 18px 4px ${rgba(C.accent, .7)},inset 0 0 26px ${rgba(C.accent, .55)}"></div>`);
    st.appendChild(H.seam);
    // dies
    H.dies = DIES.map((d, i) => {
      const bx = K.box(d.w, d.h, 7, { noBottom: true, topAsset: d.id === 'io' ? 'io-die' : 'ccd-chiplet', topCss: 'border-radius:3px;overflow:hidden' });
      bx.g.style.transform = `translate3d(${d.x}px,${d.y}px,${SUB[2]}px)`;
      const sheen = E.el(`<div class="abs" style="inset:0"></div>`); bx.f.t.appendChild(sheen);
      const glow = E.el(`<div class="abs" style="inset:0;opacity:0;box-shadow:inset 0 0 0 2px ${rgba(C.accent, .9)},inset 0 0 22px ${rgba(C.accent, .6)}"></div>`); bx.f.t.appendChild(glow);
      H.g.appendChild(bx.g);
      return { ...d, bx, sheen, glow };
    });
    const io = H.dies[0];
    H.jumped = E.el(`<div data-asset="jumped-mark" class="abs" style="left:0;top:0;width:${io.w}px;height:${io.h}px;display:flex;align-items:center;justify-content:center;font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:64px;letter-spacing:.05em;padding-left:.05em;color:rgb(236,251,255);opacity:0">JUMPED</div>`);
    io.bx.f.t.appendChild(H.jumped);
    // die bloom (light pouring out of the open package)
    H.bloom = E.el(`<div data-asset="die-bloom" style="position:absolute;left:-420px;top:-430px;width:840px;height:860px;transform:translateZ(${SUB[2] + 9}px);background:radial-gradient(closest-side,${rgba(C.accent, .42)},${rgba(C.accent, .12)} 55%,${rgba(C.accent, 0)});opacity:0;pointer-events:none"></div>`);
    H.g.appendChild(H.bloom);
    // lid: nickel top (engraving), copper underside (the figure)
    H.lidG = E.el(`<div style="${G}"></div>`);
    H.lid = K.box(LID[0], LID[1], LID[2], { topAsset: 'ihs-lid', topCss: 'border-radius:16px;overflow:hidden;clip-path:polygon(4% 0,96% 0,100% 3.5%,100% 96.5%,96% 100%,4% 100%,0 96.5%,0 3.5%)', bottomCss: 'border-radius:16px;overflow:hidden' });
    H.lid.f.b.setAttribute('data-asset', 'copper-underside');
    H.lidG.appendChild(H.lid.g); H.g.appendChild(H.lidG);
    const lt = H.lid.f.t, ENG = 'rgba(14,18,22,.9)';
    // the company mark, engraved: AMD set in the hook face beside the arrow mark (masked from the real logo file)
    const AR = `-webkit-mask:url(${E.asset('assets/logo-amd.svg')}) right center/auto 100% no-repeat;mask:url(${E.asset('assets/logo-amd.svg')}) right center/auto 100% no-repeat`;
    H.logo = E.el(`<div data-asset="amd-engraving" class="abs" style="left:98px;top:104px;height:64px;display:flex;align-items:center;gap:14px">` +
      `<span style="font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;font-size:64px;line-height:1;letter-spacing:.02em;color:${ENG}">AMD</span>` +
      `<span style="display:inline-block;width:46px;height:46px;background:${ENG};${AR}"></span></div>`);
    H.logoTxt = H.logo.firstChild;
    H.epyc = E.el(`<div class="abs" style="left:100px;top:186px;font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:26px;letter-spacing:.62em;color:${ENG}">EPYC</div>`);
    H.rule = E.el(`<div class="abs" style="left:98px;top:300px;width:324px;height:2px;background:rgba(28,34,40,.35);box-shadow:0 1px 0 rgba(255,255,255,.35)"></div>`);
    H.fund = E.el(`<div data-asset="fund-engraving" class="abs" style="left:98px;top:338px;width:360px;font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:38px;line-height:1.28;letter-spacing:.07em;color:${ENG}">` +
      `<span style="display:inline-block">YOUR</span><br><span style="display:inline-block">NASDAQ 100</span> <span style="display:inline-block">FUND</span></div>`);
    H.fundSp = [...H.fund.querySelectorAll('span')];
    lt.append(H.logo, H.epyc, H.rule, H.fund);
    // copper underside: solder (TIM) footprints of the dies, the figure etched in die-light
    const lb = H.lid.f.b;
    lb.appendChild(E.el(`<div class="abs" style="inset:0;background:radial-gradient(90% 70% at 50% 40%,rgba(255,190,140,.16),rgba(0,0,0,0) 70%)"></div>`));
    DIES.forEach(d => lb.appendChild(E.el(`<div class="abs" style="left:${LID[0] / 2 + d.x - d.w / 2}px;top:${LID[1] / 2 + d.y - d.h / 2}px;width:${d.w}px;height:${d.h}px;border-radius:4px;background:rgba(60,28,14,.35);box-shadow:inset 0 0 0 1px rgba(255,200,160,.12)"></div>`)));
    H.figLight = E.el(`<div class="abs" style="left:40px;top:150px;width:440px;height:220px;border-radius:30px;background:radial-gradient(closest-side,${rgba(C.accent, .35)},${rgba(C.accent, 0)});opacity:0"></div>`);
    H.fig = E.el(`<div data-asset="gain-figure" class="abs" style="left:0;top:168px;width:${LID[0]}px;text-align:center;font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:112px;line-height:1;letter-spacing:-.03em;color:rgb(244,250,252)"></div>`);
    H.tag = E.el(`<div data-asset="monday-tag" class="abs" style="left:0;top:318px;width:${LID[0]}px;text-align:center;font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:26px;letter-spacing:.34em;padding-left:.34em;color:rgba(255,236,222,.9);opacity:0">MONDAY CLOSE</div>`);
    lb.append(H.figLight, H.fig, H.tag);
    H.subShade = E.el(`<div class="abs" style="inset:0;background:#05070a;opacity:0"></div>`); st.appendChild(H.subShade);
    H.wrap = K.wrap(); H.wrap.appendChild(H.g); stage.appendChild(H.wrap);
    return H;
  };

  // engraved word revealed by light + focus: dim and soft before, a die-light catch on arrival, then settled metal
  const engrave = (el, t, t0, blurPx, ENGRGB = [28, 34, 40]) => {
    const k = K.expo(P(t, t0, t0 + .26)), ca = Math.max(0, 1 - P(t, t0 + .08, t0 + .62)) * P(t, t0, t0 + .05);
    const c = [0, 1, 2].map(i => Math.round(lerp(ENGRGB[i], C.accent[i] * .55 + 30, ca)));
    el.style.opacity = (.14 + .86 * k).toFixed(3);
    el.style.textShadow = ca > .02 ? `0 0 ${14 * ca}px ${rgba(C.accent, .85 * ca)}` : '0 1px 0 rgba(255,255,255,.32)';
    if (!K.softText(el, blurPx + (1 - k) * 7, c.join(','), 1) && ca <= .02) el.style.textShadow = '0 1px 0 rgba(255,255,255,.32)';
  };
  K.engrave = engrave;

  // the package's whole life as one function of t (A = the reel's anchor times)
  K.pose = (t, A) => {
    const J = A.jumped, IT = A.it, F = A.thirteen, G0 = A.google, PK = A.picked, AM = A.amd;
    const X0 = G0 - .44;                                  // reassembly starts (the hook's exit)
    const k0 = K.land(P(t, -.06, .5));                    // frame 0 is already turning toward the lens
    let rx = lerp(74, 47, k0), rz = lerp(-34, -15, k0) + Math.min(t, X0) * 1.9;
    let x = lerp(520, 478, k0), y = 840, z = lerp(-40, 40, k0) + Math.min(t, J) * 14;
    const b = K.accel(P(t, IT, J));                       // pressure build
    z += b * 70; rx += b * 3;
    const tremor = b * (1 - P(t, J, J + .05)) * 2.2;
    x += Math.sin(t * 97) * tremor; y += Math.cos(t * 83) * tremor;
    const drop = K.expo(P(t, J, J + .5));                 // the package sinks away as its lid flies to the lens
    y += drop * 190; z -= drop * 120; x += drop * 85;
    z += 64 * Math.sin(Math.PI * P(t, J, J + .38)) * (1 - .3 * P(t, J, J + .38));   // the jump itself
    // lid
    let lift = 7 * b + Math.sin(t * 61) * tremor * .6, ly = 0, lx = 0, th = 0;
    const L1 = K.expo(P(t, J, J + .42)), L2 = K.heavy(P(t, J, J + .58));
    lift += L1 * 400; ly -= L2 * 250; lx -= L2 * 30;
    th = 131 * E.bez(.45, 0, .22, 1)(P(t, J + .05, F - .03));
    // die rise / light
    const dieLit = P(t, J - .04, J + .1);
    let seam = .08 * P(t, IT - .1, IT) + .92 * b; seam *= 1 - .75 * P(t, J + .05, J + .35);
    let bloom = K.expo(P(t, J, J + .22)) * (.86 + .14 * Math.sin((t - J) * 5.3));
    // exit — reassembly while the package orbits to the foreground (the hand-off)
    const re = K.heavy(P(t, X0, G0 - .08));
    lift = lerp(lift, 0, re); ly = lerp(ly, 0, re); lx = lerp(lx, 0, re); th = lerp(th, 0, re);
    const sink = K.out(P(t, X0, X0 + .3));
    const seat = P(t, G0 - .1, G0 - .06) * (1 - P(t, G0 - .06, G0 + .22));
    seam = seam * (1 - P(t, X0, X0 + .2)) + seat * .7;
    bloom *= 1 - P(t, X0 + .05, X0 + .4);
    const ex0 = 1;
    let s = 1.2, ex = ex0;
    const go = K.sym(P(t, G0 - .3, G0 + .55));
    const park = { x: 110 - (t - G0) * 3, y: 470 + (t - G0) * 2, z: 380, rx: 60, rz: 30 + (t - G0) * 1.2, s: .9 };
    x = lerp(x, park.x, go); y = lerp(y, park.y, go); z = lerp(z, park.z, go); rx = lerp(rx, park.rx, go); rz = lerp(rz, park.rz, go);
    s = lerp(s, park.s, go); ex = lerp(ex, .36, go);
    let fg = go;
    // picked: out of the foreground, down into the socket of Google's tray
    if (PK !== undefined && t > PK - .06) {
      const sp = K.socketPose(t, A), g2 = K.heavy(P(t, PK - .06, AM + .07));
      const arc = Math.sin(Math.PI * g2) * 90;
      x = lerp(x, sp.x, g2); y = lerp(y, sp.y, g2); z = lerp(z, sp.z, g2) + arc; rx = lerp(rx, sp.rx, g2); rz = lerp(rz, sp.rz, g2);
      s = lerp(s, sp.s, g2); ex = lerp(ex, 1, K.soft(P(t, PK, AM))); fg *= 1 - K.soft(g2);
    }
    const dk = DIES.map(d => K.expo(P(t, J + .02 + d.o, J + .36 + d.o)) * (1 - sink));
    return { x, y, z, rx, rz, s, ex, fg, lift, ly, lx, th, seam, bloom, dieLit: dieLit * (1 - sink), dk, re, seat };
  };

  // the TPU tray's pose (enters at the hook's exit) and where its host socket puts the package
  K.TRAY = [700, 500, 10]; K.SOCK = [-190, -40]; K.TPU = [150, -40];
  K.trayPose = (t, A) => {
    const G0 = A.google, k = K.land(P(t, G0 - .22, G0 + .48));
    return { x: lerp(880, 478, k) - Math.max(0, t - G0) * 2.5, y: lerp(990, 1010, k), z: lerp(-700, 150, k), rx: lerp(30, 39, k),
      rz: lerp(-34, -12, k) + Math.max(0, t - G0) * 1.1, s: 1 };
  };
  K.socketPose = (t, A) => {
    const tp = K.trayPose(t, A), ch = [['x', tp.rx], ['z', tp.rz]], o = rot(ch, [K.SOCK[0], K.SOCK[1], K.TRAY[2] + 6]);
    return { x: tp.x + o[0], y: tp.y + o[1], z: tp.z + o[2], rx: tp.rx, rz: tp.rz, s: .4 };
  };

  // render the package for pose p; zf = focus plane; A = anchors (for the engraving reveals and caps)
  K.renderPackage = (H, t, p, zf, A, opt0 = {}) => {
    K.place(H.g, p);
    const dof = (z, f, k, m) => Math.min(12, K.dof(z, f, k, m) + p.fg * 10);
    const ch = [['x', p.rx], ['z', p.rz]];
    const o = { ex: p.ex };
    // substrate
    K.shadeSides(H.sub, ch, [40, 46, 44], { ...o, spec: .25 });
    const zSub = K.worldZ(p, ch, [0, 0, 8]);
    K.blurBox(H.sub, dof(zSub, zf));
    H.subShade.style.opacity = clamp(1 - (.45 + .7 * p.ex * (.35 + .65 * Math.max(0, K.normal(ch, 't')[2])))).toFixed(3);
    K.blurWrap(H.wrap, Math.min(12, p.fg * 10 + (opt0.objDof ? K.dof(zSub, zf, .018, 6) : 0)));
    // caps catch the die-light one after another, faster and faster, as the pressure builds
    const IT = A.it, J = A.jumped;
    H.caps.forEach((g, i) => {
      const order = (i * 7) % H.caps.length, u = order / (H.caps.length - 1);
      const ti = IT + (J - IT - .02) * (1 - Math.pow(1 - u, 1.8));
      const k = P(t, ti, ti + .05) * (.35 + .65 * Math.max(0, 1 - P(t, ti + .05, ti + .45)));
      g.style.opacity = (k * (1 - p.re)).toFixed(3);
    });
    H.seam.style.opacity = clamp(p.seam).toFixed(3);
    // dies
    const nT = K.normal(ch, 't');
    H.dies.forEach((d, i) => {
      const dz = d.rise * p.dk[i];
      d.bx.g.style.transform = `translate3d(${d.x}px,${d.y}px,${(SUB[2] + dz).toFixed(2)}px)`;
      d.bx.g.style.visibility = p.lift > 3 || p.dk[i] > 0 ? 'visible' : 'hidden';
      K.shadeSides(d.bx, ch, [30, 36, 42], { ...o, rim: 1.4 });
      const L = light(nT, o);
      let dd = [nT[0] - HALF[0], nT[1] - HALF[1], 0]; dd = R.z(-p.rz, dd);
      d.bx.f.t.style.background = `linear-gradient(${(120 + dd[0] * 90).toFixed(1)}deg, rgb(10,14,18) 0%, rgb(${shadeRGB([34, 52, 64], L).join(',')}) ${(48 + dd[1] * 40).toFixed(1)}%, rgb(8,11,14) 100%)`;
      d.sheen.style.background = `linear-gradient(${(100 + i * 9) % 180}deg, rgba(0,0,0,0) 35%, ${rgba(C.accent, .22 * p.dieLit)} 50%, rgba(0,0,0,0) 65%)`;
      d.glow.style.opacity = (p.dieLit * (.55 + .45 * p.dk[i])).toFixed(3);
      const zD = K.worldZ(p, ch, [d.x, d.y, SUB[2] + dz]);
      K.blurBox(d.bx, dof(zD, zf));
    });
    H.jumped.style.opacity = p.dieLit.toFixed(3);
    H.jumped.style.textShadow = `0 0 ${(18 + 10 * p.bloom).toFixed(1)}px ${rgba(C.accent, .95)}, 0 0 3px ${rgba(C.accent, 1)}`;
    H.bloom.style.opacity = clamp(p.bloom * .95).toFixed(3);
    // lid
    H.lidG.style.transform = `translate3d(${p.lx.toFixed(2)}px,${p.ly.toFixed(2)}px,${(SUB[2] + 2 + p.lift).toFixed(2)}px) rotateX(${p.th.toFixed(3)}deg)`;
    const lch = [['x', p.rx], ['z', p.rz], ['x', p.th]];
    K.shadeSides(H.lid, lch, [110, 116, 122], { ...o, spec: .9, pow: 30, rim: 2.6 });
    const ln = K.normal(lch, 't'), lbN = K.normal(lch, 'b');
    H.lid.f.t.style.background = K.metal([132, 138, 144], ln, p.rz, { ...o, gloss: .5 });
    const rimOf = k => { const L = K.light(K.normal(lch, k), o); return Math.min(1, L.rim * 1.8) };
    const re_ = rimOf('e'), rn = rimOf('n'), rw = rimOf('w'), rs = rimOf('s');
    H.lid.f.t.style.boxShadow = `inset ${(-3 * re_ + 3 * rw).toFixed(1)}px ${(3 * rn - 3 * rs).toFixed(1)}px 0 ${K.rgba(C.accent, Math.max(re_, rn, rw, rs).toFixed(3))}, inset 0 0 0 1px rgba(255,255,255,.25)`;
    H.lid.f.b.style.background = K.metal([196, 110, 66], lbN, p.rz, { ...o, gloss: .4, bounce: .2 });
    const zLid = K.worldZ(p, ch, [p.lx, p.ly, SUB[2] + p.lift + LID[2]]);
    K.blurBox(H.lid, dof(zLid, zf) * .8, p.fg < .05);
    // engraving: each line blurs by its own depth on the tilted lid (the rack is physical)
    const zLogo = K.worldZ(p, ch, [p.lx - 90, p.ly - 146, SUB[2] + p.lift + LID[2]]);
    const zFund = K.worldZ(p, ch, [p.lx - 60, p.ly + 120, SUB[2] + p.lift + LID[2]]);
    const bLogo = dof(zLogo, zf, .03), bFund = dof(zFund, zf, .03);
    H.logo.style.opacity = (1 - Math.min(.45, bLogo * .07)).toFixed(3);
    K.softText(H.logoTxt, bLogo * .7, '14,18,22', .92);
    K.softText(H.epyc, bLogo, '14,18,22', .9);
    const gl = P(t, .16, .62);
    const catchK = Math.sin(Math.PI * gl) * p.ex;          // the engraving catches the die-light as the lid turns to the lens
    if (catchK > .02 && bLogo < .35) H.logoTxt.style.textShadow = `0 0 ${(12 * catchK).toFixed(1)}px ${rgba(C.accent, (.8 * catchK).toFixed(3))}, 0 1px 0 rgba(255,255,255,.3)`;
    else if (bLogo < .35) H.logoTxt.style.textShadow = '0 1px 0 rgba(255,255,255,.3)';
    if (A.your !== undefined) {
      engrave(H.fundSp[0], t, A.your, bFund); engrave(H.fundSp[1], t, A.nasdaq, bFund); engrave(H.fundSp[2], t, A.fund, bFund);
      // the hook's line has done its job once the package seals: it fades so the second frames keep to ≤ 6 words (T23)
      const gone = A.google !== undefined ? K.out(P(t, A.google - .44, A.google - .12)) : 0;
      if (gone > 0) H.fundSp.forEach(sp => sp.style.opacity = (+sp.style.opacity * (1 - gone)).toFixed(3));
    } else H.fundSp.forEach(s => { s.style.opacity = '1'; K.softText(s, bFund, '14,18,22', .9) });
    // the figure: lit from the open package below, lands whole when the underside turns to the lens
    const F = A.thirteen, fl = P(t, F - .04, F + .1);
    const bFig = dof(K.worldZ(p, ch, [p.lx, p.ly, SUB[2] + p.lift]), zf, .03);
    E.css(H.fig, {
      textShadow: `0 0 ${(6 + 26 * fl * (1 - .5 * P(t, F + .1, F + .7))).toFixed(1)}px ${rgba(C.accent, (.25 + .6 * fl).toFixed(3))}, 0 2px 0 rgba(90,40,18,.6)` });
    H.figLight.style.opacity = (fl * (1 - p.re) * .9).toFixed(3);
    E.css(H.tag, { opacity: (K.expo(P(t, A.tag || F + .12, (A.tag || F + .12) + .3)) * (1 - p.re)).toFixed(3) });
  };

  // =====================================================================================================
  // GOOGLE'S TPU TRAY — matte tray, the TPU package with 4 HBM stacks, an empty SP5-style host socket, silkscreen labels
  // =====================================================================================================
  K.buildTray = (stage) => {
    const T = { g: E.el(`<div style="${G}"></div>`) }, [TW, TH, TD] = K.TRAY;
    T.pcb = K.box(TW, TH, TD, { noBottom: true, topAsset: 'tpu-tray', topCss: 'border-radius:22px;overflow:hidden;background:#0d1714' });
    T.g.appendChild(T.pcb.g);
    const pt = T.pcb.f.t;
    pt.appendChild(E.el(`<div class="abs" style="inset:0;background:radial-gradient(80% 60% at 35% 25%,rgba(255,255,255,.06),rgba(0,0,0,0) 65%),repeating-linear-gradient(90deg,rgba(255,255,255,.018) 0 1px,rgba(0,0,0,0) 1px 6px)"></div>`));
    [[-320, -220], [320, -220], [-320, 220], [320, 220]].forEach(([x, y]) => pt.appendChild(E.el(`<div class="abs" style="left:${TW / 2 + x - 11}px;top:${TH / 2 + y - 11}px;width:22px;height:22px;border-radius:50%;box-shadow:inset 0 0 0 4px rgba(201,160,90,.55);background:#05070a"></div>`)));
    const SILK = `font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;color:rgba(232,238,242,.92);white-space:nowrap`;
    T.google = E.el(`<div data-asset="google-silkscreen" class="abs" style="left:${TW / 2 + K.TPU[0] - 200}px;top:${TH / 2 + 132}px;width:400px;text-align:center;${SILK};font-size:64px;letter-spacing:.1em;padding-left:.1em">GOOGLE</div>`);
    T.own = E.el(`<div data-asset="own-chip-silkscreen" class="abs" style="left:${TW / 2 + K.TPU[0] - 200}px;top:${TH / 2 + 196}px;width:400px;text-align:center;${SILK};font-size:26px;letter-spacing:.3em;padding-left:.3em"><span style="display:inline-block">OWN</span> <span style="display:inline-block">AI CHIP</span></div>`);
    T.ownSp = [...T.own.querySelectorAll('span')];
    T.host = E.el(`<div data-asset="host-cpu-silkscreen" class="abs" style="left:${TW / 2 + K.SOCK[0] - 160}px;top:${TH / 2 + 132}px;width:320px;text-align:center;${SILK};font-size:38px;letter-spacing:.16em;padding-left:.16em">HOST CPU</div>`);
    pt.append(T.google, T.own, T.host);
    // TPU package
    T.tpuG = E.el(`<div style="${G};transform:translate3d(${K.TPU[0]}px,${K.TPU[1]}px,${TD}px)"></div>`);
    T.tsub = K.box(330, 320, 10, { noBottom: true, topAsset: 'tpu-package', topCss: 'border-radius:8px;overflow:hidden;background:#141c1c' });
    T.tpuG.appendChild(T.tsub.g);
    T.tlid = K.box(176, 226, 14, { noBottom: true, topAsset: 'tpu-lid', topCss: 'border-radius:10px;overflow:hidden' });
    T.tlid.g.style.transform = 'translate3d(0,0,10px)'; T.tpuG.appendChild(T.tlid.g);
    T.tpuTxt = E.el(`<div class="abs" style="left:0;top:0;width:176px;height:226px;display:flex;align-items:center;justify-content:center;font-family:'Space Grotesk',Inter,sans-serif;font-weight:600;font-size:38px;letter-spacing:.28em;padding-left:.28em;color:rgba(28,34,40,.8)">TPU</div>`);
    T.tlid.f.t.appendChild(T.tpuTxt);
    T.tGlow = E.el(`<div class="abs" style="left:73px;top:43px;width:184px;height:234px;border-radius:14px;opacity:0;border:2px solid ${rgba(C.accent, .9)};box-shadow:0 0 16px 3px ${rgba(C.accent, .6)}"></div>`);
    T.tsub.f.t.appendChild(T.tGlow);
    T.hbm = [[-128, -62], [-128, 62], [128, -62], [128, 62]].map(([x, y], i) => {
      const bx = K.box(52, 104, 18, { noBottom: true, topAsset: 'hbm-stack', topCss: 'border-radius:4px;overflow:hidden' });
      bx.g.style.transform = `translate3d(${x}px,${y}px,10px)`; T.tpuG.appendChild(bx.g); return bx;
    });
    T.g.appendChild(T.tpuG);
    // host socket (empty until AMD seats)
    T.sockG = E.el(`<div style="${G};transform:translate3d(${K.SOCK[0]}px,${K.SOCK[1]}px,${TD}px)"></div>`);
    T.sock = K.box(272, 282, 8, { noBottom: true, topAsset: 'host-socket', topCss: 'border-radius:10px;overflow:hidden;background:#11161a' });
    T.sockG.appendChild(T.sock.g);
    T.pins = E.el(`<div data-asset="lga-pins" class="abs" style="left:18px;top:18px;width:236px;height:246px;border-radius:4px;background:radial-gradient(circle at 50% 50%,rgba(214,176,104,.9) 0 1.4px,rgba(0,0,0,0) 1.9px) 0 0/7px 7px,#191d20"></div>`);
    T.pinGlint = E.el(`<div class="abs" style="left:18px;top:18px;width:236px;height:246px;opacity:0;background:linear-gradient(115deg,rgba(255,255,255,0) 35%,rgba(255,236,200,.5) 50%,rgba(255,255,255,0) 65%);background-size:260% 100%"></div>`);
    T.sRim = E.el(`<div class="abs" style="inset:3px;border-radius:9px;opacity:0;border:2px solid ${rgba(C.accent, .95)};box-shadow:0 0 18px 4px ${rgba(C.accent, .55)},inset 0 0 24px ${rgba(C.accent, .4)}"></div>`);
    T.sock.f.t.append(T.pins, T.pinGlint, T.sRim);
    T.g.appendChild(T.sockG);
    T.wrap = K.wrap(); T.wrap.appendChild(T.g); stage.appendChild(T.wrap);
    return T;
  };

  K.renderTray = (T, t, p, zf, A) => {
    K.place(T.g, p);
    const ch = [['x', p.rx], ['z', p.rz]], n = K.normal(ch, 't');
    const zT = K.worldZ(p, ch, [0, 0, 0]), b = K.dof(zT, zf);
    K.shadeSides(T.pcb, ch, [24, 34, 32], { spec: .2, rim: 1.2 });
    K.blurBox(T.pcb, b, true);
    K.shadeSides(T.tsub, ch, [30, 36, 36], { rim: 1.2 }); K.blurBox(T.tsub, b);
    K.shadeSides(T.tlid, ch, [150, 156, 160], { spec: .8, rim: 1.4 });
    T.tlid.f.t.style.background = K.metal([164, 170, 176], n, p.rz, { gloss: .55 });
    K.blurBox(T.tlid, b, true);
    T.hbm.forEach((h, i) => {
      K.shadeSides(h, ch, [28, 32, 38], { rim: 1.3 });
      const g = P(t, A.google + .22 + i * .07, A.google + .7 + i * .07);
      h.f.t.style.background = `linear-gradient(${(150 + i * 4)}deg, rgb(12,16,20) 0%, rgb(46,58,70) ${(20 + 60 * g).toFixed(1)}%, rgb(10,13,16) 100%)`;
      K.blurBox(h, b);
    });
    K.shadeSides(T.sock, ch, [44, 50, 56], { rim: 1.2, spec: .4 }); K.blurBox(T.sock, b);
    // silkscreen reveals on the spoken words
    const silk = (el, t0, bp) => { const k = K.expo(P(t, t0, t0 + .28)); el.style.opacity = (.1 + .9 * k).toFixed(3); if (!K.softText(el, bp + (1 - k) * 6, '232,238,242', .92)) el.style.textShadow = 'none' };
    silk(T.google, A.google + .02, b);
    silk(T.ownSp[0], A.own, b); silk(T.ownSp[1], A.ai, b);
    const ownOut = 1 - .92 * K.out(P(t, A.but + .02, A.but + .3));   // said and read (held 1.26 s): it steps back for HOST CPU
    T.ownSp.forEach(sp => sp.style.opacity = (+sp.style.opacity * ownOut).toFixed(3));
    silk(T.host, A.but + .1, b);
    // the TPU powers on (makes), the empty socket lights (but), pins catch the key (still), both breathe once AMD seats
    const seat = P(t, A.amd + .02, A.amd + .14), br = .82 + .18 * Math.sin((t - A.amd) * 4.4);
    T.tGlow.style.opacity = (K.expo(P(t, A.makes, A.makes + .3)) * (seat > 0 ? lerp(.8, br, seat) : .8)).toFixed(3);
    K.blurWrap(T.wrap, b);
    const pg = P(t, A.still, A.still + .55);
    E.css(T.pinGlint, { opacity: (Math.sin(Math.PI * pg) * .9).toFixed(3), backgroundPosition: `${(100 - pg * 100).toFixed(1)}% 0` });
    const rim = K.expo(P(t, A.but, A.but + .25)) * (1 - .6 * seat) + seat * .9 * br;
    T.sRim.style.opacity = rim.toFixed(3);
    return zT;
  };

  // =====================================================================================================
  // BACKGROUND — graphite-sweep: a product stage in a cold void (cyclorama falloff, an overhead softbox out of focus,
  // a floor that catches a pool of the object's light, slow haze). Shots steer the pool with E.frame.pool = {x, y, r, k}.
  // =====================================================================================================
  E.background('graphite-sweep', {
    build(el) {
      el.style.background = `linear-gradient(180deg, rgb(8,11,15) 0%, rgb(16,24,32) 46%, rgb(10,14,19) 62%, rgb(5,7,10) 100%)`;
      el.innerHTML = '';
      el.append(
        E.el(`<div data-asset="softbox" class="abs" style="left:90px;top:-260px;width:900px;height:620px;border-radius:50%;background:radial-gradient(closest-side,rgba(206,226,238,.16),rgba(120,160,190,.06) 55%,rgba(0,0,0,0));filter:blur(18px)"></div>`),
        E.el(`<div class="abs ek-horizon" style="left:-100px;top:1080px;width:1280px;height:260px;background:radial-gradient(60% 50% at 50% 50%,rgba(150,190,215,.07),rgba(0,0,0,0) 70%)"></div>`),
        E.el(`<div class="abs ek-pool" style="left:0;top:0;width:900px;height:360px;border-radius:50%;background:radial-gradient(closest-side,${rgba(C.accent, .2)},${rgba(C.accent, .05)} 55%,${rgba(C.accent, 0)});opacity:0"></div>`),
        E.el(`<div class="abs ek-haze" style="left:-300px;top:500px;width:1700px;height:700px;background:radial-gradient(40% 40% at 30% 50%,rgba(180,210,230,.045),rgba(0,0,0,0) 70%),radial-gradient(35% 45% at 75% 40%,rgba(180,210,230,.035),rgba(0,0,0,0) 70%)"></div>`),
        E.el(`<div class="abs" style="inset:0;background:radial-gradient(120% 75% at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%)"></div>`)
      );
    },
    render(el, t) {
      const pool = E.frame.pool || { x: 478, y: 1300, r: 1, k: .3 };
      const p = el.querySelector('.ek-pool'), hz = el.querySelector('.ek-haze');
      E.css(p, { transform: `translate(${(pool.x - 450).toFixed(1)}px,${(pool.y - 180).toFixed(1)}px) scale(${pool.r.toFixed(3)},${(pool.r * .9).toFixed(3)})`, opacity: clamp(pool.k).toFixed(3) });
      hz.style.transform = `translateX(${(t * 9 % 300).toFixed(2)}px)`;   // ambient drift (linear is for ambient only)
    },
  });

  // =====================================================================================================
  // CAPTION — etch-line: a small Space Grotesk line that etches in by focus, the emphasised word in die-light cyan.
  // Hidden through section 1 (0–9.82 s: the objects' engraved words carry the muted read there).
  // =====================================================================================================
  E.capStyle('etch-line', {
    build(c, i, el) {
      const hide = c.words.length && c.words[0].at < 9.8;
      el.innerHTML = `<div style="position:absolute;left:0;right:0;top:96px;text-align:center;font-family:'Space Grotesk',Inter,sans-serif;font-weight:500;font-size:44px;letter-spacing:.02em;line-height:1.2"></div>`;
      const line = el.firstChild;
      const spans = c.words.map(w => { const s = E.el(`<span style="display:inline-block;white-space:pre">${E.esc(w.t)} </span>`); line.appendChild(s); return { s, w } });
      return (t) => {
        el.style.opacity = hide ? '0' : '1';
        if (hide) return;
        for (const { s, w } of spans) {
          const k = K.expo(P(t, w.at - .02, w.at + .2));
          s.style.opacity = k.toFixed(3); K.softText(s, (1 - k) * 8, w.k ? '76,217,255' : '232,238,242');
        }
      };
    },
  });
})();
