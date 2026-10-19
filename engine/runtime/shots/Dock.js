// Dock — market structure: the incumbents sit in a dock, a newcomer tile drops in with a tag, the dock squeezes,
// then a metric bar drains to loss red.
// props: players [{name, size?}], newcomer {name, size?}, tag, metric, drainTo (0..1, default .55)
// anchors: in, newcomer, squeeze, metric, drain
'use strict';
E.shot('Dock', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : at.drain + 1;
  const NW = at.newcomer, SQ = at.squeeze, n = p.players.length, all = [...p.players, p.newcomer];
  const fit = nm => Math.max(20, Math.min(36, Math.round(200 / Math.max(4, nm.length))));
  let tiles, newT, dock, mgL, mgT, mgF;
  return {
    win: [T, N + 0.5],
    keys: [[T, 478, 860, 1.2], [N + 0.1, 478, 840, 1.36]],
    fast: [[T, T + 0.4]],
    events: [T, NW, SQ, at.metric, at.drain],
    build() {
      mgL = E.el(`<div class="abs" style="left:0;width:956px;top:560px;text-align:center;font-size:30px;color:var(--sub);font-weight:500">${E.esc(p.metric)}</div>`);
      mgT = E.el(`<div class="abs" style="left:178px;top:620px;width:600px;height:30px;border-radius:15px;background:var(--line);overflow:hidden"><div style="height:30px;border-radius:15px;width:600px;background:linear-gradient(90deg,var(--accentHi),var(--accent))"></div></div>`);
      mgF = mgT.firstChild;
      dock = E.el(`<div class="abs surf" style="left:98px;top:900px;width:760px;height:200px;border-radius:100px"></div>`);
      const wrap = E.el('<div></div>');
      tiles = all.map((pl, i) => {
        const d = E.el(`<div class="abs surf" style="width:136px;height:136px;margin-left:-68px;margin-top:-68px;border-radius:34px;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:${pl.size || fit(pl.name)}px;letter-spacing:-.01em;color:${i === n ? 'var(--accentText)' : 'var(--ink)'}">${E.esc(pl.name)}</div>`);
        if (i === n) d.style.boxShadow = '0 0 0 3px var(--accent),0 18px 40px rgba(var(--accentRGB),.35)';
        wrap.appendChild(d); return d;
      });
      newT = E.el(`<div class="abs" style="left:0;top:0;padding:10px 20px;border-radius:999px;background:var(--accent);color:var(--onAccent);font-weight:600;font-size:24px;white-space:nowrap">${E.esc(p.tag || '')}</div>`);
      cam.append(mgL, mgT, dock, wrap, newT);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T + 0.05, T + 0.4)), out = E.P(t, N + 0.05, N + 0.4);
      E.css(layer, { opacity: inn, filter: `blur(${(1 - inn) * 16 + out * 10}px)` });
      const sq = E.eIO(E.P(t, SQ, SQ + 0.35)), dw = E.lerp(760, 600, sq), dl = 98 + (760 - dw) / 2;
      E.css(dock, { width: dw + 'px', left: dl + 'px', transform: `translateY(${(1 - inn) * 30}px)` });
      const n4 = E.eIO(E.P(t, NW + 0.05, NW + 0.4));
      let txN = 0;
      tiles.forEach((d, i) => {
        let x, y = 1000, o = 1, s = 1;
        if (i < n) x = E.lerp(98 + 760 * (n > 1 ? .2 + .6 * i / (n - 1) : .5), dl + dw * (.14 + .72 * i / n), n4);
        else { x = dl + dw * .86; const f = E.eOut(E.P(t, NW, NW + 0.25)); y = E.lerp(560, 1000, f); o = E.P(t, NW - 0.03, NW + 0.05); s = f < 1 ? 1.06 : E.lerp(1.06, 1, E.P(t, NW + 0.25, NW + 0.4)); txN = x }
        E.css(d, { left: x + 'px', top: y + 'px', opacity: o, transform: `scale(${s * E.lerp(1, .88, sq)},${s})` });
      });
      E.css(newT, { left: (txN - 84) + 'px', top: '872px', opacity: E.P(t, NW + 0.25, NW + 0.4) * (1 - E.P(t, SQ + 0.35, SQ + 0.55)), transform: `translateY(${(1 - E.eOut(E.P(t, NW + 0.25, NW + 0.45))) * 10}px)` });
      E.blurIn(mgL, t, at.metric, .3, 14); E.blurIn(mgT, t, at.metric + 0.05, .3, 14);
      const mg = E.eIO(E.P(t, at.drain, at.drain + 0.38));
      E.css(mgF, { width: E.lerp(600, 600 * (p.drainTo ?? .55), mg) + 'px', background: mg > .5 ? 'linear-gradient(90deg,var(--lossHi),var(--loss))' : 'linear-gradient(90deg,var(--accentHi),var(--accent))' });
    },
  };
});
