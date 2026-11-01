// @shot {"props": ["months"], "anchors": ["in", "gain", "salary"]}
// A document card inside the iridescent ring (reference 1:13–1:21, the PR doc): rows appear on their words and a
// yellow highlighter sweeps the words that matter (the reference highlights "attached" the same way).
'use strict';
E.shot('SolDoc', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  let ring, card, r1, r2, h1, h2;
  return {
    win: [T, N],
    events: [T, at.gain, at.salary],
    build() {
      const scr = S.screen(cam, '#fff');
      ring = S.ring(scr, 960, 620);
      card = E.el(`<div data-asset="tax-doc" class="abs" style="left:${S.W / 2 - 300}px;top:36px;width:600px;height:425px;background:#fff;border-radius:6px;box-shadow:0 0 0 1px rgba(0,0,0,.05),0 14px 40px rgba(60,40,120,.08);padding:30px 34px">
        <div style="font-weight:600;font-size:24px;color:${S.INK}">Your income tax</div>
        <div style="margin-top:10px;display:flex;gap:10px;font-weight:500;font-size:15px;color:${S.GREY}"><span style="padding:3px 10px;border-radius:6px;background:#f2f2f4">Income</span><span style="padding:3px 10px;border-radius:6px;background:#f2f2f4">Capital gains</span><span style="padding:3px 10px;border-radius:6px;background:#f2f2f4">India</span></div>
        <div style="margin-top:26px;font-weight:500;font-size:19px;color:${S.INK}">Salary</div>
        <div style="margin-top:10px;height:10px;width:440px;border-radius:5px;background:#eeeef1"></div>
        <div style="margin-top:10px;height:10px;width:360px;border-radius:5px;background:#eeeef1"></div>
        <div class="r1" style="margin-top:28px;font-weight:500;font-size:21px;color:${S.INK};opacity:0"><span class="h1" style="padding:0 4px">US stock gain</span>, sold within ${p.months.value} months</div>
        <div class="r2" style="margin-top:22px;font-weight:500;font-size:21px;color:${S.INK};opacity:0">Taxed at your <span class="h2" style="padding:0 4px">slab rate</span>, like salary</div>
        <div style="margin-top:30px;height:10px;width:400px;border-radius:5px;background:#f3f3f5"></div>
        <div style="margin-top:10px;height:10px;width:300px;border-radius:5px;background:#f3f3f5"></div></div>`);
      scr.append(card);
      r1 = card.querySelector('.r1'); r2 = card.querySelector('.r2'); h1 = card.querySelector('.h1'); h2 = card.querySelector('.h2');
    },
    render(t) {
      E.frame.sub = 'dark';
      ring(t, E.eOut(P(t, T, T + 0.5)));
      css(card, { transform: `scale(${E.lerp(1.03, 1, S.settle(P(S.q(t - T), 0, 0.13)))})` });
      r1.style.opacity = t >= at.gain ? 1 : 0; r2.style.opacity = t >= at.salary ? 1 : 0;
      const hlc = (k) => `linear-gradient(${S.YEL},${S.YEL}) no-repeat 0 0/${k * 100}% 100%`;
      h1.style.background = hlc(E.eOut(P(t, at.gain + 0.1, at.gain + 0.4)));
      h2.style.background = hlc(E.eOut(P(t, at.salary + 0.1, at.salary + 0.4)));
    },
  };
});
