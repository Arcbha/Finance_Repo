// @shot {"props": ["fig"], "anchors": ["in", "amd", "your", "nasdaq", "fund", "it", "jumped", "thirteen", "percent"]}
// CrucibleHook — rows 1–2, the kinetic-type hook. Concept "THE CRUCIBLE": your Nasdaq 100 fund is a crucible on a
// foundry floor, its wall cast out of the words NASDAQ 100 FUND, and AMD is the metal standing in it. The rally is heat.
//   frame 0  MACRO: an extreme close on the white-hot inside of AMD's M; it snaps out (0.38 s) to the whole slab — AMD,
//            fresh-cast, 61 % of the frame wide, with TRUE 3D depth that grows as the snap settles; it cools to cream
//   "AMD"    a heat kick on the spoken name
//   0.55 s   the crucible forms round AMD's base: an iron lip, a molten pool; its wall is a ring of dark iron letters
//   "your"   YOUR smears in top-left in perspective, white-hot, and cools (heat is the leader: nothing travels to it)
//   "Nasdaq" the ring's letters ignite word by word — NASDAQ · 100 · FUND — iron → white → warm cream; the ring settles
//   "It just" BUILD: the furnace steps up at shrinking gaps (0.13 → 0.07 s): pool, bloom, the ring, AMD's underside heat;
//            the camera pushes on an accelerating curve, AMD trembles
//   "jumped" PEAK: JUMPED stands up out of the molten pool toward the lens, its depth extruding 0 → 18 layers in 0.12 s,
//            white-hot; AMD is thrown up to the top right, glowing amber (the repeatable ingot, state 2); the crucible
//            sinks out of frame and the camera follows down; the hall's bloom flares
//   "13"     +13.3% lands WHOLE, lower right (flat, hard-stepped extrusion), smearing in from the right; it takes the hot
//            amber, JUMPED cools to cream and leans further back; MONDAY CLOSE tag
//   release  heat breathing, a re-heat on "percent", a slow push centred on the figure's "+"
//   exit     the "+" is a door: SocketPick opens Google's cold world through it while this scene scales into it.
// The figure comes from prices.json figures via props.fig. Every frame is a pure function of t.
'use strict';
E.shot('CrucibleHook', ctx => {
  const { props: p, at, cam } = ctx, { P, lerp, css } = E, F = E.furnace, C = F.C;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.8;
  const g = F.geo(), SH = g.SH, FIG = g.FIG, CT = g.CT;
  const tA = at.amd, tY = at.your, tNQ = at.nasdaq, tF = at.fund, tIt = at.it, tPc = at.percent;
  const figTxt = E.fig({ pct: p.fig.value }), FG = F.figGeo(figTxt); F.plus = FG.plus;
  const bump = (t, a, d) => (t < a || t > a + d) ? 0 : Math.sin(Math.PI * (t - a) / d);

  // ---- geometry (world px; perspective 1500 at the safe-zone centre 478,860)
  const PX = 478, PY = 1000, R = 430, TILT = -24;                       // crucible centre (pool plane), radius, camera tilt
  const AS = 1.69;                                                      // AMD: HERO 260 × 1.69 = 440 px → 655 px wide (61 %)
  const AMD0 = { x: PX, y: PY + 18, z: 0, rx: TILT, ry: -3, s: AS };   // standing in the pool (sunk 18 px)
  const AMD1 = { x: 650, y: 681, z: 0, rx: -4, ry: 28, s: .55 };        // thrown top right (screen y ≈ 360 after the pan)
  const YOUR = { x: 300, y: 506, z: 0, rx: -8, ry: 22, s: 1.55 };
  const JMP = { x: PX, y: PY + 6, z: 0 };
  const RING = 'NASDAQ 100 FUND', RSC = .9, RFS = F.HEAD, TRK = .05;
  const MACRO = 3.3, FX = 478, FY = 700, PAN = -260;
  const rings = []; { let s = 0; const ef = RFS * RSC, tot = F.adv(RING) * ef + (RING.length - 1) * TRK * ef;
    [...RING].forEach((ch, i) => { const w = (F.ADV[ch] ?? .48) * ef; rings.push({ ch, w, th: (s + w / 2 - tot / 2) / R, wd: RING.slice(0, i + 1).split(' ').length - 1, j: i }); s += w + TRK * ef }); }
  const IGN = [tNQ, tNQ + .24, tF];                                     // NASDAQ · 100 (said inside "Nasdaq") · FUND
  const RASSET = ['nasdaq-type', 'hundred-type', 'fund-type'];

  let root, world, grp, grp2, pool, lip, amd, your, jmp, ov, figR, figL = [], figFace, figGh = [], tag;
  return {
    win: [T, N + .36],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],                   // the stage holds; the hook's own 3D camera moves
    fast: [[T, T + .3], [SH, SH + .14], [N, N + .36]],
    events: [T, .1, .27, tA, .42, .55, .68, .82, tY, tY + .17, tNQ, tNQ + .24, tF, tF + .19, 2.12, ...CT, SH + .12, SH + .33, SH + .62, FIG, FIG + .24, 3.92, tPc, 4.42],
    build() {
      document.fonts.load(`400 ${F.HERO}px Anton`);
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0"></div>`);
      world = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0"></div>`);
      root.appendChild(world);
      // the crucible: pool + lip lie flat in the floor plane; the wall is a ring of letters
      grp = E.el(`<div class="abs" style="left:0;top:0;width:0;height:0;transform-style:preserve-3d;transform-origin:0 0"></div>`);
      pool = E.el(`<div data-asset="molten-pool" style="position:absolute;left:${-R + 10}px;top:${-R + 10}px;width:${2 * R - 20}px;height:${2 * R - 20}px;border-radius:50%;transform:rotateX(90deg)"></div>`);
      lip = E.el(`<div data-asset="crucible-lip" style="position:absolute;left:${-R - 26}px;top:${-R - 26}px;width:${2 * R + 52}px;height:${2 * R + 52}px;border-radius:50%;transform:rotateX(90deg) translateZ(1px)"></div>`);
      grp.append(pool, lip);
      grp2 = E.el(`<div class="abs" style="left:0;top:0;width:0;height:0;transform-style:preserve-3d;transform-origin:0 0"></div>`);
      rings.forEach(r => {
        if (r.ch === ' ') return;
        r.el = E.el(`<div ${r.j === 0 || RING[r.j - 1] === ' ' ? `data-asset="${RASSET[r.wd]}"` : ''} style="position:absolute;left:0;top:0;width:${(r.w / RSC + 2).toFixed(1)}px;text-align:center;font-family:Anton,Inter,sans-serif;font-size:${RFS}px;line-height:${RFS}px;white-space:pre;color:transparent;-webkit-background-clip:text;background-clip:text;backface-visibility:hidden;transform-origin:0 0;opacity:0;transform:rotateY(${(r.th * 180 / Math.PI).toFixed(3)}deg) translateZ(${R}px) scale(${RSC}) translate(${(-(r.w / RSC + 2) / 2).toFixed(1)}px,${(-F.BL * RFS).toFixed(1)}px)">${E.esc(r.ch)}</div>`);
        grp2.appendChild(r.el);
      });
      amd = F.word3d('AMD', { fs: F.HERO, n: 14, step: 5, asset: 'amd-ingot' });
      your = F.word3d('YOUR', { fs: F.HEAD, n: 8, step: 4, asset: 'your-type', ghosts: 4 });
      jmp = F.word3d('JUMPED', { fs: F.HERO, n: 18, step: 5, asset: 'jumped-type', side: F.sideHot });
      // one isolated stage per object; DOM order = depth order: pool, AMD, JUMPED, the ring's front wall, YOUR
      [grp, amd.root, jmp.root, grp2, your.root].forEach(o => { const st = F.stage(); st.appendChild(o); world.appendChild(st) });
      // flat overlay: the figure (hard-stepped extrusion) + tag, in screen px
      ov = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0"></div>`);
      const Wf = Math.ceil(F.adv(figTxt) * F.HERO + 30);
      const fb = `position:absolute;left:0;top:0;width:${Wf}px;font-family:Anton,Inter,sans-serif;font-size:${F.HERO}px;line-height:${F.HERO}px;white-space:pre;`;
      figR = E.el(`<div data-asset="gain-figure" style="position:absolute;left:0;top:0;width:${Wf}px;height:${F.HERO}px;transform-origin:0 0;opacity:0"></div>`);
      for (let k = 10; k >= 1; k--) { const L = E.el(`<div style="${fb}color:${F.mix(F.sideHot[0], F.sideHot[1], k / 10)}">${E.esc(figTxt)}</div>`); L._k = k; figR.appendChild(L); figL.push(L) }
      for (let j = 0; j < 4; j++) { const G = E.el(`<div style="${fb}color:transparent;-webkit-background-clip:text;background-clip:text;opacity:0">${E.esc(figTxt)}</div>`); figR.appendChild(G); figGh.push(G) }
      figFace = E.el(`<div style="${fb}color:transparent;-webkit-background-clip:text;background-clip:text">${E.esc(figTxt)}</div>`); figR.appendChild(figFace);
      tag = E.el(`<div data-asset="monday-tag" style="position:absolute;left:0;top:0;padding:11px 20px 11px 26px;border-radius:6px;font-family:Inter,sans-serif;font-size:${F.TAG}px;line-height:32px;font-weight:600;letter-spacing:.16em;color:#F3E9DA;white-space:pre;background:linear-gradient(180deg,#2A1A0E,#140C07);box-shadow:inset 4px 0 0 #FFB020,0 8px 24px rgba(0,0,0,.45);opacity:0">MONDAY CLOSE</div>`);
      ov.append(figR, tag);
      root.appendChild(ov);
      cam.appendChild(root);
    },
    render(t) {
      const heat = F.heat(t), hb = Math.max(0, Math.min(1, (heat - .39) / .5));
      const pk = t >= SH ? 1 : 0, u = t - SH;
      // ---- camera: macro snap-out → slow push → accelerating pressure push → peak shake → pan down with the crucible
      const ms = Math.exp(Math.log(MACRO) * (1 - C.expo(P(t, T, T + .38))));
      let pz = 30 * C.ease(P(t, .4, tIt)) + 70 * C.accel(P(t, tIt, SH)) + 30 * C.glide(P(t, SH, N));
      let sx = 0, sy = PAN * C.heavy(P(t, SH + .18, SH + .62));
      if (t >= tIt && t < SH) { const a = 3.4 * Math.pow(P(t, tIt, SH), 2); sx += a * Math.sin(t * 211); sy += a * Math.sin(t * 173 + 1) }
      if (pk && u < .45) { const d = Math.exp(-u / .09); sx += 18 * Math.sin(u * 90) * d; sy += 24 * Math.sin(u * 71 + .6) * d }
      const kz = F.pushK(pz);
      world.style.transform = `translate(${F.VX}px,${F.VY}px) scale(${kz.toFixed(4)}) translate(${-F.VX}px,${-F.VY}px) translate(${sx.toFixed(2)}px,${sy.toFixed(2)}px) translate(${FX}px,${FY}px) scale(${ms.toFixed(4)}) translate(${-FX}px,${-FY}px)`;
      // ---- exit: the whole hook scales into the figure's "+" while SocketPick opens through it
      const pl = FG.plus, S = Math.min(F.doorS(t), 7), xo = C.fade(P(t, N + .1, N + .3));
      root.style.transform = t >= N ? `translate(${pl.x}px,${pl.y}px) scale(${S.toFixed(4)}) translate(${-pl.x}px,${-pl.y}px)` : 'none';
      root.style.opacity = (1 - xo).toFixed(3);

      // ---- the crucible
      const spin = -7 + 1.4 * t + 6 * C.expo(P(t, tF + .05, tF + .55));
      const sink = 980 * C.exitE(P(t, SH + .1, SH + .62));
      grp.style.transform = grp2.style.transform = `translate3d(${PX}px,${(PY + sink).toFixed(1)}px,0) rotateX(${TILT}deg) rotateY(${spin.toFixed(3)}deg)`;
      const lk = C.quint(P(t, .55, .85)), pkk = C.expo(P(t, .64, .92));
      css(lip, { opacity: lk.toFixed(3), transform: `rotateX(90deg) translateZ(1px) scale(${lerp(.7, 1, lk).toFixed(4)})`,
        background: `radial-gradient(circle,rgba(0,0,0,0) 0 ${(R - 4) / (R + 26) * 100 - 0.5}%,rgba(255,${Math.round(150 + 60 * hb)},40,${(.55 + .4 * hb).toFixed(3)}) ${((R - 2) / (R + 26) * 100).toFixed(2)}%,#3A2615 ${((R + 4) / (R + 26) * 100).toFixed(2)}%,#1F130A 96%,rgba(10,6,3,0) 100%)` });
      const sw = 8 * Math.sin(t * 3.1), sw2 = 7 * Math.cos(t * 2.3);
      const gone = 1 - C.fade(P(t, SH - .03, SH + .02));
      css(pool, { opacity: (pkk * gone).toFixed(3), transform: `rotateX(90deg) scale(${lerp(.35, 1, pkk).toFixed(4)})`,
        background: `radial-gradient(circle at ${50 + sw}% ${50 + sw2}%,rgba(255,236,190,${(.25 + .7 * hb).toFixed(3)}) 0%,rgba(255,198,74,${(.32 + .55 * hb).toFixed(3)}) ${(12 + 22 * hb).toFixed(1)}%,rgba(160,116,34,${(.55 + .3 * hb).toFixed(3)}) ${(40 + 25 * hb).toFixed(1)}%,rgba(40,26,10,.96) 82%,rgba(20,13,6,.98) 100%)` });
      lip.style.opacity = (lk * gone).toFixed(3);
      rings.forEach(r => {
        if (!r.el) return;
        const ti = IGN[r.wd] + .014 * (r.j % 6), k = C.expo(P(t, ti, ti + .07)), cool = C.ease(P(t, ti + .07, ti + .62));
        const ironOp = C.fade(P(t, .62 + .01 * r.j, .9 + .01 * r.j));
        r.el.style.backgroundImage = k < 1 ? F.grad(F.pal.iron, F.pal.white, k)
          : hb > 0 ? F.grad(F.pal.cream, F.pal.hot, Math.max(hb, 1 - cool)) : F.grad(F.pal.white, F.pal.cream, cool);
        r.el.style.opacity = (ironOp * (1 - C.fade(P(t, SH + .08, SH + .42)))).toFixed(3);
        r.el.style.filter = k > 0 ? F.glowHot(Math.max(k * (1 - .75 * cool), .5 * hb)) : 'none';
      });

      // ---- AMD: fresh-cast (white-hot, cooling), extrusion grows as the snap lands; heat kick on the name; peak throw
      const ak = C.expo(P(t, SH, SH + .32)), hop = -150 * Math.sin(Math.PI * Math.min(1, ak)) * (pk ? 1 : 0);
      const tr = t >= tIt && t < SH ? 3.5 * Math.pow(P(t, tIt, SH), 2) : 0;
      const kick = .035 * bump(t, tA - .02, .24);
      const ap = {
        x: lerp(AMD0.x, AMD1.x, ak) + tr * Math.sin(t * 197), y: lerp(AMD0.y, AMD1.y, ak) + hop + tr * Math.sin(t * 163 + 2), z: 0,
        rx: lerp(AMD0.rx, AMD1.rx, ak), ry: lerp(AMD0.ry + 2.5 * Math.sin(t * .9), AMD1.ry, ak), rz: lerp(0, -4, ak) * (1 - C.soft(P(t, SH + .3, SH + .8))), s: lerp(AMD0.s, AMD1.s, ak) * (1 + kick),
      };
      amd.pose(ap);
      amd.depth(C.quint(P(t, .16, .56)), 1, pk ? F.sideHot : F.sideCream);
      const cool0 = C.ease(P(t, .3, .85));
      const amdBg = pk ? F.grad(F.pal.white, F.pal.hot, C.ease(P(t, SH, SH + .4))) : (t < .85 ? F.grad(F.pal.white, F.pal.cream, cool0) : F.grad(F.pal.cream, F.pal.hot, .55 * hb));
      amd.paint(amdBg, F.glowHot(pk ? .9 - .25 * C.ease(P(t, SH, SH + 1.2)) : Math.max(1 - cool0, .6 * hb, 4 * kick)));

      // ---- YOUR: smears in from the left in perspective, white-hot, cools; leaves on the peak
      const Y0 = tY - .03, yk = C.quint(P(t, Y0, Y0 + .16)), yx = q => -320 * (1 - C.quint(P(q, Y0, Y0 + .16)));
      const yo = C.exitE(P(t, SH, SH + .12)), ycool = C.ease(P(t, Y0 + .08, Y0 + .6));
      your.pose({ ...YOUR, x: YOUR.x + yx(t) - 640 * yo });
      const yop = t < Y0 ? 0 : C.fade(P(t, Y0, Y0 + .06)) * (1 - yo);
      your.depth(lerp(.15, 1, C.expo(P(t, Y0 + .04, Y0 + .26))), yop);
      const ybg = F.grad(F.pal.white, F.pal.cream, ycool);
      your.paint(ybg, F.glowHot(.9 * (1 - ycool) + .25 * hb), yop);
      your.ghost([1, 2, 3, 4].map(j => [yx(t - j * .022) - yx(t), 0, t < Y0 + .2 ? yop * .34 / j : 0]), ybg);

      // ---- JUMPED: stands up out of the pool toward the lens, depth extruding; cools when the figure takes the heat
      if (pk) {
        const sk = C.expo(P(t, SH, SH + .16)), rk = C.quint(P(t, SH, SH + .5)), react = C.soft(P(t, FIG + .2, FIG + .7));
        jmp.pose({ ...JMP, rx: lerp(66, 4, sk), ry: lerp(0, 26, rk) + 6 * react, s: 1 + .012 * Math.sin(t * 2.4) });
        jmp.depth(C.expo(P(t, SH, SH + .12)), 1, t >= FIG ? F.sideCream : F.sideHot);
        const jc = C.ease(P(t, FIG, FIG + .32));
        jmp.paint(t < FIG ? F.grad(F.pal.white, F.pal.hot, C.ease(P(t, SH + .05, SH + .5))) : F.grad(F.pal.hot, F.pal.cream, jc),
          F.glowHot(t < FIG ? 1 - .3 * C.ease(P(t, SH, SH + .6)) : .7 * (1 - jc)));
      } else { jmp.depth(0, 0); jmp.paint('none', 'none', 0) }

      // ---- the figure: whole, flat, smears in from the right; takes the hot amber; re-heats on "percent"
      const fx = q => 360 * (1 - C.quint(P(q, FIG, FIG + .15))), fop = t < FIG ? 0 : C.fade(P(t, FIG, FIG + .05));
      const fdk = C.expo(P(t, FIG, FIG + .2)), fcool = C.ease(P(t, FIG + .05, FIG + .55));
      css(figR, { opacity: fop.toFixed(3), transform: `translate(${(FG.x0 + fx(t)).toFixed(1)}px,${(FG.FY - F.CAPMID * FG.fs).toFixed(1)}px) scale(${FG.FSC})` });
      figL.forEach(L => { L.style.transform = `translate(${(L._k * 2.3 * fdk).toFixed(2)}px,${(L._k * 2.9 * fdk).toFixed(2)}px)` });
      const fbg = F.grad(F.pal.white, F.pal.hot, fcool), reh = bump(t, tPc, .5);
      figFace.style.backgroundImage = fbg; figFace.style.filter = F.glowHot(.75 + .25 * (1 - fcool) + .35 * reh);
      figGh.forEach((G, j) => { const o = 0; G.style.opacity = o.toFixed(3); G.style.backgroundImage = fbg; G.style.transform = `translateX(${((fx(t - (j + 1) * .02) - fx(t)) / FG.FSC).toFixed(1)}px)` });
      const tk = C.land(P(t, FIG + .24, FIG + .46));
      css(tag, { opacity: C.fade(P(t, FIG + .24, FIG + .34)).toFixed(3), transform: `translate(${(FG.FR - 290 + 40 * (1 - tk)).toFixed(1)}px,${(FG.FY + .5 * FG.fs + 30).toFixed(1)}px)` });
      // hold stays alive: slow push centred on the "+"
      const push = 1 + .025 * C.ease(P(t, FIG + .2, N));
      ov.style.transform = `translate(${pl.x}px,${pl.y}px) scale(${push.toFixed(4)}) translate(${-pl.x}px,${-pl.y}px)`;
    },
  };
});
