// @shot {"props": ["mode"], "anchors": ["in"]}
// CashGauge — the reel's signature set piece. Google's spare cash as a lit sight glass in a boiler room.
//   mode "open"  (frame 0): tight on the glass; the green level drains through the drawn ZERO into red while
//                           "GOOGLE IS BURNING / CASH ON AI" is lit from below. Push in (the only move from frame 0).
//   mode "close" (the payoff): arrives on the same tight framing, "WHO PAYS? YOU DO." answers frame 0's question,
//                           then pulls back: the pipe from YOUR NASDAQ 100 FUND is lit and ₹ coins run into the glass;
//                           the share of the fund that is Alphabet lands; the CTA asks for a vote.
// props: mode, title[2] (open) · answer[2], share (figures), per (figures), shareSub, fund[3], cta, vote[2] (close), logo
// anchors: in · close: share, cta, vote (optional)
'use strict';
E.shot('CashGauge', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const { P, eOut, eIO, lerp, css, esc } = E, open = p.mode === 'open', G = E.gaugeG;
  const TIGHT = [240, 845, open ? 1.1 : 1.14];
  const keys = open ? [[T, ...TIGHT], [N, 240, 845, 1.14]]
    : [[T, ...TIGHT], [T + 0.35, ...TIGHT], [T + 1.6, 478, 860, 1.0], [N, 478, 862, 0.985]];
  let gk, ttl, l1, l2, pipe, card, fundEls, hero, h1, h2, h3, cta, ctaQ, chips, coins;
  const glowText = (hot) => `background-image:linear-gradient(0deg,${hot ? 'var(--lossHi)' : 'var(--accentHi)'} 0%,${hot ? 'var(--accentHi)' : 'var(--surf0)'} 55%,var(--surf0) 100%);-webkit-background-clip:text;background-clip:text;color:transparent`;
  return {
    win: [T, N + (open ? 0.3 : 0.45)],
    keys,
    capModes: [[T, N, 'dark']],
    events: open ? [T, T + 0.2, T + 1.4] : [T, T + 0.25, T + 1.0, T + 1.6, at.share, at.share + 0.4, at.cta, at.vote].filter(x => x !== undefined),
    build() {
      gk = E.gaugeKit(ctx.uid, p.logo);
      cam.append(gk.el);
      if (open) {
        ttl = E.el(`<div class="abs" style="left:110px;top:258px;width:740px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.6));font-weight:650;font-size:58px;line-height:1.02;letter-spacing:-.01em;text-transform:uppercase">
          <div>${esc(p.title[0]).replace(/BURNING/i, m => `<span style="${glowText(true)}">${m}</span>`)}</div><div style="${glowText(false)}">${esc(p.title[1])}</div></div>`);
        [l1, l2] = ttl.children;
        l1.innerHTML = l1.innerHTML.replace(/^([^<]*)/, m => `<span style="${glowText(false)}">${m}</span>`);
        layer.append(ttl);
        return;
      }
      // the pipe from the fund card into the red end of the glass, with a valve wheel
      pipe = E.el(`<svg class="abs" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
        <defs><linearGradient id="${ctx.uid}pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--accentHi)"/><stop offset=".5" style="stop-color:var(--accent)"/><stop offset="1" style="stop-color:var(--fieldDeep)"/></linearGradient></defs>
        <rect x="${G.x1}" y="${G.pipeY - 15}" width="${500 - G.x1}" height="30" rx="6" fill="url(#${ctx.uid}pg)"/>
        <rect class="flow" x="${G.x1}" y="${G.pipeY - 6}" width="${500 - G.x1}" height="12" rx="6" style="fill:var(--accentHi)" opacity="0"/>
        <circle cx="405" cy="${G.pipeY}" r="30" fill="none" style="stroke:var(--accentHi)" stroke-width="6"/><circle cx="405" cy="${G.pipeY}" r="8" style="fill:var(--accentHi)"/>
        <rect x="${G.x1 - 4}" y="${G.pipeY - 24}" width="12" height="48" rx="3" style="fill:var(--fieldDeep)"/><rect x="492" y="${G.pipeY - 24}" width="12" height="48" rx="3" style="fill:var(--fieldDeep)"/></svg>`);
      card = E.el(`<div class="abs" style="left:500px;top:806px;width:340px;padding:22px 24px 24px;border-radius:26px;background:linear-gradient(180deg,rgba(var(--accentRGB),.20),rgba(var(--shadowRGB),.55));box-shadow:inset 0 0 0 2px rgba(var(--accentRGB),.65),0 30px 60px rgba(0,0,0,.55),0 0 50px rgba(var(--accentRGB),.25)">
        <div style="font-weight:650;font-size:32px;line-height:1.08;letter-spacing:.02em;color:var(--surf0)">${esc(p.fund[0])}</div>
        <div style="margin-top:12px;font-weight:500;font-size:23px;line-height:1.25;color:rgba(255,250,243,.78)">${esc(p.fund[1])}</div>
        <div style="margin-top:6px;font-weight:500;font-size:23px;line-height:1.25;color:rgba(255,250,243,.78)">${esc(p.fund[2])}</div></div>`);
      fundEls = [...card.children];
      hero = E.el(`<div class="abs" style="left:500px;top:478px;width:350px;filter:drop-shadow(0 6px 22px rgba(0,0,0,.6))">
        <div class="d" style="font-weight:600;font-size:176px;${glowText(false)}">₹${esc(p.share.value)}</div>
        <div style="margin-top:4px;font-weight:600;font-size:46px;letter-spacing:-.02em;color:var(--surf0)">of every ₹${esc(p.per.value)}</div>
        <div style="margin-top:6px;font-weight:500;font-size:23px;color:var(--accentHi)">${esc(p.shareSub)}</div></div>`);
      [h1, h2, h3] = hero.children;
      coins = Array.from({ length: 6 }, () => E.el(`<div class="abs" style="left:0;top:0;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:radial-gradient(circle at 35% 30%,var(--accentHi),var(--accent) 60%,var(--fieldDeep));box-shadow:0 0 18px rgba(var(--accentRGB),.9);display:flex;align-items:center;justify-content:center;font-weight:650;font-size:24px;color:var(--surf0)">₹</div>`));
      cam.append(pipe, ...coins, card, hero);
      ttl = E.el(`<div class="abs" style="left:110px;top:262px;width:740px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.6));font-weight:650;font-size:64px;line-height:1;letter-spacing:-.01em;text-transform:uppercase;white-space:nowrap">
        <span style="${glowText(false)}">${esc(p.answer[0])}</span> <span class="yd" style="${glowText(true)}">${esc(p.answer[1])}</span></div>`);
      cta = E.el(`<div class="abs" style="left:110px;top:352px;width:740px">
        <div style="font-weight:600;font-size:40px;letter-spacing:-.02em;color:var(--surf0)">${esc(p.cta)}</div></div>`);
      ctaQ = cta.firstElementChild;
      chips = E.el(`<div class="abs" style="left:520px;top:412px;display:flex;gap:18px">${p.vote.map((v, i) => `<div style="padding:10px 30px;border-radius:999px;font-weight:650;font-size:28px;letter-spacing:.08em;${i ? 'background:rgba(var(--shadowRGB),.7);color:var(--surf0);box-shadow:inset 0 0 0 2px rgba(255,250,243,.5)' : 'background:var(--accent);color:var(--onAccent)'}">${esc(v)}</div>`).join('')}</div>`);
      layer.append(ttl, cta, chips);
    },
    render(t) {
      const ex = P(t, N, N + (open ? 0.3 : 0.45));
      E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      if (open) {
        // the drain: crosses ZERO on "cash", keeps sinking; never travels upward into place
        const d = eIO(P(t, T, T + 2.3)), lv = lerp(0.72, -0.5, d) - 0.04 * P(t, T + 2.3, N + 0.3);
        gk.set(t, lv, P(lv, 0, -0.5));
        E.blurIn(l1, t, T + 0.08); E.blurIn(l2, t, T + 0.2);
        gk.el.style.opacity = t < N ? 1 : 0;   // FundPipe redraws the same glass in the same place: no double image
        return;
      }
      // payoff: the hole fills a little with shareholders' money, still below zero
      const fill = eOut(P(t, T + 1.4, N)), lv = lerp(-0.78, -0.5, fill);
      gk.set(t, lv, lerp(.8, .45, fill));
      const a = eOut(P(t, T, T + 0.3)), y = eOut(P(t, T + 0.22, T + 0.55));
      css(ttl, { opacity: a, filter: `blur(${(1 - a) * 12}px) drop-shadow(0 4px 18px rgba(0,0,0,.6))` });
      ttl.querySelector('.yd').style.opacity = y;
      const wide = P(t, T + 1.25, T + 1.6);           // the right-hand column only exists once the frame has opened
      css(pipe, { opacity: wide }); css(card, { opacity: wide });
      pipe.querySelector('.flow').setAttribute('opacity', String(wide * (.35 + .25 * Math.sin(t * 6))));
      coins.forEach((c, i) => {
        const s = T + 1.5 + i * 0.42, u = ((t - s) % 2.52 + 2.52) % 2.52 / 0.95, on = t >= s && u <= 1;
        css(c, { left: lerp(500, G.x1 + 10, eIO(Math.min(1, u))) + 'px', top: G.pipeY + 'px', opacity: on ? Math.min(1, u * 6, (1 - u) * 6) * wide : 0 });
      });
      E.blurIn(h1, t, at.share, .36, 0); E.blurIn(h2, t, at.share + 0.15, .32, 0); E.blurIn(h3, t, at.share + 0.3, .32, 0);
      E.blurIn(ctaQ, t, at.cta, .32, 0);
      const ch = [...chips.children];
      ch.forEach((c, i) => { E.blurIn(c, t, at.vote + i * 0.12, .3, 0) });
      if (ch[0]) ch[0].style.boxShadow = t >= at.vote + 0.5 ? `0 0 ${18 + 10 * Math.sin(t * 5)}px rgba(var(--accentRGB),.8)` : 'none';
    },
  };
});
