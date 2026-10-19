// @shot {"props": ["old", "new", "oldName", "newName", "oldTag", "newTag"], "anchors": ["in", "rise", "old", "record", "break"]}
// RecordTowers — the old record as a stack of lot tiles, the new issue stacking past it. Hyundai's tower stands with
// a dashed record line at its top; Jio's tiles drop in row by row on "breaks" and the last row lands above the line on
// "record": the old line greys out and is struck, a new accent line takes the top. Heights are to scale (figures:KEY).
// Geometry is shared with Sliver (Jio tower: 6 × 20 tiles, x 540, base 1180, pitch 38) so the next shot morphs it.
'use strict';
E.shot('RecordTowers', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const PITCH = 38, TILE = 32, BASE = 1180, COLS = 6, XN = 540, XO = 170, NT = 120;
  const vo = p.old && p.old.value, vn = p.new && p.new.value;
  const OT = Math.round(NT * vo / vn);                      // tiles in the old tower, to scale
  const recY = BASE - (OT / COLS) * PITCH, topN = BASE - (NT / COLS) * PITCH;
  const hash = i => { const x = Math.sin(i * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x); };
  const pos = (x0, j) => ({ x: x0 + (j % COLS) * PITCH, y: BASE - (Math.floor(j / COLS) + 1) * PITCH + (PITCH - TILE) });
  let cv, g, nmO, nmN, figO, tagO, figN, tagN, strike;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.04]],
    fast: [[T, T + 0.3]],
    events: [T, at.rise, at.old, at.record, at.break, at.break + 0.35],
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0"></canvas>`); cam.append(cv); g = cv.getContext('2d');
      const lbl = (x, y, w, txt, col, sz, wt, extra = '') => E.el(`<div class="abs" style="left:${x}px;top:${y}px;width:${w}px;color:${col};font-weight:${wt};font-size:${sz}px;letter-spacing:-.01em;white-space:nowrap;${extra}">${E.esc(txt)}</div>`);
      nmO = lbl(XO, BASE + 22, 260, p.oldName, 'var(--sub)', 32, 500);
      nmN = lbl(XN, BASE + 22, 300, p.newName, 'var(--ink)', 32, 600);
      tagO = lbl(XO, recY - 128, 330, p.oldTag, 'var(--sub)', 24, 600, 'letter-spacing:.12em;text-transform:uppercase');
      figO = lbl(XO, recY - 92, 360, '', 'var(--ink)', 52, 450, 'letter-spacing:-.03em');
      strike = E.el(`<div class="abs" style="left:${XO - 6}px;top:${recY - 116}px;height:3px;width:0;background:var(--sub)"></div>`);
      tagN = lbl(XN, topN - 128, 340, p.newTag, 'var(--accentText)', 24, 600, 'letter-spacing:.12em;text-transform:uppercase');
      figN = lbl(XN, topN - 92, 360, '', 'var(--accentText)', 52, 500, 'letter-spacing:-.03em');
      cam.append(nmO, nmN, tagO, figO, strike, tagN, figN);
    },
    render(t) {
      g.clearRect(0, 0, 1080, 1920);
      const out = E.P(t, N, N + 0.42), gone = 1 - out;
      const ink = E.rgb('inkRGB'), acc = E.rgb('accentRGB');
      // base line
      g.globalAlpha = 0.25 * gone * E.eOut(E.P(t, T, T + 0.3)); g.fillStyle = E.T.ink; g.fillRect(120, BASE + 4, 740, 2);
      // old tower: lands fast at the shot start
      for (let j = 0; j < OT; j++) {
        const r = Math.floor(j / COLS), t0 = T - 0.05 + 0.4 * r / (OT / COLS) + hash(j) * 0.05, a = E.P(t, t0, t0 + 0.2);
        if (a <= 0) continue; const q = pos(XO, j), fall = (1 - a) * (1 - a) * 70;
        g.globalAlpha = a * 0.34 * gone; g.fillStyle = `rgb(${ink})`;
        g.beginPath(); g.roundRect(q.x, q.y - fall, TILE, TILE, 6); g.fill();
      }
      // new tower: row by row from "breaks", last row lands on "record" (drawn until the next shot takes it over)
      if (t < N) for (let j = 0; j < NT; j++) {
        const r = Math.floor(j / COLS), t0 = at.rise + (at.break - 0.2 - at.rise) * r / (NT / COLS - 1) + hash(j + 50) * 0.05, a = E.P(t, t0, t0 + 0.2);
        if (a <= 0) continue; const q = pos(XN, j), fall = (1 - a) * (1 - a) * 90;
        g.globalAlpha = a; g.fillStyle = `rgb(${acc})`;
        g.beginPath(); g.roundRect(q.x, q.y - fall, TILE, TILE, 6); g.fill();
      }
      // the record line: dashed, drawn on "2024"; greys and splits on "record"
      const ld = E.eOut(E.P(t, at.record - 0.1, at.record + 0.35)), br = E.eOut(E.P(t, at.break, at.break + 0.4));
      if (ld > 0) {
        g.save(); g.setLineDash([14, 10]); g.lineWidth = 3;
        g.strokeStyle = `rgba(${br > 0 ? ink : acc},${(0.85 - 0.55 * br) * gone})`;
        const x0 = 120, x1 = 120 + 740 * ld;
        g.beginPath(); g.moveTo(x0, recY - 3); g.lineTo(Math.min(x1, XN - 18), recY - 3); g.stroke();
        if (x1 > XN + COLS * PITCH + 6) { g.beginPath(); g.moveTo(XN + COLS * PITCH + 6, recY - 3 + br * 26); g.lineTo(x1, recY - 3 + br * 60); g.stroke(); }
        g.restore();
      }
      if (br > 0) { // the new line at the top of the new tower
        g.globalAlpha = gone; g.fillStyle = `rgb(${acc})`;
        g.fillRect(XN - 18, topN - 4, (COLS * PITCH + 40) * br, 4);
      }
      g.globalAlpha = 1;
      // labels
      E.blurIn(nmO, t, T + 0.05, .3, 12); E.blurIn(nmN, t, at.rise, .3, 12);
      E.blurIn(tagO, t, at.record - 0.05, .3, 12); E.blurIn(figO, t, at.old, .3, 12);
      figO.textContent = E.figAny(p.old, E.eOut(E.P(t, at.old, at.record)));
      E.blurIn(tagN, t, at.break + 0.05, .3, 12); E.blurIn(figN, t, at.break - 0.1, .3, 12);
      figN.textContent = E.figAny(p.new, 1);
      E.css(strike, { width: `${br * 210}px` });
      E.css(tagO, { opacity: Number(tagO.style.opacity || 1) * (1 - 0.45 * br) });
      // focus-pull the previous scene (a library shot that doesn't exit by itself) out as this one arrives
      const pl = layer.previousElementSibling, po = E.P(t, T - 0.05, T + 0.3);
      if (pl && t < T + 0.6) E.css(pl, { opacity: 1 - po, filter: `blur(${po * 18}px)` });
      E.css(layer, { opacity: E.eOut(E.P(t, T, T + 0.3)), filter: `blur(${(1 - E.eOut(E.P(t, T, T + 0.3))) * 14}px)` });
      [nmO, nmN, tagO, figO, strike, tagN, figN].forEach(el => E.css(el, { opacity: Number(el.style.opacity || 1) * gone }));
    },
  };
});
