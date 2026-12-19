// Orbit — this reel's own vocabulary beyond shots (P13): a launch-webcast world for SpaceX.
//   E.background('orbit-deck')     deep-space canvas: three parallax star layers, an Earth limb that sinks and curves as the
//                                   reel "gains altitude", an altitude ladder on the right margin; at every shot handover the
//                                   stars streak sideways (the star-streak handover).
//   E.object('starlink-shells')     FieldFigure texture: a faint globe ringed by orbital planes with satellite trains running
//                                   along them; one shell draws in per beat, more planes fill in as the figure lands.
//   E.capStyle('telemetry')         webcast lower third: LIVE pip + mission clock (T+mm:ss.d), an accent rule that grows with
//                                   the words, each word locking in from a scrambled readout.
//   E.capStyle('events')            flight-event track: words sit on a timeline rail like MAX-Q / MECO, each dot lights and the
//                                   rail fills as the word is spoken, its T+ time stamped above.
// Pure functions of t only (seeded hash, no randomness).
'use strict';
(() => {
  const { P, eOut, eIO, lerp, clamp, css, esc } = E;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };

  // ---------------------------------------------------------------- background: orbit-deck
  const STARS = Array.from({ length: 260 }, (_, i) => ({
    x: hash(i) * 1080, y: hash(i + 500) * 1920, d: [0.35, 0.6, 1][i % 3], r: 0.7 + hash(i + 900) * (i % 3 === 2 ? 1.7 : 1.0),
    a: 0.22 + hash(i + 1300) * 0.5, f: 0.6 + hash(i + 1700) * 1.8, ph: hash(i + 2100) * 6.28,
  }));
  let bgc, bg;
  E.background('orbit-deck', {
    build(el) {
      bgc = E.el(`<canvas width="1080" height="1920" style="position:absolute;inset:0"></canvas>`); el.appendChild(bgc); bg = bgc.getContext('2d');
    },
    render(el, t) {
      const g = bg, ink = E.T.inkRGB, acc = E.T.accentRGB, D = E.tl.duration || 30;
      const base = g.createRadialGradient(540, 700, 60, 540, 900, 1500);
      base.addColorStop(0, E.T.canvas[0]); base.addColorStop(0.55, E.T.canvas[1]); base.addColorStop(1, E.T.canvas[2]);
      g.fillStyle = base; g.fillRect(0, 0, 1080, 1920);
      // star-streak handover: every shot change pans the starfield; speed → streak length
      const cuts = (E.tl.shots || []).slice(1).map(s => s.at.in);
      let pan = 0, vel = 0;
      for (const a of cuts) { pan += eIO(P(t, a - 0.2, a + 0.35)); const u = P(t, a - 0.2, a + 0.35); vel = Math.max(vel, u > 0 && u < 1 ? Math.sin(Math.PI * u) : 0) }
      for (const s of STARS) {
        const x = ((s.x - t * 14 * s.d - pan * 260 * s.d) % 1080 + 1080) % 1080, y = s.y + Math.sin(t * 0.07 + s.ph) * 6 * s.d;
        const al = s.a * (0.7 + 0.3 * Math.sin(t * s.f + s.ph)), L = vel * 90 * s.d;
        if (L > 1.5) { g.strokeStyle = `rgba(${ink},${al * 0.8})`; g.lineWidth = s.r * 1.4; g.beginPath(); g.moveTo(x, y); g.lineTo(x + L, y); g.stroke() }
        else { g.fillStyle = `rgba(${ink},${al})`; g.beginPath(); g.arc(x, y, s.r, 0, 6.2832); g.fill() }
      }
      // Earth limb: sinks and curves harder as the reel climbs
      const k = eIO(P(t, 0, D)), R = lerp(3600, 2300, k), top = lerp(1600, 1770, k), cy = top + R;
      const body = g.createLinearGradient(0, top, 0, 1920); body.addColorStop(0, 'rgba(6,7,9,.92)'); body.addColorStop(1, 'rgba(2,2,3,1)');
      g.fillStyle = body; g.beginPath(); g.arc(540, cy, R, 0, 6.2832); g.fill();
      g.save(); g.shadowColor = `rgba(${acc},.55)`; g.shadowBlur = 40;
      g.strokeStyle = `rgba(${acc},.6)`; g.lineWidth = 3; g.beginPath(); g.arc(540, cy, R, Math.PI * 1.25, Math.PI * 1.75); g.stroke(); g.restore();
      const haze = g.createLinearGradient(0, top - 90, 0, top + 6); haze.addColorStop(0, `rgba(${acc},0)`); haze.addColorStop(1, `rgba(${acc},.11)`);
      g.fillStyle = haze; g.fillRect(0, top - 90, 1080, 96);
      // city lights drifting along the night side
      for (let i = 0; i < 70; i++) {
        const u = ((hash(i + 40) * 1.6 - 0.3 + t * 0.006) % 1.3) - 0.15, ang = Math.PI * (1.36 + u * 0.28), rr = R - 14 - hash(i + 77) * 70;
        const x = 540 + Math.cos(ang) * rr, y = cy + Math.sin(ang) * rr; if (y > 1920) continue;
        g.fillStyle = `rgba(255,214,150,${0.18 + 0.25 * hash(i + 11)})`; g.fillRect(x, y, 2, 2);
      }
      // altitude ladder on the right margin (outside the safe zone): ticks scroll down as altitude rises
      // NextDayClock: the ladder drops a notch (altitude lost) on its clock word, the marker flashes loss red
      let drop = 0, red = 0;
      for (const s of (E.tl.shots || []).filter(s => s.type === 'NextDayClock')) { drop += eIO(P(t, s.at.clock, s.at.clock + 0.5)); red = Math.max(red, P(t, s.at.clock, s.at.clock + 0.15) * (1 - P(t, s.at.clock + 1.2, s.at.clock + 1.8))) }
      const step = 36, off = ((t * 22 + pan * 40 - drop * 180) % step + step) % step;
      for (let j = -1; j < 1920 / step + 1; j++) {
        const y = j * step + off, major = ((j - Math.floor((t * 22 + pan * 40 - drop * 180) / step)) % 5 + 5) % 5 === 0;
        g.fillStyle = `rgba(${ink},${major ? 0.16 : 0.08})`; g.fillRect(1052 - (major ? 22 : 10), y, major ? 22 : 10, 2);
      }
      g.fillStyle = red > 0.01 ? `rgba(${E.T.lossRGB},${0.5 + 0.5 * red})` : `rgba(${acc},.5)`; g.beginPath(); g.moveTo(1022, 960); g.lineTo(1008, 952); g.lineTo(1008, 968); g.fill();
    },
  });

  // ---------------------------------------------------------------- texture: starlink-shells
  const PLANES = Array.from({ length: 12 }, (_, i) => ({
    inc: (-58 + i * 10.5) * Math.PI / 180, rx: 330 + (i % 4) * 70, w: (0.32 + (i % 3) * 0.07) * (i % 2 ? -1 : 1), ph: hash(i + 60) * 6.28,
  }));
  E.object('starlink-shells', {
    inside(g, t, a) {
      const [c0, c1, c2] = E.T.cellsBg, cl = E.T.cells, C = [478, 830];
      const bgr = g.createRadialGradient(C[0], C[1], 80, C[0], C[1], 1300); bgr.addColorStop(0, c0); bgr.addColorStop(0.55, c1); bgr.addColorStop(1, c2);
      g.fillStyle = bgr; g.fillRect(0, 0, 1080, 1920);
      // the globe: a disc with drifting meridians
      const RG = 250;
      g.fillStyle = `rgba(${cl},.10)`; g.beginPath(); g.arc(C[0], C[1], RG, 0, 6.2832); g.fill();
      g.strokeStyle = `rgba(${cl},.22)`; g.lineWidth = 2; g.stroke();
      g.lineWidth = 1.4; g.strokeStyle = `rgba(${cl},.12)`;
      for (let m = 0; m < 6; m++) { const ph = ((m / 6 + t * 0.03) % 1) * Math.PI; g.beginPath(); g.ellipse(C[0], C[1], Math.abs(Math.cos(ph)) * RG, RG, 0, 0, 6.2832); g.stroke() }
      for (let l = -2; l <= 2; l++) { const yy = C[1] + l * RG * 0.36, hw = Math.sqrt(RG * RG - (l * RG * 0.36) ** 2); g.beginPath(); g.ellipse(C[0], yy, hw, hw * 0.12, 0, 0, 6.2832); g.stroke() }
      // orbital planes: 5 on arrival, filling to 12 as the figure lands; each draws in along the sweep
      const shown = lerp(4, 9, a.density), co = Math.cos, si = Math.sin;
      
      PLANES.forEach((pl, i) => {
        const vis = clamp(shown - i, 0, 1); if (vis <= 0) return;
        const draw = clamp(a.sweep * 1.6 - i * 0.06, 0, 1) * (i < 5 ? 1 : eOut(vis)); if (draw <= 0) return;
        const ry = pl.rx * 0.26;
        g.save(); g.translate(C[0], C[1]); g.rotate(pl.inc);
        g.strokeStyle = `rgba(${cl},${0.15 * vis})`; g.lineWidth = 2; g.beginPath(); g.ellipse(0, 0, pl.rx, ry, 0, -Math.PI / 2, -Math.PI / 2 + draw * 6.2832); g.stroke();
        // satellite train: 16 dots + short tails, dimmer behind the globe
        for (let s = 0; s < 16; s++) {
          const th = pl.ph + s * 0.39 + t * pl.w;
          for (let tail = 0; tail < 4; tail++) {
            const tt = th - tail * 0.035 * Math.sign(pl.w), x = Math.cos(tt) * pl.rx, y = Math.sin(tt) * ry;
            const behind = Math.sin(tt) < 0 && x * x + y * y < RG * RG ? 0.3 : 1, wy = C[1] + x * si(pl.inc) + y * co(pl.inc);
            const hush = wy > 500 && wy < 900 ? 0.35 : 1;   // the label + figure band stays quiet
            g.fillStyle = `rgba(${cl},${(0.62 - tail * 0.15) * vis * behind * hush * Math.min(1, draw * 1.5)})`;
            g.beginPath(); g.arc(x, y, 4.6 - tail, 0, 6.2832); g.fill();
          }
        }
        g.restore();
      });
      // landing pulse: a ring leaves the globe
      if (a.spot > 0.01) { g.strokeStyle = `rgba(${cl},${0.4 * a.spot})`; g.lineWidth = 5; g.beginPath(); g.arc(C[0], C[1], RG + (1 - a.spot) * 520, 0, 6.2832); g.stroke() }
      if (a.arrive > 0.01) { g.fillStyle = `rgba(255,255,255,${0.22 * a.arrive})`; g.fillRect(0, 0, 1080, 1920) }
    },
  });

  // ---------------------------------------------------------------- caption: telemetry lower third
  const W = 817, GLYPHS = '0123456789ABCDEFHKLMNPRSTVXZ';
  const met = t => { const s = Math.max(0, t), m = Math.floor(s / 60); return `T+${String(m).padStart(2, '0')}:${(s - m * 60).toFixed(1).padStart(4, '0')}` };
  const tint = (w, col) => w.k === '_' ? col[2] : w.k === '^' ? col[3] : w.k ? col[1] : col[0];
  E.capStyle('telemetry', {
    build(c, i, el) {
      const fs = c.words.map(w => w.t).join(' ').length > 30 ? 48 : 54;
      el.innerHTML = `<div class="plate" style="position:absolute;left:-70px;right:-160px;bottom:-60px;height:340px;background:radial-gradient(75% 60% at 30% 62%,rgba(0,0,0,.72),rgba(0,0,0,.4) 50%,rgba(0,0,0,0) 100%);opacity:0"></div><div style="position:absolute;left:0;bottom:26px;width:${W}px">
        <div class="meta" style="display:flex;align-items:center;gap:12px;font-weight:600;font-size:24px;letter-spacing:.14em;font-variant-numeric:tabular-nums;margin-bottom:12px">
          <span class="pip" style="width:12px;height:12px;border-radius:50%;background:var(--loss)"></span><span class="live">LIVE</span><span class="clk"></span></div>
        <div class="rule" style="height:3px;width:0;background:var(--accent);border-radius:2px;margin-bottom:14px"></div>
        <div class="txt" style="line-height:1.12;letter-spacing:-.02em;font-weight:600;font-size:${fs}px;font-variant-numeric:tabular-nums">${c.words.map(w => `<span class="w" style="white-space:pre">${esc(w.t)}${w.sp ? ' ' : ''}</span>`).join('')}</div></div>`;
      const sp = [...el.querySelectorAll('.w')], meta = el.querySelector('.meta'), clk = el.querySelector('.clk'), rule = el.querySelector('.rule'), pip = el.querySelector('.pip'), plate = el.querySelector('.plate');
      return (t, { col, glow, mode }) => {
        plate.style.opacity = mode === 'dark' ? eOut(P(t, c.in - 0.05, c.in + 0.25)) : 0;
        const k0 = eOut(P(t, c.in - 0.05, c.in + 0.25));
        css(meta, { opacity: k0, color: col[0], textShadow: glow, transform: `translateX(${(1 - k0) * -30}px)` });
        clk.textContent = met(t); pip.style.opacity = 0.45 + 0.55 * (0.5 + 0.5 * Math.cos(t * 6.2832));
        let reach = 0;
        sp.forEach((s, j) => {
          const w = c.words[j], on = t >= w.at - 0.03, life = t - (w.at - 0.03), full = w.t + (w.sp ? ' ' : '');
          if (!on) { css(s, { opacity: 0 }); return }
          const lock = clamp(life / 0.12, 0, 1), n = w.t.length, fixed = Math.floor(lock * n + 1e-6);
          s.textContent = lock >= 1 ? full : [...w.t].map((ch, ci) => ci < fixed || /[\s.,:;!?$%]/.test(ch) ? ch : GLYPHS[Math.floor(hash(j * 31 + ci * 7 + Math.floor(t * 40)) * GLYPHS.length)]).join('') + (w.sp ? ' ' : '');
          css(s, { opacity: 1, color: lock < 1 ? col[1] : tint(w, col), textShadow: glow });
          reach = Math.max(reach, s.offsetLeft + s.offsetWidth);
        });
        rule.style.width = Math.max(0, reach - 14) * k0 + 'px';
      };
    },
  });

  // ---------------------------------------------------------------- caption: flight-event track
  E.capStyle('events', {
    build(c, i, el) {
      const n = c.words.length, chars = c.words.map(w => w.t).join('').length;
      const fs = Math.min(58, Math.floor((W - 40 - (n - 1) * 46) / Math.max(1, chars * 0.56)));
      el.innerHTML = `<div class="plate" style="position:absolute;left:-70px;right:-160px;bottom:-60px;height:340px;background:radial-gradient(75% 60% at 30% 62%,rgba(0,0,0,.72),rgba(0,0,0,.4) 50%,rgba(0,0,0,0) 100%);opacity:0"></div><div class="row" style="position:absolute;left:0;bottom:46px;display:flex;gap:46px;align-items:flex-end;white-space:nowrap">
          ${c.words.map(w => `<div class="ev" style="position:relative"><div class="ts" style="font-weight:600;font-size:22px;letter-spacing:.12em;font-variant-numeric:tabular-nums;margin-bottom:6px">${met(w.at)}</div>
            <div class="lb" style="font-weight:650;font-size:${fs}px;letter-spacing:-.02em;line-height:1">${esc(w.t)}</div></div>`).join('')}</div>
        <div class="rail" style="position:absolute;left:0;bottom:22px;height:3px;border-radius:2px"></div>
        <div class="fill" style="position:absolute;left:0;bottom:22px;height:3px;border-radius:2px;background:var(--accent);width:0"></div>
        ${c.words.map(() => `<div class="dot" style="position:absolute;bottom:14px;width:19px;height:19px;margin-left:-2px;border-radius:50%;box-sizing:border-box"></div>`).join('')}`;
      const ev = [...el.querySelectorAll('.ev')], dots = [...el.querySelectorAll('.dot')], rail = el.querySelector('.rail'), fill = el.querySelector('.fill'), plate = el.querySelector('.plate');
      const xs = ev.map(e => e.offsetLeft), endX = ev[n - 1].offsetLeft + ev[n - 1].offsetWidth;
      dots.forEach((d, j) => d.style.left = xs[j] + 'px');
      return (t, { col, glow, mode }) => {
        const k0 = eOut(P(t, c.in - 0.05, c.in + 0.3));
        plate.style.opacity = mode === 'dark' ? k0 : 0;
        css(rail, { width: endX * k0 + 'px', background: col[0], opacity: 0.28 });
        let fx = 0;
        ev.forEach((e, j) => {
          const w = c.words[j], p = P(t, w.at - 0.04, w.at + 0.22), on = p > 0;
          if (on) fx = lerp(j ? xs[j - 1] : 0, xs[j] + 8, eOut(p));
          const [ts, lb] = e.children;
          css(ts, { opacity: on ? 0.75 * eOut(p) : 0, color: col[0], textShadow: glow });
          css(lb, { opacity: on ? eOut(p) : 0.0, color: tint(w, col), textShadow: glow, filter: `blur(${(1 - eOut(p)) * 10}px)`, transform: `translateX(${(1 - eOut(p)) * -18}px)` });
          const d = dots[j], pulse = on ? Math.max(0, 1 - P(t, w.at, w.at + 0.5)) : 0;
          css(d, { opacity: k0, background: on ? E.T.accent : E.T.canvas[1], border: `3px solid ${on ? E.T.accent : col[0]}`,
            boxShadow: pulse > 0 ? `0 0 0 ${6 + 18 * (1 - pulse)}px rgba(${E.T.accentRGB},${0.45 * pulse})` : 'none' });
        });
        if (t >= c.words[n - 1].at + 0.22) fx = endX;
        fill.style.width = fx * k0 + 'px';
      };
    },
  });
})();
