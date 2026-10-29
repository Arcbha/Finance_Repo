// @shot {"props": ["mode"], "anchors": ["in"]}
// CashGauge — the reel's signature set piece. Google's cash left over after spending, as a lit sight glass in a boiler room.
//   mode "open"  (frame 0): tight on the glass; the green level drains through the drawn ZERO into red while
//                           "GOOGLE IS BURNING / CASH ON AI" is lit from below. Push in (the only move from frame 0).
//   mode "close" (the payoff): arrives on the same tight framing, "WHO PAYS? / SHAREHOLDERS. / YOU'RE ONE." answers
//                           frame 0's question, then pulls back: the pipe from YOUR NASDAQ 100 FUND is lit and ₹ coins
//                           run into the glass; on 'shareholders' the red level rises back through ZERO into green, fed
//                           by the coins (frame 0's drain answered); the share of the fund that is Alphabet lands.
//                           Frame = gauge + ₹ share + fund card; the CTA lives in the captions only.
// props: mode, title[2] (open) · answer[2] (answer[1] split on '. ' into two lines), share (figures), per (figures),
//        shareSub [line1, line2], fund[3] (close), logo
// anchors: in · close: rise (level starts climbing, SHAREHOLDERS lands), share, green (LEFT OVER lights), glow (top-up)
'use strict';
E.shot('CashGauge', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const { P, eOut, eIO, lerp, css, esc } = E, open = p.mode === 'open', G = E.gaugeG;
  const TIGHT = [240, 845, open ? 1.1 : 1.14];
  const keys = open ? [[T, ...TIGHT], [N, 240, 845, 1.14]]
    : [[T, ...TIGHT], [T + 0.35, ...TIGHT], [T + 1.6, 478, 860, 1.0], [N, 478, 862, 0.985]];
  let gk, ttl, l1, l2, pipe, card, fundEls, hero, h1, h2, h3, coins, a1, a2, zup, zdn;
  const glowText = (hot) => `background-image:linear-gradient(0deg,${hot ? 'var(--lossHi)' : 'var(--accentHi)'} 0%,${hot ? 'var(--accentHi)' : 'var(--surf0)'} 55%,var(--surf0) 100%);-webkit-background-clip:text;background-clip:text;color:transparent`;
  return {
    win: [T, N + (open ? 0.3 : 0.45)],
    keys,
    capModes: [[T, N, 'dark']],
    events: open ? [T, T + 0.2, T + 1.4] : [T, T + 0.25, T + 1.0, T + 1.6, at.rise, at.rise + 0.35, at.share, at.share + 0.4, at.green, at.glow].filter(x => x !== undefined),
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
        <div style="margin-top:6px;font-weight:500;font-size:23px;line-height:1.3;color:var(--accentHi);white-space:nowrap">${esc(p.shareSub[0])}<br>${esc(p.shareSub[1])}</div></div>`);
      [h1, h2, h3] = hero.children;
      coins = Array.from({ length: 6 }, () => E.el(`<div class="abs" style="left:0;top:0;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:radial-gradient(circle at 35% 30%,var(--accentHi),var(--accent) 60%,var(--fieldDeep));box-shadow:0 0 18px rgba(var(--accentRGB),.9);display:flex;align-items:center;justify-content:center;font-weight:650;font-size:24px;color:var(--surf0)">₹</div>`));
      cam.append(pipe, ...coins, card, hero);
      const [b1, b2] = String(p.answer[1]).split(/(?<=\.)\s+/);
      ttl = E.el(`<div class="abs" style="left:110px;top:262px;width:740px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.6));font-weight:650;font-size:58px;line-height:.98;letter-spacing:-.01em;text-transform:uppercase;white-space:nowrap">
        <div style="${glowText(false)}">${esc(p.answer[0])}</div><div class="a1" style="${glowText(true)}">${esc(b1)}</div><div class="a2" style="text-align:right;padding-right:12px;${glowText(false)}">${esc(b2 || '')}</div></div>`);
      a1 = ttl.querySelector('.a1'); a2 = ttl.querySelector('.a2');
      zup = gk.el.querySelector('.zup'); zdn = gk.el.querySelector('.zdn');
      layer.append(ttl);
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
      // payoff: on 'shareholders' the hole fills with their money and climbs back through ZERO into green (frame 0 answered)
      const R = at.rise ?? T + 1.2, G1 = at.green ?? R + 1.7;
      const fill = eIO(P(t, R + 0.15, G1)), top = 0.1 * eOut(P(t, at.glow ?? G1 + 2, (at.glow ?? G1 + 2) + 0.8));
      const lv = lerp(-0.78, 0.42, fill) + top;
      gk.set(t, lv, Math.max(0, .8 * (1 - fill * 1.6)));
      const lit = eOut(P(lv, 0, 0.25));
      css(zup, { opacity: .55 + .45 * lit, textShadow: lit ? `0 0 ${14 + 6 * Math.sin(t * 4)}px rgba(var(--gainRGB),${.9 * lit})` : 'none' });
      css(zdn, { opacity: .85 - .5 * lit });
      const a = eOut(P(t, T, T + 0.3)), y = eOut(P(t, T + 0.22, T + 0.55));
      css(ttl, { opacity: a, filter: `blur(${(1 - a) * 12}px) drop-shadow(0 4px 18px rgba(0,0,0,.6))` });
      E.blurIn(a1, t, R, .34, 0); E.blurIn(a2, t, R + 0.35, .32, 0);
      const wide = P(t, T + 1.25, T + 1.6);           // the right-hand column only exists once the frame has opened
      css(pipe, { opacity: wide }); css(card, { opacity: wide });
      pipe.querySelector('.flow').setAttribute('opacity', String(wide * (.35 + .25 * Math.sin(t * 6))));
      coins.forEach((c, i) => {
        const s = T + 1.3 + i * 0.42, u = ((t - s) % 2.52 + 2.52) % 2.52 / 0.95, on = t >= s && u <= 1;
        css(c, { left: lerp(500, G.x1 + 10, eIO(Math.min(1, u))) + 'px', top: G.pipeY + 'px', opacity: on ? Math.min(1, u * 6, (1 - u) * 6) * wide : 0 });
      });
      E.blurIn(h1, t, at.share, .36, 0); E.blurIn(h2, t, at.share + 0.15, .32, 0); E.blurIn(h3, t, at.share + 0.3, .32, 0);
    },
  };
});
