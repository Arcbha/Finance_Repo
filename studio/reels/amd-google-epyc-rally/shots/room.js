// room.js — the reel's world for amd-google-epyc-rally: "THE VITRINE".
//   A dark gallery at night. One cool key lamp (the colorist's light pool, #10202A → #0B0D10 → warm-black corners), a warm
//   bounce low right, a polished black floor that recedes to eye level (seams converge on the vanishing point), a faint
//   volumetric shaft from the lamp. Type stands in this room as lit material: a word only exists once the lamp's light
//   reaches it (the hook's "leader" is light, never a travelling object).
//   E.room.cam(t)  → {z, x, y, hh}: one dolly camera for the whole section (F = 1400 px focal), resolved from the timeline.
//   E.room.lamp(t) → {x, on, boost}: where the key lamp points (screen x), how bright, and the impact boost.
//   E.room.litBg(o) → background-image string for gradient type lit by the lamp (veil right of the light edge, specular band).
//   E.background('gallery-pool') · E.capStyle('lit-glass') (the signature subtitle; it starts in section 2 — section 1's
//   big type IS the subtitle, T29).
'use strict';
(() => {
  const { P, lerp, css } = E, B = E.bez;
  const ease = B(.25, .1, .25, 1), heavy = B(.65, 0, .3, 1), whip = B(.8, 0, .2, 1), fade = B(.4, 0, .2, 1),
    glide = B(.21, .99, .39, .86), accel = B(.6, 0, 1, .5), settle = B(.08, .55, .2, 1), blurE = B(.5, 1, .89, 1), soft = B(.2, 0, 0, 1);
  const F = 1400, VPX = 478, VPY = 860;
  const R = E.room = { F, VPX, VPY };

  let geo = null;
  R.geo = () => {
    if (geo) return geo;
    const sh = (E.tl && E.tl.shots) || [];
    const h = sh.find(s => s.type === 'VitrineHook'), q = sh.find(s => s.type === 'GlassPick');
    const qi = q ? sh.indexOf(q) : -1, nx = qi >= 0 ? sh[qi + 1] : null;
    const a = (h && h.at) || {}, b = (q && q.at) || {};
    const fr = x => Math.round(x * 30) / 30;
    geo = {
      it: a.it ?? 2.353, SH: fr((a.jumped ?? 2.87) - .034), FIG: Math.ceil((a.thirteen ?? 3.478) * 30 - 1e-6) / 30,
      W0: b.in ?? 4.803, G: b.google ?? 5.193, BUT: b.but ?? 7.565, AM: b.amd ?? 8.866, end: nx ? nx.at.in : 9.824,
    };
    return geo;
  };

  // ---- camera: hook dolly (slow push → accelerating pressure push → glide), reset under the shard wipe, slow push
  R.cam = t => {
    const g = R.geo();
    if (t < g.W0 + .14) {
      let z = 60 * ease(P(t, -.1, g.it)) + 90 * accel(P(t, g.it, g.SH)) + 40 * glide(P(t, g.SH, g.W0));
      let x = 0, y = 0;
      if (t >= g.it && t < g.SH) { const a = 3.2 * Math.pow(P(t, g.it, g.SH), 2.2); x = a * Math.sin(t * 211); y = a * Math.sin(t * 173 + 1) }
      if (t >= g.SH && t < g.SH + .5) { const d = Math.exp(-(t - g.SH) / .08); x = 16 * Math.sin((t - g.SH) * 88) * d; y = 22 * Math.sin((t - g.SH) * 67 + .6) * d }
      return { z, x, y, hh: 240 };
    }
    return { z: 90 * ease(P(t, g.W0 + .14, g.end)), x: 0, y: 0, hh: 300 };
  };
  // ---- the shard wipe geometry (shared: GlassPick draws the shard, VitrineHook hides behind its leading edge)
  const wipeE = B(.7, 0, .3, 1);
  R.wipe = t => { const g = R.geo(), k = wipeE(P(t, g.W0 - .08, g.W0 + .34)), Lx = lerp(1250, -1000, k); return { Lx, Tx: Lx + 640, on: t >= g.W0 - .08 && t < g.W0 + .34, done: t >= g.W0 + .34 } };
  R.s = (z, t) => F / Math.max(60, F + z - R.cam(t).z);

  // ---- the key lamp
  R.lamp = t => {
    const g = R.geo();
    let x, on = 1, boost = 0;
    if (t < g.W0 + .14) {
      if (t < .5) x = lerp(160, 990, ease(P(t, -.06, .44)));
      else x = lerp(990, 330, heavy(P(t, .5, 1.7))) + (t > 1.7 ? 24 * Math.sin((t - 1.7) * 1.4) : 0);
      if (t >= g.it && t < g.SH) { on = 1 + .35 * accel(P(t, g.it, g.SH)); }
      if (t >= g.SH) { const u = t - g.SH; boost = u < .1 ? 1 : Math.exp(-(u - .1) / .35); x = lerp(x, 478, .6 * Math.exp(-u / .9)) }
      if (Math.abs(t - .7) < .2) boost = Math.max(boost, .35 * (1 - Math.abs(t - .7) / .2));      // the vitrine lands
    } else {
      on = t < g.G - .03 ? .28 : lerp(.28, 1, fade(P(t, g.G - .03, g.G + .1)));
      x = t < g.G + .2 ? lerp(150, 990, ease(P(t, g.G - .03, g.G + .2))) : lerp(990, 340, heavy(P(t, g.G + .2, g.G + 1.3)));
      if (t > g.G + 1.3) x += 22 * Math.sin((t - g.G - 1.3) * 1.3);
      x = lerp(x, 790, whip(P(t, g.BUT - .04, g.BUT + .22)));
      x = lerp(x, 690, ease(P(t, g.AM - .05, g.AM + .55)));
      if (Math.abs(t - g.BUT) < .25) boost = Math.max(0, .5 * (1 - Math.abs(t - g.BUT - .03) / .22));
      if (t >= g.AM && t < g.AM + .6) boost = Math.max(boost, .4 * Math.exp(-(t - g.AM) / .2));
    }
    return { x, on, boost };
  };

  // ---- lit type: gradient fill clipped to text. lx = lamp x and edge = light edge, both in the element's own px.
  const NEUT = ['#FFFFFF', '#EEE8FA', '#B8AEDA'], JADE = ['#F8F4FF', '#B07CFF', '#5A2BD6'], WARM = ['#FFF9F0', '#F5EADC', '#CDB79C'];
  const hx = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, k) => { const A = hx(a), Bb = hx(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, Bb[i], k))).join(',')})` };
  R.pal = { NEUT, JADE, WARM };
  R.litBg = ({ edge = 1e5, lx = -1e5, spec = .5, pal = NEUT, pal2 = null, k2 = 0, veil = .9 }) => {
    const c = i => pal2 ? mix(pal[i], pal2[i], k2) : pal[i];
    const layers = [];
    if (edge < 1e4) layers.push(`linear-gradient(90deg,rgba(9,13,16,0) ${(edge - 70).toFixed(0)}px,rgba(255,255,255,.55) ${(edge - 12).toFixed(0)}px,rgba(9,13,16,${veil}) ${(edge + 46).toFixed(0)}px)`);
    if (spec > 0) layers.push(`linear-gradient(100deg,rgba(255,255,255,0) ${(lx - 150).toFixed(0)}px,rgba(255,255,255,${spec.toFixed(3)}) ${lx.toFixed(0)}px,rgba(255,255,255,0) ${(lx + 150).toFixed(0)}px)`);
    layers.push(`linear-gradient(180deg,${c(0)} 8%,${c(1)} 52%,${c(2)} 96%)`);
    return layers.join(',');
  };
  R.bloomCool = k => `drop-shadow(0 0 ${(16 * k).toFixed(1)}px rgba(196,178,250,${(.38 * k).toFixed(3)}))`;
  R.bloomJade = k => `drop-shadow(0 0 ${(6 * k).toFixed(1)}px rgba(176,124,255,${(.85 * k).toFixed(3)})) drop-shadow(0 0 ${(22 * k).toFixed(1)}px rgba(176,124,255,${(.55 * k).toFixed(3)})) drop-shadow(0 0 ${(60 * k).toFixed(1)}px rgba(90,43,214,${(.45 * k).toFixed(3)}))`;
  R.bloomWarm = k => `drop-shadow(0 0 ${(18 * k).toFixed(1)}px rgba(245,214,170,${(.36 * k).toFixed(3)}))`;
  R.H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  R.curves = { ease, heavy, whip, fade, glide, accel, settle, blurE, soft };

  // ---- background: the gallery
  E.background('gallery-pool', {
    build(el) {
      el.innerHTML = `<div class="abs gp" data-asset="gallery-room" style="left:0;top:0;width:1080px;height:1920px"></div>
        <div class="abs sf" style="left:-300px;top:-300px;width:900px;height:2300px;transform-origin:450px 0;filter:blur(46px);background:linear-gradient(90deg,rgba(160,215,230,0) 0%,rgba(160,215,230,.10) 45%,rgba(160,215,230,0) 100%)"></div>
        <canvas class="abs fl" width="540" height="960" style="left:0;top:0;width:1080px;height:1920px"></canvas>
        <div class="abs mo" style="left:0;top:0;width:1080px;height:1920px;background:repeating-linear-gradient(0deg,rgba(255,255,255,.022) 0 1px,transparent 1px 3px)"></div>`;
      el._gp = el.querySelector('.gp'); el._sf = el.querySelector('.sf'); el._fl = el.querySelector('.fl').getContext('2d');
    },
    render(el, t) {
      const L = R.lamp(t), c = R.cam(t), b = Math.min(1, L.boost), on = Math.min(1.35, L.on);
      const px = (L.x / 1080 * 100), py = 26 + 1.5 * Math.sin(t * .7);
      const pr = Math.round(lerp(16, 23, b) * on), pg = Math.round(lerp(32, 50, b) * on), pb = Math.round(lerp(42, 63, b) * on);
      el._gp.style.background = `radial-gradient(ellipse 50% 35% at 80% 90%,rgba(120,70,40,.10),rgba(120,70,40,0) 100%),` +
        `radial-gradient(ellipse ${(70 + 6 * b).toFixed(1)}% ${(55 + 5 * b).toFixed(1)}% at ${px.toFixed(1)}% ${py.toFixed(1)}%,rgb(${pr},${pg},${pb}) 0%,#0B0D10 55%,#070504 100%)`;
      // volumetric shaft from the lamp (ambient sway, linear drift allowed)
      css(el._sf, { transform: `translateX(${(L.x - 420).toFixed(1)}px) rotate(${(-14 + 2 * Math.sin(t * .5)).toFixed(2)}deg)`, opacity: (.55 + .45 * b) * Math.min(1, on) });
      // polished floor below eye level: haze at the horizon, seams converging on the vanishing point, the lamp's reflection
      const g = el._fl, vx = (VPX - c.x) / 2, vy = (VPY - c.y) / 2, hh = c.hh / 2;
      g.clearRect(0, 0, 540, 960);
      const fg = g.createLinearGradient(0, vy, 0, 960);
      fg.addColorStop(0, 'rgba(0,0,0,0)'); fg.addColorStop(.18, 'rgba(10,16,20,.55)'); fg.addColorStop(1, 'rgba(4,4,4,.35)');
      g.fillStyle = fg; g.fillRect(0, vy, 540, 960 - vy);
      const rf = g.createRadialGradient(L.x / 2, vy + hh * 1.25, 4, L.x / 2, vy + hh * 1.25, 260);
      rf.addColorStop(0, `rgba(150,205,220,${(.11 * Math.min(1, on) + .08 * b).toFixed(3)})`); rf.addColorStop(1, 'rgba(150,205,220,0)');
      g.save(); g.translate(L.x / 2, vy + hh * 1.25); g.scale(1, .28); g.translate(-L.x / 2, -(vy + hh * 1.25));
      g.fillStyle = rf; g.fillRect(0, 0, 540, 960 * 4); g.restore();
      g.lineWidth = 1;
      for (let i = -7; i <= 7; i++) {                                    // seams toward the vanishing point
        const wx = i * 150, s0 = F / Math.max(60, F - 900 - c.z), x0 = vx + wx * s0 / 2, y0 = vy + hh * s0;
        const grd = g.createLinearGradient(x0, y0, vx, vy); grd.addColorStop(0, 'rgba(200,225,235,.05)'); grd.addColorStop(1, 'rgba(200,225,235,0)');
        g.strokeStyle = grd; g.beginPath(); g.moveTo(x0, y0); g.lineTo(vx + wx * .02, vy + 2); g.stroke();
      }
      for (let k = 0; k < 14; k++) {                                     // cross seams receding
        const z = -900 + k * 420 - (c.z % 420), s = F / Math.max(60, F + z - c.z), y = vy + hh * s;
        if (y > 962 || y < vy + 2) continue;
        g.strokeStyle = `rgba(200,225,235,${(.045 * Math.min(1, (y - vy) / 120)).toFixed(3)})`; g.beginPath(); g.moveTo(0, y); g.lineTo(540, y); g.stroke();
      }
      const hz = g.createLinearGradient(0, vy - 30, 0, vy + 30);       // horizon haze
      hz.addColorStop(0, 'rgba(120,170,185,0)'); hz.addColorStop(.5, `rgba(120,170,185,${(.05 + .05 * b).toFixed(3)})`); hz.addColorStop(1, 'rgba(120,170,185,0)');
      g.fillStyle = hz; g.fillRect(0, vy - 30, 540, 60);
    },
  });

  // ---- signature subtitle: lit-glass (top headline, section 2 on)
  //   each 2–3-word group racks into focus out of the dark (blur 10 → 0, E.bez(.5,1,.89,1) 0.14 s) and the lamp's light
  //   edge passes across it (dark → lit, cool-white gradient); the key word is emissive jade on a frosted glass plate
  //   (top specular hairline, scaleX settle). Older groups dim to 62 %.
  const FOLLOW = [0, .06, .13, .17, .24];
  E.capStyle('lit-glass', {
    build(c, i, el) {
      const g0 = R.geo();
      if (c.out <= g0.end + .01) return () => { el.style.opacity = 0; el.style.display = 'none' };
      css(el, { top: '-968px', height: '170px' });
      let rank = 0; const rk = c.words.map((w, j) => (rank = j && w.at === c.words[j - 1].at ? rank + 1 : 0));
      const html = c.words.map(w => {
        const key = !!w.k;
        const plate = key ? `<span class="pl" style="position:absolute;left:-14px;right:-14px;top:8%;bottom:2%;border-radius:12px;background:linear-gradient(180deg,rgba(200,235,245,.13),rgba(200,235,245,.05));box-shadow:inset 0 1px 0 rgba(255,255,255,.35),inset 0 0 0 1px rgba(200,235,245,.16),0 10px 30px rgba(0,0,0,.35);transform-origin:0 50%"></span>` : '';
        return `<span class="w" style="position:relative;display:inline-block;margin:0 ${key ? 18 : 0}px;padding:2px 2px 6px">${plate}<span class="tx" style="position:relative;display:inline-block;font-size:46px;font-weight:600;letter-spacing:-.015em;color:transparent;-webkit-background-clip:text;background-clip:text">${E.esc(w.t)}</span></span>${w.sp ? ' ' : ''}`;
      }).join('');
      el.innerHTML = `<div style="position:absolute;left:0;top:0;width:817px;text-align:center;line-height:1.22">${html}</div>`;
      const ws = [...el.querySelectorAll('.w')].map((s, j) => {
        const w = c.words[j];
        return { s, w, tx: s.querySelector('.tx'), pl: s.querySelector('.pl'), at: w.at + FOLLOW[Math.min(rk[j], 4)], wd: 30 + 24 * w.t.length };
      });
      const groups = [...new Set(c.words.map(w => w.at))];
      return t => {
        ws.forEach(o => {
          const u = t - o.at, k = blurE(P(u, 0, .14)), op = fade(P(u, 0, .08));
          const nextG = groups.find(gg => gg > o.w.at), old = nextG !== undefined ? fade(P(t, nextG, nextG + .2)) : 0;
          const edge = lerp(-40, o.wd + 60, ease(P(u, 0, .22)));
          o.s.style.opacity = u < -.001 ? 0 : (op * (o.w.k ? 1 : lerp(1, .62, old))).toFixed(3);
          o.tx.style.backgroundImage = R.litBg({ edge: u < .23 ? edge : 1e5, lx: -1e5, spec: 0, pal: o.w.k ? JADE : NEUT, veil: .8 });
          o.tx.style.filter = `blur(${(10 * (1 - k)).toFixed(2)}px) ${o.w.k ? R.bloomJade(.55) : 'drop-shadow(0 2px 14px rgba(0,0,0,.6))'}`;
          if (o.pl) { const b = settle(P(u, .06, .3)); css(o.pl, { transform: `scaleX(${b.toFixed(4)})`, opacity: b > 0 ? 1 : 0 }) }
        });
      };
    },
  });
})();
