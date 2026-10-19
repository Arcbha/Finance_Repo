// InsideObject — the far side of the dive: the object's texture fills the frame; big label, a progress pill that
// fills and confirms, then a density change with its label. Captions switch to dark mode here.
// props: texture (object id), bigLabel, sub, pill, date, densityLabel, densitySub
// anchors: in, label, sub, pill, fill, date, density, densitySub
'use strict';
E.shot('InsideObject', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const DN = at.density, PL = at.pill, FL = at.fill;
  const SUB = at.sub ?? at.label + 0.22, DATE = at.date ?? FL + 1.0, DSUB = at.densitySub ?? DN + 0.9;   // optional anchors
  let cv, g, g5, g5l, pill, fill, ck, date, smT, smS;
  return {
    win: [T, N + 0.42],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.15]],
    capModes: [[T + 0.05, N + 0.15, E.T.fieldCapMode || 'dark']],
    events: [T, at.label, at.sub, PL, FL, FL + 0.7, at.date, DN, at.densitySub].filter(x => x !== undefined),
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;inset:0"></canvas>`); layer.insertBefore(cv, cam); g = cv.getContext('2d');
      g5 = E.el(`<div class="abs d" style="left:0;width:956px;top:420px;text-align:center;color:var(--onField);font-weight:300;font-size:330px">${E.esc(p.bigLabel)}</div>`);
      g5l = E.el(`<div class="abs" style="left:0;width:956px;top:770px;text-align:center;color:rgba(var(--onFieldRGB),.78);font-weight:500;font-size:38px;letter-spacing:-.01em">${E.esc(p.sub || '')}</div>`);
      pill = E.el(`<div class="abs" style="left:228px;top:880px;width:500px;height:92px;border-radius:46px;background:rgba(var(--onFieldRGB),.10);box-shadow:inset 0 0 0 1.5px rgba(var(--onFieldRGB),.28);overflow:hidden">
        <div class="abs" style="left:0;top:0;height:92px;width:0;background:linear-gradient(90deg,rgba(90,140,255,.55),rgba(140,180,255,.85))"></div>
        <div class="abs" style="left:22px;top:20px;width:52px;height:52px;border-radius:50%;background:var(--onField);color:var(--field0);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:28px">✓</div>
        <div class="abs" style="left:92px;top:26px;color:var(--onField);font-weight:600;font-size:34px;letter-spacing:-.01em">${E.esc(p.pill)}</div>
        <div class="abs" style="right:30px;top:30px;color:rgba(var(--onFieldRGB),.85);font-weight:500;font-size:28px">${E.esc(p.date || '')}</div></div>`);
      [fill, ck, , date] = pill.children;
      smT = E.el(`<div class="abs d" style="left:0;width:956px;top:640px;text-align:center;color:var(--onField);font-weight:500;font-size:96px">${E.esc(p.densityLabel || '')}</div>`);
      smS = E.el(`<div class="abs" style="left:0;width:956px;top:760px;text-align:center;color:rgba(var(--onFieldRGB),.78);font-weight:450;font-size:38px">${E.esc(p.densitySub || '')}</div>`);
      cam.append(g5, g5l, pill, smT, smS);
    },
    render(t) {
      E.objects[p.texture].inside(g, t, { arrive: 1 - E.P(t, T, T + 0.45), sweep: E.P(t, PL + 0.15, PL + 1.85), spot: E.P(t, DN - 0.11, DN + 0.29), density: E.eIO(E.P(t, DN, DN + 0.69)) });
      const out = E.P(t, N, N + 0.4); E.css(layer, { opacity: E.P(t, T + 0.03, T + 0.17) * (1 - out), filter: `blur(${out * 18}px)` });
      E.blurIn(g5, t, at.label, .35, 30); E.blurIn(g5l, t, SUB, .3, 12); E.blurIn(pill, t, PL, .3, 16);
      fill.style.width = 500 * E.eIO(E.P(t, FL, FL + 0.7)) + 'px';
      const c = E.P(t, FL + 0.7, FL + 0.95); E.css(ck, { transform: `scale(${c > 0 ? E.eBack(c) : 0})` });
      E.css(date, { opacity: E.P(t, DATE, DATE + 0.22) });
      const fo = E.P(t, DN - 0.16, DN + 0.14); if (fo > 0) [g5, g5l, pill].forEach(el => E.css(el, { opacity: 1 - fo, filter: `blur(${fo * 18}px)` }));
      E.blurIn(smT, t, DN, .35, 24); E.blurIn(smS, t, DSUB, .3, 12);
    },
  };
});
