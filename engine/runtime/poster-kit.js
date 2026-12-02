// poster-kit.js — helpers for studio poster pages (engine/poster.py). Deterministic, no animation.
//   <script src="/engine/runtime/poster-kit.js"></script>
//   window.posterReady = async () => { await PK.fonts(); PK.fitWidth('#w2', 1120); PK.matchSize('#w1', '#w2'); PK.capTop('#w1', 222); PK.capTop('#w2', 588); }
// Text roles for the audit: data-t="headline|copy|figure|object|credit|chrome"; data-cite="<source>" on any figure;
// data-bleed on display type allowed to run off the frame; data-hero on the one focal element.
(function () {
  const $ = s => (typeof s === 'string' ? document.querySelector(s) : s);
  const ctx = document.createElement('canvas').getContext('2d');
  const cs = el => getComputedStyle(el);
  const fontOf = (el, px) => { const c = cs(el); return `${c.fontStyle} ${c.fontWeight} ${c.fontStretch} ${px || parseFloat(c.fontSize)}px ${c.fontFamily}`; };
  const runWidth = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect().width; };
  window.PK = {
    async fonts() { await document.fonts.ready; },
    // scale an element's font-size so its text run is exactly `w` CSS px wide (handles variable width axes)
    fitWidth(sel, w) { const el = $(sel); const px = parseFloat(cs(el).fontSize); el.style.fontSize = (px * w / runWidth(el)) + 'px'; return parseFloat(el.style.fontSize); },
    matchSize(sel, from) { $(sel).style.fontSize = cs($(from)).fontSize; },
    // place an absolutely positioned line so the top of its capitals sits at y (line-height must be 1)
    capTop(sel, y, ch = 'H') {
      const el = $(sel), px = parseFloat(cs(el).fontSize);
      ctx.font = fontOf(el, px); try { ctx.fontStretch = cs(el).fontStretch; } catch (e) {}
      const m = ctx.measureText(ch);
      const half = (px - (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent)) / 2;
      el.style.top = (y - (half + m.fontBoundingBoxAscent - m.actualBoundingBoxAscent)) + 'px';
      return m.actualBoundingBoxAscent;
    },
    capHeight(sel, ch = 'H') { const el = $(sel); ctx.font = fontOf(el); return ctx.measureText(ch).actualBoundingBoxAscent; },

    // ---- cover-loop helpers (studio/COVER-MOTION.md, editor 2026-12-02). Pure functions of t in [0, 1): t = 0 is the finished poster
    // and every helper returns to it at t = 1, so the loop is seamless. Seeded — never Math.random() / Date.now().
    rnd(seed) { let x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); },
    wave(t, cycles = 1) { return Math.sin(Math.PI * t * cycles) ** 2; },                       // 0 → 1 → 0, flat at both ends
    seg(t, a, b) { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); },   // eased 0→1 inside [a, b]
    // split-flap / ticker board: the element's final text scrambles, then each character lands left to right inside `at`
    // (default 0.12–0.6). Mark the element data-kinetic (done here) — the "Words stay clear" gate lets it move and checks it
    // sits readable ≥ 40 % of the loop. chars: the drum (digits for prices, A–Z for names).
    flap(sel, t, { at = [0.12, 0.6], chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', fps = 25, seed = 7 } = {}) {
      const el = $(sel); el.setAttribute('data-kinetic', 'flap');
      if (el.dataset.final == null) el.dataset.final = el.textContent;
      const fin = el.dataset.final, [a, b] = at;
      if (t <= a || t >= b) { el.textContent = fin; return; }
      const step = Math.floor(t * 4 * fps), out = [];         // the drum flips every frame of a 4 s loop
      for (let i = 0; i < fin.length; i++) {                  // all spin from a; character i lands at 30 % … 90 % of the window
        const land = a + (b - a) * (0.3 + 0.6 * i / Math.max(1, fin.length - 1)), ch = fin[i];
        out.push(ch === ' ' || t >= land ? ch : chars[Math.floor(PK.rnd(seed + i * 31 + step) * chars.length)]);
      }
      el.textContent = out.join('');
    },
    // number roll (odometer): shows `to` at the loop's ends, rolls from `from` inside `at`
    roll(sel, t, from, to, { at = [0.1, 0.55], fmt = v => Math.round(v).toLocaleString('en-IN') } = {}) {
      const el = $(sel); el.setAttribute('data-kinetic', 'roll');
      const k = t <= at[0] || t >= at[1] ? 1 : PK.seg(t, at[0], at[1]);
      el.textContent = fmt(from + (to - from) * k);
    },
    // small periodic shake: an idling engine, a ringing phone, a trembling hand. hz = whole cycles per loop (seamless)
    jiggle(sel, t, { x = 0, y = 2, rot = 0.4, hz = 12, seed = 3 } = {}) {
      const el = $(sel), p = 2 * Math.PI * t * hz, q = 2 * Math.PI * t * (hz + 1);
      el.style.transform = `translate(${(x * Math.sin(p + seed)).toFixed(2)}px, ${(y * Math.sin(q)).toFixed(2)}px) rotate(${(rot * Math.sin(p * 0.5 + seed)).toFixed(3)}deg)`;
    },
    // a light sweep across an element (a glint on metal, a scanner on a board): an overlay child moved by background-position
    sweep(sel, t, { at = [0.2, 0.7], angle = 105, width = 22, strength = 0.55 } = {}) {
      const el = $(sel); let o = el.querySelector(':scope > .pk-sweep');
      if (!o) { o = document.createElement('i'); o.className = 'pk-sweep'; Object.assign(o.style, { position: 'absolute', inset: 0, pointerEvents: 'none', mixBlendMode: 'screen', backgroundSize: '300% 100%' }); el.appendChild(o); }
      const k = PK.seg(t, at[0], at[1]);
      o.style.backgroundImage = `linear-gradient(${angle}deg, transparent ${50 - width / 2}%, rgba(255,255,255,${strength}) 50%, transparent ${50 + width / 2}%)`;
      o.style.backgroundPosition = `${(100 - 200 * k).toFixed(1)}% 0`; o.style.opacity = k > 0 && k < 1 ? 1 : 0;
    },
    // seamless particles on a <canvas> laid over the picture: smoke · steam · dust · sparks · embers · snow · confetti.
    // Each particle has its own phase, so the field at t = 1 is the field at t = 0. origin/spread/rise in canvas px.
    particles(canvas, t, { kind = 'smoke', n = 60, seed = 11, origin = [0.5, 0.9], spread = 0.25, rise = 0.6, size = 1, color = '255,255,255', cycles = 1 } = {}) {
      const c = $(canvas), g = c.getContext('2d'), W = c.width, H = c.height;
      g.clearRect(0, 0, W, H);
      const K = { smoke: { r: 60, a: 0.16, drift: 0.12, grow: 2.4 }, steam: { r: 34, a: 0.2, drift: 0.06, grow: 1.8 }, dust: { r: 26, a: 0.22, drift: 0.35, grow: 1.6 },
                  sparks: { r: 3, a: 0.95, drift: 0.5, grow: 0.4 }, embers: { r: 4, a: 0.85, drift: 0.2, grow: 0.6 }, snow: { r: 5, a: 0.8, drift: 0.15, grow: 1 },
                  confetti: { r: 7, a: 0.95, drift: 0.3, grow: 1 } }[kind] || { r: 30, a: 0.2, drift: 0.2, grow: 1.5 };
      const down = kind === 'snow' || kind === 'confetti';
      for (let i = 0; i < n; i++) {
        const ph = (t * cycles + PK.rnd(seed + i)) % 1, life = Math.sin(Math.PI * ph);
        const x0 = origin[0] * W + (PK.rnd(seed + i * 7) - 0.5) * spread * W;
        const y = down ? ph * H * 1.1 - 0.05 * H : origin[1] * H - ph * rise * H;
        const x = x0 + Math.sin(ph * 6.283 * (1 + PK.rnd(i)) + i) * K.drift * W * 0.15 + (PK.rnd(seed + i * 3) - 0.5) * K.drift * W * ph;
        const r = K.r * size * (0.5 + PK.rnd(seed + i * 5)) * (1 + K.grow * ph);
        if (K.r > 20) { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${color},${(K.a * life).toFixed(3)})`); gr.addColorStop(1, `rgba(${color},0)`); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
        else { g.fillStyle = `rgba(${color},${(K.a * life).toFixed(3)})`; g.fillRect(x - r / 2, y - r / 2, r, kind === 'sparks' ? r * 3 : r); }
      }
    },
  };
})();
