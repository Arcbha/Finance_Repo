// zine.js — the collage-zine world for amd-google-epyc-rally-c (reel-local, not a shot).
// Background `kraft-zine`, caption style `scrap-strip`, and the stop-motion helpers both section-1 shots share (E.zine).
// Inks come from this reel's color.json: riso vermilion #EF3B2D (one spot), print-teal #1E6F8C, ink #1B1512, kraft ground.
'use strict';
(() => {
  const INK = '#1B1512', RED = '#EF3B2D', TEAL = '#1E6F8C', PAPER = '#F2EADA', TAPE = 'rgba(236,224,190,.80)';
  const hash = (a, b = 0) => { const x = Math.sin(a * 127.1 + b * 311.7 + 74.7) * 43758.5453; return x - Math.floor(x) };
  const FPS2 = 15;                                   // stop-motion: poses held on 2s (30 fps → 15 poses/s)
  const st = t => Math.floor(t * FPS2 + 1e-6) / FPS2;
  // boil: every piece re-posed on 3s (0.1 s) by a hair, as if re-placed by hand between frames
  const boil = (id, t, amp = 1) => {
    const k = Math.floor(t * 10 + 1e-6);
    return { x: (hash(id, k) - .5) * 3.2 * amp, y: (hash(id + 9, k) - .5) * 3.2 * amp, r: (hash(id + 17, k) - .5) * .9 * amp };
  };
  // slap: a hand slaps a piece down — poses on 2s sampled from one overshoot curve (E.eBack), opacity on its own short curve
  const SLAP_S = [1.22, .955, 1.022, .994, 1];
  const SLAP_R = [5.5, -1.6, .7, -.2, 0];
  const slap = (t, t0) => {
    if (t < t0) return { o: 0, s: 1.22, r: 5.5, on: false };
    const k = Math.min(SLAP_S.length - 1, Math.floor((t - t0) * FPS2 + 1e-6));
    return { o: k === 0 ? .62 : 1, s: SLAP_S[k], r: SLAP_R[k], on: true };
  };
  // grow: a stepped 0..1 reveal (tape pulled on, a marker line drawn) — n poses, each held dt
  const grow = (t, t0, n = 3, dt = 2 / 30, ease = x => x) => {
    if (t < t0) return 0;
    const k = Math.min(n, Math.floor((t - t0) / dt + 1e-6) + 1);
    return ease(k / n);
  };
  // a torn-paper rectangle as a CSS polygon (seeded jagged edges)
  const torn = (w, h, seed, jag = 6, step = 26) => {
    const pts = [];
    const edge = (x0, y0, x1, y1, side) => {
      const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(2, Math.round(L / step));
      for (let i = 0; i < n; i++) {
        const u = i / n, j = (hash(seed + side * 31, i) - .5) * 2 * jag;
        const nx = (y1 - y0) / L, ny = -(x1 - x0) / L;
        pts.push([x0 + (x1 - x0) * u + nx * j, y0 + (y1 - y0) * u + ny * j]);
      }
    };
    edge(0, 0, w, 0, 1); edge(w, 0, w, h, 2); edge(w, h, 0, h, 3); edge(0, h, 0, 0, 4);
    return `polygon(${pts.map(p => `${p[0].toFixed(1)}px ${p[1].toFixed(1)}px`).join(',')})`;
  };
  // the same in percent (for boxes whose size the browser decides)
  const tornPct = seed => {
    const pts = [], n = 7;
    for (let i = 0; i < n; i++) pts.push([i / n * 100, (hash(seed, i) * 7)]);
    for (let i = 0; i < 3; i++) pts.push([100 - hash(seed + 1, i) * 2.5, i / 3 * 100]);
    for (let i = 0; i < n; i++) pts.push([100 - i / n * 100, 100 - hash(seed + 2, i) * 7]);
    for (let i = 0; i < 3; i++) pts.push([hash(seed + 3, i) * 2.5, 100 - i / 3 * 100]);
    return `polygon(${pts.map(p => `${p[0].toFixed(1)}% ${p[1].toFixed(1)}%`).join(',')})`;
  };
  // tape strip with zig-zag torn ends
  const tapeEl = (w, h, name) => E.el(`<div data-asset="${name}" class="abs" style="width:${w}px;height:${h}px;transform-origin:0 50%;background:${TAPE};
      clip-path:polygon(0 8%,4% 0,96% 0,100% 14%,97% 30%,100% 50%,97% 70%,100% 86%,96% 100%,4% 100%,0 88%,3% 70%,0 50%,3% 30%);
      box-shadow:inset 0 0 18px rgba(255,255,255,.35);mix-blend-mode:multiply"></div>`);
  // paper scrap holding content (torn edges, soft contact shadow)
  const scrap = (w, h, seed, bg, html, name, extra = '') => {
    const el = E.el(`<div data-asset="${name}" class="abs" style="width:${w}px;height:${h}px;filter:drop-shadow(3px 7px 6px rgba(40,25,10,.32));${extra}">
      <div class="abs" style="inset:0;clip-path:${torn(w, h, seed)};background:${bg}"></div>
      <div class="abs" style="inset:0">${html}</div></div>`);
    return el;
  };
  const paperBg = () => `${PAPER} url('${E.asset('assets/zine-paper.jpg')}') center/700px 700px`;
  // apply a pose to a piece placed at (x, y) with base rotation r0
  const pose = (el, x, y, r0, s = 1, o = 1, b = { x: 0, y: 0, r: 0 }) => {
    el.style.left = (x + b.x).toFixed(1) + 'px'; el.style.top = (y + b.y).toFixed(1) + 'px';
    el.style.transform = `rotate(${(r0 + b.r).toFixed(2)}deg) scale(${s.toFixed(3)})`;
    el.style.opacity = o;
  };
  // the empty zine spread both shots share at the hand-off (pixel-identical in both layers)
  const spread = () => E.el(`<div data-asset="zine-spread" class="abs" style="left:-80px;top:-120px;width:1240px;height:2160px;overflow:hidden">
      <div class="abs" style="inset:0;background:url('${E.asset('assets/zine-kraft.jpg')}') center/1240px 2160px;transform:scaleX(-1);filter:saturate(1.06) brightness(.97)"></div>
      <div class="abs" style="left:540px;top:0;width:120px;height:100%;background:linear-gradient(90deg,rgba(60,40,15,0),rgba(60,40,15,.20) 46%,rgba(255,240,210,.18) 54%,rgba(60,40,15,0))"></div>
      <div class="abs" style="inset:0;background:radial-gradient(120% 80% at 38% 34%,rgba(255,246,225,.26),rgba(255,246,225,0) 55%),radial-gradient(140% 100% at 50% 50%,rgba(0,0,0,0) 58%,rgba(40,24,8,.34))"></div>
    </div>`);
  // half-plane clip of a rectangle (for the page peel)
  const clipRect = (W, H, C, d, dist, keepFar) => {
    const R = [[0, 0], [W, 0], [W, H], [0, H]], f = p => (p[0] - C[0]) * d[0] + (p[1] - C[1]) * d[1] - dist;
    const out = [];
    for (let i = 0; i < 4; i++) {
      const a = R[i], b = R[(i + 1) % 4], fa = keepFar ? f(a) : -f(a), fb = keepFar ? f(b) : -f(b);
      if (fa >= 0) out.push(a);
      if ((fa >= 0) !== (fb >= 0)) { const u = fa / (fa - fb); out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]) }
    }
    return out;
  };
  const reflect = (pts, C, d, dist) => pts.map(p => { const k = 2 * (dist - ((p[0] - C[0]) * d[0] + (p[1] - C[1]) * d[1])); return [p[0] + k * d[0], p[1] + k * d[1]] });
  const poly = pts => pts.length < 3 ? 'polygon(0 0,0 0,0 0)' : `polygon(${pts.map(p => `${p[0].toFixed(1)}px ${p[1].toFixed(1)}px`).join(',')})`;
  // a wobbly hand-drawn path through points (seeded), as an SVG path d
  const handPath = (pts, seed, wob = 5) => {
    const q = pts.map((p, i) => [p[0] + (hash(seed, i) - .5) * wob, p[1] + (hash(seed + 3, i) - .5) * wob]);
    let d = `M${q[0][0].toFixed(1)} ${q[0][1].toFixed(1)}`;
    for (let i = 1; i < q.length - 1; i++) { const m = [(q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2]; d += ` Q${q[i][0].toFixed(1)} ${q[i][1].toFixed(1)} ${m[0].toFixed(1)} ${m[1].toFixed(1)}` }
    const l = q[q.length - 1]; d += ` L${l[0].toFixed(1)} ${l[1].toFixed(1)}`;
    return d;
  };
  const ARCH = (wt = 900, wd = 125) => `font-family:Archivo,'Inter',sans-serif;font-weight:${wt};font-stretch:${wd}%;font-variation-settings:'wdth' ${wd}`;
  const SERIF = `font-family:'DM Serif Display',Georgia,serif;font-weight:400`;
  const ITAL = `font-family:'Instrument Serif',Georgia,serif;font-style:italic;font-weight:400`;
  E.zine = { INK, RED, TEAL, PAPER, hash, st, boil, slap, grow, torn, tornPct, tapeEl, scrap, paperBg, pose, spread, clipRect, reflect, poly, handPath, ARCH, SERIF, ITAL };

  // ---- background: kraft stock with a slow window light drifting across it (ambient, linear allowed) ----
  E.background('kraft-zine', {
    build(el) {
      el.appendChild(E.el(`<div class="abs" style="left:-60px;top:-80px;width:1200px;height:2080px;background:url('${E.asset('assets/zine-kraft.jpg')}') center/1200px 2080px"></div>`));
      el.appendChild(E.el(`<div class="abs kz-light" style="left:-300px;top:-300px;width:1700px;height:2500px;background:radial-gradient(40% 30% at 50% 40%,rgba(255,244,220,.30),rgba(255,244,220,0))"></div>`));
      el.appendChild(E.el(`<div class="abs" style="inset:0;background:radial-gradient(130% 95% at 50% 46%,rgba(0,0,0,0) 56%,rgba(38,22,8,.38))"></div>`));
    },
    render(el, t) { const l = el.querySelector('.kz-light'); if (l) l.style.transform = `translate(${(Math.sin(t * .21) * 60).toFixed(1)}px,${(t * 3 % 120 - 60).toFixed(1)}px)` },
  });

  // ---- caption style: words on a torn strip of zine paper; the emphasised word on its own vermilion scrap ----
  // Section 1 (the hook and the second frames) carries its words as cut paper, so the strip stays hidden there.
  E.capStyle('scrap-strip', {
    build(c, i, el) {
      const words = c.words || [], t0 = words.length ? words[0].at : 0, quiet = t0 < 9.7;
      const right = i % 2 === 1;
      const row = E.el(`<div class="abs" style="${right ? 'right:10px' : 'left:10px'};bottom:34px;display:flex;flex-wrap:wrap;gap:8px 10px;max-width:760px;justify-content:${right ? 'flex-end' : 'flex-start'}"></div>`);
      const spans = words.map((w, j) => {
        const key = !!w.k;
        const s = E.el(`<div style="position:relative;padding:${key ? '4px 16px 10px' : '8px 14px 10px'};transform-origin:50% 60%">
          <div style="position:absolute;inset:0;clip-path:${tornPct(900 + i * 13 + j)};background:${key ? RED : paperBg()}"></div>
          <span style="position:relative;${key ? SERIF + ';font-size:64px;color:' + INK : ARCH(800, 112) + ';font-size:44px;color:' + INK};letter-spacing:-.01em;white-space:pre">${E.esc(w.t)}</span></div>`);
        row.appendChild(s); return s;
      });
      el.appendChild(row);
      return (t) => {
        el.style.opacity = quiet ? 0 : 1;
        if (quiet) return;
        spans.forEach((s, j) => {
          const w = words[j], k = slap(t, w.at - .02), b = boil(500 + i * 40 + j, t, .6);
          s.style.opacity = k.o; s.style.transform = `translate(${b.x}px,${b.y}px) rotate(${(((hash(i, j) - .5) * 5) + k.r * .5 + b.r).toFixed(2)}deg) scale(${k.s})`;
        });
      };
    },
  });
})();
