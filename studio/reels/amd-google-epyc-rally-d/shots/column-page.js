// column-page — the reel's world for the editorial-swiss language: tokens (from color.json), the page background
// and the signature subtitle "folio-line". Pure functions of t; no randomness.
'use strict';
// colour tokens mirror studio/reels/amd-google-epyc-rally-d/color.json (ground / type / counter / accent)
E.SW = {
  ground: '#0D0D0C', type: '#F1EFE8', typeRGB: '241,239,232', grey: '#8A8A84', greyRGB: '138,138,132',
  sig: '#D2F23C', sigRGB: '210,242,60',
  face: "'Space Grotesk', Inter, system-ui, sans-serif", wide: "Archivo, 'Space Grotesk', Inter, sans-serif",
  L: 70, R: 1010, CW: (1010 - 70) / 12,
};

// a warm-black page with one soft key light from the upper left (no grain, no vignette: the rules must stay sharp);
// the key light drifts a few px per second (ambient, linear allowed)
E.background('column-page', {
  build(el) {
    el.appendChild(E.el(`<div class="abs" data-bg="page" style="left:0;top:0;width:1080px;height:1920px;background:${E.SW.ground}"></div>`));
    el.appendChild(E.el(`<div class="abs" data-bg="key" style="left:-420px;top:-520px;width:1500px;height:1500px;border-radius:50%;background:radial-gradient(closest-side, rgba(${E.SW.typeRGB},.055), rgba(${E.SW.typeRGB},.018) 55%, rgba(0,0,0,0) 100%)"></div>`));
  },
  render(el, t) {
    const k = el.querySelector('[data-bg="key"]');
    if (k) k.style.transform = `translate(${(t * 3.2) % 400}px, ${t * 1.4}px)`;
  },
});

// folio-line: the signature subtitle. Flush-left Space Grotesk at the subtitle size, sitting on a grey rule that
// draws along the column grid with a small index number; each word unmasks from below on its spoken time.
// Section 1 (0-9.82 s) carries no subtitles (editor's fix on the earlier versions): cues before 9.8 s stay hidden.
E.capStyle('folio-line', {
  build(c, i, el) {
    const ws = c.words || [];
    const t0 = ws.length ? (ws[0].at ?? ws[0].start ?? 0) : 0;
    const hidden = t0 < 9.8;
    const idx = String(i + 1).padStart(2, '0');
    el.innerHTML = `<div style="position:relative;text-align:left;font-family:${E.SW.face};">
      <div data-r style="position:absolute;left:0;top:-14px;height:1px;width:100%;background:rgba(${E.SW.greyRGB},.6);transform-origin:0 0"></div>
      <div data-i style="position:absolute;left:0;top:-48px;font-size:24px;font-weight:500;letter-spacing:.08em;color:${E.SW.grey}">${idx}</div>
      <div data-w style="font-size:52px;font-weight:500;letter-spacing:-.01em;line-height:1.12;color:${E.SW.type}">${ws.map(w => `<span style="display:inline-block;overflow:hidden;vertical-align:bottom;padding-right:.24em"><span style="display:inline-block">${E.esc(String(w.t ?? w.text ?? ''))}</span></span>`).join('')}</div>
    </div>`;
    const rule = el.querySelector('[data-r]'), spans = [...el.querySelectorAll('[data-w] > span > span')];
    const land = E.bez(.08, .55, .2, 1), wipe = E.bez(.25, .8, .25, 1);
    return (t, o = {}) => {
      if (hidden) { el.style.opacity = 0; return }
      const ou = E.clamp((o.out || 0) * 2.2, 0, 1); el.style.opacity = 1 - ou; el.style.transform = `translateX(${-ou * E.SW.CW}px)`;
      rule.style.transform = `scaleX(${land(E.P(t, t0 - .12, t0 + .3))})`;
      spans.forEach((s, j) => {
        const a = ws[j].at ?? ws[j].start ?? t0, k = wipe(E.P(t, a - .02, a + .2));
        s.style.transform = `translateY(${(1 - k) * 105}%)`;
                s.style.fontWeight = ws[j].k ? 700 : 500;
      });
    };
  },
});
