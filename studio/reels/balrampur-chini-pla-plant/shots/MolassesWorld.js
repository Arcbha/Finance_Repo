// MolassesWorld — the reel's shared world: the molasses-deep background, the caption-glaze subtitle and the sugar
// helpers (glyph sampling for grain-built type, the pink pool) used by MeltHook / LevelRise / PlantBeat.
// Palette = the colorist's color.json tokens only: ground #2A1610 -> #170B08 -> #080403, type #F7EFE3,
// accent #FF3D8B (PLASTIC), counter #6F8FA8 (the cold plant / Nifty).
'use strict';
(() => {
  const C = { g0: '#2A1610', g1: '#170B08', g2: '#080403', type: '#F7EFE3', accent: '#FF3D8B', counter: '#6F8FA8',
    typeRGB: '247,239,227', accentRGB: '255,61,139', counterRGB: '111,143,168', g1RGB: '23,11,8', g2RGB: '8,4,3', g0RGB: '42,22,16' };
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const cache = {};

  // sample the inside of a word set in a web font, in world coordinates (the DOM word uses line-height 1,
  // transform-origin 0 0 and transform scale(s), so canvas and DOM share one baseline)
  function glyphs(key, text, o) {
    if (cache[key]) return cache[key];
    const font = `${o.weight} ${o.fs}px ${o.family}`;
    if (!document.fonts || !document.fonts.check(font)) return null;
    const cv = document.createElement('canvas'), g = cv.getContext('2d');
    g.font = font; const m = g.measureText(text);
    const A = m.fontBoundingBoxAscent, D = m.fontBoundingBoxDescent, base = (o.fs - (A + D)) / 2 + A;
    const s = o.width ? o.width / m.width : (o.scale || 1);
    cv.width = Math.ceil(m.width) + 8; cv.height = o.fs;
    g.font = font; g.fillStyle = '#000'; g.fillText(text, 0, base);
    const data = g.getImageData(0, 0, cv.width, cv.height).data, step = o.step / s, pts = [];
    let top = 1e9, bot = -1e9;
    for (let y = step / 2; y < cv.height; y += step) for (let x = step / 2; x < cv.width; x += step) {
      if (data[(Math.floor(y) * cv.width + Math.floor(x)) * 4 + 3] > 140) { pts.push({ x: o.left + x * s, y: o.top + y * s, ux: x / m.width }); top = Math.min(top, y); bot = Math.max(bot, y) }
    }
    pts.forEach((p, i) => { p.uy = (p.y - (o.top + top * s)) / Math.max(1, (bot - top) * s); p.h = hash(i + key.length * 31) });
    return (cache[key] = { pts, s, w: m.width * s, h: o.fs * s, ink: [o.top + top * s, o.top + bot * s] });
  }

  // one sugar crystal: a lit facet and a shade facet, warm-rimmed
  function grain(g, x, y, size, rot, a, tint) {
    const c = Math.cos(rot), s = Math.sin(rot);
    g.setTransform(c, s, -s, c, x, y);
    g.globalAlpha = a;
    g.fillStyle = tint || C.type; g.fillRect(-size / 2, -size / 2, size, size);
    g.fillStyle = `rgba(${C.g1RGB},.28)`; g.fillRect(-size / 2, 0, size, size / 2);
    g.fillStyle = `rgba(${C.typeRGB},.9)`; g.fillRect(-size / 2, -size / 2, size * 0.42, size * 0.42);
  }

  // the pink pool: a filled body under a slow two-sine surface (the same function draws it in both shots, so the
  // hook's rising level and the vessel's level hand over without a seam)
  function poolTop(x, t, amp) { return amp * (Math.sin(x * 0.011 + t * 2.3) * 0.6 + Math.sin(x * 0.027 - t * 3.1) * 0.4) }
  function pool(g, y, t, amp, x0, x1, fill, bottom = 1920) {
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
    g.beginPath(); g.moveTo(x0, bottom);
    for (let x = x0; x <= x1 + 0.1; x += 12) g.lineTo(x, y + poolTop(x, t, amp));
    g.lineTo(x1, bottom); g.closePath();
    // a deep glossy body: hot pink only at the meniscus, sinking to a dark wine of accent over molasses
    const gr = g.createLinearGradient(0, y - 20, 0, y + 520);
    gr.addColorStop(0, fill); gr.addColorStop(0.12, `rgba(${C.accentRGB},.78)`); gr.addColorStop(0.5, `rgba(${C.accentRGB},.34)`); gr.addColorStop(1, `rgba(${C.accentRGB},.2)`);
    g.fillStyle = `rgba(${C.g1RGB},1)`; g.fill();
    g.fillStyle = gr; g.fill();
    // gloss: a soft cream band and the bright meniscus line
    g.beginPath();
    for (let x = x0; x <= x1 + 0.1; x += 12) { const yy = y + poolTop(x, t, amp); x === x0 ? g.moveTo(x, yy) : g.lineTo(x, yy) }
    g.strokeStyle = `rgba(${C.typeRGB},.55)`; g.lineWidth = 3; g.stroke();
  }

  E.SW = { C, hash, glyphs, grain, pool, poolTop };

  // ---------- background: molasses-deep (a syrup-dark world with a caramel glow off the upper-left edge) ----------
  E.background('molasses-deep', {
    build(el) {
      const cv = E.el(`<canvas width="540" height="960" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>`);
      el.appendChild(cv); el._g = cv.getContext('2d');
      const b = document.createElement('canvas'); b.width = 540; b.height = 960; const g = b.getContext('2d');
      const r = g.createRadialGradient(150, 250, 0, 170, 300, 900);
      r.addColorStop(0, C.g0); r.addColorStop(0.42, C.g1); r.addColorStop(1, C.g2);
      g.fillStyle = r; g.fillRect(0, 0, 540, 960);
      el._base = b;
    },
    render(el, t) {
      const g = el._g; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.drawImage(el._base, 0, 0);
      // slow syrup haze: three soft warm clouds drifting (linear drift is ambient, allowed)
      for (let i = 0; i < 3; i++) {
        const x = 270 + Math.sin(t * 0.13 + i * 2.1) * 220, y = 300 + i * 240 + Math.cos(t * 0.11 + i) * 60, rr = 260 + i * 40;
        const hz = g.createRadialGradient(x, y, 0, x, y, rr);
        hz.addColorStop(0, `rgba(${C.g0RGB},.55)`); hz.addColorStop(1, `rgba(${C.g0RGB},0)`);
        g.fillStyle = hz; g.fillRect(x - rr, y - rr, rr * 2, rr * 2);
      }
      // corner falloff back to the true black point
      const v = g.createRadialGradient(270, 420, 300, 270, 480, 760);
      v.addColorStop(0, `rgba(${C.g2RGB},0)`); v.addColorStop(1, `rgba(${C.g2RGB},.75)`);
      g.fillStyle = v; g.fillRect(0, 0, 540, 960);
    },
  });

  // ---------- caption-glaze: words settle down like syrup; the feeling word is glazed (pink while the plastic is hot,
  // slate once the plant is cold). In the hook (< 4.2 s) the on-screen type IS the subtitle, so the band stays empty.
  // On the explainer's lab-white print bed (PrintBed, 4.16-11.1 s) the words are set in its ink (color.json explainer.type).
  E.capStyle('caption-glaze', {
    build(c, i, el) {
      const settle = E.bez(.2, 0, 0, 1), pour = E.bez(.4, 0, .2, 1);
      // the silo window (S3 figures): reveal groups carry their first word's time, so the window opens at the group
      // that holds "₹2,000" (19.58), not at the spoken figure (critic s3-1: the figure leaked into the 19.4 s cue)
      const silo = a => a > 19.4 && a < 24.3;
      const ownedIn = (W, j) => {
        const w = W[j]; if (!w) return false;
        const fig = x => x && /\d/.test(x.t) && ((x.at > 5.2 && x.at < 11.1) || silo(x.at));
        return fig(w) || (/^Cr\b/.test(w.t) && silo(w.at) && (j === 0 || fig(W[j - 1])));   // the silo shows "₹2,000 Cr" whole: the unit goes too
      };
      const owned = j => ownedIn(ws, j);   // the vessel / the silo owns its figures (V10, one number one place)
      // a silo cue left with one visible word borrows the previous cue's last word ("last" + "year's"), and that
      // previous cue gives it up, so every line stays 2–5 words on one line
      const all = (E.tl && E.tl.captions) || [], vis = c => (c && c.words ? c.words.filter((w, j) => !ownedIn(c.words, j)) : []);
      const nxt = all[i + 1], prv = all[i - 1], src = c.words || [];
      const lone = c => c && c.words && c.words.length && silo(c.words[0].at) && vis(c).length === 1;
      const give = lone(nxt) && vis({ words: src }).length >= 3, take = lone(c) && prv && prv.words && prv.words.length;
      const ws = src.map(w => ({ ...w }));
      if (take) ws.unshift({ ...prv.words[prv.words.length - 1], sp: true, at: ws[0].at });
      if (give) { ws.pop(); if (ws.length) ws[ws.length - 1].sp = false }
      const hook = ws.length && ws[0].at < 4.2;
      const bed = ws.length && ws[0].at >= 4.1 && ws[0].at < 11.1, col = bed ? '#141A22' : C.type;
      const box = E.el(`<div style="position:absolute;left:0;right:0;bottom:46px;text-align:center;line-height:1.12;letter-spacing:-.02em"></div>`);
      const spans = ws.map((w, j) => {
        const k = !!w.k;
        const s = E.el(`<span style="display:inline-block;position:relative;white-space:pre;margin:0 ${k ? 6 : 0}px;font-family:${k ? "'Instrument Serif',serif" : 'Inter,sans-serif'};font-style:${k ? 'italic' : 'normal'};font-weight:${k ? 400 : 600};font-size:${k ? 66 : 50}px;color:${col}">${E.esc(w.t)}${w.sp || j < ws.length - 1 ? ' ' : ''}</span>`);   // a cue that spans a clause keeps its space ("makes. At")
        if (k) { const bar = E.el(`<i style="position:absolute;left:2px;right:10px;bottom:4px;height:9px;border-radius:5px;transform-origin:0 50%;z-index:-1"></i>`); s.appendChild(bar); s._bar = bar;
          bar.style.background = (w.at >= 8.4 && w.at < 11.1) ? C.counter : C.accent }
        box.appendChild(s); return s;
      });
      el.appendChild(box);
      // a figure the shot already shows is dropped from the line; the words after it wait and land together with the
      // next spoken word, so no preposition ever stands alone ("in" -> "in a")
      const hid = ws.findIndex((w, j) => owned(j));
      const held = j => (hid >= 0 && j === hid + 1 && ws[j + 1]) ? ws[j + 1].at : ws[j].at;
      return (t, o) => {
        if (hook) { box.style.opacity = 0; return }
        const out = o && o.out ? o.out : 0;
        box.style.opacity = 1 - out;
        ws.forEach((w, j) => {
          if (owned(j)) { spans[j].style.display = 'none'; return }   // the vessel owns the figure (one number, one place)
          const wa = held(j);
          const k = settle(E.P(t, wa - 0.12, wa + 0.04));            // critic v2-1: full ink by the time the word lands
          const s = spans[j];
          s.style.opacity = k; s.style.transform = `translateY(${(1 - k) * -16}px)`; s.style.filter = `blur(${(1 - k) * 6}px)`;
          if (s._bar) s._bar.style.transform = `scaleX(${pour(E.P(t, w.at + 0.06, w.at + 0.3))})`;
        });
      };
    },
  });
})();
