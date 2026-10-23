// EndBrand — bookend: blue field sweeps back in, wordmark + tagline, a tap on Follow. Brand text from timeline.brand.
// anchors: in (usually end: of the last kept word)
'use strict';
E.shot('EndBrand', ctx => {
  const { at, cam, layer } = ctx, T = at.in, b = E.tl.brand, D = E.tl.duration;
  // camera v2 on a theme with endField "canvas" (noir): the end card stays in the reel's dark world — no light field
  // sweeps in for the last 1.7 s (ai-credit-spreads: the lime field was the reel's only flat light frame)
  const dark = E.tl.camera === 'v2' && E.tl.theme.endField === 'canvas';
  const ink = dark ? 'var(--ink)' : 'var(--onField)', sub = dark ? 'rgba(var(--inkRGB),.86)' : 'rgba(var(--onFieldRGB),.82)';
  const KE = [[T + 0.15, 478, 860, 1.0], [D, 478, 860, 1.07]];
  let wm, tag, fol;
  return {
    z: 7,
    win: [T + 0.15, 1e9],
    keys: KE,
    fast: [[T, T + 0.45]],
    capModes: dark ? [] : [[T + 0.2, 1e9, 'blue']],
    cursor: [[T + 0.75, T + 1.45, t => ctx.camAt(t), 600, 1320, 263, 1056, T + 1.02]],
    events: [T, T + 0.3, T + 0.55, T + 0.7, T + 1.02],
    build() {
      wm = E.el(`<div class="abs d" style="left:138px;top:640px;color:${ink};font-weight:550;font-size:128px">${b.wordmark.map(E.esc).join('<br>')}</div>`);
      tag = E.el(`<div class="abs" style="left:142px;top:920px;color:${sub};font-weight:450;font-size:34px;letter-spacing:-.01em">${E.esc(b.tagline)}</div>`);
      fol = E.el(`<div class="abs" style="left:138px;top:1010px;width:250px;height:92px;border-radius:46px;background:${dark ? 'var(--accent)' : 'var(--onField)'};color:${dark ? 'var(--onAccent)' : 'var(--field0)'};display:flex;align-items:center;justify-content:center;font-weight:600;font-size:34px;box-shadow:0 14px 30px rgba(0,20,90,.25);white-space:nowrap">${E.esc(b.follow)}</div>`);
      // dark end card: a soft falloff behind the wordmark block so the tagline reads over a lit world (ai-credit-spreads)
      if (dark) cam.append(E.el(`<div class="abs" style="left:-120px;top:520px;width:1100px;height:700px;background:radial-gradient(60% 55% at 40% 50%,rgba(0,0,0,.78) 0%,rgba(0,0,0,.5) 55%,rgba(0,0,0,0) 100%)"></div>`));
      cam.append(wm, tag, fol);
    },
    always(t) { if (!dark && t > T - 0.05) E.frame.blue = 1350 * (1 - E.eIO(E.P(t, T, T + 0.45))) },
    render(t) {
      E.blurIn(wm, t, T + 0.3, .4, 30); E.blurIn(tag, t, T + 0.55, .3, 12); E.blurIn(fol, t, T + 0.7, .3, 12);
      fol.textContent = t >= T + 1.05 ? b.following : b.follow;
      if (t >= T + 1.0 && t < T + 1.12) fol.style.transform = 'scale(.93)';
    },
  };
});
