// @shot {"props": ["words", "paid"], "anchors": ["in", "words", "pile"]}
// Blue ground, a white statement near the top, things pile at the bottom (reference 37–40 s, envelopes): the paid
// Organon block sits first (solid, its value), then dashed ghost blocks — the costs still to come — drop onto it one
// every 4 grid frames (0.267 s), each landing in 2 steps with a small seeded tilt, until the statement is complete.
'use strict';
E.shot('SunPile', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, times = E.arr(at.words);
  const BW = 600, BH = 118, BASE = 1560, G = 0.267;
  const n = Math.max(1, Math.floor((N - 0.25 - at.pile) / G));
  let st, base, ghosts = [];
  return {
    win: [T, N],
    events: [T, ...times, ...Array.from({ length: n }, (_, i) => at.pile + i * G)],
    build() {
      const scr = S.screen(cam, 'linear-gradient(180deg,#64b4f7 0%,#3a90ec 45%,#2a76dc 100%)');
      st = S.statement(scr, p.words, times, { size: 50, y: 420 });
      base = S.block(BW, BH, { label: S.cr(p.paid.value) + ' · this quarter', vs: .36 }); css(base, { left: (S.CX - BW / 2) + 'px', top: (BASE - BH) + 'px' }); scr.append(base);
      for (let i = 0; i < n; i++) {
        const g = S.block(BW, BH, { ghost: true, label: 'Organon costs · more to come', vs: .3 });
        css(g, { left: (S.CX - BW / 2 + (S.hash(i + 2) - .5) * 70) + 'px', top: (BASE - BH - (i + 1) * (BH + 10)) + 'px' });
        scr.append(g); ghosts.push(g);
      }
    },
    render(t) {
      E.frame.sub = 'off';
      st.render(t);
      const tq = S.q(t);
      css(base, { transform: `translateY(${(1 - S.settle(P(tq, T, T + 0.2))) * 300}px)` });
      ghosts.forEach((g, i) => {
        const a = at.pile + i * G;
        if (tq < a) { g.style.display = 'none'; return } g.style.display = 'flex';
        const k = P(tq, a, a + 0.134);                              // 2 grid frames: high, then home
        css(g, { transform: `translateY(${(1 - k) * -220}px) rotate(${(S.hash(i) - .5) * 6}deg)` });
      });
    },
  };
});
