// @shot {"props": ["word", "cards", "photo", "kinetic"], "anchors": ["in", "snaps", "burst", "tap"]}
// Kinetic beat (T28): the word pinned dead centre at hero size never moves; full-bleed launch cards snap beneath it
// on the spoken names (black ↔ white, the brand mark is the only colour), a 2-frame flicker burst of every mark, then
// the still read: a hand on a phone's US-stocks screen, one thumb tap. The pinned word inverts with the card under it.
// props: word, cards [{img, ground}], photo, kinetic: true · anchors: in, snaps[] (one per card), burst, tap
'use strict';
E.shot('UsMontage', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const sn = E.arr(at.snaps), B = at.burst, TAP = at.tap, cards = p.cards;
  const FL = 2 / 25;
  const BG = { black: 'radial-gradient(80% 55% at 50% 52%,#23262e 0%,#0a0b0e 60%,#000 100%)', white: 'radial-gradient(80% 55% at 50% 52%,#ffffff 0%,#eef0f4 55%,#c9ced8 100%)' };                                    // flicker: a new mark every 2 frames
  const which = t => {                                  // → ['card', i] | ['flick', i] | ['photo']
    if (t >= TAP) return ['photo'];
    if (t >= B) return ['flick', Math.floor((t - B) / FL) % cards.length];
    let i = 0; sn.forEach((s, j) => { if (t >= s - 0.02) i = j }); return ['card', i];
  };
    const caps = [];
  sn.forEach((s, j) => { if (cards[j].ground === 'black') caps.push([j ? s : T - 0.1, Math.min(sn[j + 1] ?? B, B), 'dark']) });
  caps.push([TAP, N + 0.3, 'dark']);
  let els, photo, word, ring, glare;
  return {
    win: [T - 0.05, N + 0.36],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.02]],
    fast: [],
    events: [T, ...sn, B, TAP, TAP + 0.5],
    capModes: caps,
    build() {
      els = cards.map(c => {
        const blk = c.ground === 'black';
        const el = E.el(`<div class="abs" style="left:-60px;top:-60px;width:1200px;height:2040px;display:none;background:${blk
          ? 'radial-gradient(80% 55% at 50% 52%,#23262e 0%,#0a0b0e 60%,#000 100%)' : 'radial-gradient(80% 55% at 50% 52%,#ffffff 0%,#eef0f4 55%,#c9ced8 100%)'}">
          <img src="${E.asset(c.img)}" style="position:absolute;left:${60 + 478 - 330}px;top:${60 + 1020 - 130}px;width:660px;height:260px;object-fit:contain;${blk ? 'filter:invert(1) hue-rotate(180deg) saturate(1.4)' : ''}"></div>`);
        return el;
      });
      photo = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;display:none;overflow:hidden">
        <img src="${E.asset(p.photo)}" style="position:absolute;left:-40px;top:-20px;width:1160px;height:1960px;object-fit:cover;object-position:50% 50%">
        <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,0) 40%,rgba(0,0,0,0) 62%,rgba(0,0,0,.6))"></div></div>`);
      ring = E.el(`<div class="abs" style="left:0;top:0;width:120px;height:120px;border-radius:60px;border:5px solid #fff;opacity:0"></div>`);
      word = E.el(`<div class="abs" style="left:110px;top:${735 - K.HERO * .55}px;width:736px;text-align:center;font-size:${K.HERO}px;font-weight:650;letter-spacing:-.05em;line-height:1.1;color:#fff;mix-blend-mode:difference">${E.esc(p.word)}</div>`);
      cam.append(...els, photo, ring, word);
    },
    render(t) {
      E.css(layer, { opacity: 1 - E.P(t, N, N + 0.36), filter: `blur(${E.P(t, N, N + 0.36) * 16}px)` });
      const [kind, i] = which(t);
      els.forEach((el, j) => {
        const on = (kind === 'card' || kind === 'flick') && j === i; el.style.display = on ? 'block' : 'none'; if (!on) return;
        const blk = cards[j].ground === 'black' && kind === 'card';
        el.style.background = blk ? BG.black : BG.white; el.querySelector('img').style.filter = blk ? 'invert(1) hue-rotate(180deg) saturate(1.4)' : 'none';
        const t0 = kind === 'card' ? sn[j] : B + Math.floor((t - B) / FL) * FL, k = E.eBack(E.P(t, t0 - 0.02, t0 + 0.2));
        E.css(el.querySelector('img'), { transform: `scale(${kind === 'card' ? E.lerp(.86, 1, k) * (1 + .03 * E.P(t, t0, t0 + .6)) : 1.06})` });
      });
      photo.style.display = kind === 'photo' ? 'block' : 'none';
      if (kind === 'photo') E.css(photo.firstElementChild, { transform: `scale(${1 + .03 * E.P(t, TAP, N)})` });
      // the thumb's one tap on the screen
      const r = E.P(t, TAP + 0.12, TAP + 0.6);
      E.css(ring, { opacity: r > 0 && r < 1 ? (1 - r) : 0, transform: `translate(${470 - 60}px,${1000 - 60}px) scale(${.4 + 1.2 * E.eOut(r)})` });
      E.css(word, { mixBlendMode: kind === 'photo' ? 'normal' : 'difference', textShadow: kind === 'photo' ? '0 6px 40px rgba(0,0,0,.6)' : 'none' });
    },
  };
});
