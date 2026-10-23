// @shot {"props": ["tag", "question", "pay", "block"], "anchors": ["in", "market", "pay", "shut", "block"]}
// PocketMarket — hook: a phone held up in the stands at night, a cricket market open on it (no numbers: a probability
// bar that breathes, Yes / No). A thumb tap on Yes (`market`), the pay row slides up (`pay`), then a steel roller shutter
// drops over the screen (`shut` → lands on `block`) with a lock and the block line. The stadium glows out of focus behind.
'use strict';
E.shot('PocketMarket', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const PX = 200, PY = 250, PW = 560, PH = 1040;            // phone (world coords)
  let g, phone, bar, yes, ripple, payRow, shutter, lock, slats;
  return {
    win: [T - 1, N + 0.45],
    keys: [[T, 478, 820, 1.0], [N, 500, 700, 1.07]],         // the frame-0 push, held to the cut
    fast: [],
    events: [T, at.market, at.pay, at.shut, at.block],
    capModes: [[T - 1, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      phone = E.el(`<div class="abs" style="left:${PX}px;top:${PY}px;width:${PW}px;height:${PH}px;border-radius:78px;background:linear-gradient(160deg,#2a2233,#0b0810 40%,#140e1c);box-shadow:inset 0 0 0 3px rgba(255,190,110,.35),0 50px 120px rgba(0,0,0,.75),0 0 140px rgba(150,170,255,.18);transform:rotate(-5deg) scale(.86);transform-origin:50% 12%">
        <div class="scr abs" style="left:18px;top:18px;right:18px;bottom:18px;border-radius:62px;overflow:hidden;background:radial-gradient(120% 70% at 50% 0%,#1d1630,#0c0916 70%)">
          <div class="abs" style="left:0;right:0;top:22px;text-align:center"><div style="display:inline-block;width:150px;height:34px;border-radius:20px;background:#000"></div></div>
          <img class="abs" src="${E.asset('assets/logo-polymarket.png')}" style="left:44px;top:100px;width:220px;filter:brightness(0) invert(1);opacity:.92">
          <div class="abs" style="left:44px;top:200px;padding:8px 18px;border-radius:999px;background:rgba(255,179,71,.16);color:${PAL.sodium};font-size:24px;font-weight:650;letter-spacing:.12em">${E.esc(p.tag)}</div>
          <div class="abs" style="left:44px;right:44px;top:270px;font-size:64px;font-weight:620;line-height:1.05;letter-spacing:-.03em;color:#fff">${E.esc(p.question)}</div>
          <div class="abs" style="left:44px;right:44px;top:520px;height:22px;border-radius:12px;background:rgba(170,150,255,.22);overflow:hidden"><div class="bar abs" style="left:0;top:0;bottom:0;border-radius:12px;background:linear-gradient(90deg,#ffb347,#ffd79a)"></div></div>
          <div class="yes abs" style="left:44px;top:590px;width:224px;height:112px;border-radius:30px;background:${PAL.sodium};color:#2a1203;font-size:46px;font-weight:650;display:flex;align-items:center;justify-content:center;overflow:hidden">Yes<div class="rip abs" style="left:50%;top:50%;width:40px;height:40px;margin:-20px;border-radius:50%;background:rgba(255,255,255,.7);opacity:0"></div></div>
          <div class="abs" style="left:288px;top:590px;width:224px;height:112px;border-radius:30px;background:rgba(170,150,255,.2);color:#e8e2ff;font-size:46px;font-weight:650;display:flex;align-items:center;justify-content:center">No</div>
          <div class="pay abs" style="left:44px;right:44px;top:760px;height:96px;border-radius:26px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);display:flex;align-items:center;padding:0 28px;font-size:34px;font-weight:600;color:#dfe6ff;opacity:0"><span style="display:inline-block;width:44px;height:44px;border-radius:50%;background:#2f6bd8;margin-right:18px;box-shadow:inset 0 0 0 5px rgba(255,255,255,.85)"></span>${E.esc(p.pay)}</div>
          <div class="shut abs" style="left:0;right:0;top:0;height:100%;transform:translateY(-102%);background:repeating-linear-gradient(180deg,#3a3242 0 30px,#241e2c 30px 34px,#4a4152 34px 36px);box-shadow:0 12px 30px rgba(0,0,0,.7)">
            <div class="abs" style="left:0;right:0;bottom:0;height:26px;background:linear-gradient(#5c5266,#2b2433)"></div>
            <div class="lock abs" style="left:0;right:0;top:330px;text-align:center;opacity:0">
              <div style="margin:0 auto;width:92px;height:64px;border:12px solid ${PAL.sodium};border-bottom:none;border-radius:50px 50px 0 0"></div>
              <div style="margin:-2px auto 0;width:150px;height:116px;border-radius:20px;background:${PAL.sodium};box-shadow:0 0 50px rgba(255,179,71,.6)"></div>
              <div style="margin-top:44px;font-size:60px;font-weight:650;letter-spacing:-.02em;color:#fff6e6;text-shadow:0 0 24px rgba(255,179,71,.6)">${E.esc(p.block)}</div>
            </div></div>
        </div></div>`);
      bar = phone.querySelector('.bar'); yes = phone.querySelector('.yes'); ripple = phone.querySelector('.rip');
      payRow = phone.querySelector('.pay'); shutter = phone.querySelector('.shut'); lock = phone.querySelector('.lock');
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
      E.blurIn(payRow, t, at.pay, 0.32, 30);
      const drop = E.P(t, at.shut, at.block);
      const y = drop < 1 ? -102 + 102 * E.eExpIn(drop) : 0;
      const bounce = t > at.block ? Math.sin(E.P(t, at.block, at.block + 0.22) * Math.PI) * -2.2 : 0;
      E.css(shutter, { transform: `translateY(${y + bounce}%)` });
      const lk = E.eOut(E.P(t, at.block + 0.05, at.block + 0.4));
      E.css(lock, { opacity: lk, filter: `blur(${(1 - lk) * 10}px)` });
    },
  };
});
