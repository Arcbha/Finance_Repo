// bone.js — the world of amd-google-epyc-rally-b: "Datasheet on bone paper" (color.json: bone ground, ink #10162B,
// cobalt #1F4BFF the one accent, AMD red #E5262B kept to one proof-mark).
//   E.bone.tile(kind)   → dataURL of a seamless 640 px paper tile ('bone' | 'navy'): mottling, fibres, pores (seeded)
//   E.bone.c            → the reel's named curves (a curve per property, TRANSITIONS.md)
//   E.bone.H(n)         → seeded hash 0..1
//   SVG filters: #bn-ink (rough ink edge + density mottle), #bn-wick1 / #bn-wick2 (capillary ink edge, scale animated)
//   E.background('bone-stock') · E.capStyle('proof-fold') (signature subtitle; it starts in section 2: section 1's big
//   type IS the subtitle, T29)
'use strict';
(() => {
  const { P, lerp, css } = E, B = E.bez;
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const BN = E.bone = { H };
  BN.C = { ink: '#10162B', cobalt: '#1F4BFF', red: '#E5262B', g0: '#F6F1E6', g1: '#EFE8D8', g2: '#E4DCC8', navy: '#151C35' };
  BN.c = {
    land: B(.08, .55, .2, 1), heavy: B(.65, 0, .3, 1), expo: B(.16, 1, .3, 1), quint: B(.22, 1, .36, 1), fade: B(.4, 0, .2, 1),
    soft: B(.2, 0, 0, 1), exitE: B(.5, 0, .8, .4), accel: B(.6, 0, 1, .5), ease: B(.25, .1, .25, 1), blurE: B(.5, 1, .89, 1),
    glide: B(.21, .99, .39, .86), inout: B(.54, 0, .44, 1), slide: B(.25, .8, .25, 1),
  };
  // the flood origin (screen px) = the foot of the +13.3% pop-up in the hook's tilted spread (shared by both shots)
  BN.FLOOD = { x: 560, y: 1310 };

  const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 };
  const cache = {};
  BN.tile = kind => {
    if (cache[kind]) return cache[kind];
    const dark = kind === 'navy', N = 640, c = document.createElement('canvas'); c.width = c.height = N;
    const g = c.getContext('2d'), r = rng(dark ? 77 : 13);
    g.fillStyle = dark ? BN.C.navy : BN.C.g1; g.fillRect(0, 0, N, N);
    const wrap = (x, y, R, fn) => { for (const dx of [-N, 0, N]) for (const dy of [-N, 0, N]) { if (x + dx + R < 0 || x + dx - R > N || y + dy + R < 0 || y + dy - R > N) continue; g.save(); g.translate(dx, dy); fn(); g.restore() } };
    for (let i = 0; i < 80; i++) {                                    // mottling: the cloud of a laid sheet
      const x = r() * N, y = r() * N, R = 30 + r() * 120, a = .02 + r() * .035, light = r() > .5;
      const col = dark ? (light ? '170,185,230' : '0,0,12') : (light ? '255,253,246' : '150,122,80');
      wrap(x, y, R, () => { const gr = g.createRadialGradient(x, y, 0, x, y, R); gr.addColorStop(0, `rgba(${col},${a})`); gr.addColorStop(1, `rgba(${col},0)`); g.fillStyle = gr; g.fillRect(x - R, y - R, 2 * R, 2 * R) });
    }
    for (let i = 0; i < 2800; i++) {                                  // fibres
      const x = r() * N, y = r() * N, L = 5 + r() * 28, a = r() * Math.PI * 2, bend = (r() - .5) * 9, light = r() > .45;
      const col = dark ? (light ? `rgba(190,205,245,${(.03 + r() * .05).toFixed(3)})` : `rgba(0,0,10,${(.06 + r() * .06).toFixed(3)})`)
        : (light ? `rgba(255,255,252,${(.12 + r() * .2).toFixed(3)})` : `rgba(120,94,58,${(.04 + r() * .07).toFixed(3)})`);
      const x2 = x + L * Math.cos(a), y2 = y + L * Math.sin(a), mx = (x + x2) / 2 + bend * Math.sin(a), my = (y + y2) / 2 - bend * Math.cos(a), lw = .5 + r() * .9;
      wrap(x, y, L + 6, () => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(mx, my, x2, y2); g.stroke() });
    }
    for (let i = 0; i < 6000; i++) {                                  // pores
      const light = r() > .5; g.fillStyle = dark ? (light ? 'rgba(200,210,245,.05)' : 'rgba(0,0,0,.10)') : (light ? 'rgba(255,255,255,.22)' : 'rgba(110,86,50,.08)');
      g.fillRect(r() * N, r() * N, 1, 1);
    }
    return (cache[kind] = c.toDataURL('image/jpeg', .92));
  };
  // the paper surface as CSS: tile + a soft light falloff (key light top-left), for any element
  BN.paperBg = (kind, ox = 0, oy = 0) => dark(kind)
    ? `radial-gradient(ellipse 90% 60% at 28% 18%,rgba(120,140,210,.14),rgba(120,140,210,0) 70%),radial-gradient(ellipse 80% 50% at 80% 100%,rgba(0,0,8,.35),rgba(0,0,8,0) 70%),url(${BN.tile(kind)}) ${ox}px ${oy}px / 640px 640px repeat`
    : `radial-gradient(ellipse 90% 60% at 28% 18%,rgba(255,252,244,.55),rgba(255,252,244,0) 70%),radial-gradient(ellipse 80% 50% at 85% 100%,rgba(110,84,46,.10),rgba(110,84,46,0) 70%),url(${BN.tile(kind)}) ${ox}px ${oy}px / 640px 640px repeat`;
  const dark = k => k === 'navy';

  const FILTERS = `<svg width="0" height="0" style="position:absolute">
    <filter id="bn-ink" x="-4%" y="-6%" width="108%" height="112%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="4" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="d"/>
      <feTurbulence type="fractalNoise" baseFrequency="0.3" numOctaves="2" seed="9" result="m"/>
      <feColorMatrix in="m" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.22 1.08" result="ma"/>
      <feComposite in="d" in2="ma" operator="in"/>
    </filter>
    <filter id="bn-wick1" x="-4%" y="-10%" width="108%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.035 0.42" numOctaves="2" seed="21" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="2" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <filter id="bn-wick2" x="-4%" y="-10%" width="108%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.035 0.42" numOctaves="2" seed="34" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="2" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <filter id="bn-fibre" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.09 0.6" numOctaves="2" seed="5" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
  </svg>`;
  BN.wick = (id, s) => { const f = document.querySelector(`#${id} feDisplacementMap`); if (f) f.setAttribute('scale', s.toFixed(2)) };

  // ---- background: bone stock under everything (the stand-in rows after section 1 sit on it too)
  E.background('bone-stock', {
    build(el) {
      const R = document.documentElement.style;                      // the colorist's accent for every shot of this reel
      R.setProperty('--accent', BN.C.cobalt); R.setProperty('--accentRGB', '31,75,255'); R.setProperty('--accentText', BN.C.cobalt);
      R.setProperty('--ink', BN.C.ink); R.setProperty('--inkRGB', '16,22,43');
      el.innerHTML = FILTERS + `<div class="abs bs" data-asset="paper-sheet" style="left:0;top:0;width:1080px;height:1920px"></div>
        <div class="abs bv" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(ellipse 75% 60% at 45% 42%,rgba(0,0,0,0) 55%,rgba(90,66,34,.16) 100%)"></div>`;
      el._bs = el.querySelector('.bs'); el._bs.style.background = BN.paperBg('bone');
    },
    render(el, t) {                                                   // ambient: the key light breathes a little (linear allowed)
      el._bs.style.backgroundPosition = `0 0,0 0,${(-6 * Math.sin(t * .21)).toFixed(1)}px ${(4 * Math.sin(t * .17)).toFixed(1)}px`;
    },
  });

  // ---- signature subtitle: proof-fold (top headline, section 2 on)
  //   each 2–3-word group opens out of a crease (rotateX 82° → 0 about its baseline, quint 0.16 s; opacity at half the
  //   time); ink-navy Inter; the key word is cobalt with a hand-ruled hairline under it (scaleX, land). Older groups dim.
  const FOLLOW = [0, .05, .12, .16, .23];
  E.capStyle('proof-fold', {
    build(c, i, el) {
      if (c.out <= 9.83) return () => { el.style.opacity = 0; el.style.display = 'none' };
      css(el, { top: '-968px', height: '170px', perspective: '900px' });
      let rank = 0; const rk = c.words.map((w, j) => (rank = j && w.at === c.words[j - 1].at ? rank + 1 : 0));
      el.innerHTML = `<div style="position:absolute;left:0;top:0;width:817px;text-align:center;line-height:1.22">${c.words.map(w =>
        `<span class="w" style="position:relative;display:inline-block;padding:2px 2px 10px;transform-origin:50% 82%">` +
        `<span style="font-size:46px;font-weight:600;letter-spacing:-.015em;color:${w.k ? BN.C.cobalt : BN.C.ink}">${E.esc(w.t)}</span>` +
        (w.k ? `<span class="rl" style="position:absolute;left:0;right:0;bottom:4px;height:3px;background:${BN.C.cobalt};transform-origin:0 50%"></span>` : '') +
        `</span>${w.sp ? ' ' : ''}`).join('')}</div>`;
      const ws = [...el.querySelectorAll('.w')].map((s, j) => ({ s, w: c.words[j], rl: s.querySelector('.rl'), at: c.words[j].at + FOLLOW[Math.min(rk[j], 4)] }));
      const groups = [...new Set(c.words.map(w => w.at))];
      return t => ws.forEach(o => {
        const u = t - o.at, k = BN.c.quint(P(u, 0, .16)), op = BN.c.fade(P(u, 0, .08));
        const nx = groups.find(gg => gg > o.w.at), old = nx !== undefined ? BN.c.fade(P(t, nx, nx + .2)) : 0;
        css(o.s, { opacity: u < 0 ? 0 : (op * (o.w.k ? 1 : lerp(1, .6, old))).toFixed(3), transform: `rotateX(${(82 * (1 - k)).toFixed(2)}deg)` });
        if (o.rl) o.rl.style.transform = `scaleX(${BN.c.land(P(u, .08, .34)).toFixed(4)})`;
      });
    },
  });
})();
