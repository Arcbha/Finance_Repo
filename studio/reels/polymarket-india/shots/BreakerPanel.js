// @shot {"props": ["plate", "breakers"], "anchors": ["in", "trips", "warns"]}
// BreakerPanel — the crackdown as the ground's lighting panel in the control room: a steel cabinet lit by one sodium
// work-lamp, four big breakers in a row (amber pilot lamp on = live). Each breaker trips on its spoken word (`trips`,
// one per breaker): the lever throws down, a spark, the pilot dies and the room loses a little light. `warns`: the next
// breaker's pilot flickers just before (content events between trips). breakers: [{big, small}] — big is the label.
'use strict';
E.shot('BreakerPanel', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5, B = p.breakers, n = B.length;
  const trips = at.trips, warns = at.warns || [];
  const X0 = 128, GAP = 12, BW = Math.floor((700 - GAP * (n - 1)) / n), Y0 = 560, BH = 520;
  let g, panel, units = [];
  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 880, 1.0], [N, 478, 820, 1.08]],
    fast: [],
    events: [T, ...trips, ...warns],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      panel = E.el(`<div class="abs" style="left:-60px;top:250px;width:1200px;height:1900px;border-radius:26px;background:linear-gradient(170deg,#3c3860 0%,#25223f 45%,#15132c 100%);box-shadow:inset 0 2px 0 rgba(255,220,170,.25),inset 0 0 0 2px rgba(0,0,0,.4),0 60px 120px rgba(0,0,0,.7)">
        <div class="abs" style="left:0;top:0;right:0;bottom:0;border-radius:26px;background:repeating-linear-gradient(92deg,rgba(255,255,255,.025) 0 1px,rgba(0,0,0,0) 1px 4px)"></div>
        ${[[150, 30], [1010, 30], [150, 1080], [1010, 1080]].map(([x, y]) => `<div class="abs" style="left:${x}px;top:${y}px;width:26px;height:26px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#8a8090,#2a2430)"></div>`).join('')}
        <div class="abs" style="left:248px;top:90px;width:580px;box-sizing:border-box;padding:20px 24px;text-align:center;border-radius:12px;background:linear-gradient(#1a1520,#100c15);box-shadow:inset 0 2px 6px rgba(0,0,0,.8),0 1px 0 rgba(255,220,170,.15);font-size:28px;font-weight:620;letter-spacing:.06em;text-transform:uppercase;color:#d9d2ec">${E.esc(p.plate)}</div>
        <div class="abs" style="left:150px;top:150px;width:880px;height:1;"></div>
        <div class="abs" style="left:110px;top:1130px;width:960px;height:4px;background:rgba(0,0,0,.55);box-shadow:0 2px 0 rgba(255,220,170,.08)"></div>
        ${[0, 1, 2, 3, 4, 5].map(k => `<div class="abs" style="left:${250 + k * 120}px;top:1200px;width:80px;height:14px;border-radius:7px;background:#07050a;box-shadow:inset 0 2px 4px #000,0 1px 0 rgba(255,220,170,.1)"></div>`).join('')}
      </div>`);
      cam.append(c, panel);
      units = B.map((b, i) => {
        const x = X0 + i * (BW + GAP);
        const u = E.el(`<div class="abs" style="left:${x}px;top:${Y0}px;width:${BW}px;height:${BH}px">
          <div class="abs" style="left:0;top:0;width:${BW}px;height:330px;border-radius:18px;background:linear-gradient(#141018,#0b080f);box-shadow:inset 0 3px 10px rgba(0,0,0,.9),0 1px 0 rgba(255,220,170,.12)"></div>
          <div class="pil abs" style="left:${BW / 2 - 17}px;top:24px;width:34px;height:34px;border-radius:50%"></div>
          <div class="slot abs" style="left:${BW / 2 - 18}px;top:84px;width:36px;height:220px;border-radius:18px;background:#050307;box-shadow:inset 0 2px 6px #000"></div>
          <div class="lev abs" style="left:${BW / 2 - 44}px;top:84px;width:88px;height:120px;border-radius:20px;background:linear-gradient(180deg,#f2ede6,#b9b0a6);box-shadow:0 10px 18px rgba(0,0,0,.6),inset 0 -6px 0 rgba(0,0,0,.18)"></div>
          <div class="spk abs" style="left:${BW / 2 - 90}px;top:120px;width:180px;height:180px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,246,228,.95),rgba(255,179,71,.5) 40%,rgba(255,120,40,0));opacity:0"></div>
          <div class="abs" style="left:0;width:${BW}px;top:350px;text-align:center">
            <div class="big" style="font-size:${Math.min(52, Math.floor((BW - 8) / (Math.max(...b.big.split(' ').map(w => w.length)) * 0.58)))}px;font-weight:650;letter-spacing:-.02em;color:#fff3e0;line-height:1">${E.esc(b.big)}</div>
            <div style="margin-top:12px;font-size:24px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:#b8b0d8;line-height:1.2">${E.esc(b.small)}</div>
          </div></div>`);
        panel.parentNode.appendChild(u);
        return { u, pil: u.querySelector('.pil'), lev: u.querySelector('.lev'), spk: u.querySelector('.spk'), big: u.querySelector('.big') };
      });
    },
    render(t) {
      const tripped = trips.filter(x => t >= x).length;
      const dim = 1 - 0.13 * tripped - 0.05 * E.P(t, trips[0] || T, (trips[trips.length - 1] || T) + 0.5);
      // the room: dark, one sodium work-lamp above the cabinet, haze in its cone
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#0a0710'; g.fillRect(-120, -160, 1320, 2240);
      const wall = g.createLinearGradient(0, 0, 0, 1920); wall.addColorStop(0, '#1c1746'); wall.addColorStop(1, '#0c0a26');
      g.fillStyle = wall; g.fillRect(-120, -160, 1320, 2240);
      g.globalCompositeOperation = 'lighter';
      const fl = trips.some(x => t > x && t < x + 0.12) ? 0.65 : 1;
      W.bloom(g, 480, 80, 760, PAL.sodium, 0.42 * dim * fl); W.bloom(g, 1000, 1500, 700, PAL.rim, 0.4); W.bloom(g, 60, 1300, 600, PAL.cool, 0.22); W.bloom(g, 480, 140, 160, PAL.hot, 0.7 * dim * fl);
      W.cone(g, 480, 60, -60, 1040, 1500, PAL.sodium, 0.16 * dim * fl);
      W.motes(g, 480, 60, -60, 1040, 1500, t, 110, 7, 0.6 * dim);
      W.bloom(g, 960, 1700, 520, PAL.rim, 0.2);
      g.globalCompositeOperation = 'source-over';
      const v = g.createRadialGradient(480, 820, 360, 520, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(2,0,6,.7)');
      g.fillStyle = v; g.fillRect(-120, -160, 1320, 2240);
      W.xfade(ctx.layer, t, T, N);
      const ent = E.eOut(E.P(t, T - 0.05, T + 0.4));
      E.css(panel, { opacity: ent, filter: `blur(${(1 - ent) * 12}px) brightness(${0.7 + 0.3 * dim})` });
      units.forEach((o, i) => {
        const tr = trips[i] ?? 1e9, k = E.P(t, tr, tr + 0.16), w = warns.find(x => x < tr && x > (trips[i - 1] ?? -1e9));
        E.css(o.u, { opacity: E.eOut(E.P(t, T + i * 0.08, T + i * 0.08 + 0.35)), filter: `brightness(${0.75 + 0.25 * dim})` });
        E.css(o.lev, { top: `${84 + 100 * E.eExpIn(k) - (t > tr && t < tr + 0.2 ? Math.sin(E.P(t, tr + 0.16, tr + 0.3) * Math.PI) * 6 : 0)}px` });
        const warn = w !== undefined && t > w && t < tr ? 0.5 + 0.5 * Math.sin((t - w) * 38) : 1;
        const live = t < tr ? warn : Math.max(0, 1 - E.P(t, tr, tr + 0.12) * 1.0);
        E.css(o.pil, { background: live > 0.05 ? `radial-gradient(circle at 40% 40%,#fff3d6,${PAL.sodium} 55%,#b45a12)` : 'radial-gradient(circle at 40% 40%,#4a3a30,#1a1210)', boxShadow: live > 0.05 ? `0 0 ${24 * live}px rgba(255,179,71,${0.8 * live})` : 'none', opacity: 0.35 + 0.65 * Math.max(live, 0.0) });
        const sp = E.P(t, tr + 0.1, tr + 0.5);
        E.css(o.spk, { opacity: sp > 0 && sp < 1 ? (1 - sp) : 0, transform: `scale(${0.6 + sp * 0.9})` });
        E.css(o.big, { color: t >= tr ? `rgb(${[255, 243, 224].map((c, j) => Math.round(E.lerp(c, [255, 179, 71][j], E.P(t, tr, tr + 0.3))))})` : '#fff3e0', textShadow: t >= tr ? `0 0 ${18 * (1 - E.P(t, tr + 0.3, tr + 1.5))}px rgba(255,179,71,.7)` : 'none' });
      });
    },
  };
});
