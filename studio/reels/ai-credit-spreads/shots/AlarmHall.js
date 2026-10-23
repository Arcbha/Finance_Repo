// @shot {"props": ["mode"], "optional": ["left", "leftSub", "right", "rightValue"], "anchors": ["in"], "optionalAnchors": ["beacon", "quake", "signL", "pick", "side", "signR", "calm", "you"]}
// AlarmHall — the signature set piece. Full frame, no card: the cold aisle of an AI datacentre, racks on both walls,
// haze, a polished floor full of LED streaks, one red beacon at the far end.
//   mode "alarm" (first look, on the twist): the camera dollies down the aisle through the haze, every LED green (the
//   rally). The beacon lamp lights on "bond"; on "ran" the tubes cut, the beacon spins and the LEDs flip red in a
//   cascade that runs from the far end toward the camera while the dolly surges forward.
//   mode "split" (the payoff): the camera travels backward up the aisle (a reveal): left wall red under the beacon,
//   right wall still green. Hanging aisle signs light on their words (the bond market's side, your IT stocks' side,
//   the figure from prices.json); on "side" a line of white light runs down the floor from the far end to the
//   viewer's feet; on "you" both colours fall on the viewer's side of the floor.
'use strict';
E.shot('AlarmHall', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const split = p.mode === 'split', Q = at.quake != null ? at.quake : T + 1.6;
  const loss = E.rgb('lossRGB'), gain = E.rgb('gainRGB');
  const camZ = t => split ? 2.0 - 1.2 * E.eIO(E.P(t, T - 0.1, N + 0.3)) : 0.42 * (t - T) + 1.2 * E.eOut(E.P(t, Q, Q + 1.5));
  let cv, g;
  const signs = [];
  const sign = (X, Y, Zw, rgb, label, value, t0) => {
    const el = E.el(`<div class="abs" style="left:0;top:0;width:340px;transform-origin:0 0">
      <div style="position:absolute;left:70px;top:-460px;width:2px;height:460px;background:rgba(${rgb},.35)"></div>
      <div style="position:absolute;right:70px;top:-460px;width:2px;height:460px;background:rgba(${rgb},.35)"></div>
      <div class="pl" style="position:relative;padding:20px 26px 22px;border-radius:14px;background:linear-gradient(180deg,rgba(0,0,0,.66),rgba(0,0,0,.86));border:2px solid rgba(${rgb},.8)">
        <div style="font-size:32px;font-weight:600;letter-spacing:.14em;color:rgb(${rgb});white-space:nowrap">${E.esc(label)}</div>
        <div class="v" style="margin-top:4px;font-size:64px;font-weight:650;letter-spacing:-.04em;line-height:1;color:var(--ink);white-space:nowrap;text-shadow:0 0 26px rgba(${rgb},.75)">${E.esc(value)}</div></div></div>`);
    signs.push({ el, pl: el.querySelector('.pl'), X, Y, Zw, rgb, t0 });
    return el;
  };
  return {
    win: [T, N + 0.45],
    keys: split ? [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.0]] : [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.025]],
    fast: [],
    events: [T, at.beacon, Q, split ? null : Q + 0.6, at.signL, at.pick, at.side, at.signR, at.calm, at.you].filter(x => x != null && x >= T),
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>`);
      cam.append(cv); g = cv.getContext('2d');
      if (split) {
        cam.append(sign(-0.52, 0.72, 4.2, loss.join(','), p.left || 'BONDS', p.leftSub || 'RISK-OFF', at.signL ?? T + 1));
        const rv = p.rightValue ? E.figAny(p.rightValue, 1) : '';
        cam.append(sign(0.36, 0.72, 4.2, gain.join(','), p.right || 'NIFTY IT', rv, at.signR ?? T + 3));
      }
    },
    render(t) {
      const ex = E.P(t, N, N + 0.4); E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      const z = camZ(t);
      let s;
      if (!split) {
        const bk = at.beacon != null ? E.P(t, at.beacon, at.beacon + 0.3) : 0;
        const flick = t > Q - 0.14 && t < Q - 0.09 ? 0.25 : 1;
        s = { cam: z, alarm: E.eOut(E.P(t, Q - 0.04, Q + 0.3)), front: t < Q ? 1e9 : E.lerp(24, -1, Math.pow(E.P(t, Q, Q + 0.75), 0.85)),
          lights: t < Q ? flick : 0.08 * (1 - E.P(t, Q, Q + 0.2)) + 0.06, beacon: 0.12 + 0.5 * bk + 0.38 * E.P(t, Q, Q + 0.2),
          spin: t >= Q ? (t - Q) * 7 + 1.25 : null, haze: 1 + 0.25 * E.P(t, Q, Q + 0.5) };
      } else {
        const pk = at.pick != null ? E.eOut(E.P(t, at.pick, at.pick + 0.5)) : 0;
        s = { cam: z, alarm: 1, split: 1, lights: 0.4, beacon: 0.85 + 0.15 * pk, spin: (t - T) * 6 + 2.2,
          line: at.side != null ? E.eOut(E.P(t, at.side - 0.05, at.side + 0.85)) : 0, you: at.you != null ? E.eOut(E.P(t, at.you - 0.1, at.you + 0.45)) : 0, haze: 1.05 };
      }
      E.hall.draw(g, t, s);
      for (const sg of signs) {
        const Z = Math.max(0.6, sg.Zw - z), [x, y] = E.hall.proj(sg.X, sg.Y, Z), sc = 2.2 / Z;
        const k = E.eOut(E.P(t, sg.t0 - 0.04, sg.t0 + 0.35));
        E.css(sg.el, { opacity: k, filter: `blur(${(1 - k) * 10}px)`, transform: `translate(${(x - 170 * sc).toFixed(1)}px,${y.toFixed(1)}px) scale(${sc.toFixed(4)})` });
        sg.pl.style.boxShadow = `0 0 ${30 + 40 * k}px rgba(${sg.rgb},${(.5 * k).toFixed(3)}),inset 0 0 34px rgba(${sg.rgb},${(.22 * k).toFixed(3)}),0 40px 70px rgba(0,0,0,.6)`;
      }
    },
  };
});
