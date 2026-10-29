// @shot {"props": ["tunnel", "coin", "burn", "burn2"], "anchors": ["in", "ribs", "vpn", "note", "drop", "coin", "burn", "burn2"], "optionalAnchors": ["peg"]}
// ServiceTunnel — the money route, under the stand at night: a dark service tunnel receding into the ground. Its
// running lights wake rib by rib on `ribs`; the stencil over the arch (`tunnel`, "VPN") flickers on at `vpn`. A rupee
// note slides up to the mouth on `note`, goes in on `drop` and shrinks into the dark; on `coin` a blue coin (`coin`,
// "USDC") rolls out of the far end toward the camera. The burn lands under it in two parts (`burn`, `burn2`); on `peg`
// (optional) the coin's rim flares with a dollar mark. One slow push; no gate, no bank — just the way around.
'use strict';
E.shot('ServiceTunnel', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const TW = 400, TX = 478 - TW / 2, TY = 400, TH = 600;   // tunnel arch (world)
  const MX = 478, MY = TY + TH * 0.62;                      // vanishing point
  let g, note, sten, coin, cTxt, cUsd, b1, b2;
  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 840, 1.06]],
    fast: [],
    events: [T, at.ribs, at.vpn, at.note, at.drop, at.coin, at.burn, at.burn2, ...(at.peg ? [at.peg] : [])],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      sten = E.el(`<div class="abs" style="left:${TX}px;width:${TW}px;top:${TY - 100}px;height:84px;text-align:center;font-size:70px;font-weight:650;letter-spacing:.3em;text-indent:.3em;color:${PAL.cool};opacity:.12">${E.esc(p.tunnel)}</div>`);
      note = E.el(`<div class="abs" style="left:0;top:0;width:230px;height:118px;border-radius:12px;background:linear-gradient(135deg,#ffe3b4,#ffb347 60%,#d98a2e);box-shadow:0 18px 40px rgba(0,0,0,.6),inset 0 0 0 4px rgba(90,40,0,.35);display:flex;align-items:center;justify-content:center;font-size:72px;font-weight:650;color:#3a1a04;opacity:0">₹</div>`);
      coin = E.el(`<div class="abs" style="left:${MX - 130}px;top:${MY - 130}px;width:260px;height:260px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#7fb0ff,#2f6bd8 55%,#173d8a);box-shadow:0 0 0 12px rgba(255,255,255,.85),0 0 90px rgba(111,140,255,.75),0 30px 60px rgba(0,0,0,.6);opacity:0">
        <div class="ct abs" style="left:0;right:0;top:96px;text-align:center;font-size:58px;font-weight:650;letter-spacing:.02em;color:#fff">${E.esc(p.coin)}</div>
        <div class="cu abs" style="left:0;right:0;top:172px;text-align:center;font-size:34px;font-weight:650;color:#dfe9ff;opacity:0">$</div></div>`);
      b1 = E.el(`<div class="abs" style="left:128px;width:700px;top:1046px;text-align:center;font-size:58px;font-weight:650;letter-spacing:-.01em;color:#fff6e6;text-shadow:0 0 22px rgba(111,140,255,.7);opacity:0">${E.esc(p.burn)}</div>`);
      b2 = E.el(`<div class="abs" style="left:128px;width:700px;top:1122px;text-align:center;font-size:36px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:${PAL.sodium};text-shadow:0 0 18px rgba(255,179,71,.6);opacity:0">${E.esc(p.burn2)}</div>`);
      cam.append(c, sten, note, coin, b1, b2);
      cTxt = coin.querySelector('.ct'); cUsd = coin.querySelector('.cu');
    },
    render(t) {
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      const wall = g.createLinearGradient(0, -160, 0, 2080);
      wall.addColorStop(0, '#0c0a22'); wall.addColorStop(0.45, '#1d1546'); wall.addColorStop(0.55, '#2a1d5c'); wall.addColorStop(1, '#120c2a');
      g.fillStyle = wall; g.fillRect(-120, -160, 1320, 2240);
      for (let i = 0; i < 9; i++) { g.fillStyle = `rgba(255,255,255,${0.025 + 0.015 * (i % 2)})`; g.fillRect(-120, 220 + i * 92, 1320, 2) }   // concrete courses
      const fl = g.createLinearGradient(0, TY + TH, 0, 2080); fl.addColorStop(0, '#2b1f52'); fl.addColorStop(1, '#07051a');
      g.fillStyle = fl; g.fillRect(-120, TY + TH, 1320, 2080 - TY - TH);
      g.globalCompositeOperation = 'lighter';
      W.bloom(g, 120, 120, 620, PAL.sodium, 0.26 + 0.03 * Math.sin(t * 7.3));      // a sodium lamp at the stairwell, off to the left
      W.cone(g, 120, 140, -100, 420, 1500, PAL.sodium, 0.1);
      W.motes(g, 120, 140, -100, 420, 1500, t, 50, 31, 0.5);
      // the wet floor: joints running into the tunnel, the tunnel's cold light pooled on it
      for (let i = -7; i <= 7; i++) { g.strokeStyle = 'rgba(170,150,255,.07)'; g.lineWidth = 2; g.beginPath(); g.moveTo(MX + i * 34, TY + TH + 2); g.lineTo(MX + i * 280, 2080); g.stroke() }
      for (let i = 0; i < 6; i++) { const y = TY + TH + 2 + Math.pow(i / 6, 1.8) * 1080; g.fillStyle = 'rgba(170,150,255,.05)'; g.fillRect(-120, y, 1320, 2) }
      const vOn = E.P(t, at.vpn - 0.05, at.vpn + 0.35), cOn = E.P(t, at.coin - 0.1, at.coin + 0.6);
      W.bloom(g, MX, TY + TH + 60, 360, PAL.cool, 0.16 + 0.22 * vOn + 0.2 * cOn);
      // the tunnel: black mouth, ribs receding to the vanishing point, running lights that wake rib by rib
      g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#05030c'; g.beginPath(); g.moveTo(TX, TY + TH); g.lineTo(TX, TY + TW / 2); g.arc(MX, TY + TW / 2, TW / 2, Math.PI, 0); g.lineTo(TX + TW, TY + TH); g.closePath(); g.fill();
      g.globalCompositeOperation = 'lighter';
      for (let i = 0; i < 10; i++) {
        const k = ((i / 10) + t * 0.2) % 1, s = 1 - k * 0.92;
        const wake = 0.22 + 0.78 * E.eOut(E.P(t, at.ribs + k * 0.6, at.ribs + k * 0.6 + 0.25));
        const rx = (TW / 2) * s, cy = MY + (TY + TW / 2 - MY) * s, by = MY + (TY + TH - MY) * s;
        g.strokeStyle = W.rgba(PAL.rim, 0.5 * s * (1 - k * 0.3) * wake); g.lineWidth = 3 * s + 1;
        g.beginPath(); g.moveTo(MX - rx, by); g.lineTo(MX - rx, cy); g.arc(MX, cy, rx, Math.PI, 0); g.lineTo(MX + rx, by); g.stroke();
        W.bloom(g, MX - rx * 0.8, by - 6 * s, 26 * s + 4, PAL.cool, 0.5 * s * wake);
        W.bloom(g, MX + rx * 0.8, by - 6 * s, 26 * s + 4, PAL.cool, 0.5 * s * wake);
      }
      W.bloom(g, MX, MY, 170 + 70 * vOn, PAL.cool, 0.2 + 0.35 * vOn);
      g.globalCompositeOperation = 'source-over';
      const v = g.createRadialGradient(MX, 820, 380, 540, 960, 1300); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(4,2,16,.6)');
      g.fillStyle = v; g.fillRect(-120, -160, 1320, 2240);
      W.xfade(ctx.layer, t, T, N);
      // the stencil flickers on
      const fk = t < at.vpn ? 0 : (E.P(t, at.vpn, at.vpn + 0.3) < 1 ? (H(Math.floor(t * 30)) > 0.4 ? 1 : 0.3) : 1);
      E.css(sten, { opacity: 0.12 + 0.88 * fk, textShadow: fk > 0.5 ? '0 0 26px rgba(111,140,255,.9),0 0 60px rgba(111,140,255,.5)' : 'none', color: fk > 0.5 ? '#dfe6ff' : PAL.cool });
      // the note: slides up to the mouth on `note`, goes in on `drop`, shrinks into the dark before the coin appears
      const inK = E.eOut(E.P(t, at.note - 0.1, at.note + 0.5)), sl = E.eIO(E.P(t, at.drop, at.coin - 0.05));
      const x0 = E.lerp(-300, TX - 150, inK), y0 = 1040;
      const x = E.lerp(x0, MX - 115, sl), y = E.lerp(y0, MY - 59, sl), sc = 1 - 0.85 * E.eExpIn(sl);
      E.css(note, { transform: `translate(${x}px,${y + Math.sin(t * 1.6) * 6}px) rotate(${-6 + 6 * sl + Math.sin(t * 2.1) * 1.5}deg) scale(${sc})`, opacity: Math.min(1, inK * 2) * (1 - E.P(sl, 0.85, 1)) });
      // the coin rolls out of the dark toward the camera
      const ck = E.eOut(E.P(t, at.coin - 0.1, at.coin + 0.5));
      E.css(coin, { opacity: ck, filter: `blur(${(1 - ck) * 10}px)`, transform: `translateY(${ck * 100}px) scale(${0.25 + 0.75 * ck}) rotate(${(1 - ck) * -120 + Math.sin(t * 1.4) * 3}deg)` });
      if (at.peg) {
        const pg = E.P(t, at.peg - 0.05, at.peg + 0.3), fl_ = Math.sin(Math.PI * E.P(t, at.peg, at.peg + 0.6));
        E.css(cUsd, { opacity: E.eOut(pg) }); E.css(cTxt, { transform: `translateY(${-14 * E.eOut(pg)}px)` });
        E.css(coin, { boxShadow: `0 0 0 ${12 + 6 * fl_}px rgba(255,255,255,.85),0 0 ${90 + 60 * fl_}px rgba(111,140,255,.75),0 30px 60px rgba(0,0,0,.6)` });
      }
      E.blurIn(b1, t, at.burn, 0.32, 0);
      E.blurIn(b2, t, at.burn2, 0.32, 0);
    },
  };
});
