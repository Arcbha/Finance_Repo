// belt.js — the world of amd-google-epyc-rally-c, variant C: "THE FUND BELT".
//   A fogged server hall in petrol teal (color.json: #12384A → #0C2431 → #07141D, type #E8F4F1, flamingo #FF4F9A only
//   for the stake word, the figure and the picked package's heat). Your Nasdaq 100 fund is a conveyor belt of chip
//   packages running through it; the story happens to one package on it.
//   E.fb.geo()        anchor times of both section-1 shots (read from the timeline)
//   E.fb.S(t)         the belt's scroll (px, leftward) — one shared function so both shots draw the same belt
//   E.fb.drawBelt(g, s, o)   belt surface + front rail on a 1080×320 canvas (belt top at canvas y 60 = world y FB.BY)
//   E.fb.drawPkg(g, x, yb, w, o)   a generic chip package (the fund's other holdings)
//   E.fb.pkgEl(o)     a DOM chip package (CPU with the AMD lid, or a TPU with Google's mark)
//   E.fb.word(txt)    an Anton display word (FS 300, cap centre at .494 em) + E.fb.place(el, cx, cy, sc)
//   E.background('petrol-fog') · E.capStyle('rail-label') (signature subtitle; it starts at row 5 — in section 1 the
//   big type IS the subtitle, T29).
'use strict';
(() => {
  const { P, lerp, css } = E, B = E.bez;
  const FB = E.fb = {};
  FB.C = { type: '#E8F4F1', typeRGB: '232,244,241', acc: '#FF4F9A', accRGB: '255,79,154', g0: '#12384A', g1: '#0C2431', g2: '#07141D' };
  // curves (studio/TRANSITIONS.md): land · heavy · whip + per-property companions
  FB.cv = {
    land: B(.08, .55, .2, 1), heavy: B(.65, 0, .3, 1), whip: B(.8, 0, .2, 1), fade: B(.4, 0, .2, 1), soft: B(.2, 0, 0, 1),
    blurE: B(.5, 1, .89, 1), exitE: B(.5, 0, .8, .4), quint: B(.22, 1, .36, 1), expo: B(.16, 1, .3, 1), mask: B(.25, .8, .25, 1),
    drop: B(.24, .26, .18, 1), ease: B(.25, .1, .25, 1), glide: B(.21, .99, .39, .86), accel: B(.6, 0, 1, .5), sym: B(.54, 0, .44, 1),
  };
  const cv = FB.cv;
  FB.H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  FB.BY = 1170; FB.BD = 130; FB.RH = 96;          // belt top (world y), surface depth, front rail height

  let geo = null;
  FB.geo = () => {
    if (geo) return geo;
    const sh = (E.tl && E.tl.shots) || [];
    const h = sh.find(s => s.type === 'BeltHook'), q = sh.find(s => s.type === 'PickBelt');
    const qi = q ? sh.indexOf(q) : -1, nx = qi >= 0 ? sh[qi + 1] : null;
    const a = (h && h.at) || {}, b = (q && q.at) || {};
    const it = a.it ?? 2.353;
    geo = {
      amd: a.amd ?? .35, your: a.your ?? .994, nasdaq: a.nasdaq ?? 1.319, fund: a.fund ?? 1.777, it, just: it + .19,
      jumped: a.jumped ?? 2.87, thirteen: a.thirteen ?? 3.478, percent: a.percent ?? 4.069,
      W0: b.in ?? 4.803, google: b.google ?? 5.193, makes: b.makes ?? 5.651, own: b.own ?? 6.301, ai: b.ai ?? 6.56,
      chips: b.chips ?? 6.753, but: b.but ?? 7.565, still: b.still ?? 8.016, picked: b.picked ?? 8.408, amd2: b.amd ?? 8.866,
      end: nx ? nx.at.in : 9.824,
    };
    // the build: belt lurches at shrinking gaps .13 / .11 / .09 / .08 / .07 (stutter steps)
    geo.steps = [0, .13, .24, .33, .41, .48].map(x => it + x);
    geo.settle = geo.amd + .55;
    return geo;
  };

  // ---- belt scroll: displacement segments, each on its own curve (pure function of t)
  FB.S = t => {
    const G = FB.geo(); if (t < 0) t = 0;
    let s = 1100 * Math.min(t, G.amd);                                           // frame 0: already running
    s += 202 * (1 - Math.pow(1 - P(t, G.amd, G.settle), 3));                     // brakes on "AMD" (cubic out, speed-continuous)
    s += 14 * Math.max(0, Math.min(t, G.it) - G.settle);                         // crawl (ambient)
    G.steps.forEach(c => { s += 24 * cv.land(P(t, c, c + .067)) });             // stutter steps
    s += 10 * Math.max(0, Math.min(t, G.W0) - G.jumped);                         // crawl after the peak
    s += 1200 * cv.whip(P(t, G.W0, G.W0 + .6));                                  // the surge: carries the hook off
    s += 12 * Math.max(0, t - (G.W0 + .6));                                      // crawl in the second frames
    return s;
  };
  FB.U0 = () => 600 + FB.S(FB.geo().settle);                                     // belt-x of the AMD package's slot

  // ---- drawing: the belt (canvas 1080×320, top surface at y0 = 60)
  FB.drawBelt = (g, s, o = {}) => {
    const y0 = 60, D = FB.BD, R = FB.RH, heat = o.heat || 0, hx = o.hx ?? 600;
    g.clearRect(0, 0, 1080, 320);
    let gr = g.createLinearGradient(0, y0 + D + R, 0, y0 + D + R + 60);
    gr.addColorStop(0, 'rgba(2,8,12,.55)'); gr.addColorStop(1, 'rgba(2,8,12,0)');
    g.fillStyle = gr; g.fillRect(0, y0 + D + R, 1080, 60);
    gr = g.createLinearGradient(0, y0, 0, y0 + D);
    gr.addColorStop(0, '#0A2430'); gr.addColorStop(.5, '#08202A'); gr.addColorStop(1, '#061820');
    g.fillStyle = gr; g.fillRect(0, y0, 1080, D);
    const off = ((s % 44) + 44) % 44;                                             // ribs travel with the belt
    g.lineWidth = 2;
    for (let k = -2; k < 28; k++) {
      const x = k * 44 - off, xt = x + (x - 540) * -.07;
      g.strokeStyle = 'rgba(170,220,228,.075)';
      g.beginPath(); g.moveTo(xt, y0 + 3); g.lineTo(x, y0 + D); g.stroke();
    }
    gr = g.createLinearGradient(0, y0, 0, y0 + 18);                               // back lip catching the hall light
    gr.addColorStop(0, 'rgba(190,236,240,.30)'); gr.addColorStop(1, 'rgba(190,236,240,0)');
    g.fillStyle = gr; g.fillRect(0, y0, 1080, 18);
    gr = g.createLinearGradient(0, y0 + D, 0, y0 + D + R);                        // front rail: brushed steel, teal-cold
    gr.addColorStop(0, '#2A5A69'); gr.addColorStop(.08, '#1A4352'); gr.addColorStop(.6, '#0F2C38'); gr.addColorStop(1, '#0A2029');
    g.fillStyle = gr; g.fillRect(0, y0 + D, 1080, R);
    g.fillStyle = 'rgba(220,250,250,.42)'; g.fillRect(0, y0 + D, 1080, 2);
    for (let k = 0; k < 6; k++) { g.fillStyle = 'rgba(0,0,0,.22)'; g.fillRect(k * 216 + 2, y0 + D + 6, 2, R - 12) }
    if (heat > .01) {                                                             // flamingo heat reflected in the rail
      const rg = g.createRadialGradient(hx, y0 + D + 10, 4, hx, y0 + D + 10, 260);
      rg.addColorStop(0, `rgba(${FB.C.accRGB},${(.38 * heat).toFixed(3)})`); rg.addColorStop(1, `rgba(${FB.C.accRGB},0)`);
      g.fillStyle = rg; g.fillRect(0, y0, 1080, D + R);
    }
  };
  // a generic package (the fund's other holdings); yb = canvas y of its foot
  FB.drawPkg = (g, x, yb, w, o = {}) => {
    const h = w * .62, th = 14, x0 = x - w / 2, y0 = yb - h - th, a = o.a ?? 1;
    if (x0 > 1100 || x0 + w < -20) return;
    g.save(); g.globalAlpha = a;
    g.fillStyle = 'rgba(0,0,0,.42)'; g.beginPath(); g.ellipse(x, yb + 3, w * .56, 9, 0, 0, 7); g.fill();
    g.fillStyle = '#072628'; g.fillRect(x0, yb - th, w, th);
    let gr = g.createLinearGradient(0, y0, 0, yb - th); gr.addColorStop(0, '#1C5559'); gr.addColorStop(1, '#0E3A3F');
    g.fillStyle = gr; g.fillRect(x0, y0, w, h);
    const ix = w * .14, iy = h * .15;
    gr = g.createLinearGradient(x0, y0, x0 + w, yb - th);
    gr.addColorStop(0, '#9DB8BD'); gr.addColorStop(.55, '#67868D'); gr.addColorStop(1, '#3F5C64');
    g.fillStyle = gr; g.fillRect(x0 + ix, y0 + iy, w - 2 * ix, h - 2 * iy);
    g.fillStyle = 'rgba(255,255,255,.32)'; g.fillRect(x0 + ix, y0 + iy, w - 2 * ix, 2);
    g.restore();
  };
  // a DOM package: kind 'cpu' (metal lid + AMD mark) or 'tpu' (bare die + 4 memory stacks + Google's mark)
  FB.pkgEl = ({ w, kind = 'cpu', asset }) => {
    const h = Math.round(w * .62), th = 14, ix = Math.round(w * .14), iy = Math.round(h * .15);
    const sub = `<div style="position:absolute;left:0;top:0;width:${w}px;height:${h}px;border-radius:4px;background:linear-gradient(180deg,#1C5559,#0E3A3F);box-shadow:inset 0 1px 0 rgba(200,240,240,.25)"></div>
      <div style="position:absolute;left:0;top:${h}px;width:${w}px;height:${th}px;background:#072628;border-radius:0 0 3px 3px"></div>`;
    let face;
    if (kind === 'cpu') face = `<div class="lid" style="position:absolute;left:${ix}px;top:${iy}px;width:${w - 2 * ix}px;height:${h - 2 * iy}px;border-radius:3px;background:linear-gradient(135deg,#B3CBCF 0%,#7A989E 55%,#46636B 100%);box-shadow:inset 0 2px 0 rgba(255,255,255,.4),inset 0 -2px 0 rgba(0,0,0,.25)">
        <img data-asset="logo-amd" src="${E.asset('assets/logo-amd.png')}" style="position:absolute;left:14%;top:30%;width:72%;height:auto;opacity:.78"></div>`;
    else face = `<div style="position:absolute;left:${Math.round(w * .3)}px;top:${iy}px;width:${Math.round(w * .4)}px;height:${h - 2 * iy}px;border-radius:2px;background:linear-gradient(135deg,#2B3E45,#0B171C);box-shadow:inset 0 1px 0 rgba(255,255,255,.22)">
        <img data-asset="logo-google" src="${E.asset('assets/logo-google.png')}" style="position:absolute;left:12%;top:38%;width:76%;height:auto;filter:brightness(0) invert(.9);opacity:.85"></div>`
      + [0, 1].map(j => [0, 1].map(k => `<div style="position:absolute;left:${k ? Math.round(w * .75) : Math.round(w * .1)}px;top:${iy + j * Math.round((h - 2 * iy) / 2) + 2}px;width:${Math.round(w * .15)}px;height:${Math.round((h - 2 * iy) / 2) - 4}px;border-radius:2px;background:linear-gradient(180deg,#5E7A82,#33484F)"></div>`).join('')).join('');
    const el = E.el(`<div class="abs" data-asset="${asset}" style="left:0;top:0;width:${w}px;height:${h + th}px;transform-origin:${w / 2}px ${h + th}px;will-change:transform">
      <div class="sh" style="position:absolute;left:-8%;width:116%;top:${h + th - 8}px;height:22px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.55),rgba(0,0,0,0))"></div>
      ${sub}${face}
      <div class="heat" style="position:absolute;left:-10%;top:-12%;width:120%;height:124%;border-radius:10px;background:radial-gradient(closest-side,rgba(${FB.C.accRGB},.55),rgba(${FB.C.accRGB},0));mix-blend-mode:screen;opacity:0"></div></div>`);
    return { el, heat: el.querySelector('.heat'), sh: el.querySelector('.sh'), w, h: h + th };
  };
  // place a package by its foot centre (x, yb)
  FB.placePkg = (p, x, yb, sc = 1, rot = 0, lift = 0) => {
    p.el.style.transform = `translate(${(x - p.w / 2).toFixed(1)}px,${(yb - p.h - lift).toFixed(1)}px) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(4)})`;
  };

  // ---- display type (Anton, FS 300 = the hero step of the ladder; scaled by transform)
  FB.FS = 300; FB.capMid = .494 * 300;
  FB.word = (txt, asset, extra = '') => E.el(`<div class="abs" data-asset="${asset}" style="left:0;top:0;width:1200px;text-align:center;font-family:Anton,Inter,sans-serif;font-size:300px;line-height:300px;font-weight:400;white-space:pre;transform-origin:600px ${FB.capMid}px;will-change:transform,filter,opacity;${extra}">${E.esc(txt)}</div>`);
  FB.place = (el, cx, cy, sc, rot = 0) => { el.style.transform = `translate(${(cx - 600).toFixed(2)}px,${(cy - FB.capMid).toFixed(2)}px) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(4)})` };
  FB.typeFill = (k = 0) => `linear-gradient(180deg,#F4FBF9 0%,${FB.C.type} 58%,#B9D3D0 100%)`;
  FB.pinkFill = `linear-gradient(180deg,#FFB3D3 0%,#FF6FAE 40%,${FB.C.acc} 70%,#E2337F 100%)`;
  FB.bloom = k => `drop-shadow(0 0 ${(14 * k).toFixed(1)}px rgba(${FB.C.accRGB},${(.75 * Math.min(1, k)).toFixed(3)})) drop-shadow(0 0 ${(46 * k).toFixed(1)}px rgba(${FB.C.accRGB},${(.38 * Math.min(1, k)).toFixed(3)}))`;
  FB.shade = 'drop-shadow(0 18px 30px rgba(2,10,14,.55))';
  // sticker (die-cut label riding on an object): heading step (64 px) or tag step (28 px)
  FB.sticker = (txt, asset, size = 64) => E.el(`<div class="abs" data-asset="${asset}" style="left:0;top:0;padding:${size * .16}px ${size * .34}px ${size * .12}px;border-radius:${size * .2}px;background:linear-gradient(170deg,#F2FAF8,#D5E6E3);color:${FB.C.g1};font-family:${size > 40 ? 'Anton,' : ''}Inter,sans-serif;font-weight:${size > 40 ? 400 : 650};font-size:${size}px;line-height:${size * 1.08}px;letter-spacing:${size > 40 ? '.02em' : '.12em'};white-space:pre;box-shadow:0 10px 22px rgba(2,10,14,.5),inset 0 -2px 0 rgba(0,0,0,.08);transform-origin:50% 50%;opacity:0">${E.esc(txt)}<span style="position:absolute;right:0;bottom:0;width:${size * .42}px;height:${size * .42}px;border-radius:0 0 ${size * .2}px 0;background:linear-gradient(135deg,rgba(0,0,0,0) 50%,#A9C2BE 50%,#F6FCFB 100%)"></span></div>`);

  // ---- flamingo bloom in the fog (where and how hot), read by the background
  FB.bloomAt = t => {
    const G = FB.geo(), out = [];
    const k1 = t < G.thirteen ? .55 * cv.expo(P(t, G.jumped, G.jumped + .2)) * (1 - P(t, G.jumped + .3, G.thirteen))
      : cv.expo(P(t, G.thirteen, G.thirteen + .18)) * (1 - .35 * P(t, G.thirteen + .2, G.thirteen + 1.1));
    const surge = 1 - cv.exitE(P(t, G.W0, G.W0 + .35));
    if (t > G.jumped && t < G.W0 + .4) out.push({ x: t < G.thirteen ? 690 : 470, y: t < G.thirteen ? 760 : 470, r: 520, k: k1 * surge * (1 + .06 * Math.sin(t * 9)) });
    const k2 = cv.expo(P(t, G.picked + .38, G.picked + .55)) * (1 - .5 * P(t, G.picked + .6, G.picked + 1.2)) * (1 - P(t, G.end, G.end + .4));
    if (t > G.picked) out.push({ x: 560, y: 1210, r: 430, k: k2 });
    return out;
  };

  // ---- background: petrol server-hall fog
  //   radial ground with falloff, receding rack-light columns on both walls, three fog banks drifting (linear = ambient),
  //   a far belt running the other way high in the haze (depth), a cold floor glow under the main belt, flamingo bloom.
  E.background('petrol-fog', {
    build(el) {
      el.innerHTML = `<canvas class="abs" data-asset="fog-hall" width="540" height="960" style="left:0;top:0;width:1080px;height:1920px"></canvas>
        <canvas class="abs fb" width="1080" height="320" style="left:0;top:300px;width:1080px;height:320px;transform-origin:540px 160px;transform:scale(.62);filter:blur(4px);opacity:.3"></canvas>
        <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.012) 0 1px,transparent 1px 4px)"></div>`;
      const cs = el.querySelectorAll('canvas');
      el._g = cs[0].getContext('2d'); el._fbE = cs[1]; el._fb = cs[1].getContext('2d');
    },
    render(el, t) {
      const g = el._g, W = 540, Hh = 960;
      let gr = g.createRadialGradient(W * .5, Hh * .46, 20, W * .5, Hh * .5, Hh * .72);
      gr.addColorStop(0, '#1A4A5C'); gr.addColorStop(.38, FB.C.g0); gr.addColorStop(.7, FB.C.g1); gr.addColorStop(1, FB.C.g2);
      g.fillStyle = gr; g.fillRect(0, 0, W, Hh);
      // rack-light columns on both walls, receding to the vanishing point (270, 400)
      for (let side = -1; side <= 1; side += 2) for (let k = 0; k < 9; k++) {
        const d = (k + (t * .04) % 1) / 9, s = 1 - d * .86, x = 270 + side * (40 + 300 * s * s), top = 400 - 360 * s, bot = 400 + 330 * s;
        const wd = Math.max(1.2, 9 * s), a = .05 + .11 * s * (.7 + .3 * Math.sin(k * 2.1 + t * 1.3));
        const lg = g.createLinearGradient(0, top, 0, bot);
        lg.addColorStop(0, 'rgba(150,215,225,0)'); lg.addColorStop(.25, `rgba(150,215,225,${a.toFixed(3)})`); lg.addColorStop(.8, `rgba(150,215,225,${(a * .6).toFixed(3)})`); lg.addColorStop(1, 'rgba(150,215,225,0)');
        g.fillStyle = lg; g.fillRect(x - wd / 2, top, wd, bot - top);
      }
      // fog banks (ambient linear drift)
      [[.3, .35, 260, .10, 9], [.75, .55, 300, .08, -7], [.45, .8, 340, .07, 5]].forEach(([fx, fy, r, a, v], i) => {
        const x = ((fx * W + v * t) % (W + 300) + W + 300) % (W + 300) - 150, y = fy * Hh + 14 * Math.sin(t * .4 + i);
        const rg = g.createRadialGradient(x, y, 10, x, y, r);
        rg.addColorStop(0, `rgba(120,185,200,${a})`); rg.addColorStop(1, 'rgba(120,185,200,0)');
        g.fillStyle = rg; g.fillRect(0, 0, W, Hh);
      });
      // cold floor glow under the main belt
      gr = g.createRadialGradient(W * .5, 670, 10, W * .5, 670, 330);
      gr.addColorStop(0, 'rgba(110,190,205,.16)'); gr.addColorStop(1, 'rgba(110,190,205,0)');
      g.save(); g.translate(W * .5, 670); g.scale(1, .32); g.translate(-W * .5, -670); g.fillStyle = gr; g.fillRect(0, 0, W, Hh * 3); g.restore();
      // flamingo bloom
      FB.bloomAt(t).forEach(b => {
        if (b.k < .005) return;
        const rg = g.createRadialGradient(b.x / 2, b.y / 2, 4, b.x / 2, b.y / 2, b.r / 2);
        rg.addColorStop(0, `rgba(${FB.C.accRGB},${(.34 * b.k).toFixed(3)})`); rg.addColorStop(.45, `rgba(${FB.C.accRGB},${(.12 * b.k).toFixed(3)})`); rg.addColorStop(1, `rgba(${FB.C.accRGB},0)`);
        g.fillStyle = rg; g.fillRect(0, 0, W, Hh);
      });
      // vignette falloff
      gr = g.createRadialGradient(W * .5, Hh * .48, Hh * .3, W * .5, Hh * .5, Hh * .78);
      gr.addColorStop(0, 'rgba(4,12,18,0)'); gr.addColorStop(1, 'rgba(4,12,18,.55)');
      g.fillStyle = gr; g.fillRect(0, 0, W, Hh);
      // the far belt, running the other way in the haze (depth + constant change)
      const s2 = -150 * t;
      FB.drawBelt(el._fb, s2);
      for (let n = -2; n < 8; n++) { const x = ((n * 260 - s2) % 2600 + 2600) % 2600 - 300; FB.drawPkg(el._fb, x, 125, 150) }
    },
  });

  // ---- signature subtitle: rail-label (row 5 on). Each 2–3-word group slides in along a steel rail plate at the top
  //   (line mask, E.bez(.25,.8,.25,1) 0.22 s), older groups slide on left and dim; the key word sits on a die-cut
  //   sticker plate (the hook's sticker language). Section 1 shows none (its type is the subtitle).
  const FOLLOW = [0, .06, .13, .17, .24];
  E.capStyle('rail-label', {
    build(c, i, el) {
      const g0 = FB.geo();
      if (c.out <= g0.end + .01) return () => { el.style.opacity = 0; el.style.display = 'none' };
      css(el, { top: '-968px', height: '150px' });
      let rank = 0; const rk = c.words.map((w, j) => (rank = j && w.at === c.words[j - 1].at ? rank + 1 : 0));
      const html = c.words.map(w => {
        const key = !!w.k;
        return `<span class="w" style="position:relative;display:inline-block;margin:0 ${key ? 10 : 0}px;padding:${key ? '2px 14px 6px' : '2px 2px 6px'};border-radius:10px;${key ? `background:linear-gradient(170deg,#F2FAF8,#D5E6E3);color:${FB.C.g1};box-shadow:0 8px 18px rgba(2,10,14,.45)` : `color:${FB.C.type};text-shadow:0 2px 14px rgba(0,0,0,.6)`};font-size:46px;font-weight:600;letter-spacing:-.01em">${E.esc(w.t)}</span>${w.sp ? ' ' : ''}`;
      }).join('');
      el.innerHTML = `<div style="position:absolute;left:0;top:0;width:817px;text-align:center;line-height:1.25;overflow:hidden;padding:6px 0">${html}</div>`;
      const ws = [...el.querySelectorAll('.w')].map((s, j) => ({ s, w: c.words[j], at: c.words[j].at + FOLLOW[Math.min(rk[j], 4)] }));
      const groups = [...new Set(c.words.map(w => w.at))];
      return t => {
        ws.forEach(o => {
          const u = t - o.at, k = cv.mask(P(u, 0, .22)), op = cv.fade(P(u, 0, .11));
          const nextG = groups.find(gg => gg > o.w.at), old = nextG !== undefined ? cv.fade(P(t, nextG, nextG + .2)) : 0;
          o.s.style.opacity = u < -.001 ? 0 : (op * (o.w.k ? 1 : lerp(1, .6, old))).toFixed(3);
          o.s.style.transform = `translateX(${(60 * (1 - k)).toFixed(1)}px)`;
        });
      };
    },
  });
})();
