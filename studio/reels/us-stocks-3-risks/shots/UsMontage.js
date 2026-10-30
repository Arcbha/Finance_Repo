// @shot {"props": ["word", "cards", "photo", "kinetic"], "anchors": ["in", "snaps", "tap"]}
// Kinetic beat (T28): the word pinned dead centre at hero size never moves; full-bleed launch cards snap beneath it
// on a 0.53 / 0.47 s metronome (black ↔ white, the brand mark is the only colour; hard swaps, no push — motion spec
// (a)), then ONE stepped zoom on the last mark into the phone (motion spec (c): 14 states of 1/15 s, the measured
// per-step ratios, ≈ ×5.35 in all; the phone takes over at the peak step and brakes to rest), then the still read:
// the phone held dead still with one thumb tap. The pinned word inverts with the card under it.
// props: word, cards [{img, ground}], photo, kinetic: true · anchors: in, snaps[] (one per card; the last is the zoom), tap
'use strict';
E.shot('UsMontage', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const sn = E.arr(at.snaps), TAP = at.tap, cards = p.cards, LAST = cards.length - 1;
  const BG = { black: 'radial-gradient(80% 55% at 50% 52%,#23262e 0%,#0a0b0e 60%,#000 100%)', white: 'radial-gradient(80% 55% at 50% 52%,#ffffff 0%,#eef0f4 55%,#c9ced8 100%)' };
  // spec (c): one zoom drawn at 15 Hz — per-step scale ratios measured on x-sol-launch-1m 18.50–19.43 s
  const STEP = 1 / 15, R = [1.012, 1.058, 1.115, 1.172, 1.25, 1.329, 1.365, 1.27, 1.142, 1.076, 1.042, 1.023, 1.011, 1.003];
  const CUM = R.reduce((a, r) => (a.push(a[a.length - 1] * r), a), [1]);           // CUM[k] = scale after k steps
  const Z0 = sn[LAST], SWAP = 8, OX = 478, OY = 1020;                              // the zoom point: the mark's centre
  const stepAt = t => Math.max(0, Math.min(R.length, Math.floor((t - Z0) / STEP + 1e-6)));
  const which = t => {                                  // → ['card', i, k] | ['photo', k]
    if (t >= Z0) { const k = stepAt(t); return k >= SWAP ? ['photo', k] : ['card', LAST, k] }
    let i = 0; sn.forEach((s, j) => { if (t >= s - 0.02) i = j }); return ['card', i, 0];
  };
  const caps = [];
  sn.forEach((s, j) => { if (cards[j].ground === 'black') caps.push([j ? s : T - 0.1, j === LAST ? N + 0.3 : sn[j + 1], 'dark']) });
  caps.push([Z0, N + 0.3, 'dark']);
  let els, photo, word, ring;
  return {
    win: [T - 0.05, N + 0.36],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.02]],
    fast: [],
    events: [T, ...sn, Z0 + SWAP * STEP, Z0 + R.length * STEP, TAP, TAP + 0.5],
    capModes: caps,
    build() {
      els = cards.map(c => {
        const blk = c.ground === 'black';
        // marks set large (≥ 0.6 W) so each card reads full-bleed, like the reference's images
        const el = E.el(`<div class="abs" style="left:-60px;top:-60px;width:1200px;height:2040px;display:none;background:${blk ? BG.black : BG.white}">
          <img src="${E.asset(c.img)}" style="position:absolute;left:${60 + OX - 380}px;top:${60 + OY - 170}px;width:760px;height:340px;object-fit:contain;transform-origin:380px 170px;${blk ? 'filter:invert(1) hue-rotate(180deg) saturate(1.4)' : ''}"></div>`);
        return el;
      });
      photo = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;display:none;overflow:hidden;transform-origin:${OX}px ${OY}px">
        <img src="${E.asset(p.photo)}" style="position:absolute;left:-40px;top:-20px;width:1160px;height:1960px;object-fit:cover;object-position:50% 50%">
        <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,0) 40%,rgba(0,0,0,0) 62%,rgba(0,0,0,.6))"></div></div>`);
      ring = E.el(`<div data-asset="thumb-tap" class="abs" style="left:0;top:0;width:120px;height:120px;border-radius:60px;border:5px solid #fff;opacity:0"></div>`);
      word = E.el(`<div class="abs" style="left:110px;top:${735 - K.HERO * .55}px;width:736px;text-align:center;font-size:${K.HERO}px;font-weight:700;letter-spacing:-.04em;line-height:1.1;color:#fff;mix-blend-mode:difference">${E.esc(p.word)}</div>`);
      cam.append(...els, photo, ring, word);
    },
    render(t) {
      E.css(layer, { opacity: 1 - E.P(t, N, N + 0.36), filter: `blur(${E.P(t, N, N + 0.36) * 16}px)` });
      const [kind, i, k] = which(t), kz = kind === 'photo' ? i : k;
      els.forEach((el, j) => {
        // the zoomed card stays under the phone while the phone is still smaller than the frame (one continuous zoom)
        const on = (kind === 'card' && j === i) || (kind === 'photo' && j === LAST && CUM[kz] / CUM[R.length] < 1);
        el.style.display = on ? 'block' : 'none'; if (!on) return;
        // spec (a): hard swaps, no push; only the first card settles 1.072 → 1.0085 → 1 in three 15 Hz steps
        let sc = 1;
        if (j === LAST && t >= Z0) sc = CUM[kz];
        else if (j === 0) sc = [1.072, 1.0085, 1][Math.max(0, Math.min(2, Math.floor((t - sn[0]) / STEP)))];
        E.css(el.querySelector('img'), { transform: `scale(${sc})` });
      });
      photo.style.display = kind === 'photo' ? 'block' : 'none';
      if (kind === 'photo') E.css(photo, { transform: `scale(${CUM[kz] / CUM[R.length]})` });   // brakes to rest at 1, then holds still
      // the thumb's one tap on the phone's 3M tab, inside the still read
      const r = E.P(t, TAP + 0.12, TAP + 0.6);
      E.css(ring, { opacity: r > 0 && r < 1 ? (1 - r) : 0, transform: `translate(${561 - 60}px,${1056 - 60}px) scale(${.4 + 1.2 * E.eOut(r)})` });
      E.css(word, { mixBlendMode: kind === 'photo' ? 'normal' : 'difference', textShadow: kind === 'photo' ? '0 6px 40px rgba(0,0,0,.6)' : 'none' });
    },
  };
});
