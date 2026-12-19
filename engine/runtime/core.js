// Engine core: time helpers, eases, camera, blur-in, blue field, cursor, captions.
// Every shot module (shots/*.js) registers with E.shot(); main.js builds scenes from build/timeline.json.
'use strict';
const E = window.E = { shots: {}, objects: {}, frame: {}, cursorSegs: [], fast: [], events: [], capModes: [] };
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, P = (t, a, b) => clamp((t - a) / (b - a));
const eOut = x => 1 - Math.pow(1 - x, 3), eIO = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eExpIn = x => x <= 0 ? 0 : Math.pow(2, 10 * x - 10);
const eBack = x => { const c = 1.4; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2) }; // single gentle overshoot
const css = (el, o) => { for (const k in o) el.style[k] = o[k] };
const show = (el, on) => el.style.display = on ? 'block' : 'none';
const AX = 478, AY = 860; // optical centre
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const MINUS = '−';   // minus sign for figures
// a CSS cubic-bezier as a pure easing: E.bez(.22,1,.36,1)(x) — reanimate's easing.ts fits reference motion to these
// (references/cards/<id>/motion/spec.md); solved by Newton steps on x, so it stays a pure function of t
const bez = (x1, y1, x2, y2) => {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const fx = u => ((ax * u + bx) * u + cx) * u, dx = u => (3 * ax * u + 2 * bx) * u + cx, fy = u => ((ay * u + by) * u + cy) * u;
  return x => { if (x <= 0) return 0; if (x >= 1) return 1; let u = x; for (let i = 0; i < 8; i++) { const d = dx(u); if (Math.abs(d) < 1e-6) break; u -= (fx(u) - x) / d } return fy(Math.min(1, Math.max(0, u))) };
};
Object.assign(E, { $, clamp, lerp, P, eOut, eIO, eExpIn, eBack, bez, css, show, AX, AY, esc });

E.shot = (name, factory) => { E.shots[name] = factory };
// list anchors (letters, digits, tags, label, values…) may come as one word or several
E.arr = v => v == null ? [] : [].concat(v);
E.object = (name, def) => { E.objects[name] = def };
// reel-local extensions: caption styles and backgrounds a reel invents (studio/reels/<slug>/shots/*.js)
E.capStyles = {}; E.backgrounds = {};
E.capStyle = (name, def) => { E.capStyles[name] = def };
E.background = (name, def) => { E.backgrounds[name] = def };
// html → first element
E.el = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild };

// one deliberate move per shot: piecewise ease-in-out between keys (zoom in log space)
E.cam = (K, t) => {
  if (t <= K[0][0]) return K[0].slice(1); if (t >= K[K.length - 1][0]) return K[K.length - 1].slice(1);
  let i = 0; while (K[i + 1][0] < t) i++; const a = K[i], b = K[i + 1], u = eIO((t - a[0]) / (b[0] - a[0]));
  return [lerp(a[1], b[1], u), lerp(a[2], b[2], u), Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), u))];
};
E.setCam = (el, c) => el.style.transform = `translate(${AX}px,${AY}px) scale(${c[2]}) translate(${-c[0]}px,${-c[1]}px)`;
E.toScr = (c, x, y) => [(x - c[0]) * c[2] + AX, (y - c[1]) * c[2] + AY];
// element enters from soft focus
E.blurIn = (el, t, t0, d = .32, dy = 24) => { const k = eOut(P(t, t0, t0 + d)); css(el, { opacity: k, filter: `blur(${(1 - k) * 14}px)`, transform: `translateY(${(1 - k) * dy}px)` }) };

// figures — always computed from prices.json series, never typed
// k = count-up progress 0..1; counts towards the rounded figure so the last frame equals what is said
E.fig = (s, k = 1, dp = 1) => (s.pct < 0 ? MINUS : s.pct > 0 ? '+' : '') + (+Math.abs(s.pct).toFixed(dp) * k).toFixed(dp) + '%';
E.money = (v, cur) => (cur === 'INR' ? '₹' : cur === 'USD' ? '$' : '') + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
E.tone = s => s.pct === undefined ? 'ink' : s.pct < 0 ? 'loss' : 'gain';
// theme tokens (engine/themes.json via timeline.theme); 'r,g,b' tokens as numbers
E.rgb = k => E.T[k].split(',').map(Number);
// prices: refs carry pct (a move); figures: refs carry value (an amount, a share, a %)
E.figAny = (v, k = 1) => v.pct !== undefined ? E.fig(v, k) : E.figText(v, k);
// figures:KEY values (revenue, payout…) — ₹ with Indian grouping, $ with Western; k = count-up progress 0..1
E.figText = (f, k = 1) => {
  const inr = f.currency === 'INR', dp = f.dp ?? (Number.isInteger(f.value) || Math.abs(f.value) >= 100 ? 0 : 1);
  const v = (+(f.value * k).toFixed(dp)).toLocaleString(inr ? 'en-IN' : 'en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp });
  const sym = inr ? '₹' : f.currency === 'USD' ? '$' : '';
  return f.unit === '%' ? `${v}%` : `${sym}${v}${f.unit ? ' ' + f.unit : ''}`;
};

// ---- blue field (bookends): shots set E.frame.blue = x offset to show it this frame
E.blueField = t => {
  const on = E.frame.blue !== undefined && E.frame.blue !== null; show($('blue'), on); if (!on) return;
  $('blue').style.transform = `translateX(${E.frame.blue}px)`;
  $('bw').setAttribute('cx', 1350 + 120 * Math.sin(.4 * t)); $('bw').setAttribute('cy', 900 + 200 * Math.sin(.3 * t));
  $('bd').setAttribute('cx', 300 + 150 * Math.sin(.35 * t + 1)); $('bd').setAttribute('cy', 1500 + 150 * Math.sin(.27 * t));
};

// ---- cursor: only where a person would actually tap. seg = [t0, t1, camFn, x0, y0, x1, y1, pressAt]
E.cursor = t => {
  const c = $('cursor'), r = $('ripple'); c.style.opacity = 0; r.style.opacity = 0;
  for (const [a, b, cf, x0, y0, x1, y1, pa] of E.cursorSegs) {
    if (t < a || t > b) continue;
    const k = eIO(P(t, a, pa - .08)), cm = cf(t), [x, y] = E.toScr(cm, lerp(x0, x1, k), lerp(y0, y1, k));
    css(c, { left: x + 'px', top: y + 'px', opacity: Math.min(P(t, a, a + .15), 1 - P(t, b - .15, b)) * (1 - (E.frame.brollFocus || 0)), transform: `scale(${t >= pa && t < pa + .12 ? .82 : 1})` });
    if (t >= pa && t < pa + .45) { const q = P(t, pa, pa + .45), z = 40 + q * 150; css(r, { left: (x - z / 2) + 'px', top: (y - z / 2) + 'px', width: z + 'px', height: z + 'px', opacity: (1 - q) * .8 }) }
  }
};

// ---- captions: cues from the timeline; colour mode follows the background (shots declare blue/dark spans)
// style "plain" (golden): one centred line in the caption band. style "play": play.js (subtitle play).
E.captionMode = t => { if (E.frame.brollFull) return 'dark'; for (const [a, b, m] of E.capModes) if (t >= a && t < b) return m; return 'light' };
// [text, accent, loss, gain] for the current background; light = the theme canvas, blue = the colour field, dark = a dark plate
E.capCols = mode => mode === 'blue' ? E.T.capField : mode === 'dark' ? E.T.capDark : E.T.capLight;
E.caps = t => {
  if (E.tl.captionStyle === 'play') return E.play(t);
  const c = E.tl.captions.find(c => t >= c.in && t < c.out), el = $('capt'); if (!c) { el.style.opacity = 0; return } el.style.opacity = 1;
  const mode = E.captionMode(t), col = E.capCols(mode);
  css(el, { color: col[0], textShadow: mode === 'light' ? `0 0 22px rgba(${E.T.capGlow},.95),0 0 4px rgba(${E.T.capGlow},.9)` : '0 2px 16px rgba(0,16,70,.35)' });
  // *word* accent · *_word* loss · *^word* gain
  el.innerHTML = esc(c.text).replace(/\*([\^_]?)([^*]+)\*/g, (m, f, w) => `<span style="color:${f === '_' ? col[2] : f === '^' ? col[3] : col[1]};white-space:nowrap${!f && mode === 'light' && E.T.capMarker ? `;background:linear-gradient(transparent 55%,${E.T.accent} 55%,${E.T.accent} 92%,transparent 92%)` : ''}">${w}</span>`);
};
