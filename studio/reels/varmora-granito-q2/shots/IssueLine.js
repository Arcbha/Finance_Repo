// @shot {"props": ["price", "level", "label", "priceLabel", "priceSub"], "anchors": ["in", "line", "clear", "value", "valueEnd"]}
// IssueLine — the payoff of the hook's open loop: a tiler's laser level set at the IPO price. The stock's last close sits
// below it on a small glazed tile; on `line` the emitter fires and the beam draws across the column; on `clear` the
// gap between the close and the beam shades (a left→right wipe); the level's figure counts to the end of its word.
// props: price "prices:SYM" (uses .last), level "figures:KEY", label (level caption), priceLabel, priceSub
'use strict';
E.shot('IssueLine', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const LN = at.line ?? T + 0.3, CL = at.clear ?? LN + 0.5, V0 = at.value ?? CL + 0.4, VE = at.valueEnd ?? V0 + 0.3;
  const lv = p.level, last = p.price.last;
  const yOf = v => 1180 - (v - 120) * 24;                       // price → height (₹120 at y 1180)
  const YL = yOf(lv.value), YP = yOf(last), X0 = 150, X1 = 887, TW = 330, TH = 250;
  let beam, emit, cap, val, gap, tile;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 820, 1.0], [N + 0.4, 478, 820, 1.04]],
    fast: [],
    events: [T, LN, CL, V0, VE],
    build() {
      gap = E.el(`<div class="abs" style="left:${X0}px;top:${YL}px;width:${X1 - X0}px;height:${YP - YL - 6}px;transform-origin:0 50%;
        background:repeating-linear-gradient(135deg,rgba(var(--accentRGB),.16) 0 10px,rgba(var(--accentRGB),.05) 10px 22px)"></div>`);
      emit = E.el(`<div class="abs" style="left:70px;top:${YL - 30}px;width:70px;height:60px;border-radius:14px;background:var(--ink);box-shadow:0 10px 24px rgba(var(--shadowRGB),.22)">
        <div style="position:absolute;right:10px;top:22px;width:16px;height:16px;border-radius:50%;background:var(--accentHi, var(--accent))"></div></div>`);
      beam = E.el(`<div class="abs" style="left:${X0}px;top:${YL - 3}px;width:${X1 - X0}px;height:6px;border-radius:3px;transform-origin:0 50%;
        background:var(--accent);box-shadow:0 0 18px rgba(var(--accentRGB),.85),0 0 46px rgba(var(--accentRGB),.45)"></div>`);
      cap = E.el(`<div class="abs lbl" style="right:${1080 - X1}px;top:${YL - 210}px;text-align:right">${E.esc(p.label)}</div>`);
      val = E.el(`<div class="abs d" style="right:${1080 - X1}px;top:${YL - 168}px;font-size:132px;font-weight:450;letter-spacing:-.045em;line-height:1;white-space:nowrap;color:var(--ink)"></div>`);
      tile = E.el(`<div class="abs" style="left:${X0}px;top:${YP}px;width:${TW}px;height:${TH}px;border-radius:14px;
        background:linear-gradient(150deg,var(--surf0),var(--surf1));box-shadow:0 1px 2px rgba(var(--shadowRGB),.08),0 10px 22px rgba(var(--shadowRGB),.10),0 34px 70px rgba(var(--shadowRGB),.12)">
        <div class="lbl" style="position:absolute;left:30px;top:32px">${E.esc(p.priceLabel)}</div>
        <div style="position:absolute;left:28px;top:96px;font-size:64px;font-weight:550;letter-spacing:-.035em;white-space:nowrap;color:var(--ink)">${E.esc(E.money(last, 'INR'))}</div>
        <div style="position:absolute;left:30px;bottom:30px;font-size:26px;font-weight:500;color:var(--sub);white-space:nowrap">${E.esc(p.priceSub)}</div></div>`);
      cam.append(gap, tile, emit, beam, cap, val);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.4)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${((1 - inn) * 16 + out * 16).toFixed(1)}px)` });
      E.blurIn(tile, t, T + 0.05, .34, 0); E.blurIn(emit, t, T + 0.15, .3, 0);
      const b = E.eIO(E.P(t, LN, LN + 0.55));
      E.css(beam, { transform: `scaleX(${b.toFixed(3)})`, opacity: b > 0 ? 1 : 0 });
      const gw = E.eIO(E.P(t, CL, CL + 0.6));
      E.css(gap, { transform: `scaleX(${gw.toFixed(3)})`, opacity: gw > 0 ? 1 : 0 });
      E.blurIn(cap, t, LN + 0.2, .32, 0);
      val.textContent = E.figText(lv, E.eOut(E.P(t, V0, VE)));
      E.css(val, { opacity: E.eOut(E.P(t, V0 - 0.2, V0 + 0.1)) });
    },
  };
});
