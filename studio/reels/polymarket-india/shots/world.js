// polymarket-india — the reel's world: a cricket ground at night, graded violet night + sodium floodlight.
// Shared helpers (E.PMW), the reel background `floodlit-haze` and the signature subtitle `sodium`.
'use strict';
(() => {
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const PAL = {
    night0: '#0b0a24', night1: '#1c1650', night2: '#36237a', haze: '#52309a', rim: '#9a5ae0',
    sodium: '#ffb347', sodiumHi: '#ffe3b4', hot: '#fff5e4', emberDeep: '#8a2a0c', phone: '#cfe2ff', cool: '#6f8cff',
  };
  const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})` };
  // soft light: additive radial bloom
  const bloom = (g, x, y, r, hex, a) => {
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, rgba(hex, a)); gr.addColorStop(0.35, rgba(hex, a * 0.35)); gr.addColorStop(1, rgba(hex, 0));
    g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
  };
  // a light cone from (x,y) to a floor span [x0,x1] at y1 — haze lit by a lamp
  const cone = (g, x, y, x0, x1, y1, hex, a) => {
    const gr = g.createLinearGradient(x, y, (x0 + x1) / 2, y1);
    gr.addColorStop(0, rgba(hex, a)); gr.addColorStop(0.55, rgba(hex, a * 0.32)); gr.addColorStop(1, rgba(hex, 0));
    g.fillStyle = gr; g.beginPath(); g.moveTo(x - 10, y); g.lineTo(x + 10, y); g.lineTo(x1, y1); g.lineTo(x0, y1); g.closePath(); g.fill();
  };
  // dust / moths drifting through a cone (deterministic)
  const motes = (g, x, y, x0, x1, y1, t, n, seed, a) => {
    for (let i = 0; i < n; i++) {
      const u = (hash(seed + i) + t * (0.05 + hash(seed + i * 3) * 0.07)) % 1, v = hash(seed + i * 7);
      const py = y + (y1 - y) * u, half = ((x1 - x0) / 2) * u + 10, cx = x + (((x0 + x1) / 2) - x) * u;
      const px = cx + (v * 2 - 1) * half * 0.9 + Math.sin(t * 1.7 + i) * 16;
      const tw = 0.45 + 0.55 * Math.sin(t * (1.3 + hash(seed + i * 5) * 2) + i * 2.1) ** 2;
      g.fillStyle = rgba(PAL.sodiumHi, a * tw * (1 - u * 0.6)); g.beginPath(); g.arc(px, py, 1.2 + hash(seed + i * 11) * 1.8, 0, 6.283); g.fill();
    }
  };
  // scene hand-over: focus-pull in at T, focus-pull out over the next shot's entry (no hard cuts)
  const xfade = (layer, t, T, N, noIn) => {
    const k = noIn ? 1 : E.eOut(E.P(t, T - 0.05, T + 0.4)), o = E.eIO(E.P(t, N - 0.02, N + 0.42));
    E.css(layer, { opacity: String(Math.max(0, k * (1 - o))), filter: `blur(${(1 - k) * 14 + o * 18}px)` });
  };
  const canvas = () => E.el(`<canvas width="1080" height="1920" class="abs" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
  E.PMW = { hash, PAL, rgba, bloom, cone, motes, canvas, xfade };

  // ── background: floodlit haze — violet night, two floodlight beams raking slowly through haze, motes in the light,
  //    a magenta rim of distant stands at the foot. Replaces the theme canvas for the whole reel.
  E.background('floodlit-haze', {
    build(el) { const c = canvas(); el.appendChild(c); el._g = c.getContext('2d') },
    render(el, t) {
      const g = el._g; if (!g) return;
      const sky = g.createLinearGradient(0, 0, 0, 1920);
      sky.addColorStop(0, PAL.night0); sky.addColorStop(0.45, PAL.night1); sky.addColorStop(0.82, PAL.night2); sky.addColorStop(1, PAL.haze);
      g.globalCompositeOperation = 'source-over'; g.fillStyle = sky; g.fillRect(0, 0, 1080, 1920);
      g.globalCompositeOperation = 'lighter';
      const sw = Math.sin(t * 0.55) * 140 + Math.sin(t * 1.3) * 30;
      bloom(g, -60, 120, 640, PAL.sodium, 0.2);
      bloom(g, 1160, 260, 780, PAL.rim, 0.42);
      bloom(g, 540 + Math.sin(t * 0.4) * 200, 900, 700, PAL.cool, 0.16);
      cone(g, -40, 110, 380 + sw, 1020 + sw, 1920, PAL.sodium, 0.09);
      cone(g, 1120, 250, 60 - sw, 560 - sw, 1920, PAL.phone, 0.12);
      motes(g, -40, 110, 380 + sw, 1020 + sw, 1920, t, 90, 11, 0.6);
      motes(g, 1120, 250, 60 - sw, 560 - sw, 1920, t, 70, 23, 0.5);
      // distant stands: a rim of tiny lights along the foot, breathing
      for (let i = 0; i < 160; i++) {
        const x = hash(i * 13) * 1080, y = 1690 + hash(i * 17) * 150 + Math.sin(x / 140) * 26;
        const a = 0.15 + 0.35 * Math.sin(t * (0.8 + hash(i) * 1.6) + i) ** 2;
        g.fillStyle = rgba(hash(i * 5) > 0.7 ? PAL.phone : PAL.sodiumHi, a); g.fillRect(x, y, 2.2, 2.2);
      }
      bloom(g, 540, 2050, 1000, PAL.rim, 0.36);
      g.globalCompositeOperation = 'source-over';
      const v = g.createRadialGradient(520, 860, 380, 540, 960, 1250);
      v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(3,2,14,.48)');
      g.fillStyle = v; g.fillRect(0, 0, 1080, 1920);
    },
  });

  // ── signature subtitle: `sodium` — each sense group strikes like a stadium lamp: ember-red glow → amber → white-hot,
  //    a halo blooms behind the key word (italic serif), the type casts a soft shadow downward as if lit from above,
  //    and a filament rule under the line warms with the first word.
  E.capStyle('sodium', {
    build(c, i, el) {
      const toks = c.words, keyN = toks.filter(w => w.k && !/\d/.test(w.t)).length;
      const len = toks.map(w => w.t).join(' ').length;
      const base = len > 34 ? 50 : len > 22 ? 56 : 62, key = Math.min(118, Math.round(base * 1.85));
      const right = i % 2 === 1;
      const box = E.el(`<div style="position:absolute;${right ? 'right:6px;text-align:right' : 'left:6px;text-align:left'};bottom:34px;max-width:800px;line-height:1.04;letter-spacing:-.02em"></div>`);
      const spans = toks.map(w => {
        const isKey = w.k && !/\d/.test(w.t);
        const s = E.el(`<span style="position:relative;display:inline-block;white-space:pre;${isKey
          ? `font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;font-size:${key}px;letter-spacing:-.01em;padding:0 .06em`
          : `font-family:Inter,sans-serif;font-weight:620;font-size:${base}px`}">${E.esc(w.t)}${w.sp ? ' ' : ''}</span>`);
        if (isKey) {
          const halo = E.el(`<span style="position:absolute;left:-30%;top:-40%;width:160%;height:180%;border-radius:50%;pointer-events:none;background:radial-gradient(closest-side,rgba(255,179,71,.55),rgba(255,120,40,.18) 55%,rgba(255,120,40,0));z-index:-1;opacity:0"></span>`);
          s.appendChild(halo); s._halo = halo;
        }
        s._key = isKey; box.appendChild(s); return s;
      });
      const fil = E.el(`<div style="position:absolute;${right ? 'right:6px' : 'left:6px'};bottom:18px;height:3px;width:${Math.min(780, 120 + len * 15)}px;border-radius:3px;transform-origin:${right ? '100%' : '0'} 50%;background:linear-gradient(90deg,rgba(255,227,180,.9),rgba(255,179,71,.6),rgba(255,120,40,0));transform:scaleX(0)"></div>`);
      el.append(box, fil);
      const lerpC = (a, b, k) => a.map((x, j) => Math.round(E.lerp(x, b[j], k)));
      const EMB = [150, 40, 12], AMB = [255, 179, 71], HOT = [255, 246, 230];
      return (t, o) => {
        const k0 = E.eOut(E.P(t, toks[0].at - 0.05, toks[0].at + 0.5));
        E.css(fil, { transform: `scaleX(${k0})`, opacity: 0.25 + 0.75 * k0 });
        spans.forEach((s, j) => {
          const w = toks[j], st = E.P(t, w.at - 0.04, w.at + 0.45);       // the strike: 0 → 1 over 0.49 s
          if (st <= 0) { E.css(s, { opacity: 0 }); return }
          const a = E.P(st, 0, 0.3), b = E.P(st, 0.3, 1);
          const col = st < 0.3 ? lerpC(EMB, AMB, E.eOut(a)) : lerpC(AMB, s._key ? AMB.map((x, n) => Math.round(E.lerp(x, HOT[n], 0.35))) : HOT, E.eIO(b));
          const flare = Math.max(0, 1 - Math.abs(st - 0.3) / 0.3);           // the strike's flash, peaks a third of the way
          E.css(s, {
            opacity: Math.min(1, st * 3), color: `rgb(${col})`,
            filter: `blur(${(1 - Math.min(1, st * 2.4)) * 6}px)`,
            textShadow: `0 0 ${10 + flare * 26}px rgba(255,150,60,${0.35 + flare * 0.5}), 0 14px 22px rgba(4,0,10,.72), 0 2px 3px rgba(4,0,10,.6)`,
          });
          if (s._halo) E.css(s._halo, { opacity: E.eOut(st) * (0.75 + 0.25 * Math.sin(t * 3.1)) });
        });
      };
    },
  });
})();
