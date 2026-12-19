// @shot {"props": ["value", "label", "sub"], "anchors": ["in", "value", "valueEnd"]}
// TileHook — the hook figure fired onto a tile. A large glazed tile rolls in on a line of rollers (horizontal, never
// upward), still glowing from the kiln; the figure climbs from the first second and lands at the end of its spoken
// word; then a gloss sweep crosses the glaze as the tile cools.
// props: value "figures:KEY" (a %), label (micro-label), sub (small line under the figure)
'use strict';
E.shot('TileHook', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const V0 = at.value, VE = at.valueEnd ?? V0 + 0.7;
  const X1 = 108, Y = 372, S = 744, RY = Y + S + 16;       // tile rests on the rollers at RY
  const v = p.value, sign = v.value > 0 ? '+' : '';
  const show = k => sign + E.figText(v, k);
  const veins = [0, 1, 2, 3].map(i => {
    const h = n => { const x = Math.sin((i * 11 + n) * 78.233) * 43758.5453; return x - Math.floor(x) };
    const y0 = 80 + h(1) * 600, y1 = 80 + h(2) * 600;
    return `<path d="M-10 ${y0} C ${S * .3} ${y0 + (h(3) - .5) * 300}, ${S * .7} ${y1 + (h(4) - .5) * 300}, ${S + 10} ${y1}" stroke="rgba(var(--inkRGB),${(0.05 + h(5) * 0.04).toFixed(3)})" stroke-width="${(1 + h(6) * 2).toFixed(1)}" fill="none"/>`;
  }).join('');
  let tile, glaze, sheen, lbl, val, sub, rollers, rc;
  const slide = t => E.eOut(E.P(t, T, T + 0.85));
  const tileX = t => E.lerp(780, X1, slide(t));
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 800, 1.0], [N, 478, 800, 1.06]],
    fast: [[T, T + 0.45]],
    events: [T, T + 0.4, T + 0.85, V0, VE, VE + 0.25],
    build() {
      rollers = E.el(`<canvas class="abs" width="1080" height="60" style="left:0;top:${RY - 30}px;width:1080px;height:60px"></canvas>`);
      rc = rollers.getContext('2d');
      tile = E.el(`<div class="abs" style="left:0;top:${Y}px;width:${S}px;height:${S}px;border-radius:16px;overflow:hidden;
        background:linear-gradient(150deg,var(--surf0),var(--surf1) 70%,var(--chip));
        box-shadow:0 1px 2px rgba(var(--shadowRGB),.08),0 6px 14px rgba(var(--shadowRGB),.08),0 22px 44px rgba(var(--shadowRGB),.10),0 48px 90px rgba(var(--shadowRGB),.10),0 90px 160px rgba(var(--shadowRGB),.06)">
        <svg width="${S}" height="${S}" style="position:absolute;left:0;top:0">${veins}</svg></div>`);
      glaze = E.el(`<div style="position:absolute;inset:0;border-radius:16px"></div>`);
      sheen = E.el(`<div style="position:absolute;top:-40%;height:180%;width:260px;left:0;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.75),rgba(255,255,255,0));transform:rotate(18deg);opacity:0"></div>`);
      lbl = E.el(`<div class="lbl" style="position:absolute;left:56px;top:62px">${E.esc(p.label)}</div>`);
      val = E.el(`<div class="d" style="position:absolute;left:44px;top:250px;font-size:212px;font-weight:450;letter-spacing:-.045em;line-height:1;white-space:nowrap;color:var(--ink)">${show(0)}</div>`);
      sub = E.el(`<div style="position:absolute;left:58px;bottom:62px;font-size:34px;font-weight:500;color:var(--sub);letter-spacing:-.01em">${E.esc(p.sub)}</div>`);
      tile.append(glaze, sheen, lbl, val, sub);
      cam.append(rollers, tile);
    },
    render(t) {
      const out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: 1 - out, filter: `blur(${out * 16}px)` });
      const x = tileX(t);
      E.css(tile, { transform: `translateX(${x.toFixed(1)}px)` });
      // the tile is still hot from the kiln: an inner burnt-orange glow that cools over 2.4 s
      const h = 1 - E.eOut(E.P(t, T + 0.2, T + 2.6));
      E.css(glaze, { boxShadow: `inset 0 0 ${Math.round(30 + 90 * h)}px rgba(var(--accentRGB),${(0.5 * h).toFixed(3)})` });
      E.blurIn(lbl, t, T + 0.3, .32, 0); E.blurIn(sub, t, VE - 0.1, .32, 0);
      // the figure climbs from the first second and lands on the end of its spoken word
      const k = E.eIO(E.P(t, T + 0.35, VE));
      val.textContent = show(k);
      E.css(val, { opacity: E.eOut(E.P(t, T + 0.25, T + 0.6)) });
      const sw = E.eIO(E.P(t, VE + 0.05, VE + 0.75));
      E.css(sheen, { opacity: sw > 0 && sw < 1 ? 1 : 0, transform: `translateX(${E.lerp(-320, S + 120, sw)}px) rotate(18deg)` });
      // rollers turn with the tile's travel, then rest
      rc.clearRect(0, 0, 1080, 60);
      const ang = (x - X1) / 14;
      for (let cx = 22; cx < 1080; cx += 44) {
        rc.beginPath(); rc.arc(cx, 30, 13, 0, Math.PI * 2); rc.fillStyle = `rgba(${E.T.inkRGB},.10)`; rc.fill();
        rc.strokeStyle = `rgba(${E.T.inkRGB},.28)`; rc.lineWidth = 2; rc.stroke();
        rc.beginPath(); rc.moveTo(cx - Math.cos(ang) * 10, 30 - Math.sin(ang) * 10); rc.lineTo(cx + Math.cos(ang) * 10, 30 + Math.sin(ang) * 10); rc.stroke();
      }
      E.css(rollers, { opacity: E.eOut(E.P(t, T, T + 0.3)) });
    },
  };
});
