// @shot {"props": ["gate", "barred", "tunnel", "coin"], "anchors": ["in", "lock", "stamp", "slip", "vpn", "coin"]}
// ServiceTunnel — the money route, under the stand at night. Left: the bank gate (a sign plate, e.g. "Banks · UPI"):
// a rupee note slides up to it; on `lock` a steel grille drops and the gate lamp turns red, `stamp` slaps the `barred`
// word across it and the note is knocked back. Right: a dark service tunnel receding into the ground, running lights
// along its ribs. On `slip` the note turns and slides into the tunnel mouth, shrinking into the dark; on `vpn` the
// stencil over the arch flickers on (`tunnel`); on `coin` a blue coin (`coin`, e.g. "USDC") rolls out of the dark
// toward the camera. One push left → right; the A-roll keeps running under B-roll cutaways.
'use strict';
E.shot('ServiceTunnel', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const GX = 165, GW = 300, GY = 470, GH = 640;            // bank gate (world)
  const TX = 500, TW = 330, TY = 520, TH = 590;            // tunnel arch (world)
  const MX = TX + TW / 2, MY = TY + TH * 0.62;              // tunnel vanishing point
  let g, gate, grille, lamp, stamp, note, sten, coin;
  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 440, 860, 1.0], [at.coin + 0.5, 520, 860, 1.06]],
    fast: [],
    events: [T, at.lock, at.stamp, at.slip, at.vpn, at.coin],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      gate = E.el(`<div class="abs" style="left:${GX}px;top:${GY}px;width:${GW}px;height:${GH}px">
        <div class="abs" style="left:10px;right:10px;top:0;height:96px;border-radius:12px;background:#0d0a12;border:3px solid #2a2232;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:650;letter-spacing:.08em;text-transform:uppercase;color:#f4ecff">${E.esc(p.gate)}</div>
        <div class="lamp abs" style="left:${GW / 2 - 22}px;top:116px;width:44px;height:44px;border-radius:50%"></div>
        <div class="abs" style="left:0;top:180px;width:${GW}px;height:${GH - 180}px;border-radius:10px 10px 0 0;background:radial-gradient(90% 70% at 50% 100%,rgba(255,214,150,.55),rgba(255,160,70,.18) 50%,rgba(20,10,30,.9) 85%);box-shadow:inset 0 0 0 10px #231c2b,inset 0 0 0 12px rgba(255,200,140,.12);overflow:hidden">
          <div class="gril abs" style="left:10px;right:10px;top:10px;height:${GH - 190}px;transform-origin:50% 0;transform:scaleY(0);background:repeating-linear-gradient(90deg,#6a6072 0 10px,rgba(0,0,0,0) 10px 46px),repeating-linear-gradient(180deg,#4a4352 0 8px,rgba(0,0,0,0) 8px 70px)"></div>
        </div>
        <div class="stmp abs" style="left:-6px;width:${GW + 12}px;top:${180 + (GH - 180) * 0.36}px;text-align:center;opacity:0">
          <span style="display:inline-block;padding:10px 26px;border:6px solid #ff5a3c;border-radius:10px;color:#ff6a4c;background:rgba(20,6,10,.78);font-size:54px;font-weight:650;letter-spacing:.12em;text-transform:uppercase;transform:rotate(-9deg)">${E.esc(p.barred)}</span></div>
      </div>`);
      sten = E.el(`<div class="abs" style="left:${TX}px;width:${TW}px;top:${TY - 96}px;height:84px;text-align:center;font-size:66px;font-weight:650;letter-spacing:.3em;text-indent:.3em;color:${PAL.cool};opacity:.12">${E.esc(p.tunnel)}</div>`);
      note = E.el(`<div class="abs" style="left:0;top:0;width:230px;height:118px;border-radius:12px;background:linear-gradient(135deg,#ffe3b4,#ffb347 60%,#d98a2e);box-shadow:0 18px 40px rgba(0,0,0,.6),inset 0 0 0 4px rgba(90,40,0,.35);display:flex;align-items:center;justify-content:center;font-size:72px;font-weight:650;color:#3a1a04">₹</div>`);
      coin = E.el(`<div class="abs" style="left:${MX - 140}px;top:${MY - 140}px;width:280px;height:280px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#7fb0ff,#2f6bd8 55%,#173d8a);box-shadow:0 0 0 12px rgba(255,255,255,.85),0 0 90px rgba(111,140,255,.75),0 30px 60px rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;font-size:62px;font-weight:650;letter-spacing:.02em;color:#fff;opacity:0">${E.esc(p.coin)}</div>`);
      cam.append(c, gate, sten, note, coin);
      grille = gate.querySelector('.gril'); lamp = gate.querySelector('.lamp'); stamp = gate.querySelector('.stmp');
    },
    render(t) {
      // the underpass: violet concrete, a sodium lamp overhead, the tunnel's running lights
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      const wall = g.createLinearGradient(0, -160, 0, 2080);
      wall.addColorStop(0, '#0c0a22'); wall.addColorStop(0.5, '#1d1546'); wall.addColorStop(0.62, '#2a1d5c'); wall.addColorStop(1, '#120c2a');
      g.fillStyle = wall; g.fillRect(-120, -160, 1320, 2240);
      for (let i = 0; i < 9; i++) { g.fillStyle = `rgba(255,255,255,${0.025 + 0.015 * (i % 2)})`; g.fillRect(-120, 300 + i * 92, 1320, 2) }   // concrete courses
      const fl = g.createLinearGradient(0, 1110, 0, 2080); fl.addColorStop(0, '#2b1f52'); fl.addColorStop(1, '#07051a');
      g.fillStyle = fl; g.fillRect(-120, 1110, 1320, 970);
      g.globalCompositeOperation = 'lighter';
      W.bloom(g, 300, 180, 620, PAL.sodium, 0.3 + 0.03 * Math.sin(t * 7.3));
      W.cone(g, 300, 200, 40, 620, 1500, PAL.sodium, 0.12);
      W.motes(g, 300, 200, 40, 620, 1500, t, 50, 31, 0.5);
      // the wet floor: perspective joints running to the tunnel, the gate lamp and the tunnel light pooled on it
      for (let i = -6; i <= 6; i++) { g.strokeStyle = 'rgba(170,150,255,.07)'; g.lineWidth = 2; g.beginPath(); g.moveTo(MX + i * 30, 1112); g.lineTo(MX + i * 260, 2080); g.stroke() }
      for (let i = 0; i < 6; i++) { const y = 1112 + Math.pow(i / 6, 1.8) * 960; g.fillStyle = 'rgba(170,150,255,.05)'; g.fillRect(-120, y, 1320, 2) }
      const vOn = E.P(t, at.vpn - 0.05, at.vpn + 0.35), rOn = t >= at.lock ? 1 : 0;
      W.bloom(g, MX, 1150, 300, PAL.cool, 0.22 + 0.25 * vOn);
      W.bloom(g, GX + GW / 2, 1150, 260, rOn ? '#ff4a2c' : PAL.sodium, 0.16 + 0.1 * rOn);
      // tunnel: receding ribs toward the vanishing point, a strip of running lights flowing inward
      g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#05030c'; g.beginPath(); g.moveTo(TX, TY + TH); g.lineTo(TX, TY + TW / 2); g.arc(MX, TY + TW / 2, TW / 2, Math.PI, 0); g.lineTo(TX + TW, TY + TH); g.closePath(); g.fill();
      g.globalCompositeOperation = 'lighter';
      for (let i = 0; i < 9; i++) {
        const k = ((i / 9) + t * 0.22) % 1, s = 1 - k * 0.92;
        const rx = (TW / 2) * s, cy = MY + (TY + TW / 2 - MY) * s, by = MY + (TY + TH - MY) * s;
        g.strokeStyle = W.rgba(PAL.rim, 0.5 * s * (1 - k * 0.3)); g.lineWidth = 3 * s + 1;
        g.beginPath(); g.moveTo(MX - rx, by); g.lineTo(MX - rx, cy); g.arc(MX, cy, rx, Math.PI, 0); g.lineTo(MX + rx, by); g.stroke();
        W.bloom(g, MX - rx * 0.8, by - 6 * s, 26 * s + 4, PAL.cool, 0.5 * s);
        W.bloom(g, MX + rx * 0.8, by - 6 * s, 26 * s + 4, PAL.cool, 0.5 * s);
      }
      const vpnOn = E.P(t, at.vpn - 0.05, at.vpn + 0.35);
      W.bloom(g, MX, MY, 160 + 60 * vpnOn, PAL.cool, 0.25 + 0.35 * vpnOn);
      g.globalCompositeOperation = 'source-over';
      W.xfade(ctx.layer, t, T, N);
      // the gate locks: grille drops, lamp goes red, the stamp slaps
      const gr = E.P(t, at.lock - 0.12, at.lock + 0.08);
      E.css(grille, { transform: `scaleY(${gr < 1 ? E.eExpIn(gr) : 1 - 0.02 * Math.sin(E.P(t, at.lock + 0.08, at.lock + 0.3) * Math.PI)})` });
      const red = t >= at.lock;
      E.css(lamp, { background: red ? '#ff4a2c' : PAL.sodium, boxShadow: `0 0 ${red ? 50 + 12 * Math.sin(t * 9) : 30}px ${red ? 'rgba(255,74,44,.85)' : 'rgba(255,179,71,.6)'}` });
      const st = E.P(t, at.stamp - 0.05, at.stamp + 0.18);
      E.css(stamp, { opacity: st, transform: `scale(${1.6 - 0.6 * E.eOut(st)})` });
      // the note: in to the gate, knocked back on lock, slides into the tunnel on slip, gone into the dark by vpn
      const inK = E.eOut(E.P(t, T, T + 0.6)), back = E.eOut(E.P(t, at.lock, at.lock + 0.35));
      const sl = E.eIO(E.P(t, at.slip, at.vpn + 0.25));
      const x0 = -260 + (GX + 50 + 260) * inK - 70 * back, y0 = 930;
      const x = E.lerp(x0, MX - 115, sl), y = E.lerp(y0, MY - 59, sl), sc = 1 - 0.82 * E.eExpIn(sl);
      const rot = -4 + 10 * back * (1 - sl) + Math.sin(t * 2.1) * 1.5;
      E.css(note, { transform: `translate(${x}px,${y + Math.sin(t * 1.6) * 6}px) rotate(${rot}deg) scale(${sc})`, opacity: 1 - E.P(sl, 0.85, 1) });
      // the stencil flickers on, the coin rolls out of the dark
      const fk = t < at.vpn ? 0 : (E.P(t, at.vpn, at.vpn + 0.3) < 1 ? (H(Math.floor(t * 30)) > 0.4 ? 1 : 0.3) : 1);
      E.css(sten, { opacity: 0.12 + 0.88 * fk, textShadow: fk > 0.5 ? '0 0 26px rgba(111,140,255,.9),0 0 60px rgba(111,140,255,.5)' : 'none', color: fk > 0.5 ? '#dfe6ff' : PAL.cool });
      const ck = E.eOut(E.P(t, at.coin - 0.1, at.coin + 0.5));
      E.css(coin, { opacity: ck, filter: `blur(${(1 - ck) * 10}px)`, transform: `translateY(${ck * 140}px) scale(${0.25 + 0.75 * ck}) rotate(${(1 - ck) * -120 + Math.sin(t * 1.4) * 3}deg)` });
    },
  };
});
