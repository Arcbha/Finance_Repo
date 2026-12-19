// fed-fomc-2027-schedule — the reel's world: a background, a caption style and shared helpers for its shots.
//   background 'fed-night'   : Washington after hours — a deep federal-blue marble ground, fluted pilasters drifting
//                              in parallax, faint marble veins, motes in one cold light from above, vignette.
//   capStyle 'caption-leaf'  : every phrase is a tear-off calendar leaf. It swings down on its brass binding rings
//                              (hinge at the top), its sense groups print on the paper on their spoken time, the
//                              emphasised word in italic serif; the next leaf tears it away.
'use strict';
(() => {
  const { P, eOut, eIO, lerp, css, esc } = E;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };

  // shared by the reel's shots: seeded hash, a soft radial light, a film-grain pass and a vignette (all deterministic)
  E.fed = {
    hash,
    glow(g, x, y, r, rgb, a) { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(1, `rgba(${rgb},0)`); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r) },
    vignette(g, a = .62) { const gr = g.createRadialGradient(540, 900, 380, 540, 900, 1250); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(0,0,0,${a})`); g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920) },
    grain(g, t, a = .05) {
      const f = Math.floor(t * 25);
      for (let i = 0; i < 520; i++) { const x = hash(i * 3.1 + f * 17.7) * 1080, y = hash(i * 7.3 + f * 3.9) * 1920, v = hash(i + f) > .5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},${a})`; g.fillRect(x, y, 2, 2) }
    },
    canvas(parent, before) { const cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>`); before ? parent.insertBefore(cv, before) : parent.appendChild(cv); return [cv, cv.getContext('2d')] },
    // the scene's own focus-pull in and out (layer level, so the camera never sees a seam)
    pull(layer, t, T, N) { const a = eOut(P(t, T - 0.05, T + 0.4)), z = P(t, N, N + 0.42); css(layer, { opacity: a * (1 - z), filter: `blur(${(1 - a) * 16 + z * 16}px)` }) },
  };

  // ---------------------------------------------------------------- background
  E.background('fed-night', {
    build(el) {
      el.innerHTML = '';
      const [cv, g] = E.fed.canvas(el); this.g = g;
      // marble veins: a few long seeded bezier strands across a 1400px-wide slab (drifts sideways)
      this.veins = Array.from({ length: 14 }, (_, i) => {
        const y0 = hash(i * 5.1) * 2100 - 90, pts = [];
        for (let k = 0; k <= 6; k++) pts.push([-160 + k * 260, y0 + (hash(i * 9 + k) - .5) * 300 + k * (hash(i) - .5) * 90]);
        return { pts, w: .6 + hash(i * 2.2) * 1.6, a: .025 + hash(i * 4.4) * .05 };
      });
      this.motes = Array.from({ length: 70 }, (_, i) => ({ x: hash(i * 1.7) * 1080, y: hash(i * 2.9) * 1920, r: .8 + hash(i * 3.3) * 2.2, s: 4 + hash(i * 6.1) * 10, ph: hash(i * 8.8) * 6.28 }));
    },
    render(el, t) {
      const g = this.g;
      const bg = g.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, 'rgb(12,30,54)'); bg.addColorStop(.55, 'rgb(7,17,33)'); bg.addColorStop(1, 'rgb(3,8,17)');
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      // fluted pilasters, slow parallax drift (two depths)
      for (let d = 0; d < 2; d++) {
        const sp = d ? 520 : 360, off = (t * (d ? 6 : 3)) % sp, a = d ? .055 : .035, w = d ? 120 : 80;
        for (let x = -sp + off; x < 1080 + sp; x += sp) {
          const gr = g.createLinearGradient(x, 0, x + w, 0);
          gr.addColorStop(0, 'rgba(150,190,235,0)'); gr.addColorStop(.35, `rgba(150,190,235,${a})`); gr.addColorStop(.5, `rgba(210,230,255,${a * 1.5})`); gr.addColorStop(.65, `rgba(150,190,235,${a})`); gr.addColorStop(1, 'rgba(150,190,235,0)');
          g.fillStyle = gr; g.fillRect(x, 0, w, 1920);
          for (let f = 1; f < 4; f++) { g.fillStyle = `rgba(0,0,0,${a * .9})`; g.fillRect(x + f * w / 4 - 1, 0, 2, 1920) }
        }
      }
      // veins
      const vx = -(t * 5) % 260;
      g.save(); g.translate(vx, 0);
      for (const v of this.veins) {
        g.strokeStyle = `rgba(200,220,245,${v.a})`; g.lineWidth = v.w; g.beginPath(); g.moveTo(v.pts[0][0], v.pts[0][1]);
        for (let k = 1; k < v.pts.length; k++) { const p = v.pts[k - 1], q = v.pts[k]; g.quadraticCurveTo(p[0] + 130, p[1], (p[0] + q[0]) / 2 + 65, (p[1] + q[1]) / 2) }
        g.stroke();
      }
      g.restore();
      // one cold light from above + a low brass bounce
      E.fed.glow(g, 540, -160, 1300, '120,170,235', .30);
      E.fed.glow(g, 880, 1900, 900, '214,170,96', .10);
      // motes in the light
      for (const m of this.motes) {
        const y = (m.y - t * m.s + 1920 * 4) % 1920, x = m.x + Math.sin(t * .4 + m.ph) * 14, a = .10 + .22 * Math.max(0, 1 - y / 1300);
        g.fillStyle = `rgba(220,235,255,${a})`; g.beginPath(); g.arc(x, y, m.r, 0, 6.283); g.fill();
      }
      E.fed.vignette(g, .66); E.fed.grain(g, t, .035);
    },
  });

  // ---------------------------------------------------------------- caption style: tear-off calendar leaf
  E.capStyle('caption-leaf', {
    build(c, i, el) {
      const right = i % 2 === 1, toks = c.words;
      const fig = w => /\d/.test(w.t);
      const span = (w, j) => {
        const key = !!w.k && !fig(w);
        const tone = w.k === '_' ? E.T.loss : w.k === '^' ? E.T.gain : w.k ? E.T.accent : E.T.ink;
        const st = key ? `font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;font-size:80px;letter-spacing:-.01em;color:${tone};line-height:.9`
                       : `font-weight:${w.k ? 650 : 560};font-size:${w.k ? 50 : 44}px;letter-spacing:-.022em;color:${w.k ? tone : E.T.ink}`;
        return `<span class="lw" data-j="${j}" style="display:inline-block;white-space:pre;${st}">${esc(w.t)}${w.sp ? ' ' : ''}</span>`;
      };
      const tilt = (hash(i * 3.7) - .5) * 2.4;
      el.innerHTML = `<div class="leafwrap" style="position:absolute;${right ? 'right:6px' : 'left:6px'};bottom:16px;max-width:790px;perspective:900px">
        <div class="leaf" style="position:relative;transform-origin:50% 0;transform:rotate(${tilt}deg)">
          <div style="position:relative;height:26px;border-radius:12px 12px 0 0;background:linear-gradient(180deg,rgb(22,40,74),rgb(11,23,48));box-shadow:inset 0 -2px 0 rgba(0,0,0,.35)">
            ${[0.22, 0.5, 0.78].map(f => `<div style="position:absolute;left:${f * 100}%;top:-14px;width:16px;height:30px;margin-left:-8px;border-radius:8px;border:3px solid rgb(214,178,106);background:transparent;box-shadow:0 2px 4px rgba(0,0,0,.4)"></div>`).join('')}
          </div>
          <div class="page" style="position:relative;padding:14px 30px 20px;border-radius:0 0 10px 10px;background:linear-gradient(180deg,rgb(251,250,245) 0%,rgb(241,238,229) 100%);box-shadow:0 26px 50px rgba(0,0,0,.5),0 4px 10px rgba(0,0,0,.25);line-height:1.12">
            <div class="perf" style="position:absolute;left:0;right:0;top:0;height:2px;background:repeating-linear-gradient(90deg,rgba(13,18,34,.18) 0 6px,transparent 6px 12px)"></div>
            ${toks.map(span).join('')}
          </div>
        </div></div>`;
      const leaf = el.querySelector('.leaf'), spans = [...el.querySelectorAll('.lw')];
      const t0 = toks[0].at, dir = right ? 1 : -1;
      return (t, o) => {
        const k = eOut(P(t, t0 - 0.08, t0 + 0.36));
        // swings down on its rings, then the next leaf tears it away (falls a little, turns)
        const out = o.out || 0;
        css(leaf, { transform: `rotate(${tilt + dir * out * 7}deg) translateY(${out * 40}px) rotateX(${(1 - k) * -78}deg)`, opacity: String(Math.min(1, k * 1.4)) });
        spans.forEach((s, j) => {
          const w = toks[j], key = s.style.fontStyle === 'italic', q = eOut(P(t, w.at - 0.04, w.at + (key ? 0.3 : 0.2)));
          css(s, { opacity: String(q), filter: `blur(${(1 - q) * (key ? 10 : 6)}px)`, transform: `scale(${lerp(key ? 1.1 : 1.04, 1, q)})`, transformOrigin: '0 80%' });
        });
      };
    },
  });
})();
