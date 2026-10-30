// @shot {"props": ["series", "shape", "mode"], "anchors": ["in", "land"]}
// Signature set piece: the ₹ coin leaps between the red Nifty 50 line (India, a black keynote stage) and the lit Nasdaq
// sign (the US). mode "out" = frame 0: the coin is already mid-leap off the breaking line, NIFTY −11.8% under it.
// mode "back" = the return: the bitten coin leaps from the sign home onto the line; a home pin drops where it lands.
// props: series (prices:NIFTY50, for the hero %), shape (the plotted month-end closes — geometry only, never shown),
//        mode, ground, spill · anchors: in, land (coin lands), beats? (extra content events)
'use strict';
E.shot('CoinLeap', ctx => {
  const { props: p, at, cam, layer } = ctx, K = E.K, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const back = p.mode === 'back', L = at.land;
  const X0 = 110, X1 = 700, Y0 = 640, Y1 = 900;
  const v = p.shape, mx = Math.max(...v), mn = Math.min(...v);
  const pts = v.map((c, i) => [X0 + (X1 - X0) * i / (v.length - 1), Y0 + (mx - c) / (mx - mn) * (Y1 - Y0)]);
  const [ex, ey] = pts[pts.length - 1];
  const SIGN = [500, 300, 350, 150], SC = [SIGN[0] + 292, SIGN[1] + 76];   // the sign box and the coin's seat on it
  const D = 140;
  const A = back ? [SC[0], SC[1]] : [ex, ey - 40], B = back ? [ex, ey - D * .36] : SC;
  const arc = u => [E.lerp(A[0], B[0], u) + (back ? -60 : 70) * Math.sin(Math.PI * u), E.lerp(A[1], B[1], u) - 130 * Math.sin(Math.PI * u)];
  let sign, glow, line, shard, red, hero, tag, coin, trail, pin;
  return {
    win: [T, N + 0.4],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, back ? 1.03 : 1.05]],
    fast: back ? [[T, T + 0.3]] : [],
    events: [T, L, ...E.arr(at.beats)],
    capModes: K.dark(T, N + 0.3),
    build() {
      const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join(' ');
      red = E.el(`<div class="abs" style="left:${ex - 420}px;top:${ey - 300}px;width:840px;height:600px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,59,48,.30),rgba(255,59,48,0))"></div>`);
      line = E.el(`<svg data-asset="nifty-line" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1300" viewBox="0 0 1080 1300">
        <path d="${d}" fill="none" stroke="rgba(255,59,48,.35)" stroke-width="22" stroke-linejoin="round" stroke-linecap="round" style="filter:blur(10px)"/>
        <path class="ln" d="${d}" fill="none" stroke="#ff4a3d" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>
        <circle cx="${ex}" cy="${ey}" r="11" fill="#ff4a3d"/><circle cx="${ex}" cy="${ey}" r="26" fill="none" stroke="rgba(255,74,61,.5)" stroke-width="3"/></svg>`);
      shard = E.el(`<svg class="abs" style="left:${ex - 10}px;top:${ey - 10}px;overflow:visible" width="140" height="160"><path d="M10 10 L34 30 L26 44 L58 70 L50 86 L88 128" fill="none" stroke="#ff4a3d" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="20 10"/></svg>`);
      sign = E.el(`<div data-asset="nasdaq-sign" class="abs" style="left:${SIGN[0]}px;top:${SIGN[1]}px;width:${SIGN[2]}px;height:${SIGN[3]}px;border-radius:20px;background:linear-gradient(180deg,#ffffff,#e4eeff);overflow:hidden">
        <img src="${E.asset('assets/logo-nasdaq-inc.png')}" style="position:absolute;left:22px;top:35px;width:210px;height:80px;object-fit:contain;object-position:0 50%"></div>`);
      glow = E.el(`<div class="abs" style="left:${SIGN[0] - 160}px;top:${SIGN[1] - 140}px;width:${SIGN[2] + 320}px;height:${SIGN[3] + 280}px;border-radius:50%;background:radial-gradient(closest-side,rgba(60,140,255,.75),rgba(60,140,255,.18) 55%,rgba(60,140,255,0))"></div>`);
      // back: the tag sits above the line's start, leaving the space under the stage to the statement (slot-cut)
      tag = E.el(`<div class="abs" style="left:${X0}px;top:${back ? Y0 - 66 : 1004}px;font-size:${K.TAG}px;font-weight:600;letter-spacing:.14em;color:#ff8e88">NIFTY 50</div>`);
      if (!back) hero = E.el(`<div class="abs" style="left:${X0 - 8}px;top:1030px;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:#ff5a4e;white-space:nowrap">${E.fig(p.series)}</div>`);
      trail = [0, 1, 2, 3, 4, 5].map(() => E.el(`<div class="abs" style="left:0;top:0;width:14px;height:14px;border-radius:7px;background:#f4cd55"></div>`));
      if (back) pin = E.el(`<svg data-asset="home-pin" class="abs" style="left:${ex + 66}px;top:${ey - 110}px;overflow:visible" width="68" height="90" viewBox="0 0 68 90">
        <path d="M34 88 C 30 70 4 52 4 32 A30 30 0 1 1 64 32 C 64 52 38 70 34 88Z" fill="#ffffff"/><circle cx="34" cy="32" r="11" fill="#ff4a3d"/></svg>`);
      coin = K.coin(ctx.uid, D);
      cam.append(red, glow, sign, line, shard, tag, ...(hero ? [hero] : []), ...trail, ...(pin ? [pin] : []), coin.el);
    },
    render(t) {
      K.fade(layer, t, T, N, back);
      // coin: frame 0 is already mid-leap (u = .4); lands on its word with a soft settle
      const u0 = back ? 0 : .3, u = E.lerp(u0, 1, back ? E.eIO(E.P(t, T + 0.15, L)) : E.eOut(E.P(t, T, L))), [x, y] = arc(u);
      const settle = E.P(t, L, L + 0.35), bob = settle > 0 ? -10 * Math.sin(Math.PI * settle) * (1 - settle) : 0;
      const sc = back ? .8 : E.lerp(1, .8, E.P(t, T, L));
      coin.set({ x, y: y + bob, rot: (back ? -1 : 1) * 360 * (u - u0) / (1 - u0), scale: sc, bites: back ? [1, 1, 1] : [0, 0, 0], shadowA: .6 });
      trail.forEach((d, i) => {
        const uu = Math.max(u0 * .5, u - .07 * (i + 1)), [tx, ty] = arc(uu), live = u < 1 ? 1 : 1 - E.P(t, L, L + .4);
        E.css(d, { transform: `translate(${tx - 7}px,${ty - 7}px) scale(${1 - i * .13})`, opacity: (.55 - i * .08) * live });
      });
      // the sign lights up as the coin arrives (out) / dims as it leaves (back)
      const lit = back ? 1 - .6 * E.P(t, T + .2, L) : .65 + .35 * E.eOut(E.P(t, L - .1, L + .3));
      E.css(glow, { opacity: lit * (.85 + .15 * Math.sin(t * 3)) });
      E.css(sign, { boxShadow: `0 0 ${40 * lit}px rgba(80,150,255,${.8 * lit}),0 30px 60px rgba(0,0,0,.6)`, filter: `brightness(${.55 + .45 * lit})` });
      // the line's end cracks off: the shard drops away, endlessly slow
      const fall = back ? 1 : E.P(t, T - 1, N);
      E.css(shard, { transform: `translate(${10 * fall}px,${40 * fall}px) rotate(${8 * fall}deg)`, opacity: back ? .25 : .9 - .5 * fall });
      E.css(red, { opacity: .8 + .2 * Math.sin(t * 2.2) });
      if (hero) E.css(hero, { opacity: 1, transform: `translateY(${4 * Math.sin(t * 1.3)}px)` });
      if (pin) { const k = E.eBack(E.P(t, L - .25, L + .15)); E.css(pin, { opacity: E.P(t, L - .3, L - .1), transform: `translateY(${(1 - k) * -60}px)` }) }
    },
  };
});
