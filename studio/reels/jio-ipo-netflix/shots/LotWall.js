// @shot {"props": ["subject", "value", "logo", "tag"], "anchors": ["in", "value", "valueEnd", "subject", "public"]}
// LotWall — the hook. The issue size counts in, far too big for the frame, on a burnt-orange field; behind it the
// field fills with thousands of small tiles (lots) rippling out from the figure as the count climbs. On the end of the
// spoken figure the number settles to fit and the wall is complete: ₹30,213 Cr is made of lots.
// props: subject (micro-label), value (figures:KEY), logo (assets/…), tag (pill) · anchors: in, value, valueEnd, subject (logo +
// label land), public (tag pill lands)
'use strict';
E.shot('LotWall', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const V0 = at.value, V1 = at.valueEnd;
  const PITCH = 30, TILE = 22, COLS = 38, ROWS = 66, CX = 478, CY = 840;
  const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const tiles = [];
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const x = c * PITCH - 30, y = r * PITCH - 30, i = r * COLS + c;
    const d = Math.hypot((x - CX) / 1.0, (y - CY) / 1.5) / 1050;          // ripple outward from the figure
    tiles.push({ x, y, o: Math.min(1, d * 0.85 + hash(i) * 0.18), b: hash(i + 9001) });
  }
  const FIT = 200, OVER = 2.3;
  let cv, g, sub, num, unit, wrap, logo, tag;
  const field = E.T.field || ['#a8400c', '#d2601a', '#f3a35e'];
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [V1, 478, 860, 1.02], [N + 0.4, 478, 860, 1.09]],
    fast: [[V0, V0 + 0.3], [N, N + 0.4]],
    capModes: [[T, N + 0.1, E.T.fieldCapMode || 'dark']],
    events: [T, V0, V1, at.subject, at.public],
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0"></canvas>`);
      layer.insertBefore(cv, cam); g = cv.getContext('2d');
      sub = E.el(`<div class="abs" style="left:0;width:956px;top:560px;text-align:center;color:rgba(var(--onFieldRGB),.82);font-weight:600;font-size:26px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.subject)}</div>`);
      wrap = E.el(`<div class="abs" style="left:-1522px;width:4000px;top:${CY - 100}px;text-align:center;white-space:nowrap;line-height:1"></div>`);
      num = E.el(`<span class="d" style="color:var(--onField);font-weight:450;letter-spacing:-.045em;line-height:1;vertical-align:baseline"></span>`);
      unit = E.el(`<span style="color:rgba(var(--onFieldRGB),.78);font-weight:500;font-size:60px;letter-spacing:-.01em;line-height:1;margin-left:18px;vertical-align:baseline"></span>`);
      wrap.append(num, unit);
      logo = E.el(`<div class="abs" style="left:${478 - 64}px;top:400px;width:128px;height:128px;border-radius:64px;background:var(--surf0);display:flex;align-items:center;justify-content:center;box-shadow:0 18px 40px rgba(var(--shadowRGB),.28)"><img src="${E.asset(p.logo)}" style="width:96px;height:96px;object-fit:contain"></div>`);
      tag = E.el(`<div class="abs" style="left:0;width:956px;top:1110px;text-align:center"><span style="display:inline-block;padding:16px 34px;border-radius:44px;background:var(--surf0);color:var(--accentText);font-weight:600;font-size:34px;letter-spacing:-.01em">${E.esc(p.tag)}</span></div>`);
      cam.append(sub, wrap, logo, tag);
    },
    render(t) {
      // field
      const gr = g.createRadialGradient(CX, CY - 80, 60, CX, CY, 1300);
      gr.addColorStop(0, field[2]); gr.addColorStop(0.45, field[1]); gr.addColorStop(1, field[0]);
      g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920);
      // tiles: the wall of lots fills as the count climbs, then breathes
      const span = (V1 - V0) + 0.35;
      for (let i = 0; i < tiles.length; i++) {
        const q = tiles[i], ti = V0 - 0.2 + span * q.o, a = E.eOut(E.P(t, ti, ti + 0.3));
        if (a <= 0) continue;
        const crest = E.P(t, ti, ti + 0.12) * (1 - E.P(t, ti + 0.12, ti + 0.5));
        const breath = 0.5 + 0.5 * Math.sin(t * 1.7 + q.b * 6.28);
        const s = TILE * (0.35 + 0.65 * a), off = (TILE - s) / 2;
        g.globalAlpha = a * (0.07 + 0.09 * q.b + 0.05 * breath * E.P(t, V1, V1 + 0.6)) + crest * 0.35;
        g.fillStyle = E.T.onField;
        g.beginPath(); g.roundRect(q.x + off, q.y + off, s, s, 5); g.fill();
      }
      g.globalAlpha = 1;
      // the figure: over-size, counting, settling to fit on the end of the spoken figure
      const k = 0.55 + 0.45 * E.eOut(E.P(t, V0 + 0.02, V1));
      const txt = E.figAny(p.value, k), cut = txt.lastIndexOf(' ');
      num.textContent = cut > 0 ? txt.slice(0, cut) : txt;
      unit.textContent = cut > 0 ? txt.slice(cut + 1) : '';
      const z = E.lerp(OVER, 1, E.eIO(E.P(t, V0, V1 + 0.25)));
      E.css(num, { fontSize: `${FIT * z}px` });                     // the unit stays label-size, inline on the baseline
      E.css(wrap, { top: `${CY - 100 * z}px` });
      E.blurIn(wrap, t, V0 - 0.08, .26, 0);
      E.blurIn(sub, t, at.subject, .32, 14); E.blurIn(logo, t, at.subject - 0.08, .32, 18); E.blurIn(tag, t, at.public, .3, 14);
      const inn = E.eOut(E.P(t, T, T + 0.2)), out = E.P(t, N, N + 0.42);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${out * 18}px)` });
    },
  };
});
