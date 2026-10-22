// varmora-granito-q2 — reel look: the glazed-floor background and the 'kiln' signature subtitle.
//   glaze-floor: the canvas is a floor of large-format vitrified tiles seen from above — hairline grout, faint marble
//                veins, a slow diagonal drift, and a broad specular sheen that rakes across the glaze every ~9 s.
//   kiln:        words leave the kiln. Each sense group rolls in from the left along a conveyor of turning roller dots,
//                arrives burnt-orange hot and cools to ink in ~0.8 s; a heat line under the words is hot at the newest
//                word and cooled behind it; the emphasised word keeps some heat.
'use strict';
(() => {
  const TILE = 300, PER = 4, PAT = TILE * PER;            // 4×4 tiles per pattern block, wraps seamlessly
  const hash = n => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x) };

  E.background('glaze-floor', {
    build(el) {
      const cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1920;
      cv.style.cssText = 'position:absolute;left:0;top:0;width:1080px;height:1920px';
      el.appendChild(cv); el._cv = cv;
      // pattern block: tiles with a faint tonal shift, marble veins, hairline grout — drawn once, deterministic
      const pc = document.createElement('canvas'); pc.width = PAT; pc.height = PAT; const g = pc.getContext('2d');
      const ink = E.rgb('inkRGB');
      for (let r = 0; r < PER; r++) for (let c = 0; c < PER; c++) {
        const i = r * PER + c, x = c * TILE, y = r * TILE;
        g.fillStyle = `rgba(${ink},${(0.006 + hash(i) * 0.018).toFixed(3)})`; g.fillRect(x, y, TILE, TILE);
        g.save(); g.beginPath(); g.rect(x, y, TILE, TILE); g.clip();
        for (let v = 0; v < 3; v++) {                       // marble veins: long soft curves across the tile
          const s = i * 7 + v * 3, y0 = y + hash(s) * TILE, y1 = y + hash(s + 1) * TILE;
          g.beginPath(); g.moveTo(x - 10, y0);
          g.bezierCurveTo(x + TILE * .33, y0 + (hash(s + 2) - .5) * 160, x + TILE * .66, y1 + (hash(s + 4) - .5) * 160, x + TILE + 10, y1);
          g.strokeStyle = `rgba(${ink},${(0.028 + hash(s + 5) * 0.03).toFixed(3)})`; g.lineWidth = 0.8 + hash(s + 6) * 1.6; g.stroke();
        }
        g.restore();
      }
      g.strokeStyle = `rgba(${ink},.075)`; g.lineWidth = 2;
      for (let k = 0; k <= PER; k++) { g.beginPath(); g.moveTo(k * TILE, 0); g.lineTo(k * TILE, PAT); g.stroke(); g.beginPath(); g.moveTo(0, k * TILE); g.lineTo(PAT, k * TILE); g.stroke() }
      el._pat = pc;
    },
    render(el, t) {
      const g = el._cv.getContext('2d'), C = E.T.canvas;
      const bg = g.createRadialGradient(540, 730, 60, 540, 730, 1500);
      bg.addColorStop(0, C[0]); bg.addColorStop(0.55, C[1]); bg.addColorStop(1, C[2]);
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      const ox = -((t * 6) % PAT), oy = -((t * 3.5) % PAT);   // slow diagonal drift, felt not seen
      for (let x = ox; x < 1080; x += PAT) for (let y = oy; y < 1920; y += PAT) g.drawImage(el._pat, x, y);
      // specular sheen raking across the glaze: a broad soft band on the diagonal, one pass every 9 s
      const ph = (t / 9) % 1, c = -900 + ph * 3800;
      const sh = g.createLinearGradient(c - 420, c * 0.55 - 420, c + 420, c * 0.55 + 420);
      sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(0.5, 'rgba(255,255,255,.30)'); sh.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = sh; g.fillRect(0, 0, 1080, 1920);
      // a soft vignette keeps the eye on the column
      const vg = g.createRadialGradient(478, 860, 500, 478, 860, 1300);
      vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, `rgba(${E.T.shadowRGB},.10)`);
      g.fillStyle = vg; g.fillRect(0, 0, 1080, 1920);
    },
  });

  E.capStyle('kiln', {
    build(c, i, el) {
      const right = i % 2 === 1, toks = c.words || [];
      const box = E.el(`<div style="position:absolute;${right ? 'right:0;text-align:right' : 'left:0;text-align:left'};bottom:46px;max-width:817px;line-height:1.14;letter-spacing:-.022em"></div>`);
      // over a full-frame photo the cue sits on a dark glaze plate that grows with the words (never empty)
      const plate = E.el(`<div style="position:absolute;left:0;top:-14px;bottom:-44px;width:0;border-radius:14px;background:rgba(24,12,6,.66);box-shadow:0 12px 30px rgba(0,0,0,.25);opacity:0"></div>`);
      box.appendChild(plate);
      const spans = toks.map(w => {
        const s = document.createElement('span');
        s.textContent = w.t + (w.sp ? ' ' : '');
        s.style.cssText = `position:relative;display:inline-block;white-space:pre;font-size:${w.k ? 62 : 52}px;font-weight:${w.k ? 650 : 600};opacity:0`;
        box.appendChild(s); return s;
      });
      const heat = E.el(`<div style="position:absolute;left:0;bottom:-12px;height:4px;width:0;border-radius:2px"></div>`);
      const rail = E.el(`<div style="position:absolute;left:0;right:0;bottom:-30px;height:10px;opacity:0"></div>`);
      box.append(heat, rail); el.appendChild(box);
      const t0 = toks.length ? toks[0].at : c.in;
      return (t, { mode, col, glow }) => {
        const light = mode === 'light';
        let reach = 0;
        toks.forEach((w, j) => {
          const s = spans[j], a = w.at, k = E.eOut(E.P(t, a - 0.04, a + 0.28));
          const cool = E.P(t, a + 0.1, a + 0.9), h = w.k ? Math.max(0.42, 1 - cool) : 1 - cool;
          const base = w.k === '_' ? col[2] : w.k === '^' ? col[3] : w.k ? col[1] : col[0];
          const hot = Math.round(h * 72);
          E.css(s, {
            opacity: k, transform: `translateX(${((1 - k) * -22).toFixed(1)}px)`, filter: `blur(${((1 - k) * 8).toFixed(1)}px)`,
            color: `color-mix(in srgb, ${E.T.accentHi} ${hot}%, ${base})`,
            textShadow: `${glow}, 0 0 ${Math.round(4 + 18 * h)}px rgba(${E.T.accentRGB},${(0.62 * h * k).toFixed(2)})`,
          });
          if (k > 0.02) reach = Math.max(reach, s.offsetLeft + s.offsetWidth * k);
        });
        const cold = light ? `rgba(${E.T.inkRGB},.22)` : 'rgba(255,255,255,.32)';
        const left = spans.length ? Math.min(...spans.map(s => s.offsetLeft)) : 0;
        E.css(heat, { left: left + 'px', width: Math.max(0, reach - left) + 'px', background: `linear-gradient(90deg, ${cold}, rgba(${E.T.accentRGB},.95))`, boxShadow: `0 0 12px rgba(${E.T.accentRGB},.55)` });
        const bf = Math.min(1, Number(E.frame.brollFull) || 0);
        E.css(plate, { left: (left - 24) + 'px', width: Math.max(0, reach - left + 48) + 'px', opacity: reach > 0 ? bf.toFixed(3) : 0 });
        const rc = light ? `rgba(${E.T.inkRGB},.30)` : 'rgba(255,255,255,.40)';
        E.css(rail, {
          opacity: (E.eOut(E.P(t, t0 - 0.1, t0 + 0.3)) * 0.9).toFixed(3),
          background: `radial-gradient(circle at 5px 5px, ${rc} 3px, transparent 3.6px) ${((t * 46) % 22).toFixed(1)}px 0/22px 10px repeat-x`,
        });
      };
    },
  });
})();
