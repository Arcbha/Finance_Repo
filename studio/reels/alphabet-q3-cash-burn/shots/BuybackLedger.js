// @shot {"props": ["rows"], "anchors": ["in", "strike", "row2", "sell"]}
// BuybackLedger — the turn as two lines on a lit register board in the boiler room.
//   row 1: BUYBACKS + what they are; 2025 YES → 2026 NONE (the NONE stamp lands on 'stopped').
//   row 2: NEW SHARES + what that means; on 'selling' a stack of share certificates drops onto the board.
// props: rows [{title, sub, from, to}] ×2 · anchors: in, strike ('stopped'), row2 ('started'), sell ('selling')
'use strict';
E.shot('BuybackLedger', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const { P, eOut, eBack, lerp, css, esc } = E, R = p.rows;
  let board, r1, r2, s1a, s1b, s2b, strike, certs;
  const stamp = (txt, tone) => `<div style="display:inline-block;padding:10px 22px;border-radius:14px;font-weight:650;font-size:32px;letter-spacing:.06em;color:var(--${tone}Hi);box-shadow:inset 0 0 0 3px var(--${tone}Hi);background:rgba(var(--${tone}RGB),.14)">${esc(txt)}</div>`;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 850, 1.04]],
    capModes: [[T, N, 'dark']],
    events: [T, T + 0.15, at.strike, at.strike + 0.3, at.row2, at.sell, at.sell + 0.35, at.sell + 0.7],
    build() {
      board = E.el(`<div class="abs" style="left:96px;top:300px;width:768px;height:860px;border-radius:34px;background:linear-gradient(180deg,rgba(var(--accentRGB),.10),rgba(0,0,0,.35));box-shadow:inset 0 0 0 2px rgba(var(--accentRGB),.35),0 40px 80px rgba(0,0,0,.55)">
        ${[[24, 24], [744, 24], [24, 836], [744, 836]].map(([x, y]) => `<div class="abs" style="left:${x - 7}px;top:${y - 7}px;width:14px;height:14px;border-radius:50%;background:radial-gradient(circle at 35% 30%,var(--accentHi),var(--fieldDeep))"></div>`).join('')}
        <div class="abs" style="left:40px;right:40px;top:430px;height:2px;background:rgba(var(--accentRGB),.35)"></div></div>`);
      const row = (r, y) => E.el(`<div class="abs" style="left:136px;top:${y}px;width:690px">
        <div style="font-weight:650;font-size:60px;letter-spacing:-.01em;text-transform:uppercase;color:var(--surf0)">${esc(r.title)}</div>
        <div style="margin-top:8px;font-weight:500;font-size:30px;line-height:1.25;color:rgba(255,250,243,.78)">${esc(r.sub)}</div>
        <div style="margin-top:26px;display:flex;gap:22px;align-items:center">${r.from ? `<div class="a" style="position:relative">${stamp(r.from[0], r.from[1])}<div class="abs st" style="left:-6px;top:28px;height:4px;width:0;background:var(--lossHi)"></div></div>
          <div style="font-weight:600;font-size:34px;color:rgba(255,250,243,.55)">→</div>` : ''}<div class="b">${stamp(r.to[0], r.to[1])}</div></div></div>`);
      r1 = row(R[0], 340); r2 = row(R[1], 770);
      s1a = r1.querySelector('.a'); s1b = r1.querySelector('.b'); strike = r1.querySelector('.st'); s2b = r2.querySelector('.b');
      certs = Array.from({ length: 5 }, (_, i) => E.el(`<div class="abs" style="left:${600 + (i % 2 ? 14 : -8)}px;top:${1040 - i * 18}px;width:210px;height:120px;border-radius:10px;background:linear-gradient(180deg,var(--surf0),var(--surf1));box-shadow:0 14px 30px rgba(0,0,0,.5),inset 0 0 0 6px rgba(var(--accentRGB),.35);display:flex;align-items:center;justify-content:center;font-weight:650;font-size:24px;letter-spacing:.2em;color:var(--accent)">SHARE</div>`));
      cam.append(board, r1, r2, ...certs);
    },
    render(t) {
      const ex = P(t, N, N + 0.45); css(ctx.layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      E.blurIn(board, t, T - 0.05, .4, 0); E.blurIn(r1, t, T + 0.05, .34, 0);
      // the NONE stamp slams on 'stopped' (one soft overshoot), the YES gets struck through
      const k = P(t, at.strike, at.strike + 0.26);
      css(s1b, { opacity: String(k > 0 ? 1 : 0), transform: `scale(${k > 0 ? lerp(1.25, 1, eBack(k)) : 1.25}) rotate(${-4 * (1 - eOut(k))}deg)` });
      strike.style.width = 150 * eOut(P(t, at.strike + 0.1, at.strike + 0.35)) + 'px';
      s1a.style.opacity = String(1 - .45 * P(t, at.strike + 0.1, at.strike + 0.35));
      E.blurIn(r2, t, at.row2, .34, 0);
      const k2 = P(t, at.sell, at.sell + 0.26);
      css(s2b, { opacity: String(k2 > 0 ? 1 : 0), transform: `scale(${k2 > 0 ? lerp(1.25, 1, eBack(k2)) : 1.25})` });
      // certificates drop onto the board (downward only), one after another
      certs.forEach((c, i) => {
        const u = P(t, at.sell + 0.15 + i * 0.16, at.sell + 0.45 + i * 0.16);
        css(c, { opacity: String(u > 0 ? 1 : 0), transform: `translateY(${-140 * (1 - eOut(u))}px) rotate(${(i % 2 ? 3 : -4) * (1 - .5 * eOut(u))}deg)` });
      });
    },
  };
});
