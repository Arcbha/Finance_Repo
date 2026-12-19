// @shot {"props": ["images"], "anchors": ["in", "cuts"]}
// Pinned word over full-bleed 9:16 images that hard-swap on a ~0.5 s metronome (spec a): the word never moves or
// resizes, it changes only on an image cut; the first image settles 1.072 → 1.0 in 0.13 s. The last cut lands on the
// spoken figure: the pinned word becomes the figure (computed from props.fig).
'use strict';
E.shot('SunMontage', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, cuts = E.arr(at.cuts);
  let imgs = [], word;
  const wordOf = w => w === '%FIG%' ? S.pct(S.chg(p.fig)) : w;
  return {
    win: [T, N], props: { kinetic: true },
    events: [...cuts],
    build() {
      const scr = S.screen(cam, '#000');
      imgs = p.images.map(im => { const el = E.el(`<div data-asset="${im.src}" class="abs" style="left:0;top:0;width:${S.W}px;height:${S.H}px;overflow:hidden;display:none"><img src="${E.asset('assets/' + im.src + '.jpg')}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:${im.pos || '50% 50%'}"><div style="position:absolute;inset:0;background:rgba(0,0,0,${im.dim ?? 0.18})"></div></div>`); scr.append(el); return el });
      word = E.el(`<div class="abs" style="left:0;top:${S.CY - 160}px;width:${S.W}px;height:320px;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:${p.size || 210}px;letter-spacing:-.045em;color:#fff;text-shadow:0 4px 40px rgba(0,0,0,.35);white-space:nowrap"></div>`);
      scr.append(word);
    },
    render(t) {
      const k = cuts.reduce((a, c, i) => t >= c ? i : a, 0);
      imgs.forEach((el, i) => { el.style.display = i === k ? 'block' : 'none' });
      if (k === 0) { const u = S.settle(P(S.q(t - T), 0, 0.13)); imgs[0].firstChild.style.transform = `translate(${-30 * (1 - u)}px,${-4 * (1 - u)}px) scale(${E.lerp(1.072, 1, u)})` }
      word.textContent = wordOf(p.images[k].word);
      E.frame.sub = 'off';
    },
  };
});
