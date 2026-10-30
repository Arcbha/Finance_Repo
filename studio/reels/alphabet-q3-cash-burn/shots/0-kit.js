// alphabet-q3-cash-burn — the reel's own world (v3, 2026-10-30: one object, few words).
//   background 'monsoon-kerb' : a city kerb at night in the rain — drifting street-light bokeh, rain streaks, wet-road
//                               reflections that shimmer, puddle rings, grain. The cash machine stands in it.
//   capStyle  'emboss'        : bank-card lettering — each sense group presses up out of the dark like the raised
//                               characters on a debit card (flat → bevelled), then one specular glint runs across it.
//   E.atmKit                  : the street cash machine wearing Google's "G" (AtmNight, AtmYears, AtmShares draw it).
//   E.note / E.noteAt         : a ₹100 note (lavender) as a flying object.
'use strict';
(() => {
  const { P, eOut, eIO, lerp, clamp, css, esc } = E;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const mix = (a, b, k) => a.map((v, i) => Math.round(lerp(v, b[i], k)));
  const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  E.kh = hash;
  // T29 type ladder — the only four sizes in the reel (CSS px): hero · heading · subtitle size · tag
  E.TY = { hero: 150, head: 84, sub: 52, tag: 28 };

  // ------------------------------------------------------------------ background: monsoon kerb
  E.background('monsoon-kerb', {
    build(el) {
      el.style.background = 'none';
      const cv = E.el('<canvas width="540" height="960" style="position:absolute;inset:0;width:1080px;height:1920px"></canvas>');
      el.append(cv); el._g = cv.getContext('2d');
      const gt = document.createElement('canvas'); gt.width = gt.height = 128; const gg = gt.getContext('2d'), id = gg.createImageData(128, 128);
      for (let i = 0; i < 128 * 128; i++) { const v = 128 + (hash(i * 1.7) - .5) * 80; id.data.set([v, v, v, 20], i * 4) }
      gg.putImageData(id, 0, 0); el._grain = gt;
    },
    render(el, t) {
      const g = el._g, W = 540, H = 960;
      const acc = E.rgb('accentRGB'), loss = E.rgb('lossRGB'), gain = E.rgb('gainRGB');
      const sodium = mix(loss, [255, 196, 80], .62), teal = mix(gain, [30, 140, 210], .55), violet = mix(loss, [150, 110, 255], .7);
      const bg = g.createLinearGradient(0, 0, 0, H);
      bg.addColorStop(0, 'rgb(6,12,22)'); bg.addColorStop(.22, 'rgb(22,40,56)'); bg.addColorStop(.42, 'rgb(52,62,74)'); bg.addColorStop(.58, 'rgb(26,34,46)'); bg.addColorStop(.74, 'rgb(5,8,13)'); bg.addColorStop(.86, 'rgb(30,38,50)'); bg.addColorStop(1, 'rgb(14,20,28)');
      g.globalCompositeOperation = 'source-over'; g.fillStyle = bg; g.fillRect(0, 0, W, H);
      // street-light bokeh: soft discs, three depths, drifting slowly sideways
      const pal = [sodium, teal, violet, acc, sodium, teal];
      g.globalCompositeOperation = 'lighter';
      const disc = (x, y, r, c, a) => { const rg = g.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, rgba(c, a)); rg.addColorStop(.62, rgba(c, a * .7)); rg.addColorStop(1, rgba(c, 0)); g.fillStyle = rg; g.fillRect(x - r, y - r, 2 * r, 2 * r) };
      const lights = [];
      for (let i = 0; i < 34; i++) {
        const dep = hash(i + 2), r = 12 + dep * 46, sp = 2 + dep * 7;
        const x = ((hash(i) * (W + 120) + t * sp * (i % 2 ? 1 : -1)) % (W + 120) + W + 120) % (W + 120) - 60;
        const y = H * (.08 + hash(i + 5) * .56), c = pal[i % pal.length], a = (.14 + hash(i + 7) * .26) * (.85 + .15 * Math.sin(t * (.7 + hash(i + 9)) + i));
        disc(x, y, r, c, a); lights.push([x, y, r, c, a]);
      }
      // wet road: the lights smear down into vertical reflections that shimmer
      const ry = H * .74;
      lights.forEach(([x, y, r, c, a], i) => {
        const w = r * .55, sh = Math.sin(t * 2.3 + i * 1.7) * 2.5, gr = g.createLinearGradient(0, ry, 0, H);
        gr.addColorStop(0, rgba(c, a * .5)); gr.addColorStop(1, rgba(c, 0));
        g.fillStyle = gr; g.fillRect(x - w / 2 + sh, ry + (y / H) * 30, w, H - ry);
      });
      // puddle rings
      for (let i = 0; i < 14; i++) {
        const per = 1.3 + hash(i + 31) * .9, u = ((t + hash(i + 33) * per) % per) / per;
        const x = hash(i + 35) * W, y = ry + 30 + hash(i + 37) * (H - ry - 40);
        g.strokeStyle = rgba([200, 220, 235], .22 * (1 - u)); g.lineWidth = 1; g.beginPath(); g.ellipse(x, y, 3 + u * 26, 1 + u * 6, 0, 0, 6.283); g.stroke();
      }
      // rain: thin slanted streaks, deterministic per index
      for (let i = 0; i < 160; i++) {
        const sp = 520 + hash(i + 41) * 380, len = 10 + hash(i + 43) * 22, x0 = hash(i + 45) * (W + 80) - 40;
        const y = ((hash(i + 47) * H + t * sp) % (H + 60)) - 30, x = x0 + y * .12;
        g.strokeStyle = rgba([190, 215, 235], .08 + hash(i + 49) * .14); g.lineWidth = .8;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x + len * .12, y + len); g.stroke();
      }
      g.globalCompositeOperation = 'source-over';
      const vg = g.createRadialGradient(W / 2, H * .44, W * .25, W / 2, H * .5, H * .74);
      vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.66)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
      const f = Math.floor(t * 25), ox = Math.floor(hash(f) * 128), oy = Math.floor(hash(f + 1) * 128);
      g.save(); g.translate(-ox, -oy); g.fillStyle = g.createPattern(el._grain, 'repeat'); g.fillRect(0, 0, W + 128, H + 128); g.restore();
    },
  });

  // ------------------------------------------------------------------ signature subtitle: embossed card lettering
  E.capStyle('emboss', {
    build(c, i, el) {
      const toks = c.words, right = i % 2 === 1, chars = toks.map(w => w.t).join(' ').length;
      const fs = E.TY.sub;   // one subtitle size (T29): the line wraps, it never shrinks or grows
      el.innerHTML = `<div style="position:absolute;${right ? 'right:0;text-align:right' : 'left:0;text-align:left'};bottom:22px;width:817px;line-height:1.02;letter-spacing:.02em;font-weight:600;text-transform:uppercase">${toks.map(w =>
        `<span class="w eb" style="position:relative;display:inline-block;white-space:pre;font-size:${fs}px"><span class="ink" style="position:relative;display:inline-block">${esc(w.t)}</span>${w.sp ? ' ' : ''}</span>`).join('')}</div>`;
      const inks = [...el.querySelectorAll('.eb .ink')];
      return (t, { out }) => {
        inks.forEach((ink, j) => {
          const w = toks[j], k = eOut(P(t, w.at - 0.04, w.at + 0.24)), on = t >= w.at - 0.04;
          const base = w.k === '_' ? ['#ffd2cc', 'var(--lossHi)', '#8a2a22'] : w.k ? ['#f6ffd0', 'var(--accentHi)', '#6f8f12'] : ['#ffffff', '#cfd6de', '#7d8794'];
          // the glint: a bright band runs across the word once as it finishes pressing up
          const gl = P(t, w.at + 0.12, w.at + 0.62), gx = lerp(-60, 160, gl), glA = gl > 0 && gl < 1 ? .95 : 0;
          css(ink, {
            opacity: on ? 1 : 0,
            backgroundImage: `linear-gradient(105deg,rgba(255,255,255,0) ${gx - 18}%,rgba(255,255,255,${glA}) ${gx}%,rgba(255,255,255,0) ${gx + 18}%),linear-gradient(180deg,${base[0]} 0%,${base[1]} 52%,${base[2]} 100%)`,
            WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
            transform: `scale(${lerp(1.06, 1, k)})`, transformOrigin: '50% 60%',
            // bevel: a highlight up-left and a cast shadow down-right grow as the letters rise
            filter: `blur(${(1 - k) * 4}px) drop-shadow(${-1.2 * k}px ${-1.2 * k}px 0 rgba(255,255,255,${.35 * k})) drop-shadow(${2.5 * k}px ${3 * k}px 0 rgba(0,0,0,${.7 * k})) drop-shadow(0 8px 18px rgba(0,0,0,.8))`,
          });
        });
        el.style.opacity = String(1 - (out || 0));
      };
    },
  });

  // ------------------------------------------------------------------ hand-off subtitle: the cue lands on the machine's glass
  // T29 hand-off: a statement inside the shot, at the subtitle size, building word by word in screen light on the glass
  // the shot marks with data-glass (QuoteScreen's macro, AtmNight close's screen); the next cue drops into the band in
  // emboss. It is the caption itself, so the same words are never on screen twice. Position follows the glass live.
  const opac = n => { let o = 1; for (let k = n; k && k.nodeType === 1; k = k.parentElement) { const cs = getComputedStyle(k); if (cs.display === 'none' || cs.visibility === 'hidden') return 0; o *= parseFloat(cs.opacity || 1) } return o };
  E.capStyle('glass', {
    build(c, i, el) {
      const toks = c.words;
      el.innerHTML = `<div class="gbox" style="position:absolute;left:0;top:0;width:600px;height:200px;display:flex;flex-wrap:wrap;justify-content:center;align-content:center;text-align:center;line-height:1.08;letter-spacing:.02em;font-weight:600;text-transform:uppercase;font-size:${E.TY.sub}px">${toks.map(w =>
        `<span class="gw" style="display:inline-block;white-space:pre">${esc(w.t)}${w.sp ? ' ' : ''}</span>`).join('')}</div>`;
      const box = el.querySelector('.gbox'), ws = [...el.querySelectorAll('.gw')];
      return (t, { out }) => {
        let tg = null, best = .05;
        document.querySelectorAll('[data-glass]').forEach(n => { const r = n.getBoundingClientRect(), o = r.width > 20 ? opac(n) : 0; if (o > best) { best = o; tg = n } });
        if (tg) {
          const re = el.getBoundingClientRect(), rt = tg.getBoundingClientRect(), sc = el.offsetWidth ? re.width / el.offsetWidth : 1;
          css(box, { left: (rt.left - re.left) / sc + 'px', top: (rt.top - re.top) / sc + 'px', width: rt.width / sc + 'px', height: rt.height / sc + 'px' });
        }
        ws.forEach((n, j) => {
          const w = toks[j], k = eOut(P(t, w.at - 0.04, w.at + 0.22)), on = t >= w.at - 0.04;
          css(n, { opacity: on ? k : 0, transform: `scale(${lerp(1.08, 1, k)})`, filter: `blur(${(1 - k) * 4}px)`,
            color: w.k ? '#ffffff' : 'var(--accentHi)',
            textShadow: w.k ? '0 0 22px rgba(var(--accentRGB),1),0 0 4px rgba(255,255,255,.9)' : '0 0 18px rgba(var(--accentRGB),.85),0 0 2px rgba(var(--accentRGB),1)' });
        });
        el.style.opacity = String((1 - (out || 0)) * (tg ? 1 : 0));
      };
    },
  });

  // ------------------------------------------------------------------ the ₹100 note as an object
  // the ₹ printed on the note is part of the picture (an image, not shot text: it never counts as a word on screen)
  const RUPEE = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="56" height="70" viewBox="0 0 56 70"><path d="M8 8h40M8 22h40M18 8c22 0 22 28 0 28H10l30 30" fill="none" stroke="rgba(70,40,120,.72)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>');
  E.note = (extra = '') => E.el(`<div class="abs" data-asset="rupee-note" style="left:0;top:0;width:300px;height:140px;border-radius:6px;transform-origin:50% 50%;${extra}
      background:radial-gradient(60px 54px at 78% 50%,rgba(255,255,255,.55),rgba(255,255,255,0) 70%),repeating-radial-gradient(circle at 30% 50%,rgba(90,60,140,.0) 0 6px,rgba(90,60,140,.16) 6px 7px),linear-gradient(135deg,#c7b5e6,#a58fd0 45%,#bfa9e2 70%,#9a83c6);
      box-shadow:inset 0 0 0 5px rgba(255,255,255,.35),inset 0 0 0 7px rgba(90,60,140,.35),0 10px 26px rgba(0,0,0,.55)">
      <div class="abs" style="left:186px;top:0;width:5px;height:140px;background:linear-gradient(180deg,rgba(40,140,120,.8),rgba(40,90,170,.8))"></div>
      <div class="abs" style="left:18px;top:24px;width:56px;height:70px;background:url(&quot;${RUPEE}&quot;) center/contain no-repeat"></div></div>`);
  // x, y = centre in world px; s = scale; sy = vertical squash (1 flat-on … 0 edge-on, entering a slot)
  E.noteAt = (n, x, y, s, rot, sy = 1, op = 1, blur = 0) => css(n, { transform: `translate(${x - 150}px,${y - 70}px) rotate(${rot}deg) scale(${s},${s * sy})`, opacity: op, filter: blur > .2 ? `blur(${blur}px)` : 'none' });

  // ------------------------------------------------------------------ the cash machine
  // World layout (zoom 1): kiosk x 128–828; body x 188–768, y 330–1560; fascia (G) y 340–480; screen glass x 246–710,
  // y 538–822; keypad y 880–1020; cash slot x 268–688, y 1075–1105 (centre y 1090); tray y 1130–1175.
  // Frame-0 / final framing: cam (478, 900) at zoom ≈ 1.18–1.24.
  const M = { cx: 478, slotY: 1090, slotX0: 268, slotX1: 688, trayY: 1140, scrX0: 246, scrX1: 710, scrY0: 538, scrY1: 822 };
  const G4 = ['#4285F4', '#EA4335', '#FBBC05', '#34A853'];   // the "G" mark's own four colours (brand asset, not theme)
  E.gMark = size => `<svg width="${size}" height="${size}" viewBox="0 0 48 48"><path fill="${G4[1]}" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="${G4[0]}" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="${G4[2]}" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="${G4[3]}" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>`;
  E.G4 = G4;
  E.atmKit = () => {
    const el = E.el(`<div class="abs" data-asset="atm" style="left:0;top:0;width:1080px;height:1920px">
      <div class="abs warm" style="left:-200px;top:-200px;width:1480px;height:2320px;opacity:0"></div>
      <div class="abs" style="left:128px;top:250px;width:700px;height:1400px;border-radius:44px 44px 0 0;background:linear-gradient(90deg,#07090c,#1a1f26 12%,#0d1015 50%,#1a1f26 88%,#07090c);box-shadow:0 0 0 6px rgba(255,255,255,.04),0 40px 90px rgba(0,0,0,.8)"></div>
      <div class="abs lamp" style="left:168px;top:262px;width:620px;height:22px;border-radius:11px;background:linear-gradient(180deg,#f4fbff,#bfe6ff);box-shadow:0 0 40px rgba(200,235,255,.9),0 0 120px rgba(200,235,255,.5)"></div>
      <div class="abs" style="left:128px;top:284px;width:700px;height:700px;background:radial-gradient(70% 60% at 50% 0%,rgba(200,235,255,.22),rgba(200,235,255,0))"></div>
      <div class="abs" style="left:188px;top:330px;width:580px;height:1230px;border-radius:26px 26px 0 0;background:linear-gradient(90deg,#2a3038,#59626d 9%,#3b424b 22%,#4d5560 50%,#363c45 78%,#5d6670 91%,#262b33),linear-gradient(180deg,#000,#000);box-shadow:inset 0 2px 0 rgba(255,255,255,.25)"></div>
      <div class="abs" style="left:188px;top:1180px;width:580px;height:380px;background:linear-gradient(180deg,rgba(0,0,0,.25),rgba(0,0,0,.74) 55%,rgba(0,0,0,.88))"></div>
      <div class="abs" style="left:188px;top:1170px;width:580px;height:300px;background:radial-gradient(60% 50% at 50% 0%,rgba(var(--accentRGB),.16),rgba(var(--accentRGB),0)),repeating-linear-gradient(90deg,rgba(255,255,255,.03) 0 3px,rgba(255,255,255,0) 3px 9px)"></div>
      <div class="abs" style="left:208px;top:342px;width:540px;height:138px;border-radius:16px;background:linear-gradient(180deg,#0b0d10,#15191f);box-shadow:inset 0 0 0 2px rgba(255,255,255,.08)">
        <div class="abs halo" style="left:170px;top:-30px;width:200px;height:200px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.35),rgba(255,255,255,0))"></div>
        <div class="abs" style="left:226px;top:25px;width:88px;height:88px;border-radius:50%;background:#fff;box-shadow:0 0 30px rgba(255,255,255,.6)"></div>
        <div class="abs" style="left:236px;top:35px">${E.gMark(68)}</div></div>
      <div class="abs" style="left:228px;top:520px;width:500px;height:320px;border-radius:22px;background:linear-gradient(180deg,#15191f,#0a0c0f);box-shadow:inset 0 0 0 3px rgba(255,255,255,.07),0 6px 18px rgba(0,0,0,.6)"></div>
      <div class="abs glass" style="left:${M.scrX0}px;top:${M.scrY0}px;width:${M.scrX1 - M.scrX0}px;height:${M.scrY1 - M.scrY0}px;border-radius:10px;overflow:hidden">
        <div class="abs scrbg" style="inset:0"></div>
        <div class="abs" style="inset:0;background:repeating-linear-gradient(180deg,rgba(0,0,0,0) 0 3px,rgba(0,0,0,.22) 3px 4px)"></div>
        <div class="abs refl" style="top:-40%;width:120px;height:180%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.10),rgba(255,255,255,0));transform:rotate(18deg)"></div></div>
      <div class="abs scr" style="left:${M.scrX0}px;top:${M.scrY0}px;width:${M.scrX1 - M.scrX0}px;height:${M.scrY1 - M.scrY0}px"></div>
      ${Array.from({ length: 12 }, (_, k) => `<div class="abs" style="left:${258 + (k % 3) * 70}px;top:${878 + Math.floor(k / 3) * 36}px;width:58px;height:26px;border-radius:6px;background:linear-gradient(180deg,#9aa4ae,#5d6670);box-shadow:0 3px 0 #1d2227,inset 0 1px 0 rgba(255,255,255,.5)"></div>`).join('')}
      <div class="abs" style="left:538px;top:900px;width:172px;height:38px;border-radius:8px;background:#07090b;box-shadow:inset 0 3px 6px rgba(0,0,0,.9),0 0 0 3px rgba(255,255,255,.08)"></div>
      <div class="abs cardled" style="left:556px;top:944px;width:136px;height:5px;border-radius:3px"></div>
      <div class="abs" style="left:${M.slotX0 - 14}px;top:1062px;width:${M.slotX1 - M.slotX0 + 28}px;height:56px;border-radius:12px;background:linear-gradient(180deg,#3d444d,#20252b);box-shadow:inset 0 1px 0 rgba(255,255,255,.3)"></div>
      <div class="abs slotglow" style="left:${M.slotX0 - 60}px;top:1020px;width:${M.slotX1 - M.slotX0 + 120}px;height:150px;border-radius:50%"></div>
      <div class="abs" style="left:${M.slotX0}px;top:1075px;width:${M.slotX1 - M.slotX0}px;height:30px;border-radius:6px;background:#020304;box-shadow:inset 0 6px 10px rgba(0,0,0,1)"></div>
      <div class="abs lip" style="left:${M.slotX0 + 10}px;top:1108px;width:${M.slotX1 - M.slotX0 - 20}px;height:6px;border-radius:3px"></div>
      <div class="abs" style="left:208px;top:${M.trayY - 10}px;width:540px;height:44px;border-radius:6px;background:linear-gradient(180deg,#7a838e,#3a4048 40%,#15181c);box-shadow:0 18px 30px rgba(0,0,0,.7)"></div>
      <div class="abs warm2" style="left:128px;top:250px;width:700px;height:1310px;border-radius:44px 44px 0 0;mix-blend-mode:soft-light;opacity:0;background:linear-gradient(180deg,rgba(255,196,110,.95),rgba(255,140,60,.7))"></div>
      <div class="abs notes" style="left:0;top:0;width:1080px;height:1920px"></div>
      <div class="abs shutter" data-asset="shutter" style="left:${M.slotX0 - 8}px;top:1068px;width:${M.slotX1 - M.slotX0 + 16}px;height:44px;border-radius:6px;background:repeating-linear-gradient(180deg,#a7b0ba 0 6px,#6b737d 6px 9px);box-shadow:0 6px 14px rgba(0,0,0,.7);transform-origin:50% 0;opacity:0"></div>
    </div>`);
    const q = s => el.querySelector(s);
    const warm = q('.warm'), warm2 = q('.warm2'), scrbg = q('.scrbg'), refl = q('.refl'), lip = q('.lip'), glow = q('.slotglow'), halo = q('.halo'), cardled = q('.cardled'), shutter = q('.shutter');
    return {
      el, M, scr: q('.scr'), notes: q('.notes'),
      // st: { warm 0..1 (golden past light), lip 'idle'|'pay'|'eat', flash 0..1 (slot flash), red 0..1 (screen alarm), shut 0..1 }
      set(t, st = {}) {
        const wv = st.warm || 0;
        css(warm, { opacity: wv * .8, background: `radial-gradient(70% 45% at 22% 26%,rgba(255,206,130,.8),rgba(255,150,60,.22) 60%,rgba(40,20,10,0)),linear-gradient(200deg,rgba(255,190,110,.22),rgba(120,70,30,.06) 60%,rgba(0,0,0,0))` });
        warm2.style.opacity = String(wv * .75);
        const red = st.red || 0;
        scrbg.style.background = `radial-gradient(90% 80% at 50% 45%,rgba(${mix(E.rgb('accentRGB'), E.rgb('lossRGB'), red).join(',')},${.22 + .1 * red}),rgba(4,8,6,.96) 75%),#030504`;
        css(refl, { left: (((t * 22) % 700) - 160) + 'px' });
        const mode = st.lip || 'idle', fl = st.flash || 0, pulse = .55 + .45 * Math.sin(t * 9);
        const c = mode === 'eat' ? E.rgb('lossRGB') : mode === 'pay' ? E.rgb('gainRGB') : E.rgb('accentRGB');
        const a = mode === 'idle' ? .55 + .2 * Math.sin(t * 2) : .75 + .25 * pulse;
        css(lip, { background: rgba(mix(c, [255, 255, 255], .25), 1), boxShadow: `0 0 ${14 + 30 * fl}px ${rgba(c, Math.min(1, a + fl))}`, opacity: a });
        css(glow, { background: `radial-gradient(closest-side,${rgba(c, .18 + .45 * fl)},${rgba(c, 0)})` });
        halo.style.opacity = String(.6 + .25 * Math.sin(t * 1.7));
        css(cardled, { background: rgba(E.rgb('accentRGB'), .5 + .5 * (Math.sin(t * 3) > 0 ? 1 : .2)), boxShadow: `0 0 10px ${rgba(E.rgb('accentRGB'), .8)}` });
        const sh = st.shut || 0;
        css(shutter, { opacity: sh > 0 ? 1 : 0, transform: `scaleY(${sh})` });
      },
    };
  };
  E.atmM = M;
  // a note sucked into the slot from the dark at the frame's sides (kept above the caption band): u 0..1 → noteAt args
  E.inPath = (i, u, salt = 0) => {
    const side = (i + salt) % 2 ? 1 : -1, x0 = M.cx + side * (600 + hash(i + 70 + salt) * 160), y0 = 820 + hash(i + 71 + salt) * 170, k = Math.pow(u, 1.7);
    return [lerp(x0, M.cx, k), lerp(y0, M.slotY, k) - Math.sin(k * Math.PI) * 60, lerp(2.0, 1.3, k), side * -28 * (1 - k) + Math.sin(u * 20 + i) * 6 * (1 - k), u < .84 ? 1 : 1 - (u - .84) / .16, 1, (1 - k) * 5];
  };

  // screen text helper: one or two centred lines on the machine's glass, in screen light
  E.scrText = (html, size, extra = '') => E.el(`<div class="abs" style="left:0;top:0;width:${M.scrX1 - M.scrX0}px;height:${M.scrY1 - M.scrY0}px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-weight:650;font-size:${size}px;line-height:1.02;letter-spacing:.01em;color:var(--accentHi);text-shadow:0 0 18px rgba(var(--accentRGB),.85),0 0 2px rgba(var(--accentRGB),1);${extra}">${html}</div>`);
})();
