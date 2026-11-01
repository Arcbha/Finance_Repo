// @shot {"props": ["images", "dock"], "anchors": ["in", "cuts", "dock"]}
// Pinned word over full-bleed images that hard-swap on a ~0.5 s metronome (spec a): the word never moves or resizes,
// it changes only on an image cut; the first image settles 1.072 → 1.0 in 0.13 s. Then a dock of app tiles and a
// stepped dive drawn at 15 Hz (spec c) onto one tile.
'use strict';
E.shot('SolMontage', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, cuts = E.arr(at.cuts), D = at.dock;
  let imgs = [], word, dockEl, focus = [0, 0];
  return {
    win: [T, N], props: { kinetic: true },
    events: [...cuts, D, D + 0.1],
    build() {
      const scr = S.screen(cam, '#000');
      imgs = p.images.map(im => { const el = E.el(`<div data-asset="${im.src}" class="abs" style="left:0;top:0;width:${S.W}px;height:${S.H}px;overflow:hidden;display:none"><img src="${E.asset('assets/' + im.src + '.jpg')}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:${im.pos || '50% 50%'}"></div>`); scr.append(el); return el });
      // the dock: a dusk wallpaper + a frosted bar of app tiles (the reference's MacBook dock)
      dockEl = E.el(`<div class="abs" style="left:0;top:0;width:${S.W}px;height:${S.H}px;display:none;background:radial-gradient(120% 90% at 70% 10%,#ff4fd8 0%,#8a1fd1 30%,#2a0b4a 62%,#0b0614 100%);transform-origin:0 0"></div>`);
      const n = p.dock.length, ts = 92, gap = 16, bw = n * ts + (n - 1) * gap + 36, bx = (S.W - bw) / 2, by = S.H - ts - 70;
      dockEl.append(E.el(`<div class="abs" style="left:${bx}px;top:${by}px;width:${bw}px;height:${ts + 28}px;border-radius:30px;background:rgba(255,255,255,.22);box-shadow:inset 0 0 0 1px rgba(255,255,255,.35)"></div>`));
      p.dock.forEach((l, i) => { const tl = S.tile(l, ts); E.css(tl, { left: (bx + 18 + i * (ts + gap)) + 'px', top: (by + 14) + 'px' }); dockEl.append(tl); if (i === p.diveTo) focus = [bx + 18 + i * (ts + gap) + ts / 2, by + 14 + ts / 2] });
      scr.append(dockEl);
      word = E.el(`<div class="abs" style="left:0;top:0;width:${S.W}px;height:${S.H}px;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:167px;letter-spacing:-.045em;color:#fff;text-shadow:0 4px 40px rgba(0,0,0,.35)"></div>`);
      scr.append(word);
    },
    render(t) {
      const k = cuts.reduce((a, c, i) => t >= c ? i : a, 0), inDock = t >= D;
      imgs.forEach((el, i) => { el.style.display = !inDock && i === k ? 'block' : 'none' });
      if (!inDock) {
        if (k === 0) { const u = S.settle(P(S.q(t - T), 0, 0.13)); imgs[0].firstChild.style.transform = `translate(${-30 * (1 - u)}px,${-4 * (1 - u)}px) scale(${E.lerp(1.072, 1, u)})` }
        word.style.display = 'flex'; word.textContent = p.images[k].word;
        E.frame.sub = 'off';
      } else {
        word.style.display = 'none'; dockEl.style.display = 'block';
        // stepped dive: one zoom drawn at 15 Hz, ease-in-out in ln scale, about the chosen tile
        const dur = Math.max(0.3, N - D - 0.18), u = S.diveE(P(S.q(t - D), 0.07, 0.07 + dur)), s = Math.exp(Math.log(p.zoom || 4.2) * u);
        const [fx, fy] = focus, cx = E.lerp(fx, S.W / 2, u), cy = E.lerp(fy, S.H / 2, u);
        dockEl.style.transform = `translate(${cx - fx * s}px,${cy - fy * s}px) scale(${s})`;
      }
    },
  };
  function P(t, a, b) { return E.P(t, a, b) }
});
