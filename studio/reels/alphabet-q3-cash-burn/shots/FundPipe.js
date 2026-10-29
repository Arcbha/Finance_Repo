// @shot {"props": ["mode", "fund", "ask"], "anchors": ["in", "fund", "pay"]}
// FundPipe — the same glass, wider: a copper pipe runs from its red end to the viewer's fund.
//   mode "ask"  (hook, 2nd beat): pulls back from the frame-0 framing (reveal), the pipe draws, the card
//                "YOUR NASDAQ 100 FUND?" lands on 'fund'; one pulse runs down the pipe on 'paying'; "WHO PAYS?".
//   mode "fill" (the return): the pipe and the card come back, the card says what the fund is and who sells it in
//                India; on 'India' the pipe lights — the answer lands in CashGauge "close".
// props: mode, fund [title, sub1, sub2], ask · anchors: in, fund (card lands), pay (pulse / light)
'use strict';
E.shot('FundPipe', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const { P, eOut, eIO, lerp, css, esc } = E, ask = p.mode === 'ask', G = E.gaugeG;
  const keys = ask ? [[T, 240, 845, 1.14], [T + 1.0, 478, 860, 1.0], [N, 478, 860, 0.985]] : [[T, 478, 860, 1.0], [N, 478, 856, 1.035]];
  let gk, pipe, flow, card, fundEls, ttl, pulse;
  const glowText = hot => `background-image:linear-gradient(0deg,${hot ? 'var(--lossHi)' : 'var(--accentHi)'} 0%,${hot ? 'var(--accentHi)' : 'var(--surf0)'} 55%,var(--surf0) 100%);-webkit-background-clip:text;background-clip:text;color:transparent`;
  return {
    win: [T, N + (ask ? 0.45 : 0.25)],
    keys,
    capModes: [[T, N, 'dark']],
    events: [T, T + 0.5, at.fund, at.fund + 0.3, at.pay, at.pay + 0.4],
    build() {
      gk = E.gaugeKit(ctx.uid, p.logo);
      pipe = E.el(`<svg class="abs" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
        <defs><linearGradient id="${ctx.uid}pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--accentHi)"/><stop offset=".5" style="stop-color:var(--accent)"/><stop offset="1" style="stop-color:var(--fieldDeep)"/></linearGradient>
        <clipPath id="${ctx.uid}cl"><rect class="cl" x="${G.x1 - 6}" y="${G.pipeY - 40}" width="0" height="80"/></clipPath></defs>
        <g clip-path="url(#${ctx.uid}cl)">
        <rect x="${G.x1}" y="${G.pipeY - 15}" width="${500 - G.x1}" height="30" rx="6" fill="url(#${ctx.uid}pg)"/>
        <rect class="flow" x="${G.x1}" y="${G.pipeY - 6}" width="${500 - G.x1}" height="12" rx="6" style="fill:var(--accentHi)" opacity="0"/>
        <circle cx="405" cy="${G.pipeY}" r="30" fill="none" style="stroke:var(--accentHi)" stroke-width="6"/><circle cx="405" cy="${G.pipeY}" r="8" style="fill:var(--accentHi)"/>
        <rect x="${G.x1 - 4}" y="${G.pipeY - 24}" width="12" height="48" rx="3" style="fill:var(--fieldDeep)"/><rect x="492" y="${G.pipeY - 24}" width="12" height="48" rx="3" style="fill:var(--fieldDeep)"/></g></svg>`);
      flow = pipe.querySelector('.flow');
      pulse = E.el(`<div class="abs" style="left:0;top:${G.pipeY - 40}px;width:80px;height:80px;margin-left:-40px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,240,220,.95),rgba(var(--accentRGB),.6) 45%,rgba(var(--accentRGB),0));opacity:0"></div>`);
      card = E.el(`<div class="abs" style="left:500px;top:806px;width:340px;padding:22px 24px 24px;border-radius:26px;background:linear-gradient(180deg,rgba(var(--accentRGB),.20),rgba(var(--shadowRGB),.55));box-shadow:inset 0 0 0 2px rgba(var(--accentRGB),.65),0 30px 60px rgba(0,0,0,.55),0 0 50px rgba(var(--accentRGB),.25)">
        <div style="font-weight:650;font-size:32px;line-height:1.08;letter-spacing:.02em;color:var(--surf0)">${esc(p.fund[0])}</div>
        ${p.fund[1] ? `<div style="margin-top:12px;font-weight:500;font-size:23px;line-height:1.25;color:rgba(255,250,243,.78)">${esc(p.fund[1])}</div>` : ''}
        ${p.fund[2] ? `<div style="margin-top:6px;font-weight:500;font-size:23px;line-height:1.25;color:rgba(255,250,243,.78)">${esc(p.fund[2])}</div>` : ''}</div>`);
      fundEls = [...card.children];
      cam.append(gk.el, pipe, pulse, card);
      ttl = E.el(`<div class="abs" style="left:110px;top:262px;width:740px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.6));font-weight:650;font-size:${ask ? 104 : 64}px;line-height:1;letter-spacing:-.01em;text-transform:uppercase;white-space:nowrap"><span style="${glowText(ask)}">${esc(p.ask)}</span></div>`);
      layer.append(ttl);
    },
    render(t) {
      const ex = P(t, N, N + (ask ? 0.45 : 0.25));
      css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      // the glass keeps sinking (ask) / sits at its deepest after two red quarters (fill)
      const lv = ask ? -0.54 - 0.1 * P(t, T, N) : -0.78;
      gk.set(t, lv, ask ? .7 : .85);
      // the pipe draws from the glass to the fund (ask) or comes back quickly (fill)
      const d0 = ask ? T + 0.45 : T, d = eIO(P(t, d0, d0 + (ask ? 0.55 : 0.4)));
      pipe.querySelector('.cl').setAttribute('width', String(d * (500 - G.x1 + 12)));
      // the card: lands once the frame has opened (ask) — never outside the safe zone mid-pull
      E.blurIn(card, t, at.fund, .34, 0);
      fundEls.forEach((el, i) => { if (i) E.blurIn(el, t, at.fund + (ask ? 0.1 : 0.15 + i * 0.35), .3, 0) });
      // 'paying': one pulse travels from the fund to the glass (ask); 'India': the pipe lights for good (fill)
      if (ask) {
        const u = P(t, at.pay, at.pay + 0.8);
        css(pulse, { left: lerp(500, G.x1, eIO(u)) + 'px', opacity: u > 0 && u < 1 ? Math.min(1, u * 5, (1 - u) * 5) : 0 });
        flow.setAttribute('opacity', String(.6 * Math.sin(Math.PI * u)));
        E.blurIn(ttl, t, at.pay, .34, 0);
      } else {
        const l = eOut(P(t, at.pay, at.pay + 0.5));
        flow.setAttribute('opacity', String(l * (.4 + .2 * Math.sin(t * 6))));
        E.blurIn(ttl, t, T + 0.1, .34, 0);
      }
    },
  };
});
