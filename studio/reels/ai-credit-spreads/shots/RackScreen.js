// @shot {"props": ["title", "label", "value", "bench", "path"], "optional": ["from", "to"], "anchors": ["in", "value", "valueEnd"], "optionalAnchors": ["bench"]}
// RackScreen — the hook, a macro close-up inside the datacentre: the status display built into a server rack door,
// lit from within. Servers above and below breathe green LEDs, the rack posts catch the screen's spill, the aisle
// behind is bokeh (the set the signature will open up). On the glass: whose stocks, the October move counting from
// frame 0 to the end of the spoken figure (prices.json), and the Nifty IT path lighting up an LED matrix column by
// column; the Nifty 50 lies flat as a dashed row on its word; the last close holds a peak marker. Camera: one push
// from frame 0, never back.
'use strict';
E.shot('RackScreen', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : at.valueEnd + 2;
  const v = p.value, bn = p.bench, VE = at.valueEnd, B = at.bench != null ? at.bench : VE + 0.6, PK = VE + 1.3;
  const pcts = [0, ...E.arr(p.path).map(q => q.pct)];
  const SX0 = 170, SX1 = 806, SY0 = 420, SY1 = 1120;          // the display glass
  const MX0 = 214, MX1 = 762, MY0 = 800, MY1 = 1036, COLS = 32, ROWS = 13;
  const pmax = Math.max(...pcts) * 1.06, pmin = Math.min(0, ...pcts, bn ? bn.pct : 0) - 1.5;
  const rowOf = pct => Math.round((pct - pmin) / (pmax - pmin) * (ROWS - 1));
  const lvl = c => { const f = c / (COLS - 1) * (pcts.length - 1), n = Math.floor(f), r = f - n; return n + 1 < pcts.length ? E.lerp(pcts[n], pcts[n + 1], r) : pcts[pcts.length - 1] };
  const H = E.hall, gain = E.rgb('gainRGB'), ink = E.rgb('inkRGB'), blk = E.rgb('shadowRGB');
  let cv, g, head, fig, tags, to, lbl;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.06]],
    fast: [],
    events: [T, T + 0.1, at.value, VE, PK, B].filter(x => x != null),
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>`); g = cv.getContext('2d');
      head = E.el(`<div class="abs" style="left:${MX0}px;top:452px;width:${MX1 - MX0}px">
        <div style="font-size:24px;font-weight:600;letter-spacing:.16em;color:rgba(${gain},.85);white-space:nowrap">${E.esc(p.label).toUpperCase()}</div>
        <div style="margin-top:12px;font-size:60px;font-weight:620;letter-spacing:-.03em;color:var(--ink);white-space:nowrap;text-shadow:0 0 24px rgba(${gain},.35)">${E.esc(p.title)}</div></div>`);
      fig = E.el(`<div class="abs" style="left:${MX0 - 8}px;top:590px;font-size:176px;font-weight:560;letter-spacing:-.05em;line-height:1;color:rgb(${gain});white-space:nowrap;text-shadow:0 0 40px rgba(${gain},.55),0 0 90px rgba(${gain},.3)"></div>`);
      tags = E.el(`<div class="abs" style="left:${MX0}px;top:1052px;font-size:24px;font-weight:600;color:rgba(${ink},.55);white-space:nowrap">${E.esc(p.from || '')}</div>`);
      to = E.el(`<div class="abs" style="left:${MX1 - 200}px;top:1052px;width:200px;text-align:right;font-size:24px;font-weight:600;color:rgb(${gain});white-space:nowrap">${E.esc(p.to || '')}</div>`);
      lbl = E.el(`<div class="abs" style="left:${MX1 - 300}px;top:0;width:300px;text-align:right;font-size:24px;font-weight:600;color:rgba(${ink},.8);white-space:nowrap"></div>`);
      cam.append(cv, head, fig, tags, to, lbl);
    },
    render(t) {
      const ex = E.P(t, N, N + 0.4); E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      // the aisle behind, out of focus (calm: every LED green)
      H.soft(g, t, { cam: 0.3 * t, lights: 1, beacon: 0.12, haze: 1.2 });
      // the rack: posts, units above and below the display
      const metal = H.mix(blk, ink, .06);
      g.fillStyle = H.rgba(metal, 1); g.fillRect(96, 0, 784, 1920);
      for (const x of [96, 826]) {
        const pg = g.createLinearGradient(x, 0, x + 54, 0); pg.addColorStop(0, H.rgba(H.mix(blk, ink, .1), 1)); pg.addColorStop(1, H.rgba(H.mix(blk, ink, .03), 1));
        g.fillStyle = pg; g.fillRect(x, 0, 54, 1920);
        g.fillStyle = H.rgba(blk, .9); for (let y = 10; y < 1920; y += 44) g.fillRect(x + 20, y, 14, 14);
      }
      const unit = (y0, h, id) => {
        const ug = g.createLinearGradient(0, y0, 0, y0 + h); ug.addColorStop(0, H.rgba(H.mix(blk, ink, .13), 1)); ug.addColorStop(.1, H.rgba(H.mix(blk, ink, .07), 1)); ug.addColorStop(1, H.rgba(H.mix(blk, ink, .03), 1));
        g.fillStyle = ug; g.fillRect(156, y0 + 3, 664, h - 6);
        g.fillStyle = H.rgba(blk, .75);                         // grille
        for (let yy = y0 + 18; yy < y0 + h - 12; yy += 12) for (let xx = 470; xx < 800; xx += 12) g.fillRect(xx + ((yy / 12) % 2) * 6, yy, 6, 6);
        for (let j = 0; j < 4; j++) { g.fillStyle = H.rgba(blk, .6); g.fillRect(186 + j * 66, y0 + 16, 54, h - 32) }   // drive bays
        for (let j = 0; j < 3; j++) {                            // status LEDs
          const h2 = H.hash(id * 7 + j, 3); if (h2 > 0.82 && Math.sin(t * (6 + h2 * 7) + h2 * 30) < -0.2) continue;
          const lx = 430 - j * 26, ly = y0 + h / 2;
          const r = g.createRadialGradient(lx, ly, 0, lx, ly, 26); r.addColorStop(0, H.rgba(H.mix(gain, [255, 255, 255], .6), 1)); r.addColorStop(.2, H.rgba(gain, .9)); r.addColorStop(1, H.rgba(gain, 0));
          g.globalCompositeOperation = 'lighter'; g.fillStyle = r; g.fillRect(lx - 26, ly - 26, 52, 52); g.globalCompositeOperation = 'source-over';
        }
      };
      for (let k = 0; k < 4; k++) unit(30 + k * 96, 96, k);
      for (let k = 0; k < 8; k++) unit(1150 + k * 96, 96, 10 + k);
      // the display: bezel, glass, inner glow
      g.fillStyle = H.rgba(H.mix(blk, ink, .02), 1); g.fillRect(SX0 - 14, SY0 - 14, SX1 - SX0 + 28, SY1 - SY0 + 28);
      const gl = g.createRadialGradient(488, 700, 40, 488, 760, 620);
      gl.addColorStop(0, H.rgba(H.mix(blk, gain, .2), 1)); gl.addColorStop(1, H.rgba(H.mix(blk, gain, .06), 1));
      g.fillStyle = gl; g.fillRect(SX0, SY0, SX1 - SX0, SY1 - SY0);
      // LED matrix: the October path lights column by column (pen = the count), area below it at low glow
      const cw = (MX1 - MX0) / (COLS - 1), rh = (MY1 - MY0) / (ROWS - 1), pen = E.P(t, T, VE) * (COLS - 1);
      const br = bn && bn.first ? rowOf(bn.pct) : -1, bk = E.P(t, B, B + 0.45);
      for (let c = 0; c < COLS; c++) {
        const lit = c <= pen, top = rowOf(lvl(c));
        for (let r = 0; r < ROWS; r++) {
          const x = MX0 + c * cw, y = MY1 - r * rh;
          let a = .1, col = gain, rad = 4.2;
          if (lit && r === top) { a = 1; rad = 5.4 } else if (lit && r < top) a = .28;
          if (r === br && c % 2 === 0 && c / (COLS - 1) <= bk && !(lit && r === top)) { a = Math.max(a, .55); col = ink }
          g.fillStyle = H.rgba(col, a); g.beginPath(); g.arc(x, y, rad, 0, 6.283); g.fill();
        }
      }
      g.globalCompositeOperation = 'lighter';
      const hc = Math.min(COLS - 1, Math.floor(pen)), hx = MX0 + hc * cw, hy = MY1 - rowOf(lvl(hc)) * rh;
      const pk = E.eOut(E.P(t, PK, PK + 0.4));
      const rg = g.createRadialGradient(hx, hy, 0, hx, hy, 60 + 30 * pk); rg.addColorStop(0, H.rgba(H.mix(gain, [255, 255, 255], .7), 1)); rg.addColorStop(.25, H.rgba(gain, .7)); rg.addColorStop(1, H.rgba(gain, 0));
      g.fillStyle = rg; g.fillRect(hx - 100, hy - 100, 200, 200);
      // the screen lights the rack around it
      const sp = g.createRadialGradient(488, 760, 200, 488, 760, 820); sp.addColorStop(0, H.rgba(gain, .16)); sp.addColorStop(1, H.rgba(gain, 0));
      g.fillStyle = sp; g.fillRect(0, 0, 1080, 1920);
      g.globalCompositeOperation = 'source-over';
      if (pk > 0) { g.strokeStyle = H.rgba(ink, .8 * pk); g.lineWidth = 3; g.beginPath(); g.arc(hx, hy, 14 + 6 * (1 - pk), 0, 6.283); g.stroke() }
      // glass sheen, crossing slowly
      g.save(); g.beginPath(); g.rect(SX0, SY0, SX1 - SX0, SY1 - SY0); g.clip();
      const sx = -500 + 210 * (t - T), sh = g.createLinearGradient(sx, SY0, sx + 500, SY1);
      sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(.5, 'rgba(255,255,255,.07)'); sh.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = sh; g.fillRect(SX0, SY0, SX1 - SX0, SY1 - SY0); g.restore();
      const vg = g.createRadialGradient(540, 820, 420, 540, 860, 1200); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.6)');
      g.fillStyle = vg; g.fillRect(0, 0, 1080, 1920);
      // type on the glass
      E.blurIn(head, t, T, .3, 0); E.blurIn(tags, t, T + 0.15, .3, 0);
      const k = E.eIO(E.P(t, T + 0.1, VE));
      fig.textContent = E.figAny(v, k); E.blurIn(fig, t, T + 0.05, .3, 0);
      const tk = E.eOut(E.P(t, PK, PK + 0.35)); E.css(to, { opacity: .25 + .75 * tk });
      if (bk > 0 && bn && bn.first) { lbl.style.top = (MY1 - br * rh - 46) + 'px'; lbl.style.opacity = bk; lbl.textContent = `${bn.display || 'Nifty 50'} ${E.figAny(bn, 1)}` }
      else lbl.style.opacity = 0;
    },
  };
});
