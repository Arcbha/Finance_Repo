// @shot {"props": ["shock", "shockLabel", "rows", "bench"], "optional": ["title"], "anchors": ["in", "board", "shock", "shockEnd", "rows", "bench"]}
// BladeRack — the comparison + T13 beat as props in the hall after the alarm. A dot-matrix board hangs from the
// ceiling on two cables and throws red light down the rack: the US session's loss counts on it (prices.json). Below,
// a rack of server blades in the red wash; on each player's name its blade slides out toward the camera (scale,
// shadow, its own green light) and an LED meter fills to the October move while the % counts on the name. The
// benchmark is the last blade, dim. Red light from above, green from the blades: the story's conflict in one frame.
// Camera: one slow creep in.
'use strict';
E.shot('BladeRack', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : at.bench + 1.5;
  const RW = E.arr(at.rows), rows = [...p.rows, { name: p.bench.name, value: p.bench.value, bench: true }], times = [...RW, at.bench];
  const max = Math.max(...rows.map(r => Math.abs(r.value.pct))) || 1;
  const H = E.hall, loss = E.rgb('lossRGB'), gain = E.rgb('gainRGB'), ink = E.rgb('inkRGB'), blk = E.rgb('shadowRGB');
  const BX0 = 150, BX1 = 810, BY0 = 300, BY1 = 548;               // the hanging board
  const RX0 = 132, RX1 = 828, RY0 = 610, BH = 112, BG = 18, SEG = 16, MX0 = 362, MX1 = 610;
  const by = j => RY0 + 40 + j * (BH + BG);
  let cv, g, lab, fig, ttl, names = [], vals = [];
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.04]],
    fast: [],
    events: [T, at.board, at.shock, at.shockEnd, ...RW, at.bench].filter(x => x != null),
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>`); g = cv.getContext('2d');
      lab = E.el(`<div class="abs" style="left:${BX0 + 34}px;top:${BY0 + 28}px;font-size:26px;font-weight:600;letter-spacing:.14em;color:rgb(${loss});white-space:nowrap">${E.esc(p.shockLabel).toUpperCase()}</div>`);
      fig = E.el(`<div class="abs" style="left:${BX0 + 26}px;top:${BY0 + 74}px;font-size:150px;font-weight:560;letter-spacing:-.05em;line-height:1;color:rgb(${loss});white-space:nowrap;text-shadow:0 0 36px rgba(${loss},.6),0 0 80px rgba(${loss},.3)"></div>`);
      ttl = E.el(`<div class="abs" style="left:${RX0 + 36}px;top:${RY0 - 2}px;font-size:24px;font-weight:600;letter-spacing:.14em;color:rgba(${ink},.6);white-space:nowrap">${E.esc(p.title || '').toUpperCase()}</div>`);
      cam.append(cv, lab, fig, ttl);
      rows.forEach((r, j) => {
        const n = E.el(`<div class="abs" style="left:${RX0 + 40}px;top:${by(j) + 32}px;font-size:${r.bench ? 32 : 40}px;font-weight:620;letter-spacing:-.02em;color:${r.bench ? `rgba(${ink},.7)` : 'var(--ink)'};white-space:nowrap;transform-origin:${480 - (RX0 + 40)}px 50%">${E.esc(r.name)}</div>`);
        const v = E.el(`<div class="abs" style="left:${RX1 - 210}px;top:${by(j) + 24}px;width:170px;text-align:right;font-size:${r.bench ? 38 : 50}px;font-weight:600;letter-spacing:-.03em;color:${r.bench ? `rgba(${ink},.75)` : `rgb(${gain})`};white-space:nowrap;${r.bench ? '' : `text-shadow:0 0 22px rgba(${gain},.5)`}"></div>`);
        cam.append(n, v); names.push(n); vals.push(v);
      });
    },
    render(t) {
      const ex = E.P(t, N, N + 0.4); E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      const s = H.state(t);
      H.soft(g, t, { cam: 0.14 * t, alarm: 1, front: -1, lights: .15, beacon: .9, spin: (t - s.quake) * 5.2 + 1.2, haze: 1 });
      const bo = at.board != null ? E.eOut(E.P(t, at.board - 0.05, at.board + 0.35)) : 1;
      // red light from the board, falling down the rack
      g.globalCompositeOperation = 'lighter';
      const cone = g.createLinearGradient(0, BY1, 0, 1300); cone.addColorStop(0, H.rgba(loss, .3 * bo)); cone.addColorStop(1, H.rgba(loss, 0));
      g.fillStyle = cone; g.beginPath(); g.moveTo(BX0 + 40, BY1); g.lineTo(BX1 - 40, BY1); g.lineTo(RX1 + 140, 1300); g.lineTo(RX0 - 140, 1300); g.closePath(); g.fill();
      g.globalCompositeOperation = 'source-over';
      // the rack frame
      g.fillStyle = H.rgba(H.mix(blk, loss, .08), .92); g.fillRect(RX0, RY0 - 20, RX1 - RX0, 4 * (BH + BG) + 70);
      for (const x of [RX0, RX1 - 22]) { g.fillStyle = H.rgba(H.mix(blk, ink, .12), 1); g.fillRect(x, RY0 - 20, 22, 4 * (BH + BG) + 70) }
      // blades: recessed until their word, then out toward the camera
      rows.forEach((r, j) => {
        const k = E.eOut(E.P(t, times[j] - 0.05, times[j] + 0.4)), y = by(j), cx = 480, cy = y + BH / 2, sc = 0.94 + 0.06 * k;
        g.save(); g.translate(cx, cy); g.scale(sc, sc); g.translate(-cx, -cy);
        if (k > 0) { g.fillStyle = `rgba(0,0,0,${(.55 * k).toFixed(3)})`; g.fillRect(RX0 + 30, y + BH + 4, RX1 - RX0 - 60, 18 * k) }
        const fg = g.createLinearGradient(0, y, 0, y + BH);
        fg.addColorStop(0, H.rgba(H.mix(H.mix(blk, ink, .16), loss, .25), 1)); fg.addColorStop(.12, H.rgba(H.mix(blk, ink, .08 + .04 * k), 1)); fg.addColorStop(1, H.rgba(H.mix(blk, ink, .04), 1));
        g.fillStyle = fg; g.fillRect(RX0 + 26, y, RX1 - RX0 - 52, BH);
        g.fillStyle = H.rgba(blk, .7); for (let xx = RX0 + 40; xx < RX0 + 160; xx += 10) g.fillRect(xx, y + 14, 4, BH - 28);   // vents
        // LED meter: segments fill to the move
        const n = Math.round(SEG * Math.abs(r.value.pct) / max), lit = Math.min(n, Math.floor(E.P(t, times[j], times[j] + 0.6) * (n + 0.999)));
        const sw = (MX1 - MX0) / SEG, col = r.bench ? ink : gain;
        for (let q = 0; q < SEG; q++) {
          const on = q < lit, x = MX0 + q * sw;
          g.fillStyle = H.rgba(col, on ? (r.bench ? .55 : 1) : .08); g.fillRect(x, y + BH / 2 - 14 + 0, sw - 5, 28);
        }
        if (lit > 0 && !r.bench) {
          g.globalCompositeOperation = 'lighter';
          const gx = MX0 + lit * sw / 2, gr = g.createRadialGradient(gx, y + BH / 2, 0, gx, y + BH / 2, lit * sw * .7 + 40);
          gr.addColorStop(0, H.rgba(gain, .3 * k)); gr.addColorStop(1, H.rgba(gain, 0)); g.fillStyle = gr; g.fillRect(gx - 300, y - 120, 600, BH + 240);
          g.globalCompositeOperation = 'source-over';
        }
        g.restore();
        const dk = 0.35 + 0.65 * k;
        E.css(names[j], { opacity: dk, transform: `scale(${sc})` });
        E.css(vals[j], { opacity: k, filter: `blur(${(1 - k) * 8}px)`, transform: `scale(${sc})` });
        vals[j].textContent = E.figAny(r.value, E.eIO(E.P(t, times[j], times[j] + 0.6)));
      });
      // the board: cables, housing, dot-matrix face
      g.strokeStyle = H.rgba(ink, .25); g.lineWidth = 2; g.beginPath(); g.moveTo(BX0 + 90, 0); g.lineTo(BX0 + 90, BY0); g.moveTo(BX1 - 90, 0); g.lineTo(BX1 - 90, BY0); g.stroke();
      g.fillStyle = H.rgba(H.mix(blk, ink, .1), 1); g.fillRect(BX0 - 10, BY0 - 10, BX1 - BX0 + 20, BY1 - BY0 + 20);
      g.fillStyle = H.rgba(H.mix(blk, loss, .1 + .06 * bo), 1); g.fillRect(BX0, BY0, BX1 - BX0, BY1 - BY0);
      for (let yy = BY0 + 8; yy < BY1; yy += 12) for (let xx = BX0 + 8; xx < BX1; xx += 12) { g.fillStyle = H.rgba(loss, .07 + .05 * bo); g.fillRect(xx, yy, 5, 5) }
      const vg = g.createRadialGradient(480, 860, 420, 480, 900, 1200); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.55)');
      g.fillStyle = vg; g.fillRect(0, 0, 1080, 1920);
      E.css(lab, { opacity: bo });
      E.blurIn(ttl, t, T + 0.2, .3, 0);
      const fk = E.eIO(E.P(t, at.shock, at.shockEnd));
      fig.textContent = E.figAny(p.shock, fk); E.css(fig, { opacity: E.eOut(E.P(t, at.shock - 0.2, at.shock + 0.1)) });
    },
  };
});
