// board.js — the reel's A-roll world for amd-google-epyc-rally: "inside the machine".
//   E.background('wafer-board'): a near-black blue-graphite circuit board seen from above — faint routed traces on a 128 px
//     grid (straight runs, 45° chamfered bends, vias and pads), a die/scribe grid every 512 px, a slow violet→teal silicon
//     sheen drifting across, vignette and grain. The board is ONE world: it scrolls with the story (E.amdS), so the hook's
//     tilt and the trace-whip into the second frames move the ground itself — no seam, no cut.
//   E.amdS(t): world scroll in px, a pure function of t, resolved from the shot anchors in the timeline
//     (LithoHook "it" → tilt 290 px, heavy curve · TpuPick "in" → whip 1500 px, whip curve).
//   E.amdTrace(g, pts, k, opts): draws the lit part of a routed trace (arc-length k 0..1) with a hot head.
//   E.capStyle('laser-etch'): the signature subtitle — the caption is the headline at the top (T39); each 2–3-word group
//     is laser-etched into the board: a gain-green laser dot runs the baseline and burns the word in left→right (hot mint
//     → cool ink); a key word sits in a chip-package outline (hairline, pin ticks, pin-1 dot). Hidden while the
//     kinetic-type section speaks (LithoHook + TpuPick: the type IS the subtitle there, T29 no echo).
'use strict';
(() => {
  const { P, lerp, css } = E, B = E.bez;
  const heavy = B(.65, 0, .3, 1), whip = B(.8, 0, .2, 1), ease = B(.25, .1, .25, 1), fade = B(.4, 0, .2, 1), settle = B(.08, .55, .2, 1);
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };

  // ---- the world clock: tilt + whip, resolved from the timeline once
  let geo = null;
  E.amdGeo = () => {
    if (geo) return geo;
    const sh = (E.tl && E.tl.shots) || [], h = sh.find(s => s.type === 'LithoHook'), q = sh.find(s => s.type === 'TpuPick');
    const qi = q ? sh.indexOf(q) : -1, nx = qi >= 0 ? sh[qi + 1] : null;
    geo = { t0: h && h.at.it != null ? h.at.it + .05 : 2.4, tilt: 290, w0: q ? q.at.in : 4.8, whip: 1500, kineticEnd: nx ? nx.at.in : (q ? q.at.in + 5 : 9.8) };
    geo.off = geo.tilt + geo.whip;
    return geo;
  };
  E.amdS = t => { const g = E.amdGeo(); return g.tilt * heavy(P(t, g.t0, g.t0 + .42)) + g.whip * whip(P(t, g.w0, g.w0 + .32)) };

  // ---- routed trace helper: pts in screen px; k = drawn fraction (arc length); head glows; body cools from mint to green
  E.amdTrace = (g, pts, k, o = {}) => {
    if (k <= 0 || pts.length < 2) return null;
    const G = E.T.gainRGB, seg = [];
    let L = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d }
    const reach = L * Math.min(1, k);
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    g.strokeStyle = `rgba(${o.rgb || G},${(o.a ?? .55).toFixed(3)})`; g.lineWidth = o.w || 3;
    if (o.glow) { g.shadowColor = `rgba(${G},.8)`; g.shadowBlur = o.glow }
    g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
    let acc = 0, head = pts[0];
    for (let i = 1; i < pts.length; i++) {
      const d = seg[i - 1];
      if (acc + d >= reach) { const u = (reach - acc) / d; head = [lerp(pts[i - 1][0], pts[i][0], u), lerp(pts[i - 1][1], pts[i][1], u)]; g.lineTo(head[0], head[1]); break }
      g.lineTo(pts[i][0], pts[i][1]); acc += d; head = pts[i];
    }
    g.stroke(); g.restore();
    return head;
  };
  // point at arc fraction k along a polyline
  E.amdAlong = (pts, k) => {
    let L = 0; const seg = [];
    for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d }
    let r = L * Math.max(0, Math.min(1, k)), i = 0;
    while (i < seg.length - 1 && r > seg[i]) { r -= seg[i]; i++ }
    const u = seg[i] ? r / seg[i] : 0;
    return [lerp(pts[i][0], pts[i + 1][0], u), lerp(pts[i][1], pts[i + 1][1], u)];
  };

  // ---- background: the board
  const CELL = 128;
  const cellType = (i, j) => { const h = H(i * 7.31 + j * 19.17); return h < .26 ? 0 : h < .44 ? 1 : h < .60 ? 2 : h < .86 ? 3 : 4 };
  E.background('wafer-board', {
    build(el) {
      el.style.background = 'radial-gradient(120% 75% at 50% 42%,rgb(19,22,34) 0%,rgb(10,12,19) 52%,rgb(5,6,10) 100%)';
      el.innerHTML = `<canvas class="abs bd" data-asset="circuit-board" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>
        <div class="abs sh" style="left:-700px;top:-400px;width:2400px;height:900px;transform-origin:50% 50%;background:linear-gradient(90deg,rgba(120,90,220,0) 0%,rgba(120,90,220,.07) 38%,rgba(60,190,200,.06) 55%,rgba(60,190,200,0) 80%);filter:blur(30px)"></div>
        <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(115% 85% at 50% 46%,rgba(0,0,0,0) 52%,rgba(0,0,0,.7) 100%)"></div>
        <canvas class="abs gr" width="270" height="480" style="left:0;top:0;width:1080px;height:1920px;opacity:.06;image-rendering:pixelated"></canvas>`;
      el._g = el.querySelector('.bd').getContext('2d');
      el._sh = el.querySelector('.sh');
      const gr = el.querySelector('.gr').getContext('2d'); el._gr = gr; el._img = gr.createImageData(270, 480);
    },
    render(el, t) {
      const g = el._g, S = E.amdS(t);
      g.clearRect(0, 0, 1080, 1920);
      // die / scribe grid (every 512 px of world)
      g.strokeStyle = 'rgba(150,165,215,.045)'; g.lineWidth = 2;
      for (let y = -((S % 512) + 512) % 512; y < 1920; y += 512) { g.beginPath(); g.moveTo(0, y); g.lineTo(1080, y); g.stroke() }
      for (let x = 28; x < 1080; x += 512) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 1920); g.stroke() }
      // routed traces, one decision per 128 px cell of world (a pure function of the world position)
      const j0 = Math.floor(S / CELL) - 1, j1 = j0 + Math.ceil(1920 / CELL) + 2;
      g.lineCap = 'round'; g.lineJoin = 'round';
      for (let j = j0; j <= j1; j++) for (let i = 0; i < 9; i++) {
        const ty = cellType(i, j); if (!ty) continue;
        const x0 = i * CELL - 16, y0 = j * CELL - S, cx = x0 + 64, cy = y0 + 64, h = H(i * 3.7 + j * 5.3);
        g.strokeStyle = `rgba(165,178,220,${(.05 + .035 * h).toFixed(3)})`; g.lineWidth = h > .7 ? 3 : 2;
        g.beginPath();
        if (ty === 1) { g.moveTo(cx, y0); g.lineTo(cx, y0 + CELL) }                                  // vertical run
        else if (ty === 2) { g.moveTo(x0, cy); g.lineTo(x0 + CELL, cy) }                             // horizontal run
        else if (ty === 3) {                                                                         // chamfered bend
          const r = h > .5; g.moveTo(cx, y0); g.lineTo(cx, cy - 22); g.lineTo(r ? cx + 22 : cx - 22, cy); g.lineTo(r ? x0 + CELL : x0, cy);
        } else { g.moveTo(cx - 40, cy + 30); g.lineTo(cx - 10, cy); g.lineTo(cx + 40, cy) }        // stub to a pad
        g.stroke();
        if (ty === 4 || h > .82) {                                                                   // via / pad
          g.strokeStyle = `rgba(175,188,230,${(.09 + .05 * h).toFixed(3)})`; g.lineWidth = 2;
          g.beginPath(); g.arc(ty === 4 ? cx + 46 : cx, cy, 6, 0, 6.2832); g.stroke();
        }
      }
      // silicon sheen drifts (ambient: linear by design), grain
      css(el._sh, { transform: `rotate(-24deg) translateX(${(-260 + 34 * t) % 900}px) translateY(${(-S * .15) % 600}px)` });
      const f = Math.floor(t * 25), d = el._img.data;
      for (let i = 0; i < d.length; i += 4) { const v = H(i * .37 + f * 91.7) * 255; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255 }
      el._gr.putImageData(el._img, 0, 0);
    },
  });

  // ---- signature subtitle: laser-etch (top headline)
  const FOLLOW = [0, .05, .11, .15, .22];
  E.capStyle('laser-etch', {
    build(c, i, el) {
      const g0 = E.amdGeo();
      if (c.out <= g0.kineticEnd + .01) return () => { el.style.opacity = 0; el.style.display = 'none' };
      css(el, { top: '-968px', height: '170px' });
      const G = E.T.gainRGB;
      let rank = 0; const rk = c.words.map((w, j) => (rank = j && w.at === c.words[j - 1].at ? rank + 1 : 0));
      const html = c.words.map(w => {
        const key = !!w.k;
        const box = key ? `<span class="bx" style="position:absolute;left:-12px;right:-12px;top:4%;bottom:0;border-radius:7px;box-shadow:inset 0 0 0 2px rgba(${G},.9);transform-origin:0 50%">
            ${[.2, .4, .6, .8].map(x => `<span style="position:absolute;left:${x * 100}%;top:-9px;width:3px;height:7px;background:rgba(${G},.85)"></span><span style="position:absolute;left:${x * 100}%;bottom:-9px;width:3px;height:7px;background:rgba(${G},.85)"></span>`).join('')}
            <span style="position:absolute;left:7px;top:7px;width:6px;height:6px;border-radius:3px;background:rgba(${G},.95)"></span></span>` : '';
        return `<span class="w" style="position:relative;display:inline-block;margin:0 ${key ? 16 : 0}px;padding:2px 2px 6px;font-size:46px;font-weight:600;letter-spacing:-.015em;color:var(--ink)">${box}<span class="tx" style="position:relative;display:inline-block">${E.esc(w.t)}</span><span class="lz" style="position:absolute;top:58%;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:5px;background:#fff;box-shadow:0 0 8px 3px rgba(${G},.95),0 0 22px 8px rgba(${G},.45);opacity:0"></span></span>${w.sp ? ' ' : ''}`;
      }).join('');
      el.innerHTML = `<div style="position:absolute;left:0;top:0;width:817px;text-align:center;line-height:1.22;text-shadow:0 2px 18px rgba(0,0,0,.6)">${html}</div>`;
      const ws = [...el.querySelectorAll('.w')].map((s, j) => {
        const w = c.words[j], n = w.t.length;
        return { s, w, tx: s.querySelector('.tx'), lz: s.querySelector('.lz'), bx: s.querySelector('.bx'), at: w.at + FOLLOW[Math.min(rk[j], 4)], dur: Math.min(.24, .07 + .019 * n) };
      });
      const groups = [...new Set(c.words.map(w => w.at))];
      return t => {
        ws.forEach(o => {
          const u = t - o.at, k = ease(P(u, 0, o.dur)), hot = 1 - fade(P(u, o.dur, o.dur + .3));
          const nextG = groups.find(gg => gg > o.w.at), old = nextG !== undefined ? fade(P(t, nextG, nextG + .18)) : 0;
          o.s.style.opacity = u < -.001 ? 0 : 1;
          o.tx.style.clipPath = `inset(-20% ${((1 - k) * 100).toFixed(1)}% -20% 0)`;
          const ink = o.w.k ? 1 : lerp(1, .62, old);
          o.tx.style.color = `rgba(${Math.round(lerp(243, 214, hot))},${Math.round(lerp(243, 255, hot))},${Math.round(lerp(239, 232, hot))},${ink.toFixed(3)})`;
          o.tx.style.textShadow = hot > .02 ? `0 0 ${(14 * hot).toFixed(1)}px rgba(${G},${(.7 * hot).toFixed(3)}),0 2px 18px rgba(0,0,0,.6)` : '0 2px 18px rgba(0,0,0,.6)';
          css(o.lz, { left: `${(k * 100).toFixed(1)}%`, opacity: (u > 0 && u < o.dur + .04 ? 1 - P(u, o.dur, o.dur + .04) : 0).toFixed(3) });
          if (o.bx) { const b = settle(P(u, o.dur * .5, o.dur * .5 + .22)); css(o.bx, { transform: `scaleX(${b.toFixed(4)})`, opacity: (b > 0 ? 1 : 0) }) }
        });
      };
    },
  });
})();
