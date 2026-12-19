// @shot {"props": ["left", "right"], "anchors": ["in", "leftOn", "leftTag", "rightOn", "rightShut"], "optionalAnchors": ["flow"]}
// RollerShutters — comparison as two gates in the stadium's outer wall at night, each under its own sodium lamp, each
// with its platform's sign. Left: hazard tape across the front from the outside (`left.tape`, lands on `leftOn`) but the
// platform's own steel shutter stays UP — light spills out of the open gate; its tag drops on `leftTag`. Right: the sign
// lights on `rightOn`, then the platform's own shutter rolls DOWN on `rightShut` and its stencil reads on the steel.
// flow (optional): from this word, silhouettes with lit phones walk across the concourse into the open gate.
// left/right: {logo, tape?, tag?, stencil?}
'use strict';
E.shot('RollerShutters', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const G = [{ x: 92, side: p.left }, { x: 496, side: p.right }], GW = 372, GY = 560, GH = 620;
  let g, g2, els = [];
  const slats = 'repeating-linear-gradient(180deg,#4a4352 0 22px,#2e2836 22px 25px,#5a5262 25px 27px)';
  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 470, 900, 1.0], [N, 486, 830, 1.05]],
    fast: [],
    events: [T, at.leftOn, at.leftTag, at.rightOn, at.rightShut, ...(at.flow ? [at.flow, at.flow + 0.9] : [])],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      cam.append(c);
      els = G.map(({ x, side }, i) => {
        const el = E.el(`<div class="abs" style="left:${x}px;top:${GY - 190}px;width:${GW}px;height:${GH + 190}px">
          <div class="sign abs" style="left:36px;right:36px;top:0;height:120px;border-radius:14px;background:#0d0a12;border:3px solid #2a2232;display:flex;align-items:center;justify-content:center">
            <img src="${E.asset(side.logo)}" style="max-width:230px;max-height:62px;filter:brightness(0) invert(1)"></div>
          <div class="abs" style="left:0;top:190px;width:${GW}px;height:${GH}px;border-radius:10px 10px 0 0;background:#08050c;box-shadow:inset 0 0 0 10px #231c2b,inset 0 0 0 12px rgba(255,200,140,.12);overflow:hidden">
            <div class="inner abs" style="left:10px;right:10px;top:10px;bottom:0;background:radial-gradient(90% 70% at 50% 100%,rgba(255,214,150,.9),rgba(255,160,70,.35) 45%,rgba(40,20,30,0) 80%)"></div>
            <div class="shut abs" style="left:10px;right:10px;top:10px;height:${GH - 10}px;background:${slats};transform-origin:50% 0;transform:scaleY(${i === 0 ? 0.06 : 0.06})">
              <div class="sten abs" style="left:0;right:0;top:44%;text-align:center;font-size:40px;font-weight:650;letter-spacing:.14em;color:rgba(255,179,71,.92);text-transform:uppercase;line-height:1.15;opacity:0">${E.esc(side.stencil || '')}</div>
              <div class="abs" style="left:0;right:0;bottom:0;height:22px;background:linear-gradient(#6a6072,#2b2433)"></div></div>
          </div>
          ${side.tape ? `<div class="tape abs" style="left:-24px;width:${GW + 48}px;top:${190 + GH * 0.46}px;height:64px;transform:rotate(-7deg) scaleX(0);transform-origin:0 50%;background:repeating-linear-gradient(135deg,#ffb347 0 34px,#1a1018 34px 68px);box-shadow:0 10px 24px rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center"><span style="padding:4px 16px;background:#1a1018;color:#ffe3b4;font-size:28px;font-weight:650;letter-spacing:.1em;text-transform:uppercase">${E.esc(side.tape)}</span></div>` : ''}
          ${side.tag ? `<div class="tag abs" style="left:${GW / 2 - 150}px;width:300px;top:${190 + GH * 0.68}px;padding:16px 18px;border-radius:12px;background:rgba(14,9,20,.86);border:2px solid rgba(255,179,71,.6);text-align:center;color:#fff3e0;font-size:30px;font-weight:620;line-height:1.15;opacity:0">${E.esc(side.tag)}</div>` : ''}
        </div>`);
        cam.append(el);
        return { el, sign: el.querySelector('.sign'), inner: el.querySelector('.inner'), shut: el.querySelector('.shut'), sten: el.querySelector('.sten'), tape: el.querySelector('.tape'), tag: el.querySelector('.tag') };
      });
      const c2 = W.canvas(); E.css(c2, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c2.width = 1320; c2.height = 2240; g2 = c2.getContext('2d');
      cam.append(c2);
    },
    render(t) {
      // the wall at night: brick courses in violet dark, two lamps on brackets, light pooling on the concourse
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      const wall = g.createLinearGradient(0, 0, 0, 1920); wall.addColorStop(0, '#13103a'); wall.addColorStop(0.62, '#241c54'); wall.addColorStop(0.63, '#161236'); wall.addColorStop(1, '#2e2066');
      g.fillStyle = wall; g.fillRect(-120, -160, 1320, 2240);
      g.strokeStyle = 'rgba(255,220,180,.04)'; g.lineWidth = 2;
      for (let y = 0; y < 1190; y += 46) { g.beginPath(); g.moveTo(-120, y); g.lineTo(1200, y); g.stroke(); for (let x = (y / 46) % 2 ? 0 : 60; x < 1200; x += 120) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 46); g.stroke() } }
      g.globalCompositeOperation = 'lighter';
      // Polymarket's open gate is the lit one (the twist: it still lets India in); Kalshi's stays dim, flickers on, then dies
      const kL = E.eOut(E.P(t, at.leftOn, at.leftOn + 0.4)), shutK = E.P(t, at.rightShut, at.rightShut + 0.4);
      const lampL = 1 + 0.7 * kL, lampR = (0.18 + 0.4 * E.eOut(E.P(t, at.rightOn - 0.1, at.rightOn + 0.2)) * (t < at.rightOn + 0.15 && t > at.rightOn - 0.1 ? 0.5 + 0.5 * Math.sin(t * 80) : 1)) * (1 - 0.85 * shutK);
      [[G[0].x + GW / 2, lampL], [G[1].x + GW / 2, lampR]].forEach(([x, l], i) => {
        W.bloom(g, x, 300, 340, PAL.sodium, 0.36 * l); W.bloom(g, x, 300, 70, PAL.hot, 0.8 * l);
        W.cone(g, x, 300, x - 300, x + 300, 1500, PAL.sodium, 0.14 * l); W.motes(g, x, 300, x - 300, x + 300, 1500, t, 50, 300 + i * 50, 0.55 * l);
        W.bloom(g, x, 1240, 300, PAL.sodium, 0.22 * l);
      });
      W.bloom(g, 540 + Math.sin(t * 0.6) * 300, 1500, 700, PAL.rim, 0.34); W.bloom(g, 540, -100, 800, PAL.cool, 0.2);
      // light spilling out of an open gate onto the concourse
      const spill = 1 - E.P(t, at.rightShut, at.rightShut + 0.3);
      W.bloom(g, G[0].x + GW / 2, 1200, 380, PAL.sodiumHi, 0.32 + 0.4 * kL);
      W.bloom(g, G[1].x + GW / 2, 1200, 330, PAL.sodiumHi, 0.14 * spill);
      g.globalCompositeOperation = 'source-over';
      g.fillStyle = 'rgba(4,2,8,.55)'; g.fillRect(-120, 1190, 1320, 900);
      const v = g.createRadialGradient(480, 820, 380, 520, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(4,2,16,.55)');
      g.fillStyle = v; g.fillRect(-120, -160, 1320, 2240);
      // the people still walking in: silhouettes with lit phones cross the concourse into the open gate
      g2.setTransform(1, 0, 0, 1, 120, 160); g2.clearRect(-120, -160, 1320, 2240);
      if (at.flow) for (let i = 0; i < 7; i++) {
        const u = E.P(t, at.flow + i * 0.32, at.flow + i * 0.32 + 1.7); if (u <= 0 || u >= 1) continue;
        const e = E.eIO(u), sx = 600 + H(i * 3.3) * 360, sy = 1640 + H(i * 5.1) * 120;
        const x = E.lerp(sx, G[0].x + GW / 2 + (H(i * 7.9) - 0.5) * 120, e), y = E.lerp(sy, 1176, e), s_ = E.lerp(1.15, 0.5, e), a = Math.min(1, u * 5) * (1 - E.P(u, 0.82, 1));
        const bob = Math.abs(Math.sin(u * 18 + i)) * 6 * s_;
        g2.globalAlpha = a; g2.fillStyle = '#05030a';
        g2.beginPath(); g2.ellipse(x, y - 190 * s_ - bob, 24 * s_, 28 * s_, 0, 0, 6.283); g2.fill();
        g2.beginPath(); g2.moveTo(x - 38 * s_, y - bob); g2.lineTo(x - 34 * s_, y - 150 * s_ - bob); g2.quadraticCurveTo(x, y - 175 * s_ - bob, x + 34 * s_, y - 150 * s_ - bob); g2.lineTo(x + 38 * s_, y - bob); g2.closePath(); g2.fill();
        g2.strokeStyle = W.rgba(PAL.sodiumHi, 0.55); g2.lineWidth = 2.5; g2.beginPath(); g2.ellipse(x, y - 190 * s_ - bob, 24 * s_, 28 * s_, 0, 3.4, 6.0); g2.stroke();
        g2.globalCompositeOperation = 'lighter'; W.bloom(g2, x + 30 * s_, y - 140 * s_ - bob, 40 * s_, PAL.phone, 0.8);
        g2.fillStyle = W.rgba(PAL.phone, 0.95); g2.fillRect(x + 24 * s_, y - 152 * s_ - bob, 12 * s_, 20 * s_); g2.globalCompositeOperation = 'source-over';
        g2.globalAlpha = 1;
      }
      W.xfade(ctx.layer, t, T, N);
      const [L, R] = els, ent = E.eOut(E.P(t, T - 0.05, T + 0.4));
      els.forEach(o => E.css(o.el, { opacity: ent, filter: `blur(${(1 - ent) * 12}px)` }));
      E.css(L.sign, { boxShadow: `0 0 40px rgba(255,179,71,${0.25 + 0.35 * E.eOut(E.P(t, at.leftOn, at.leftOn + 0.3))})` });
      if (L.tape) E.css(L.tape, { transform: `rotate(-7deg) scaleX(${E.eOut(E.P(t, at.leftOn, at.leftOn + 0.35))})` });
      if (L.tag) E.blurIn(L.tag, t, at.leftTag, 0.34, -26);
      E.css(R.sign, { opacity: 0.45 + 0.55 * lampR, boxShadow: `0 0 40px rgba(255,179,71,${0.3 * lampR})` });
      const d = E.P(t, at.rightShut, at.rightShut + 0.32), bounce = t > at.rightShut + 0.32 ? Math.sin(E.P(t, at.rightShut + 0.32, at.rightShut + 0.5) * Math.PI) * 0.025 : 0;
      E.css(R.shut, { transform: `scaleY(${0.06 + 0.94 * E.eExpIn(d) - bounce})` });
      // Kalshi's doorway stays dim until its sign lights (the eye belongs to Polymarket's open gate), then dies with the shutter
      const rOn = E.eOut(E.P(t, at.rightOn, at.rightOn + 0.2)) * (t < at.rightOn + 0.15 && t > at.rightOn - 0.1 ? 0.5 + 0.5 * Math.sin(t * 80) : 1);
      E.css(R.inner, { opacity: (0.2 + 0.8 * rOn) * (1 - 0.8 * d) });
      E.css(R.sten, { opacity: E.eOut(E.P(t, at.rightShut + 0.35, at.rightShut + 0.6)) });
    },
  };
});
