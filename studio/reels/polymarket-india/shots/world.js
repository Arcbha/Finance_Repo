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

  // ── signature subtitle: `sodium` — floodlight title design. The cue stands on the pitch: the line leans back in
  //    perspective (rotateX) like letters painted on the turf, the key phrase twice the size, lit in floodlight colour
  //    (amber → white-hot gradient, never darker than amber), a halo blooming behind it and a long cast shadow thrown
  //    forward onto the grass by the lamps behind. Each sense group strikes on its word: amber first, then the light
  //    climbs to white as the lamp warms.
  E.capStyle('sodium', {
    build(c, i, el) {
      const toks = c.words, isKey = w => !!w.k;
      const hasKey = toks.some(isKey), len = toks.map(w => w.t).join(' ').length;
      const keyLen = toks.filter(isKey).map(w => w.t).join(' ').length;
      const base = hasKey ? (len > 30 ? 46 : 52) : (len > 30 ? 54 : 62);
      const key = Math.min(150, Math.floor(780 / Math.max(4, keyLen * 0.6)), base * 2.2);
      const right = i % 2 === 1;
      const stage = E.el(`<div style="position:absolute;left:0;right:0;bottom:0;height:264px;perspective:900px;perspective-origin:50% 0%"></div>`);
      const mk = shadow => E.el(`<div style="position:absolute;${right ? 'right:8px;text-align:right' : 'left:8px;text-align:left'};bottom:${shadow ? -18 : 28}px;max-width:800px;line-height:.98;letter-spacing:-.025em;transform-origin:50% 100%;${shadow
        ? 'transform:rotateX(62deg) scaleY(-.9) skewX(-14deg);filter:blur(9px);opacity:.4;color:rgba(6,2,20,.95)'
        : 'transform:rotateX(16deg)'}"></div>`);
      const shadow = mk(true), line = mk(false);
      const build = (box, sh) => toks.map(w => {
        const k = isKey(w);
        const s = E.el(`<span style="position:relative;display:inline-block;white-space:pre;font-family:Inter,sans-serif;font-weight:${k ? 650 : 600};font-size:${k ? key : base}px;${k ? 'letter-spacing:-.035em' : ''}">${E.esc(w.t)}${w.sp ? ' ' : ''}</span>`);
        if (k && !sh) {
          const halo = E.el(`<span style="position:absolute;left:-35%;top:-55%;width:170%;height:210%;border-radius:50%;pointer-events:none;background:radial-gradient(closest-side,rgba(255,196,110,.62),rgba(255,140,60,.24) 50%,rgba(255,140,60,0));z-index:-1;opacity:0"></span>`);
          s.appendChild(halo); s._halo = halo;
        }
        s._key = k; box.appendChild(s); return s;
      });
      const spans = build(line, false), shs = build(shadow, true);
      stage.append(shadow, line); el.append(stage);
      const AMB = [255, 184, 82], HOT = [255, 246, 228], WARM = [255, 236, 214];
      return (t, o) => {
        spans.forEach((s, j) => {
          const w = toks[j], st = E.P(t, w.at - 0.04, w.at + 0.5);
          if (st <= 0) { E.css(s, { opacity: 0 }); E.css(shs[j], { opacity: 0 }); return }
          const kk = E.eIO(E.P(st, 0.12, 1)), tgt = s._key ? HOT : WARM;
          const col = AMB.map((x, n) => Math.round(E.lerp(x, tgt[n], s._key ? kk * 0.55 : kk)));
          const flare = Math.max(0, 1 - Math.abs(st - 0.22) / 0.3);
          const a = Math.min(1, st * 4);
          E.css(s, { opacity: a, color: `rgb(${col})`, filter: `blur(${(1 - Math.min(1, st * 3)) * 5}px)`,
            textShadow: s._key
              ? `0 0 ${16 + flare * 30}px rgba(255,170,70,${0.55 + flare * 0.4}), 0 0 60px rgba(255,150,60,.35), 0 4px 6px rgba(6,2,20,.7)`
              : `0 0 ${8 + flare * 16}px rgba(255,170,70,${0.3 + flare * 0.4}), 0 3px 5px rgba(6,2,20,.8), 0 0 18px rgba(6,2,20,.55)` });
          E.css(shs[j], { opacity: a * 0.8 });
          if (s._halo) E.css(s._halo, { opacity: E.eOut(st) * (0.8 + 0.2 * Math.sin(t * 2.6)) });
        });
      };
    },
  });
})();
