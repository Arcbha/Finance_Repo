// @shot {"props": [], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd"]}
// SocketPick — rows 3–4, the second frames: Google's cold side of the foundry, opened through the hook's "+".
//   door     the figure's "+" scales open (ln-space, 0.36 s) with a powder-blue edge; inside is Google's cold world
//   "Google" GOOGLE stands up from the floor (perspective, true 3D depth, powder-blue), smearing as it rises to face us
//   "makes"  Google's own chip stands up beside it: a TPU slab with a live die; GOOGLE re-frames up and back
//   "own"    OWN · AI · CHIPS stack beside the chip, each smearing in from the right at uneven gaps
//   "but"    the claim's letters drop out at uneven offsets and BUT lands in the gap (hot rim: the heat is coming back)
//   "still"  BUT leaves; an empty CPU socket stands up facing Google's chip (the TPU + CPU idea)
//   "picked" PICKED arrives over the socket
//   "AMD"    the AMD ingot from the hook (repeatable asset, state 3) is pressed into the socket; the socket heats amber
//            and the heat reaches the facing edge of Google's chip; tag GOOGLE CLOUD TPU 8tx
//   hold     the die keeps working, the socket breathes heat, a slow push.
'use strict';
E.shot('SocketPick', ctx => {
  const { at, cam } = ctx, { P, lerp, css } = E, F = E.furnace, C = F.C;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const tG = at.google, tMK = at.makes, tOWN = at.own, tAI = at.ai, tCH = at.chips, tBUT = at.but, tST = at.still, tPK = at.picked, tAM = at.amd;
  const H = F.H, bump = (t, a, d) => (t < a || t > a + d) ? 0 : Math.sin(Math.PI * (t - a) / d);
  const plus = () => F.plus || F.figGeo('+13.3%').plus;

  // ---- geometry
  const GOO0 = { x: 478, y: 700, s: 1.03 }, GOO1 = { x: 478, y: 520, s: .72 };
  const CHIP = { x: 290, y: 1110, ry: 26 }, SOCK = { x: 690, y: 1110, ry: -26 }, SQ = 300;
  const STACK = [['OWN', tOWN, 916], ['AI', tAI, 1028], ['CHIPS', tCH, 1140]], SX = 700, SRY = -22;
  const DROP = [0, .05, .02, .09, .04, .12, .07, .15, .03, .11];
  const BUTP = { x: 690, y: 1081, s: .95 }, PKP = { x: 690, y: 772, s: 1.25 };

  let rim, root, ground, world, goo, chip, chipFace, cells = [], sock, sockCav, amd, stack = [], but, pk, tag;
  const slab = (asset, n, sideA, sideB, faceCss) => {
    const r = E.el(`<div class="abs" data-asset="${asset}" style="left:0;top:0;width:${SQ}px;height:${SQ}px;transform-style:preserve-3d;transform-origin:${SQ / 2}px ${SQ}px"></div>`);
    for (let k = n; k >= 1; k--) r.appendChild(E.el(`<div style="position:absolute;left:0;top:0;width:${SQ}px;height:${SQ}px;border-radius:22px;background:${F.mix(sideA, sideB, k / n)};transform:translateZ(${-k * 4}px)"></div>`));
    const f = E.el(`<div style="position:absolute;left:0;top:0;width:${SQ}px;height:${SQ}px;border-radius:22px;transform:translateZ(.6px);transform-style:preserve-3d;${faceCss}"></div>`);
    r.appendChild(f); return [r, f];
  };
  const pins = (col) => `<div style="position:absolute;left:44px;right:44px;top:-13px;height:12px;background:repeating-linear-gradient(90deg,${col} 0 7px,rgba(0,0,0,0) 7px 19px)"></div>
    <div style="position:absolute;left:44px;right:44px;bottom:-13px;height:12px;background:repeating-linear-gradient(90deg,${col} 0 7px,rgba(0,0,0,0) 7px 19px)"></div>
    <div style="position:absolute;top:44px;bottom:44px;left:-13px;width:12px;background:repeating-linear-gradient(180deg,${col} 0 7px,rgba(0,0,0,0) 7px 19px)"></div>
    <div style="position:absolute;top:44px;bottom:44px;right:-13px;width:12px;background:repeating-linear-gradient(180deg,${col} 0 7px,rgba(0,0,0,0) 7px 19px)"></div>`;
  const standPose = (r, b, rx, s = 1) => { r.style.transform = `translate3d(${(b.x - SQ / 2).toFixed(1)}px,${(b.y - SQ).toFixed(1)}px,0) rotateY(${b.ry}deg) rotateX(${rx.toFixed(3)}deg) scale3d(${s},${s},${s})` };
  const letters = (txt, asset) => { let s = 0; const tot = F.adv(txt) * F.HEAD;
    return [...txt].map((ch, i) => { const w = F.ADV[ch] * F.HEAD, o = F.word3d(ch, { fs: F.HEAD, n: 7, step: 3, asset: i === 0 ? asset : null, ghosts: 3, side: F.sideCold }); o.off = s + w / 2 - tot / 2; s += w; return o }) };

  return {
    win: [T, N + .45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],
    fast: [[tG, tG + .14], [tAM, tAM + .1]],
    events: [T, T + .18, T + .36, tG, tG + .3, tMK, tMK + .3, tOWN, tAI, tCH, 7.18, tBUT - .03, tBUT, tBUT + .2, tST - .02, tST + .28, tPK, tAM, tAM + .22, 9.5],
    build() {
      rim = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:#BFE3FF;display:none"></div>`);
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      ground = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(ellipse 80% 45% at 8% 6%,rgba(191,227,255,.16),rgba(191,227,255,0) 70%),radial-gradient(ellipse 70% 22% at 50% 104%,rgba(255,150,20,.18),rgba(255,150,20,0) 100%),linear-gradient(180deg,#0B0706 0%,#050304 52%,#1A0F08 100%)"></div>`);
      world = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0"></div>`);
      root.append(ground, world);
      goo = F.word3d('GOOGLE', { fs: F.HERO, n: 14, step: 5, asset: 'google-type', ghosts: 4, side: F.sideCold });
      // Google's chip: a TPU slab with a live die
      [chip, chipFace] = slab('tpu-chip', 8, '#22384E', '#05080C', 'background:linear-gradient(160deg,#16263A,#0A121B);box-shadow:inset 0 1px 0 rgba(191,227,255,.35),inset 0 0 0 1px rgba(191,227,255,.18)');
      chipFace.insertAdjacentHTML('beforeend', `${pins('rgba(191,227,255,.75)')}<div class="die" style="position:absolute;left:66px;top:66px;width:168px;height:168px;border-radius:6px;border:2px solid rgba(191,227,255,.6);background:linear-gradient(135deg,#1C3550,#0E1A28)"></div>`);
      const die = chipFace.querySelector('.die');
      for (let i = 0; i < 36; i++) { const c = E.el(`<div style="position:absolute;left:${8 + (i % 6) * 26}px;top:${8 + Math.floor(i / 6) * 26}px;width:22px;height:22px;border-radius:3px;background:#BFE3FF;opacity:.1"></div>`); die.appendChild(c); cells.push(c) }
      // the empty CPU socket (iron, a cavity that takes heat)
      [sock] = slab('cpu-socket', 8, '#4A2C14', '#0B0706', 'background:linear-gradient(160deg,#2A1A0E,#120A06);box-shadow:inset 0 1px 0 rgba(243,233,218,.25),inset 0 0 0 1px rgba(243,233,218,.12)');
      const sf = sock.lastChild;
      sf.insertAdjacentHTML('beforeend', `${pins('rgba(205,160,110,.7)')}<div class="cav" style="position:absolute;left:42px;top:42px;width:216px;height:216px;border-radius:10px;border:3px solid #3A2615"></div>`);
      sockCav = sf.querySelector('.cav');
      amd = F.word3d('AMD', { fs: F.HERO, n: 12, step: 4, asset: 'amd-ingot', side: F.sideHot });
      sf.appendChild(amd.root);
      STACK.forEach(([w, t0, y]) => stack.push({ w, t0, y, ls: letters(w, w.toLowerCase() + '-type') }));
      but = F.word3d('BUT', { fs: F.HERO, n: 12, step: 4, asset: 'but-type', ghosts: 3, side: F.sideHot });
      pk = F.word3d('PICKED', { fs: F.HEAD, n: 8, step: 3, asset: 'picked-type', ghosts: 4 });
      // one isolated 3D stage per object (the stack shares one: its letters are parallel planes)
      const stk = F.stage(); stack.forEach(s => s.ls.forEach(l => stk.appendChild(l.root)));
      [goo.root, chip, sock, but.root, pk.root].forEach(o => { const st = F.stage(); st.appendChild(o); world.appendChild(st) });
      world.insertBefore(stk, world.children[3]);
      tag = E.el(`<div data-asset="tpu-tag" style="position:absolute;left:0;top:0;padding:11px 18px 11px 24px;border-radius:6px;font-family:Inter,sans-serif;font-size:${F.TAG}px;line-height:32px;font-weight:600;letter-spacing:.1em;color:#F3E9DA;white-space:pre;background:linear-gradient(180deg,#14212E,#0A121B);box-shadow:inset 4px 0 0 #BFE3FF,0 8px 24px rgba(0,0,0,.45);opacity:0">GOOGLE CLOUD TPU 8tx</div>`);
      root.appendChild(tag);
      cam.append(rim, root);
    },
    render(t) {
      const heat = F.heat(t);
      // ---- the door through the "+"
      const pl = plus(), S = F.doorS(t), dn = t < T + .36;
      if (dn) { rim.style.display = 'block'; rim.style.clipPath = F.plusPoly(pl, S, 7); root.style.clipPath = F.plusPoly(pl, S) }
      else { rim.style.display = 'none'; root.style.clipPath = 'none' }
      ground.style.opacity = (1 - C.fade(P(t, T + .32, T + .5))).toFixed(3);
      // ---- camera: a slow push through the section, a small re-frame on "but"
      const pz = 40 * C.ease(P(t, tG, N)), rx0 = -22 * C.heavy(P(t, tBUT - .05, tBUT + .45));
      const kz = F.pushK(pz);
      world.style.transform = `translate(${F.VX}px,${F.VY}px) scale(${kz.toFixed(4)}) translate(${-F.VX}px,${-F.VY}px) translate(${rx0.toFixed(2)}px,0)`;

      // ---- GOOGLE: stands up toward us with a smear, then re-frames up and back on "makes"
      const gk = C.expo(P(t, tG, tG + .3)), mk = C.heavy(P(t, tMK, tMK + .45)), dim = 1 - .45 * C.fade(P(t, tBUT - .05, tBUT + .2));
      const grx = q => lerp(-70, 7, C.expo(P(q, tG, tG + .3)));
      goo.pose({ x: lerp(GOO0.x, GOO1.x, mk), y: lerp(GOO0.y, GOO1.y, mk), z: 0, rx: grx(t), ry: 4 * Math.sin(t * .6), s: lerp(GOO0.s, GOO1.s, mk) });
      goo.depth(lerp(.2, 1, gk), dim, F.sideCold);
      const gbg = F.grad(F.pal.white, F.pal.cold, C.ease(P(t, tG, tG + .5)));
      goo.paint(gbg, F.glowCold(.8), dim);
      goo.ghost([1, 2, 3, 4].map(j => [0, (grx(t - j * .02) - grx(t)) * -1.6, t > tG && t < tG + .22 ? .3 / j : 0]), gbg);

      // ---- Google's chip stands up beside it; its die keeps working
      const ck = C.expo(P(t, tMK, tMK + .3));
      standPose(chip, CHIP, lerp(86, 0, ck), lerp(.8, 1, C.soft(P(t, tMK, tMK + .4))));
      chip.style.opacity = '';
      [...chip.children].forEach(c => { c.style.opacity = t < tMK ? 0 : C.fade(P(t, tMK, tMK + .08)).toFixed(3) });
      const tick = Math.floor(t * 7.3);
      cells.forEach((c, i) => { c.style.opacity = (t < tMK ? 0 : .12 + .7 * (H(i * 3.7 + tick * 1.31) > .62 ? 1 : 0) * C.fade(P(t, tMK + .1, tMK + .4))).toFixed(3) });
      const warm = C.ease(P(t, tAM, tAM + .5));
      chipFace.style.boxShadow = `inset 0 1px 0 rgba(191,227,255,.35),inset 0 0 0 1px rgba(191,227,255,.18),inset ${(-26 * warm).toFixed(1)}px 0 ${(40 * warm).toFixed(1)}px rgba(255,176,32,${(.5 * warm).toFixed(3)})`;

      // ---- OWN · AI · CHIPS: per-letter, smear in from the right; drop out at uneven offsets on "but"
      let li = 0;
      stack.forEach(s => {
        const xi = q => 280 * (1 - C.quint(P(q, s.t0 - .02, s.t0 + .14)));
        const op = t < s.t0 - .02 ? 0 : C.fade(P(t, s.t0 - .02, s.t0 + .04));
        const cr = Math.cos(SRY * Math.PI / 180), sr = Math.sin(SRY * Math.PI / 180);
        s.ls.forEach(l => {
          const d0 = tBUT - .04 + DROP[li % DROP.length], dk = C.exitE(P(t, d0, d0 + .18)), side = (li % 2 ? 1 : -1); li++;
          const x = SX + l.off * cr + xi(t), z = -l.off * sr;
          l.pose({ x, y: s.y + 300 * dk, z, ry: SRY, rz: side * 24 * dk, s: 1 });
          const o = op * (1 - C.fade(P(t, d0 + .04, d0 + .18)));
          l.depth(C.expo(P(t, s.t0, s.t0 + .2)), o, F.sideCold);
          const bg = F.grad(F.pal.white, F.pal.cream, C.ease(P(t, s.t0, s.t0 + .4)));
          l.paint(bg, 'drop-shadow(0 4px 14px rgba(0,0,0,.5))', o);
          l.ghost([1, 2, 3].map(j => [xi(t - j * .02) - xi(t), 0, t < s.t0 + .14 ? o * .3 / j : 0]), bg);
        });
      });

      // ---- BUT lands in the gap, hot-rimmed; leaves on "still"
      const bk = C.expo(P(t, tBUT, tBUT + .2)), bo = C.exitE(P(t, tST - .04, tST + .1));
      const bop = t < tBUT ? 0 : C.fade(P(t, tBUT, tBUT + .06)) * (1 - bo);
      but.pose({ x: BUTP.x + 520 * bo, y: BUTP.y, z: 0, ry: SRY, s: BUTP.s * lerp(1.25, 1, bk) });
      but.depth(bk, bop, F.sideHot);
      const bbg = F.grad(F.pal.white, F.pal.cream, C.ease(P(t, tBUT + .04, tBUT + .5)));
      but.paint(bbg, F.glowHot(.55), bop);
      but.ghost([1, 2, 3].map(j => [-520 * (C.exitE(P(t - j * .02, tST - .04, tST + .1)) - bo), 0, bo > 0 && bo < 1 ? bop * .3 / j : 0]), bbg);

      // ---- the socket stands up facing Google's chip; PICKED over it; AMD pressed in
      const sk = C.expo(P(t, tST, tST + .28));
      standPose(sock, SOCK, lerp(86, 0, sk), 1);
      [...sock.children].forEach(c => { c.style.opacity = t < tST ? 0 : C.fade(P(t, tST, tST + .08)).toFixed(3) });
      const seat = C.expo(P(t, tAM - .02, tAM + .2)), ag = t < tAM - .02 ? 0 : 1, flare = Math.exp(-Math.max(0, t - tAM - .2) / .3) * (t > tAM ? 1 : 0);
      const h2 = Math.max(0, Math.min(1, heat));
      sockCav.style.background = `radial-gradient(circle,rgba(255,200,90,${(.08 + .6 * ag * seat * (.6 + .4 * flare)).toFixed(3)}) 0%,rgba(255,140,10,${(.05 + .35 * ag * seat).toFixed(3)}) 55%,rgba(20,12,7,.9) 100%)`;
      sockCav.style.boxShadow = ag ? `0 0 ${(30 + 30 * flare).toFixed(1)}px rgba(255,150,20,${(.35 * seat + .3 * flare).toFixed(3)})` : 'none';
      const az = lerp(420, 10, seat), as = .52 * lerp(1.3, 1, seat) * (1 - .03 * bump(t, tAM + .2, .12));
      amd.root.style.transform = `translate3d(${(SQ / 2 - amd.W / 2).toFixed(1)}px,${(SQ / 2 - F.CAPMID * F.HERO).toFixed(1)}px,${az.toFixed(1)}px) scale3d(${as.toFixed(4)},${as.toFixed(4)},${as.toFixed(4)})`;
      amd.root.style.transformOrigin = `${amd.W / 2}px ${F.CAPMID * F.HERO}px`;
      amd.depth(ag ? C.expo(P(t, tAM, tAM + .2)) : 0, ag, F.sideHot);
      amd.paint(F.grad(F.pal.white, F.pal.hot, C.ease(P(t, tAM + .05, tAM + .5))), F.glowHot(.6 + .4 * flare), ag * C.fade(P(t, tAM - .02, tAM + .04)));

      const pkx = q => 300 * (1 - C.quint(P(q, tPK - .02, tPK + .15))), pop = t < tPK - .02 ? 0 : C.fade(P(t, tPK - .02, tPK + .05));
      pk.pose({ x: PKP.x + pkx(t), y: PKP.y, z: 0, ry: SOCK.ry, s: PKP.s });
      pk.depth(C.expo(P(t, tPK, tPK + .2)), pop, F.sideCream);
      const pbg = F.grad(F.pal.white, F.pal.cream, C.ease(P(t, tPK, tPK + .45)));
      pk.paint(pbg, 'drop-shadow(0 4px 16px rgba(0,0,0,.55))', pop);
      pk.ghost([1, 2, 3, 4].map(j => [pkx(t - j * .02) - pkx(t), 0, t < tPK + .15 ? pop * .3 / j : 0]), pbg);

      const tk = C.land(P(t, tAM + .22, tAM + .44));
      css(tag, { opacity: C.fade(P(t, tAM + .22, tAM + .32)).toFixed(3), transform: `translate(${(CHIP.x - 200 - 40 * (1 - tk)).toFixed(1)}px,${(CHIP.y + 46).toFixed(1)}px)` });
    },
  };
});
