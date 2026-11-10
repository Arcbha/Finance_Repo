// furnace.js — the world for amd-google-epyc-rally-a: "THE CRUCIBLE".
//   A raven-black furnace hall (colour.json "Sodium furnace"): one amber heat-bloom rising from the bottom edge, heat
//   columns wavering in it, slow smoke; cold powder-blue only for Google's side of the room.
//   E.furnace.geo()      → the section's word clock (read off the timeline)
//   E.furnace.heat(t)    → 0..1 how hot the hall is (the hook heats it, Google's world cools it, AMD re-heats it)
//   E.furnace.cold(t)    → 0..1 Google's cold rim
//   E.furnace.word3d()   → Anton set as cast metal with TRUE 3D depth (z-stacked layers inside a preserve-3d root)
//   E.furnace.plus       → the screen geometry of the figure's "+" (the hook's exit door into the second frames)
//   E.background('furnace-hall') · E.capStyle('caption-ingot')
'use strict';
(() => {
  const { P, lerp, css } = E, B = E.bez;
  // curves (studio/TRANSITIONS.md): expo/quint ease-out families, a curve per property
  const C = {
    expo: B(.16, 1, .3, 1), quint: B(.22, 1, .36, 1), land: B(.08, .55, .2, 1), heavy: B(.65, 0, .3, 1),
    soft: B(.2, 0, 0, 1), fade: B(.4, 0, .2, 1), exitE: B(.5, 0, .8, .4), accel: B(.6, 0, 1, .5), blurE: B(.5, 1, .89, 1),
    glide: B(.21, .99, .39, .86), ease: B(.25, .1, .25, 1), sym: B(.54, 0, .44, 1), steep: B(.8, 0, .2, 1),
  };
  const F = E.furnace = { C, PER: 1500, VX: 478, VY: 860 };
  F.H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  F.fr = x => Math.round(x * 30) / 30;
  // Anton advance widths (em), read off engine/runtime/fonts/Anton-Regular.ttf
  F.ADV = { A: .4854, B: .4785, C: .4741, D: .4932, E: .4116, F: .3989, G: .4849, H: .499, I: .2266, J: .4663, K: .4722, L: .3975, M: .7461, N: .498, O: .4863, P: .4722, Q: .4937, R: .4766, S: .4614, T: .3955, U: .4736, V: .4692, W: .7119, X: .4839, Y: .4463, Z: .4102, 0: .4941, 1: .3306, 2: .4941, 3: .4941, 4: .4941, 5: .4941, 6: .4941, 7: .4941, 8: .4941, 9: .4941, '+': .3555, '-': .311, '−': .311, '.': .2285, '%': 1.0566, ' ': .2344 };
  F.adv = s => [...s].reduce((a, c) => a + (F.ADV[c] ?? .48), 0);
  F.BL = .9236; F.CAPMID = .494; F.CAP = .8594;        // line-height = font-size: baseline / cap middle / cap height (em)
  F.HERO = 260; F.HEAD = 130; F.TAG = 28;               // type ladder: hero · heading · (subtitle 46) · tag

  const hx = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  F.mix = (a, b, k) => { const A = hx(a), Bb = hx(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, Bb[i], Math.max(0, Math.min(1, k))))).join(',')})` };
  // palettes (color.json): type #F3E9DA · accent #FFB020 · counter #BFE3FF · ground #1A0F08 / #0B0706 / #050304
  F.pal = {
    cream: ['#FFF8EC', '#F3E9DA', '#B9A184'],
    hot: ['#FFF8E2', '#FFD27A', '#F0A820'],
    white: ['#FFFFFF', '#FFF4D8', '#FFC23A'],
    cold: ['#F2FAFF', '#BFE3FF', '#6F9CC0'],
    iron: ['#3A2615', '#24170D', '#140C07'],
  };
  F.sideHot = ['#9A6A1E', '#1A0F08']; F.sideCream = ['#5E3A1C', '#120A06']; F.sideCold = ['#2A4560', '#05080C'];
  F.grad = (pa, pb, k) => `linear-gradient(180deg,${F.mix(pa[0], pb[0], k)} 6%,${F.mix(pa[1], pb[1], k)} 52%,${F.mix(pa[2], pb[2], k)} 98%)`;
  F.glowHot = k => `drop-shadow(0 0 ${(6 * k).toFixed(1)}px rgba(255,196,70,${(.55 * k).toFixed(3)})) drop-shadow(0 0 ${(24 * k).toFixed(1)}px rgba(255,184,64,${(.26 * k).toFixed(3)}))`;
  F.glowCold = k => `drop-shadow(0 0 ${(18 * k).toFixed(1)}px rgba(191,227,255,${(.32 * k).toFixed(3)}))`;

  // ---- the section clock
  let geo = null;
  F.geo = () => {
    if (geo) return geo;
    const sh = (E.tl && E.tl.shots) || [];
    const h = sh.find(s => s.type === 'CrucibleHook'), q = sh.find(s => s.type === 'SocketPick');
    const qi = q ? sh.indexOf(q) : -1, nx = qi >= 0 ? sh[qi + 1] : null;
    const a = (h && h.at) || {}, b = (q && q.at) || {};
    const it = a.it ?? 2.353, J = a.jumped ?? 2.87;
    geo = {
      it, SH: F.fr(J - .034), FIG: Math.ceil((a.thirteen ?? 3.478) * 30 - 1e-6) / 30, CT: [0, .13, .24, .33, .41, .48].map(x => it + x),
      D0: b.in ?? 4.773, G: b.google ?? 5.193, BUT: b.but ?? 7.565, AM: b.amd ?? 8.866, end: nx ? nx.at.in : 9.824,
    };
    return geo;
  };
  // ---- heat: the one variable the whole hall answers to
  F.heat = t => {
    const g = F.geo();
    if (t < g.it) return .2 + .14 * C.expo(P(t, .62, .9)) + .05 * C.expo(P(t, 1.78, 1.95));
    if (t < g.SH) { let h = .39; g.CT.forEach((c, i) => { h += .085 * C.expo(P(t, c, c + .05)) }); return h + .02 * Math.sin(t * 40) }
    if (t < g.D0) { const u = t - g.SH; return .62 + .38 * Math.exp(-u / .4) + .03 * Math.sin(t * 5.3) }
    const door = C.fade(P(t, g.D0, g.D0 + .4));
    let h = lerp(.62, .16, door) + .02 * Math.sin(t * 2.1);
    if (t >= g.AM - .02) h += .32 * C.expo(P(t, g.AM - .02, g.AM + .2)) + .25 * Math.exp(-Math.max(0, t - g.AM) / .25) * (t >= g.AM ? 1 : 0);
    return h;
  };
  F.cold = t => { const g = F.geo(); return C.fade(P(t, g.D0 + .05, g.D0 + .45)) * (1 - .45 * C.ease(P(t, g.AM, g.AM + .6))) };

  // ---- cast-metal type with true 3D depth. Fades go to the leaves (opacity on a preserve-3d root would flatten it).
  F.word3d = (txt, o = {}) => {
    const fs = o.fs || F.HERO, n = o.n ?? 12, step = o.step ?? 4, W = Math.ceil(F.adv(txt) * fs + 40), side = o.side || F.sideCream;
    const root = E.el(`<div class="abs" ${o.asset ? `data-asset="${o.asset}"` : ''} style="left:0;top:0;width:${W}px;height:${fs}px;transform-style:preserve-3d;transform-origin:${W / 2}px ${(F.BL * fs).toFixed(1)}px"></div>`);
    const base = `position:absolute;left:0;top:0;width:${W}px;text-align:center;font-family:Anton,Inter,sans-serif;font-size:${fs}px;line-height:${fs}px;font-weight:400;white-space:pre;`;
    const layers = [];
    for (let k = n; k >= 1; k--) {
      const L = E.el(`<div style="${base}color:${F.mix(side[0], side[1], k / n)};transform:translateZ(${(-k * step).toFixed(1)}px)">${E.esc(txt)}</div>`);
      L._k = k; root.appendChild(L); layers.push(L);
    }
    const ghosts = [...Array(o.ghosts || 0)].map(() => { const g = E.el(`<div style="${base}color:transparent;-webkit-background-clip:text;background-clip:text;opacity:0"></div>`); g.textContent = txt; root.appendChild(g); return g });
    const face = E.el(`<div style="${base}color:transparent;-webkit-background-clip:text;background-clip:text;transform:translateZ(.6px)"></div>`);
    face.textContent = txt; root.appendChild(face);
    const w = { root, face, layers, ghosts, W, fs, n, step, txt, adv: F.adv(txt) * fs };
    // depth 0..1 (extrusion grows), op 0..1, side colours
    w.depth = (k, op = 1, sd = side) => {
      const recol = sd !== w._sd; w._sd = sd;
      layers.forEach(L => {
        L.style.transform = `translateZ(${(-L._k * step * k).toFixed(2)}px)`;
        L.style.opacity = (op * (k > .02 ? 1 : 0)).toFixed(3);
        if (recol) L.style.color = F.mix(sd[0], sd[1], L._k / n);
      });
    };
    w.paint = (bg, filter, op = 1) => { face.style.backgroundImage = bg; face.style.filter = filter || 'none'; face.style.opacity = op.toFixed(3) };
    w.ghost = (offs, bg) => ghosts.forEach((g, j) => {
      const q = offs[j]; if (!q || q[2] <= .003) { g.style.opacity = 0; return }
      g.style.backgroundImage = bg; g.style.opacity = q[2].toFixed(3); g.style.transform = `translate3d(${q[0].toFixed(1)}px,${q[1].toFixed(1)}px,.3px)`;
    });
    // pose: (x, y) = the word's BASELINE centre in the parent's space; rotations about it
    w.pose = ({ x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1 }) => {
      root.style.transform = `translate3d(${(x - W / 2).toFixed(2)}px,${(y - F.BL * fs).toFixed(2)}px,${z.toFixed(2)}px) rotateY(${ry.toFixed(3)}deg) rotateX(${rx.toFixed(3)}deg) rotateZ(${rz.toFixed(3)}deg) scale3d(${s.toFixed(4)},${s.toFixed(4)},${s.toFixed(4)})`;
    };
    return w;
  };

  // ---- an isolated 3D stage: each object gets its own perspective context, so objects in different planes never share
  //      a depth sort (a shared preserve-3d context split the stacked layers along plane intersections: diagonal cuts)
  F.stage = () => E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;perspective:${F.PER}px;perspective-origin:${F.VX}px ${F.VY}px"></div>`);
  F.pushK = pz => F.PER / (F.PER - pz);                 // a dolly of pz px, as a 2D scale about the vanishing point
  // ---- the figure's "+" — the exit door (CrucibleHook draws the figure, SocketPick opens the door through it)
  //   figure: Anton HERO (260) at scale FSC, flat, right edge at FR, cap middle at FY (screen px)
  F.figGeo = figTxt => {
    const FSC = .86, fs = F.HERO * FSC, FR = 880, FY = 1010, wd = F.adv(figTxt) * fs, x0 = FR - wd;
    return { FSC, fs, FR, FY, wd, x0, plus: figTxt[0] === '+' ? { x: x0 + .17775 * fs, y: FY + (F.BL - F.CAPMID - .30515) * fs, hw: .05665 * fs, hl: .1582 * fs } : null };
  };
  F.plusPoly = (p, S, pad = 0) => {
    const a = p.hw * S + pad, l = p.hl * S + pad, x = p.x, y = p.y;
    const pts = [[x - a, y - l], [x + a, y - l], [x + a, y - a], [x + l, y - a], [x + l, y + a], [x + a, y + a], [x + a, y + l], [x - a, y + l], [x - a, y + a], [x - l, y + a], [x - l, y - a], [x - a, y - a]];
    return `polygon(${pts.map(q => `${q[0].toFixed(1)}px ${q[1].toFixed(1)}px`).join(',')})`;
  };
  // the door's scale: ln-space, steep in-out, 0.36 s
  F.doorS = t => { const g = F.geo(), k = B(.62, 0, .32, 1)(P(t, g.D0, g.D0 + .36)); return Math.exp(Math.log(90) * k) };

  // ---- background: the furnace hall
  E.background('furnace-hall', {
    build(el) {
      el.innerHTML = `<div class="abs fh" data-asset="furnace-hall" style="left:0;top:0;width:1080px;height:1920px;background:linear-gradient(180deg,#0B0706 0%,#050304 52%,#1A0F08 100%)"></div>
        <canvas class="abs fc" width="270" height="480" style="left:0;top:0;width:1080px;height:1920px;filter:blur(10px)"></canvas>
        <div class="abs cr" style="left:0;top:0;width:1080px;height:1920px;opacity:0;background:radial-gradient(ellipse 80% 45% at 8% 6%,rgba(191,227,255,.16),rgba(191,227,255,0) 70%)"></div>
        <div class="abs vg" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(ellipse 85% 70% at 50% 46%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%)"></div>`;
      el._g = el.querySelector('.fc').getContext('2d'); el._cr = el.querySelector('.cr');
    },
    render(el, t) {
      const h = Math.max(0, F.heat(t)), c = F.cold(t), g = el._g;
      g.clearRect(0, 0, 270, 480);
      // bloom from the bottom edge (height and heat follow F.heat)
      const by = 480 + 30, rx = 150 + 70 * h, ry = 120 + 230 * h;
      g.save(); g.translate(135, by); g.scale(rx / ry, 1);
      const rg = g.createRadialGradient(0, 0, 4, 0, 0, ry);
      rg.addColorStop(0, `rgba(255,214,150,${(.30 * h + .03).toFixed(3)})`); rg.addColorStop(.25, `rgba(235,172,72,${(.22 * h).toFixed(3)})`);
      rg.addColorStop(.6, `rgba(110,74,24,${(.12 * h).toFixed(3)})`); rg.addColorStop(1, 'rgba(26,15,8,0)');
      g.fillStyle = rg; g.fillRect(-ry, -ry, 2 * ry, 2 * ry); g.restore();
      // heat columns wavering in the bloom (ambient; deterministic sines)
      for (let i = 0; i < 6; i++) {
        const x0 = 20 + i * 46 + 10 * Math.sin(t * (.7 + .13 * i) + i * 2.1), top = 480 - (90 + 150 * h) * (.6 + .4 * F.H(i + 3));
        const lg = g.createLinearGradient(0, 480, 0, top);
        lg.addColorStop(0, `rgba(255,190,90,${(.06 * h).toFixed(3)})`); lg.addColorStop(1, 'rgba(255,170,40,0)');
        g.fillStyle = lg; g.beginPath(); g.moveTo(x0 - 14, 480);
        for (let y = 480; y >= top; y -= 12) g.lineTo(x0 + 9 * Math.sin(y * .05 + t * (2.2 + .3 * i)) - 10 * (y - top) / (480 - top), y);
        for (let y = top; y <= 480; y += 12) g.lineTo(x0 + 9 * Math.sin(y * .05 + t * (2.2 + .3 * i)) + 10 * (y - top) / (480 - top), y);
        g.closePath(); g.fill();
      }
      // smoke drifting through the upper hall (warm grey, very low)
      for (let i = 0; i < 3; i++) {
        const sx = 135 + 120 * Math.sin(t * .12 + i * 2.4), sy = 120 + 70 * i + 12 * Math.sin(t * .2 + i);
        const sg = g.createRadialGradient(sx, sy, 2, sx, sy, 110);
        sg.addColorStop(0, `rgba(90,62,40,${(.05 + .05 * h).toFixed(3)})`); sg.addColorStop(1, 'rgba(90,62,40,0)');
        g.fillStyle = sg; g.fillRect(0, 0, 270, 480);
      }
      // floor: a faint reflection band of the bloom at the horizon of the casting floor
      const fy = 300, fg = g.createLinearGradient(0, fy - 10, 0, fy + 10);
      fg.addColorStop(0, 'rgba(255,170,60,0)'); fg.addColorStop(.5, `rgba(255,170,60,${(.03 + .05 * h).toFixed(3)})`); fg.addColorStop(1, 'rgba(255,170,60,0)');
      g.fillStyle = fg; g.fillRect(0, fy - 10, 270, 20);
      el._cr.style.opacity = c.toFixed(3);
    },
  });

  // ---- signature subtitle: caption-ingot (section 2 on; section 1's type IS the subtitle, T29)
  //   each 2–3-word group arrives white-hot and cools to cream over 0.4 s (no movement upward, a short lateral smear);
  //   the key word stays hot amber, seated on a dark iron bar that is cast under it (scaleX settle).
  const FOLLOW = [0, .05, .12, .16, .23];
  E.capStyle('caption-ingot', {
    build(c, i, el) {
      const g0 = F.geo();
      if (c.out <= g0.end + .01) return () => { el.style.opacity = 0; el.style.display = 'none' };
      css(el, { top: '-968px', height: '170px' });
      let rank = 0; const rk = c.words.map((w, j) => (rank = j && w.at === c.words[j - 1].at ? rank + 1 : 0));
      el.innerHTML = `<div style="position:absolute;left:0;top:0;width:817px;text-align:center;line-height:1.22">${c.words.map(w => `<span class="w" style="position:relative;display:inline-block;margin:0 ${w.k ? 14 : 0}px;padding:2px 2px 8px">${w.k ? `<span class="bar" style="position:absolute;left:-10px;right:-10px;bottom:0;height:9px;border-radius:3px;background:linear-gradient(180deg,#3A2615,#140C07);box-shadow:0 0 14px rgba(255,140,10,.35);transform-origin:0 50%"></span>` : ''}<span class="tx" style="position:relative;display:inline-block;font-size:46px;font-weight:600;letter-spacing:-.012em;color:transparent;-webkit-background-clip:text;background-clip:text">${E.esc(w.t)}</span></span>${w.sp ? ' ' : ''}`).join('')}</div>`;
      const ws = [...el.querySelectorAll('.w')].map((s, j) => ({ s, w: c.words[j], tx: s.querySelector('.tx'), bar: s.querySelector('.bar'), at: c.words[j].at + FOLLOW[Math.min(rk[j], 4)] }));
      const groups = [...new Set(c.words.map(w => w.at))];
      return t => ws.forEach(o => {
        const u = t - o.at, k = C.quint(P(u, 0, .16)), cool = C.ease(P(u, .04, .44)), op = C.fade(P(u, 0, .07));
        const nx = groups.find(gg => gg > o.w.at), old = nx !== undefined ? C.fade(P(t, nx, nx + .22)) : 0;
        o.s.style.opacity = u < -.001 ? 0 : (op * (o.w.k ? 1 : lerp(1, .6, old))).toFixed(3);
        o.s.style.transform = `translateX(${(-26 * (1 - k)).toFixed(1)}px)`;
        o.tx.style.backgroundImage = F.grad(F.pal.white, o.w.k ? F.pal.hot : F.pal.cream, cool);
        o.tx.style.filter = `${o.w.k ? F.glowHot(.5 + .5 * (1 - cool)) : F.glowHot(.6 * (1 - cool))} drop-shadow(0 2px 12px rgba(0,0,0,.6))`;
        if (o.bar) { const b = C.land(P(u, .05, .3)); css(o.bar, { transform: `scaleX(${b.toFixed(4)})`, opacity: b > 0 ? 1 : 0 }) }
      });
    },
  });
})();
