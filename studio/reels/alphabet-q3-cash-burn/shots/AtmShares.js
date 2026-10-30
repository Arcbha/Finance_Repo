// @shot {"props": ["buy", "stamp", "sell"], "anchors": ["in", "stop", "start", "sell"]}
// AtmShares — the machine at night, closer on the slot. Buybacks: two last notes pay out to the viewer, then a steel
// shutter slams over the slot and ZERO is stamped across the screen. New shares: the shutter lifts, share certificates
// (cream, Google seal) print out of the slot and fly off to investors while ₹ notes fly back in through the same slot.
// v4: no 'NEW SHARES' heading — the subtitle says it and the certificates show it (T29: never the same words twice).
// props: buy (screen heading), stamp (stamp word), sell (unused, kept for older shot lists)
// anchors: in, stop (shutter + stamp), start (shutter lifts), sell (certificates out, cash in)
'use strict';
E.shot('AtmShares', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.5;
  const { P, eOut, eIO, eBack, eExpIn, lerp, css, esc } = E, h = E.kh, M = E.atmM;
  const outs = [T - 0.05, T + 0.22];                                                  // the last buybacks paid out
  const certs = [], ins = [];
  for (let a = at.start + 0.32; a < N + 0.4; a += 0.42) certs.push(a);
  for (let a = at.start + 0.5; a < N + 0.4; a += 0.42) ins.push(a);
  let atm, buy, stamp, sell, payN = [], certEl = [], inN = [];
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 930, 1.12], [N, 478, 920, 1.18]],
    events: [T, T + 0.3, at.stop, at.stop + 0.12, at.start, at.sell, ...certs.filter((_, k) => k % 2 === 0)].filter(x => x >= T && x < N),
    build() {
      atm = E.atmKit(); cam.append(atm.el);
      outs.forEach(() => { const n = E.note(); atm.notes.append(n); payN.push(n) });
      ins.forEach(() => { const n = E.note(); atm.notes.append(n); inN.push(n) });
      certs.forEach(() => {
        const c = E.el(`<div class="abs" data-asset="share-certificate" style="left:0;top:0;width:300px;height:190px;border-radius:4px;transform-origin:50% 50%;background:repeating-linear-gradient(0deg,rgba(120,100,60,.08) 0 5px,rgba(0,0,0,0) 5px 10px),linear-gradient(135deg,#fbf3dc,#eadcb4);box-shadow:inset 0 0 0 8px #fbf3dc,inset 0 0 0 11px rgba(120,95,40,.6),inset 0 0 0 16px #fbf3dc,inset 0 0 0 17px rgba(120,95,40,.45),0 12px 28px rgba(0,0,0,.6)">
          <div class="abs" style="left:116px;top:62px;width:68px;height:68px;border-radius:50%;background:#fff;box-shadow:0 0 0 4px rgba(150,120,50,.55)"></div>
          <div class="abs" style="left:126px;top:72px">${E.gMark(48)}</div></div>`);
        atm.notes.append(c); certEl.push(c);
      });
      buy = E.scrText(esc(p.buy), E.TY.sub, 'letter-spacing:.06em;justify-content:flex-start;padding-top:34px;box-sizing:border-box');
      sell = E.el('<div></div>');
      stamp = E.el(`<div class="abs" style="left:${(E.atmM.scrX1 - E.atmM.scrX0) / 2}px;top:124px;padding:0 20px;border:7px solid var(--lossHi);border-radius:10px;font-weight:650;font-size:${E.TY.head}px;line-height:1.05;letter-spacing:.08em;color:var(--lossHi);text-shadow:0 0 16px rgba(var(--lossRGB),.7);box-shadow:0 0 22px rgba(var(--lossRGB),.6),inset 0 0 18px rgba(var(--lossRGB),.4);transform-origin:50% 50%">${esc(p.stamp)}</div>`);
      atm.scr.append(buy, sell, stamp);
    },
    render(t) {
      const en = eOut(P(t, T, T + 0.3)), ex = P(t, N, N + 0.45);
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${(1 - en) * 14 + ex * 16}px)` });
      let flash = 0;
      // the last buybacks: notes slide out and fly to the viewer (cash going back to shareholders)
      outs.forEach((a, i) => {
        const n = payN[i], tau = t - a;
        if (tau < 0 || tau > 1.1) { n.style.opacity = 0; return }
        const e = P(tau, 0, .25), d = eExpIn(P(tau, .25, 1.1));
        if (tau < .25) E.noteAt(n, M.cx, M.slotY + 10 * e, 1.32, 0, e, 1);
        else E.noteAt(n, lerp(M.cx, i ? 1320 : -360, d), lerp(M.slotY + 20, 900, d), lerp(1.32, 2.4, d), (i ? 1 : -1) * 30 * d, 1, 1, d * 6);
      });
      // shutter slams on 'stopped', lifts on 'started'
      const shut = Math.min(eBack(P(t, at.stop, at.stop + 0.16)), 1 - eIO(P(t, at.start, at.start + 0.3)));
      if (t >= at.stop && t < at.stop + 0.2) flash = 1 - P(t, at.stop, at.stop + 0.2);
      // certificates print out of the slot and fly off; notes fly in through the same slot
      certs.forEach((a, i) => {
        const c = certEl[i], tau = t - a;
        if (tau < 0 || tau > 1.2) { c.style.opacity = 0; return }
        const e = P(tau, 0, .3), d = eExpIn(P(tau, .3, 1.2)), side = i % 2 ? 1 : -1;
        if (tau < .3) E.noteAt(c, M.cx, M.slotY + 14 * e, 1.25, 0, e, 1);
        else E.noteAt(c, lerp(M.cx, M.cx + side * 880, d), lerp(M.slotY + 30, 760 + h(i) * 200, d), lerp(1.25, 2.3, d), side * 28 * d, 1, 1, d * 5);
      });
      ins.forEach((a, i) => {
        const n = inN[i], u = P(t, a, a + 0.9);
        if (t < a || u >= 1) { n.style.opacity = 0; return }
        E.noteAt(n, ...E.inPath(i, u, 1));
        if (u > .84) flash = Math.max(flash, 1 - (u - .84) / .16);
      });
      atm.set(t, { lip: t < at.stop ? 'pay' : t < at.start ? 'idle' : 'eat', flash, shut, red: eOut(P(t, at.stop, at.stop + .2)) * (1 - P(t, at.start, at.start + .3)) * .6 });
      E.blurIn(buy, t, T + 0.05, .3, 0); buy.style.opacity = String(+buy.style.opacity * (1 - P(t, at.start, at.start + 0.25)));
      const sk = P(t, at.stop + 0.08, at.stop + 0.24);
      css(stamp, { opacity: sk > 0 ? (1 - P(t, at.start, at.start + 0.25)) : 0, transform: `translateX(-50%) rotate(-9deg) scale(${lerp(1.12, 1, eOut(sk))})` });
    },
  };
});
