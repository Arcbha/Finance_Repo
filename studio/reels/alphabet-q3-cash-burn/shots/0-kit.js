// alphabet-q3-cash-burn — the reel's own world, subtitle and the shared cash gauge.
//   background 'boiler-room'  : a dark boiler room — parallax pipe silhouettes, furnace glow breathing from below,
//                               rising embers, haze. Every colour comes from the ember theme tokens.
//   capStyle  'stencil'       : each sense group is sprayed on through a stencil (a bridge gap cuts every letter),
//                               overspray haze, the type lit from below by the furnace.
//   E.gaugeKit                : Google's cash-left-over-after-spending sight glass (CashGauge + FundPipe draw the same object).
'use strict';
(() => {
  const { P, eOut, eIO, lerp, clamp, css, esc } = E;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const mix = (a, b, k) => a.map((v, i) => Math.round(lerp(v, b[i], k)));
  const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

  // ------------------------------------------------------------------ background
  E.background('boiler-room', {
    build(el) {
      el.style.background = 'none';
      const cv = E.el('<canvas width="540" height="960" style="position:absolute;inset:0;width:1080px;height:1920px"></canvas>');
      el.append(cv); el._g = cv.getContext('2d');
      // grain tile, drawn once (seeded)
      const gt = document.createElement('canvas'); gt.width = gt.height = 128; const gg = gt.getContext('2d'), id = gg.createImageData(128, 128);
      for (let i = 0; i < 128 * 128; i++) { const v = 128 + (hash(i * 1.7) - .5) * 70; id.data.set([v, v, v, 22], i * 4) }
      gg.putImageData(id, 0, 0); el._grain = gt;
    },
    render(el, t) {
      const g = el._g, W = 540, H = 960;
      const ink = E.rgb('inkRGB'), sh = E.rgb('shadowRGB'), acc = E.rgb('accentRGB'), loss = E.rgb('lossRGB');
      const top = mix(ink, [0, 0, 0], .72), mid = mix(ink, sh, .5).map(v => Math.round(v * .72)), low = mix(sh, acc, .28);
      const bg = g.createLinearGradient(0, 0, 0, H);
      bg.addColorStop(0, rgba(top, 1)); bg.addColorStop(.55, rgba(mid, 1)); bg.addColorStop(1, rgba(low, 1));
      g.globalCompositeOperation = 'source-over'; g.fillStyle = bg; g.fillRect(0, 0, W, H);
      // furnace glow: breathes (two slow sines), slight left-right sway
      const br = .78 + .12 * Math.sin(t * 1.3) + .07 * Math.sin(t * 2.9 + 1.1);
      const fx = W * (.5 + .04 * Math.sin(t * .37)), fg = g.createRadialGradient(fx, H * 1.02, 10, fx, H * 1.02, H * .62);
      fg.addColorStop(0, rgba(mix(acc, [255, 214, 160], .35), .62 * br)); fg.addColorStop(.35, rgba(acc, .30 * br)); fg.addColorStop(1, rgba(loss, 0));
      g.globalCompositeOperation = 'lighter'; g.fillStyle = fg; g.fillRect(0, 0, W, H);
      g.globalCompositeOperation = 'source-over';
      // parallax pipes: three depths, drifting up very slowly (the camera sinking into the room)
      const pipes = [[.06, 34, .14, 9], [.88, 46, .2, 13], [.3, 18, .08, 6], [.72, 22, .1, 7], [.97, 14, .06, 4]];
      pipes.forEach(([x, w, a, sp], i) => {
        const px = x * W, pg = g.createLinearGradient(px - w / 2, 0, px + w / 2, 0);
        pg.addColorStop(0, rgba(mix(top, [0, 0, 0], .4), a * 3)); pg.addColorStop(.32, rgba(mix(acc, [255, 230, 200], .2), a)); pg.addColorStop(.5, rgba(mid, a * 2.6)); pg.addColorStop(1, rgba([0, 0, 0], a * 3));
        g.fillStyle = pg; g.fillRect(px - w / 2, 0, w, H);
        for (let k = 0; k < 4; k++) {                   // flanges drift with the parallax
          const fy = ((k * 290 + i * 97 - t * sp) % (H + 120) + H + 120) % (H + 120) - 60;
          g.fillStyle = rgba(mix(acc, [255, 230, 200], .25), a * 1.4); g.fillRect(px - w / 2 - 4, fy, w + 8, 7);
        }
      });
      // a horizontal header pipe near the top, out of focus
      const hy = 118 + 6 * Math.sin(t * .21), hg = g.createLinearGradient(0, hy - 16, 0, hy + 16);
      hg.addColorStop(0, rgba([0, 0, 0], .5)); hg.addColorStop(.35, rgba(mix(acc, [255, 220, 190], .3), .16)); hg.addColorStop(1, rgba([0, 0, 0], .55));
      g.fillStyle = hg; g.fillRect(0, hy - 16, W, 32);
      // haze bands
      for (let k = 0; k < 2; k++) {
        const hz = g.createRadialGradient(W * (.25 + .5 * k) + 40 * Math.sin(t * .2 + k), H * (.45 + .2 * k), 10, W * (.25 + .5 * k), H * (.45 + .2 * k), W * .7);
        hz.addColorStop(0, rgba(mix(acc, [255, 240, 220], .5), .05)); hz.addColorStop(1, rgba(acc, 0));
        g.fillStyle = hz; g.fillRect(0, 0, W, H);
      }
      // embers rising from the furnace (ambient): deterministic per index
      g.globalCompositeOperation = 'lighter';
      for (let i = 0; i < 90; i++) {
        const sp = 28 + hash(i) * 70, life = H * 1.15, y = H + 20 - ((t * sp + hash(i + 9) * life) % life);
        const x = hash(i + 3) * W + 14 * Math.sin(t * (.6 + hash(i + 5)) + i), s = .6 + hash(i + 7) * 1.8;
        const fade = clamp(1 - (H - y) / (H * .95)) * (.55 + .45 * Math.sin(t * 7 + i * 3));
        g.fillStyle = rgba(mix(acc, [255, 220, 150], hash(i + 11) * .7), .85 * fade); g.beginPath(); g.arc(x, y, s, 0, 6.283); g.fill();
      }
      g.globalCompositeOperation = 'source-over';
      // vignette + grain
      const vg = g.createRadialGradient(W / 2, H * .45, W * .3, W / 2, H * .5, H * .72);
      vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.62)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
      const f = Math.floor(t * 25), ox = Math.floor(hash(f) * 128), oy = Math.floor(hash(f + 1) * 128);
      g.save(); g.translate(-ox, -oy); g.fillStyle = g.createPattern(el._grain, 'repeat'); g.fillRect(0, 0, W + 128, H + 128); g.restore();
    },
  });

  // ------------------------------------------------------------------ signature subtitle: stencil spray
  E.capStyle('stencil', {
    build(c, i, el) {
      const toks = c.words, right = i % 2 === 1, chars = toks.map(w => w.t).join(' ').length;
      // largest size whose lines (estimated at 0.72 em per uppercase glyph) fit the 236 px band
      let fs = 92;
      while (fs > 46 && Math.ceil(chars * .72 * fs / 760) * fs * 1.0 > 236) fs -= 2;
      // the bridge: a hairline cut through every letter at 54% of the cap height (a stencil's ties)
      const mask = 'linear-gradient(180deg,#000 0,#000 51%,transparent 51%,transparent 57%,#000 57%,#000 100%)';
      el.innerHTML = `<div style="position:absolute;${right ? 'right:0;text-align:right' : 'left:0;text-align:left'};bottom:22px;width:817px;line-height:.98;letter-spacing:.01em;font-weight:650;text-transform:uppercase">${toks.map(w =>
        `<span class="w st" style="position:relative;display:inline-block;white-space:pre;font-size:${w.k ? Math.round(fs * 1.08) : fs}px"><span class="haze" style="position:absolute;left:-8%;right:-8%;top:-18%;bottom:-18%;border-radius:40%"></span><span class="ink" style="position:relative;display:inline-block;-webkit-mask-image:${mask};mask-image:${mask}">${esc(w.t)}</span>${w.sp ? ' ' : ''}</span>`).join('')}</div>`;
      const spans = [...el.querySelectorAll('.st')].map(s => [s.querySelector('.haze'), s.querySelector('.ink')]);
      const cream = E.T.surf0, hot = E.T.accentHi, acc = E.T.accentRGB, loss = E.T.lossHi;
      return (t, { out }) => {
        spans.forEach(([hz, ink], j) => {
          const w = toks[j], k = eOut(P(t, w.at - 0.03, w.at + 0.26)), on = t >= w.at - 0.03;
          // spray sweep: the paint arrives left → right through the stencil
          const top = w.k === '_' ? loss : w.k ? hot : cream;
          css(ink, { clipPath: `inset(-20% ${100 - 100 * k}% -20% 0)`, opacity: on ? 1 : 0,
            backgroundImage: `linear-gradient(0deg,${w.k ? loss : hot} 0%,${top} 46%,${w.k ? hot : cream} 100%)`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
            filter: `blur(${(1 - k) * 5}px) drop-shadow(0 3px 10px rgba(0,0,0,.75))` });
          // overspray: a warm mist that hangs a moment, then settles to a faint halo
          const mist = on ? (1 - eOut(P(t, w.at + 0.1, w.at + 0.9))) * .55 + .12 : 0;
          css(hz, { background: `radial-gradient(closest-side,rgba(${acc},${mist}),rgba(${acc},0))`, filter: 'blur(10px)', opacity: 1 - out });
        });
      };
    },
  });

  // ------------------------------------------------------------------ the gauge (shared by CashGauge and FundPipe)
  // World layout (zoom 1.0): tube x 170–310, glass y 520–1150, ZERO at y 760; pipe y 915–945 from x 310 to 520;
  // fund card x 520–850, y 820–1040. Tight framing (frame 0) = cam (240, 845) at zoom ≈ 1.1–1.14.
  const G = { x0: 170, x1: 310, y0: 520, y1: 1150, zero: 760, pipeY: 930, cardX: 520 };
  G.yOf = lv => lv >= 0 ? G.zero - lv * (G.zero - G.y0 - 18) : G.zero - lv * (G.y1 - G.zero - 18);   // lv: +1 full … −1 empty
  E.gaugeKit = (uid, logo) => {
    const w = G.x1 - G.x0, h = G.y1 - G.y0;
    const el = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px">
      <div class="abs" style="left:${G.x0 - 60}px;top:${G.y0 - 40}px;width:${w + 120}px;height:${h + 80}px;border-radius:120px;background:radial-gradient(closest-side,rgba(var(--lossRGB),.0),rgba(var(--lossRGB),0))"></div>
      <div class="abs" style="left:${G.x0 - 16}px;top:${G.y0 - 30}px;width:${w + 32}px;height:34px;border-radius:12px;background:linear-gradient(180deg,var(--accentHi),var(--accent) 45%,var(--fieldDeep));box-shadow:0 10px 24px rgba(0,0,0,.5)"></div>
      <div class="abs" style="left:${G.x0}px;top:${G.y0}px;width:${w}px;height:${h}px;border-radius:30px;overflow:hidden;background:linear-gradient(90deg,rgba(255,255,255,.05),rgba(255,255,255,.13) 22%,rgba(255,255,255,.03) 48%,rgba(255,255,255,.08) 86%,rgba(255,255,255,.02));box-shadow:inset 0 0 0 3px rgba(var(--accentRGB),.55),inset 0 0 40px rgba(0,0,0,.6)">
        <div class="abs liq" style="left:10px;right:10px;border-radius:14px"></div>
        <div class="abs bub" style="inset:0"></div>
        <div class="abs" style="left:14px;top:0;width:18px;height:100%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.22),rgba(255,255,255,0))"></div></div>
      <div class="abs" style="left:${G.x0 - 16}px;top:${G.y1 - 4}px;width:${w + 32}px;height:34px;border-radius:12px;background:linear-gradient(180deg,var(--accentHi),var(--accent) 45%,var(--fieldDeep));box-shadow:0 10px 24px rgba(0,0,0,.5)"></div>
      <div class="abs" style="left:${G.x0 - 22}px;top:${G.zero - 2}px;width:${w + 44}px;height:4px;background:var(--surf0);box-shadow:0 0 14px rgba(255,255,255,.6)"></div>
      <div class="abs" style="left:${G.x1 + 30}px;top:${G.zero - 16}px;font-weight:650;font-size:26px;letter-spacing:.14em;color:var(--surf0)">ZERO</div>
      <div class="abs zdn" style="left:${G.x1 + 30}px;top:${G.zero + 24}px;font-weight:600;font-size:22px;letter-spacing:.12em;color:var(--lossHi);opacity:.85">OVERSPENT</div>
      <div class="abs zup" style="left:${G.x1 + 30}px;top:${G.zero - 62}px;font-weight:600;font-size:22px;letter-spacing:.12em;color:var(--gainHi);opacity:.85">LEFT OVER</div>
      ${Array.from({ length: 13 }, (_, k) => { const y = G.y0 + 30 + k * (h - 60) / 12; return `<div class="abs" style="left:${G.x1 + 6}px;top:${y}px;width:${k % 3 ? 10 : 18}px;height:2px;background:rgba(var(--accentRGB),.6)"></div>` }).join('')}
      <div class="abs" style="left:${(G.x0 + G.x1) / 2 - 170}px;top:${G.y0 - 100}px;width:340px;text-align:center;white-space:nowrap;font-weight:600;font-size:21px;line-height:1.2;letter-spacing:.1em;color:var(--surf0)">CASH LEFT OVER<br>AFTER SPENDING</div>
      ${logo ? `<img class="abs" src="${E.asset(logo)}" style="left:${(G.x0 + G.x1) / 2 - 42}px;top:${G.y0 - 24}px;width:84px;height:auto;opacity:.95">` : ''}
    </div>`);
    const halo = el.children[0], liq = el.querySelector('.liq'), bub = el.querySelector('.bub');
    for (let i = 0; i < 9; i++) bub.append(E.el(`<div class="abs" style="width:${6 + hash(i) * 8}px;height:${6 + hash(i) * 8}px;border-radius:50%;border:1.5px solid rgba(255,255,255,.45)"></div>`));
    return {
      el, G,
      // lv = level (+1 full spare cash … −1 hole at the bottom); heat 0..1 = how hard it glows red
      set(t, lv, heat = 0) {
        const yl = G.yOf(lv), a = Math.min(yl, G.zero), b = Math.max(yl, G.zero), neg = lv < 0;
        css(liq, { top: (a - G.y0) + 'px', height: Math.max(0, b - a) + 'px',
          background: neg ? 'linear-gradient(180deg,var(--loss),var(--lossHi) 60%,var(--accentHi))' : 'linear-gradient(180deg,var(--gainHi),var(--gain))',
          boxShadow: neg ? '0 0 34px rgba(var(--lossRGB),.85)' : '0 0 28px rgba(var(--gainRGB),.7)' });
        css(halo, { background: `radial-gradient(closest-side,rgba(var(--lossRGB),${.55 * heat}),rgba(var(--lossRGB),0))` });
        [...bub.children].forEach((d, i) => {          // bubbles rise inside the liquid only
          const span = Math.max(1, b - a), y = b - G.y0 - ((t * (40 + hash(i + 2) * 50) + hash(i + 4) * span) % span);
          css(d, { left: (18 + hash(i + 6) * (w - 50)) + 'px', top: y + 'px', opacity: span > 30 ? .8 : 0 });
        });
      },
    };
  };
  E.gaugeG = G;
})();
