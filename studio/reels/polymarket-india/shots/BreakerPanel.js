// @shot {"props": ["plate", "breakers"], "anchors": ["in", "trips", "warns"]}
// BreakerPanel — the crackdown as the ground's lighting panel in the control room: a steel cabinet that fills the frame,
// lit by one sodium work-lamp, four big breakers in a 2×2 grid (amber pilot lamp = live). Each breaker trips on its
// spoken word (`trips`, one per breaker): the lever throws down, a spark, the pilot drops to a faint standby glow and the
// room loses a quarter of its light — after the last trip only the labels and the standby pilots are lit. `warns`: the
// next pilot flickers just before. breakers: [{big, small}] — every big label in one size, on one line.
'use strict';
E.shot('BreakerPanel', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5, B = p.breakers;
  const trips = at.trips, warns = at.warns || [];
  const X0 = 128, GAP = 24, BW = 338, Y0 = 450, RH = 400, HH = 250;   // grid 128–828 × 450–1240 (world)
  const longest = Math.max(...B.map(b => b.big.length));
  const BIG = Math.min(54, Math.floor((BW - 16) / (longest * 0.57)));   // one size for every label
  let g, panel, units = [];
  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 880, 1.0], [N, 478, 830, 1.07]],
    fast: [],
    events: [T, ...trips, ...warns],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      panel = E.el(`<div class="abs" style="left:-60px;top:250px;width:1200px;height:1900px;border-radius:26px;background:linear-gradient(170deg,#3c3860 0%,#25223f 45%,#15132c 100%);box-shadow:inset 0 2px 0 rgba(255,220,170,.25),inset 0 0 0 2px rgba(0,0,0,.4),0 60px 120px rgba(0,0,0,.7)">
        <div class="abs" style="left:0;top:0;right:0;bottom:0;border-radius:26px;background:repeating-linear-gradient(92deg,rgba(255,255,255,.025) 0 1px,rgba(0,0,0,0) 1px 4px)"></div>
        ${[[150, 30], [1010, 30]].map(([x, y]) => `<div class="abs" style="left:${x}px;top:${y}px;width:26px;height:26px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#8a8090,#2a2430)"></div>`).join('')}
        <div class="abs" style="left:248px;top:70px;width:580px;box-sizing:border-box;padding:18px 24px;text-align:center;border-radius:12px;background:linear-gradient(#1a1520,#100c15);box-shadow:inset 0 2px 6px rgba(0,0,0,.8),0 1px 0 rgba(255,220,170,.15);font-size:28px;font-weight:620;letter-spacing:.06em;text-transform:uppercase;color:#d9d2ec">${E.esc(p.plate)}</div>
      </div>`);
      const dark = E.el(`<div class="abs" style="left:-140px;top:-180px;width:1360px;height:2280px;background:#04020c;opacity:0"></div>`);
      cam.append(c, panel, dark);
      panel._dark = dark;
      units = B.map((b, i) => {
        const x = X0 + (i % 2) * (BW + GAP), y = Y0 + Math.floor(i / 2) * RH;
        const u = E.el(`<div class="abs" style="left:${x}px;top:${y}px;width:${BW}px;height:${RH}px">
          <div class="hous abs" style="left:0;top:0;width:${BW}px;height:${HH}px;border-radius:18px;background:linear-gradient(#141018,#0b080f);box-shadow:inset 0 3px 10px rgba(0,0,0,.9),0 1px 0 rgba(255,220,170,.12)">
            <div class="slot abs" style="left:${BW / 2 - 18}px;top:40px;width:36px;height:180px;border-radius:18px;background:#050307;box-shadow:inset 0 2px 6px #000"></div>
            <div class="lev abs" style="left:${BW / 2 - 52}px;top:40px;width:104px;height:100px;border-radius:20px;background:linear-gradient(180deg,#f2ede6,#b9b0a6);box-shadow:0 10px 18px rgba(0,0,0,.6),inset 0 -6px 0 rgba(0,0,0,.18)"></div></div>
          <div class="pil abs" style="left:26px;top:26px;width:34px;height:34px;border-radius:50%"></div>
          <div class="spk abs" style="left:${BW / 2 - 100}px;top:60px;width:200px;height:200px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,246,228,.95),rgba(255,179,71,.5) 40%,rgba(255,120,40,0));opacity:0"></div>
          <div class="abs" style="left:0;width:${BW}px;top:${HH + 20}px;text-align:center">
            <div class="big" style="font-size:${BIG}px;font-weight:650;letter-spacing:-.02em;color:#fff3e0;line-height:1;white-space:nowrap">${E.esc(b.big)}</div>
            <div class="sml" style="margin-top:12px;font-size:24px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:#b8b0d8;line-height:1.2;white-space:nowrap">${E.esc(b.small)}</div>
          </div></div>`);
        cam.append(u);
        return { u, hous: u.querySelector('.hous'), pil: u.querySelector('.pil'), lev: u.querySelector('.lev'), spk: u.querySelector('.spk'), big: u.querySelector('.big'), sml: u.querySelector('.sml') };
      });
    },
    render(t) {
      // room light: each trip takes a quarter (eased over 0.4 s); after the last one, only labels + standby pilots
      const lost = trips.reduce((a, x) => a + E.eOut(E.P(t, x, x + 0.4)), 0) / trips.length, dim = 1 - lost;
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      const wall = g.createLinearGradient(0, 0, 0, 1920); wall.addColorStop(0, '#1c1746'); wall.addColorStop(1, '#0c0a26');
      g.fillStyle = wall; g.fillRect(-120, -160, 1320, 2240);
      g.globalCompositeOperation = 'lighter';
      const fl = trips.some(x => t > x && t < x + 0.12) ? 0.6 : 1;
      W.bloom(g, 480, 80, 760, PAL.sodium, 0.42 * dim * fl); W.bloom(g, 480, 140, 160, PAL.hot, 0.7 * dim * fl);
      W.bloom(g, 1000, 1500, 700, PAL.rim, 0.4 * (0.25 + 0.75 * dim)); W.bloom(g, 60, 1300, 600, PAL.cool, 0.22 * (0.3 + 0.7 * dim));
      W.cone(g, 480, 60, -60, 1040, 1500, PAL.sodium, 0.16 * dim * fl);
      W.motes(g, 480, 60, -60, 1040, 1500, t, 110, 7, 0.6 * dim);
      g.globalCompositeOperation = 'source-over';
      const v = g.createRadialGradient(480, 820, 360, 520, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(2,0,6,.7)');
      g.fillStyle = v; g.fillRect(-120, -160, 1320, 2240);
      W.xfade(ctx.layer, t, T, N);
      const ent = E.eOut(E.P(t, T - 0.05, T + 0.4));
      E.css(panel, { opacity: ent, filter: `blur(${(1 - ent) * 12}px)` });
      E.css(panel._dark, { opacity: 0.86 * lost });                    // the room goes out; the units sit above it
      units.forEach((o, i) => {
        const tr = trips[i] ?? 1e9, k = E.P(t, tr, tr + 0.16), w = warns.find(x => x < tr && x > (trips[i - 1] ?? -1e9));
        E.css(o.u, { opacity: E.eOut(E.P(t, T + i * 0.08, T + i * 0.08 + 0.35)) });
        E.css(o.hous, { filter: `brightness(${0.3 + 0.7 * dim})` });
        E.css(o.lev, { top: `${40 + 80 * E.eExpIn(k)}px` });
        const warn = w !== undefined && t > w && t < tr ? 0.5 + 0.5 * Math.sin((t - w) * 38) : 1;
        const live = t < tr ? warn : Math.max(0, 1 - E.P(t, tr, tr + 0.12));
        const stby = t >= tr ? E.P(t, tr + 0.2, tr + 0.5) : 0;            // faint cool standby glow after the trip
        E.css(o.pil, { background: live > 0.05 ? `radial-gradient(circle at 40% 40%,#fff3d6,${PAL.sodium} 55%,#b45a12)` : `radial-gradient(circle at 40% 40%,rgba(200,215,255,${0.35 + 0.5 * stby}),#1a1830)`,
          boxShadow: live > 0.05 ? `0 0 ${24 * live}px rgba(255,179,71,${0.8 * live})` : `0 0 ${14 * stby}px rgba(160,190,255,${0.6 * stby})` });
        const sp = E.P(t, tr + 0.1, tr + 0.5);
        E.css(o.spk, { opacity: sp > 0 && sp < 1 ? (1 - sp) : 0, transform: `scale(${0.6 + sp * 0.9})` });
        const lit = E.P(t, tr, tr + 0.3);
        E.css(o.big, { color: t >= tr ? `rgb(${[255, 243, 224].map((c, j) => Math.round(E.lerp(c, [255, 184, 82][j], lit)))})` : '#fff3e0',
          textShadow: t >= tr ? `0 0 ${14 + 10 * (1 - E.P(t, tr + 0.3, tr + 1.5))}px rgba(255,179,71,.65)` : '0 2px 8px rgba(0,0,0,.6)' });
        E.css(o.sml, { color: `rgb(${[184, 176, 216].map(c => Math.round(c * (0.75 + 0.25 * dim) + 30 * (1 - dim)))})` });
      });
    },
  };
});
