// @shot {"props": ["since", "until", "term", "q2", "hero"], "anchors": ["in", "fcf", "zero", "but", "did", "deeper"]}
// AtmYears — the same cash machine back in time. Golden afternoon light: it pays OUT, one note after another, onto a
// growing pile, while its screen reads FREE CASH FLOW and the year rolls from the listing year to `until`. The light
// falls to night; on 'But' the slot stutters, on 'did' it reverses — it pulls the pile back in, then more, faster.
// On 'deeper' the screen goes red and the quarter's figure outgrows the glass. Direction, not size: nothing is a bar.
// props: since (figures: listing year), until (last year on the roll), term (screen heading), q2 (quarter tag),
//        hero (figures: free cash flow, US$ bn)
// anchors: in, fcf (payouts + heading), zero (year roll lands), but (stutter), did (reverse), deeper (hero)
'use strict';
E.shot('AtmYears', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 15;
  const { P, eOut, eIO, eExpIn, lerp, css, esc, clamp } = E, h = E.kh, M = E.atmM;
  const y0 = Math.round(p.since.value), y1 = Math.round(+p.until), ROLL0 = at.fcf + 1.6;   // the roll starts once the photo has covered the frame (no counter under its blur, T7)
  const pays = []; for (let k = 0, a = at.fcf - 0.05; a < at.but - 0.35; k++, a += 0.45) pays.push(a);
  const nP = pays.length, eat = pays.map((_, k) => at.did + (nP - 1 - k) * 0.24);           // the pile goes back in, top first
  const extra = []; for (let a = eat[0] + 0.2; a < N + 0.6; a += 0.3) extra.push(a);             // then more, from the dark
  const heroTxt = (p.hero.value < 0 ? '−' : '') + '$' + Math.abs(p.hero.value).toFixed(1);
  let atm, head, year, q2, hero, pile = [], ext = [], jerk;
  const pileXY = k => [M.cx + (h(k + 50) - .5) * 26, M.trayY - 14 - k * 7];
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 880, 1.0], [N, 478, 820, 1.08]],
    events: [T, at.fcf, at.fcf + 0.26, ...pays.filter((_, k) => k % 3 === 1).map(a => a + 0.6), at.zero, at.but, at.but + 0.4, at.did, ...eat.filter((_, k) => k % 3 === 0), ...extra.filter((_, k) => k % 4 === 0), at.deeper].filter(x => x >= T && x < N),
    build() {
      atm = E.atmKit(); cam.append(atm.el);
      pays.forEach(() => { const n = E.note(); atm.notes.append(n); pile.push(n) });
      extra.forEach(() => { const n = E.note(); atm.notes.append(n); ext.push(n) });
      jerk = E.note(); atm.notes.append(jerk);
      head = E.scrText(`<div style="font-size:34px;letter-spacing:.16em">${esc(p.term)}</div><div class="yr" style="margin-top:12px;font-size:118px;letter-spacing:-.01em">${y0}</div>`, 34);
      year = head.querySelector('.yr');
      q2 = E.scrText(esc(p.q2), 52, 'letter-spacing:.06em;color:var(--lossHi);text-shadow:0 0 18px rgba(var(--lossRGB),.9)');
      atm.scr.append(head, q2);
      hero = E.el(`<div class="abs" style="left:${M.cx - 360}px;top:560px;width:720px;text-align:center;pointer-events:none">
        <div class="d" style="font-weight:650;font-size:176px;line-height:1;letter-spacing:-.03em;color:var(--lossHi);text-shadow:0 0 40px rgba(var(--lossRGB),.9),0 6px 30px rgba(0,0,0,.8)">${heroTxt}</div>
        <div style="margin-top:6px;font-weight:650;font-size:58px;letter-spacing:.12em;color:var(--lossHi);text-shadow:0 0 24px rgba(var(--lossRGB),.8)">BILLION</div></div>`);
      cam.append(hero);
    },
    render(t) {
      const en = eOut(P(t, T, T + 0.3)), ex = P(t, N, N + 0.45);
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${ex * 16}px)` });
      const warm = 1 - eIO(P(t, at.fcf + 2.6, at.but - 0.1));
      const lip = t < at.but ? 'pay' : t < at.did ? 'idle' : 'eat';
      let flash = 0;
      // payouts: each note slides out of the slot edge-on, opens flat, drops onto the pile
      pays.forEach((a, k) => {
        const n = pile[k], tau = t - a, [px, py] = pileXY(k);
        if (tau < 0) { n.style.opacity = 0; return }
        if (t >= eat[k]) {                                  // reversal: lifted off the pile and swallowed
          const u = P(t, eat[k], eat[k] + 0.42), kk = eExpIn(u);
          if (u >= 1) { n.style.opacity = 0; return }
          E.noteAt(n, lerp(px, M.cx, kk), lerp(py, M.slotY, kk), lerp(1.2, 1.32, kk), 0, u < .8 ? lerp(.22, 1, kk) : (1 - u) / .2, 1);
          if (u > .8) flash = Math.max(flash, 1 - (u - .8) / .2);
          return;
        }
        const e = P(tau, 0, .28), d = eIO(P(tau, .28, .7));
        if (tau < .28) { E.noteAt(n, M.cx, M.slotY + 8 * e, 1.32, 0, e, 1); flash = Math.max(flash, 1 - e) }
        else E.noteAt(n, lerp(M.cx, px, d), lerp(M.slotY + 40, py, d), lerp(1.32, 1.2, d), (h(k + 60) - .5) * 8 * d, lerp(1, .22, d), 1);
      });
      // the stutter: a note half out of the slot jerks back in
      const sj = t - at.but;
      if (sj > 0.15 && sj < 1.1) { const o = Math.abs(Math.sin(sj * 14)) * (1 - P(sj, .7, 1.1)); E.noteAt(jerk, M.cx, M.slotY + 6, 1.32, 0, .1 + .5 * o, 1) } else jerk.style.opacity = 0;
      // more notes pulled in from the dark foreground, faster and faster
      extra.forEach((a, i) => {
        const n = ext[i], d = .95 - Math.min(.35, (a - extra[0]) * .05), u = P(t, a, a + d);
        if (t < a || u >= 1) { n.style.opacity = 0; return }
        E.noteAt(n, ...E.inPath(i, u, 1));
        if (u > .84) flash = Math.max(flash, 1 - (u - .84) / .16);
      });
      const red = eOut(P(t, at.did - 0.05, at.did + 0.3)) * .55 + eOut(P(t, at.deeper - 0.1, at.deeper + 0.2)) * .45;
      atm.set(t, { warm, lip, flash: t >= at.but && t < at.did ? 0 : flash, red });
      // screen: heading + rolling year (listing year → until, landing on 'zero'), then the quarter, then dark for the hero
      const yr = Math.round(lerp(y0, y1, eIO(P(t, ROLL0, at.zero))));
      if (year.textContent !== String(yr)) year.textContent = String(yr);
      const flick = t > at.but && t < at.did ? (Math.sin(t * 47) > -.2 ? 1 : .2) : 1;
      E.blurIn(head, t, at.fcf, .32, 0); head.style.opacity = String(+head.style.opacity * flick * (1 - P(t, at.did - 0.12, at.did)));
      E.blurIn(q2, t, at.did + 0.05, .3, 0); q2.style.opacity = String(+q2.style.opacity * (1 - P(t, at.deeper - 0.3, at.deeper - 0.1)));
      const hk = eOut(P(t, at.deeper, at.deeper + 0.34));
      css(hero, { opacity: hk, filter: `blur(${(1 - hk) * 14}px)`, transform: `scale(${lerp(1.22, 1, hk)})` });
    },
  };
});
