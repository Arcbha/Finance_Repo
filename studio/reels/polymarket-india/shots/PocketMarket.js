// @shot {"props": ["tag", "question", "pay", "block"], "anchors": ["in", "strip", "logo", "thumb", "market", "pay"]}
// PocketMarket — hook: a phone held up in the stands at night, Polymarket's cricket market open on it (no numbers: a
// probability bar that breathes, Yes / No). From frame 0 a red tape strip (`block`, e.g. "Banned in India") slams across
// the market (`strip`, ≤ 0.2 s) — the subject and the ban read by 0.5 s. A thumb tap on Yes (`market`), then the bet slip
// rises and turns green (`pay`, e.g. "Bet placed ✓"): the ban and the bet in one frame. The stadium glows out of focus.
'use strict';
E.shot('PocketMarket', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const PX = 200, PY = 250, PW = 560, PH = 1040;            // phone (world coords)
  let g, phone, bar, yes, ripple, payRow, strip, logo, thumb;
  return {
    win: [T - 1, N + 0.45],
    keys: [[T, 478, 820, 1.0], [N, 500, 700, 1.07]],         // the frame-0 push, held to the cut
    fast: [],
    events: [T, at.strip, at.logo, at.thumb, at.market, at.pay],
    capModes: [[T - 1, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      phone = E.el(`<div class="abs" style="left:${PX}px;top:${PY}px;width:${PW}px;height:${PH}px;border-radius:78px;background:linear-gradient(160deg,#2a2233,#0b0810 40%,#140e1c);box-shadow:inset 0 0 0 3px rgba(255,190,110,.35),0 50px 120px rgba(0,0,0,.75),0 0 140px rgba(150,170,255,.18);transform:rotate(-5deg) scale(.86);transform-origin:50% 12%">
        <div class="scr abs" style="left:18px;top:18px;right:18px;bottom:18px;border-radius:62px;overflow:hidden;background:radial-gradient(120% 70% at 50% 0%,#1d1630,#0c0916 70%)">
          <div class="abs" style="left:0;right:0;top:22px;text-align:center"><div style="display:inline-block;width:150px;height:34px;border-radius:20px;background:#000"></div></div>
          <img class="logo abs" src="${E.asset('assets/logo-polymarket.png')}" style="left:44px;top:100px;width:220px;filter:brightness(0) invert(1);opacity:.92">
          <div class="abs" style="left:44px;top:200px;padding:8px 18px;border-radius:999px;background:rgba(255,179,71,.16);color:${PAL.sodium};font-size:24px;font-weight:650;letter-spacing:.12em">${E.esc(p.tag)}</div>
          <div class="abs" style="left:44px;right:44px;top:270px;font-size:64px;font-weight:620;line-height:1.05;letter-spacing:-.03em;color:#fff">${E.esc(p.question)}</div>
          <div class="abs" style="left:44px;right:44px;top:520px;height:22px;border-radius:12px;background:rgba(170,150,255,.22);overflow:hidden"><div class="bar abs" style="left:0;top:0;bottom:0;border-radius:12px;background:linear-gradient(90deg,#ffb347,#ffd79a)"></div></div>
          <div class="yes abs" style="left:44px;top:590px;width:224px;height:112px;border-radius:30px;background:${PAL.sodium};color:#2a1203;font-size:46px;font-weight:650;display:flex;align-items:center;justify-content:center;overflow:hidden">Yes<div class="rip abs" style="left:50%;top:50%;width:40px;height:40px;margin:-20px;border-radius:50%;background:rgba(255,255,255,.7);opacity:0"></div></div>
          <div class="abs" style="left:288px;top:590px;width:224px;height:112px;border-radius:30px;background:rgba(170,150,255,.2);color:#e8e2ff;font-size:46px;font-weight:650;display:flex;align-items:center;justify-content:center">No</div>
          <div class="pay abs" style="left:44px;right:44px;top:750px;height:112px;border-radius:28px;background:#1fbf6a;box-shadow:0 0 60px rgba(31,191,106,.55);display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:650;color:#03210f;opacity:0">${E.esc(p.pay)}</div>
          <div class="strip abs" style="left:-40px;right:-40px;top:424px;height:78px;transform:rotate(-6deg);background:#e0352b;box-shadow:0 14px 34px rgba(0,0,0,.55),inset 0 0 0 3px rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:650;letter-spacing:.14em;text-transform:uppercase;color:#fff">${E.esc(p.block)}</div>
        </div>
        <div class="thumb abs" style="left:96px;top:628px;width:150px;height:380px;border-radius:75px 75px 56px 56px;background:linear-gradient(100deg,#3a2418,#1c110c 55%,#0d0806);box-shadow:inset 6px 8px 0 rgba(255,179,71,.28),inset -10px 0 24px rgba(0,0,0,.6),0 30px 60px rgba(0,0,0,.6);opacity:0"><div class="abs" style="left:26px;top:20px;width:98px;height:70px;border-radius:40px 40px 20px 20px;background:linear-gradient(#5a3a2a,#3a2418);opacity:.75"></div></div></div>`);
      bar = phone.querySelector('.bar'); yes = phone.querySelector('.yes'); ripple = phone.querySelector('.rip');
      payRow = phone.querySelector('.pay'); strip = phone.querySelector('.strip'); logo = phone.querySelector('.logo'); thumb = phone.querySelector('.thumb');
      cam.append(c, phone);
    },
    render(t) {
      // the stands behind: big out-of-focus floodlight bokeh + phone dots, warm upper-left, violet below
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      const sky = g.createLinearGradient(0, -160, 0, 2080); sky.addColorStop(0, '#100d2e'); sky.addColorStop(0.5, '#241a5e'); sky.addColorStop(1, '#3c2486');
      g.fillStyle = sky; g.fillRect(-120, -160, 1320, 2240);
      g.globalCompositeOperation = 'lighter';
      W.bloom(g, 80, 160, 520, PAL.sodium, 0.34); W.bloom(g, 1000, 120, 520, PAL.rim, 0.42); W.bloom(g, 540, 1500, 700, PAL.cool, 0.22);
      for (let i = 0; i < 46; i++) {
        const x = H(i * 3) * 1200 - 60 - t * (14 + H(i) * 20), y = 980 + H(i * 5) * 900 + Math.sin(t * 0.9 + i) * 14, r = 26 + H(i * 7) * 60, dr = Math.sin(t * 1.1 + i) * 18;
        W.bloom(g, x + dr, y, r, H(i * 11) > 0.3 ? PAL.phone : PAL.sodium, 0.18 + 0.16 * Math.sin(t * 2.4 + i) ** 2);
      }
      for (let i = 0; i < 14; i++) W.bloom(g, H(i * 13) * 1080 + Math.sin(t * 0.8 + i) * 20, 60 + H(i * 17) * 360, 40 + H(i) * 50, i % 3 ? PAL.phone : PAL.hot, 0.22 + 0.1 * Math.sin(t * 3 + i) ** 2);
      W.motes(g, 80, 160, 300, 1100, 1900, t, 60, 5, 0.5);
      g.globalCompositeOperation = 'source-over';
      W.xfade(ctx.layer, t, T, N, true);
      const ent = E.eOut(E.P(t, T - 0.2, T + 0.3));
      E.css(phone, { opacity: Math.max(0.0001, ent) });
      E.css(bar, { width: `${58 + 6 * Math.sin(t * 1.7) + 4 * Math.sin(t * 3.1)}%` });
      const tap = E.P(t, at.market, at.market + 0.45);
      E.css(yes, { transform: `scale(${1 - 0.06 * Math.sin(Math.PI * E.P(t, at.market, at.market + 0.2))})` });
      E.css(ripple, { opacity: tap > 0 && tap < 1 ? 0.7 * (1 - tap) : 0, transform: `scale(${1 + tap * 7})` });
      const pk = E.eOut(E.P(t, at.pay - 0.05, at.pay + 0.3));
      E.css(payRow, { opacity: pk, filter: `blur(${(1 - pk) * 10}px)`, transform: `translateY(${(1 - pk) * 40}px) scale(${1 + 0.05 * Math.sin(Math.PI * E.P(t, at.pay + 0.1, at.pay + 0.4))})` });
      const lg = Math.sin(Math.PI * E.P(t, at.logo - 0.05, at.logo + 0.6));    // the name lands: the mark flares
      E.css(logo, { filter: `brightness(0) invert(1) drop-shadow(0 0 ${4 + 22 * lg}px rgba(255,179,71,${0.2 + 0.7 * lg}))` });
      const th = E.eOut(E.P(t, at.thumb, at.market - 0.05)), away = E.eIO(E.P(t, at.market + 0.22, at.market + 0.6));
      const press = Math.sin(Math.PI * E.P(t, at.market - 0.05, at.market + 0.18));
      E.css(thumb, { opacity: Math.min(1, th * 1.6) * (1 - away), transform: `translate(${(1 - th) * 170 + away * 220}px,${(1 - th) * 430 + away * 520}px) rotate(${(1 - th) * 14 - 8}deg) scale(${1 - 0.04 * press})` });
      const sk = E.P(t, at.strip - 0.05, at.strip + 0.2);       // the ban tape slams on (scale down + flash), then breathes
      E.css(strip, { opacity: Math.min(1, sk * 2.5), transform: `rotate(-6deg) scale(${1.35 - 0.35 * E.eOut(sk)})`, filter: `brightness(${1 + 0.6 * (1 - sk) + 0.08 * Math.sin(t * 3)})` });
    },
  };
});
