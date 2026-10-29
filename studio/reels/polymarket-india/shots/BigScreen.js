// @shot {"props": ["cards"], "anchors": ["in", "cards"]}
// BigScreen — the turn told on the ground's giant LED screen, seen close from the stands under the night sky. Each card
// (`cards`: [{text, sub?, tone: "good"|"quote"|"warn"}], one anchor each) scans onto the LED face on its word, and the
// screen's colour floods the haze and the crowd below: a bright green "good news" frame (the head fake), a green quote,
// then the warning turns the whole ground ember. The A-roll under the turn's B-roll cutaways; it surfaces between them.
'use strict';
E.shot('BigScreen', ctx => {
  const { props: p, at, cam } = ctx, W = E.PMW, PAL = W.PAL, H = W.hash;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const SX = 108, SW = 740, SY = 360, SH = 600;            // the screen (world)
  const TONE = {
    good: { bg: 'linear-gradient(160deg,#36e08a,#16a85a)', fg: '#03210f', spill: '#2fe07f', size: 128, w: 650 },
    quote: { bg: 'linear-gradient(160deg,#0f4a2c,#072615)', fg: '#eafff2', spill: '#2fe07f', size: 56, w: 600 },
    warn: { bg: 'linear-gradient(160deg,#3a1206,#1a0603)', fg: '#ffe3b4', spill: '#ff7a2c', size: 56, w: 620 },
  };
  const cards = p.cards.map((c, i) => ({ ...c, at: at.cards[i], tn: TONE[c.tone] || TONE.quote }));
  const spillAt = t => {                                     // the colour the screen throws on the ground right now
    let c = null; for (const k of cards) if (t >= k.at - 0.05) c = k; return c;
  };
  let g, scr, faces = [];
  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 790, 1.0], [N, 478, 780, 1.05]],
    fast: [],
    events: [T, ...cards.map(c => c.at)],
    capModes: [[T, N, 'dark']],
    build() {
      const c = W.canvas(); E.css(c, { left: '-120px', top: '-160px', width: '1320px', height: '2240px' }); c.width = 1320; c.height = 2240; g = c.getContext('2d');
      scr = E.el(`<div class="abs" style="left:${SX}px;top:${SY}px;width:${SW}px;height:${SH}px;border-radius:16px;background:#05030a;border:10px solid #1b1424;box-shadow:0 40px 120px rgba(0,0,0,.8);overflow:hidden"></div>`);
      faces = cards.map(k => {
        const big = k.tone === 'good';
        const f = E.el(`<div class="abs" style="left:0;top:0;right:0;bottom:0;background:${k.tn.bg};display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 46px;text-align:center;opacity:0">
          <div style="font-size:${k.tn.size}px;font-weight:${k.tn.w};line-height:${big ? 0.96 : 1.12};letter-spacing:${big ? '-.03em' : '-.015em'};color:${k.tn.fg}">${E.esc(k.text)}</div>
          ${k.sub ? `<div style="margin-top:30px;font-size:26px;font-weight:650;letter-spacing:.14em;text-transform:uppercase;color:${k.tone === 'warn' ? PAL.sodium : '#9ff0c2'}">${E.esc(k.sub)}</div>` : ''}
        </div>`);
        scr.append(f); return f;
      });
      scr.append(E.el(`<div class="abs" style="left:0;top:0;right:0;bottom:0;background:radial-gradient(circle,rgba(0,0,0,0) 1.6px,rgba(0,0,0,.28) 2.2px) 0 0/7px 7px"></div>`));   // LED pitch
      cam.append(c, scr);
    },
    render(t) {
      const cur = spillAt(t), sp = cur ? cur.tn.spill : PAL.sodium;
      const flip = cur ? Math.sin(Math.PI * E.P(t, cur.at - 0.05, cur.at + 0.35)) : 0;
      g.setTransform(1, 0, 0, 1, 120, 160); g.globalCompositeOperation = 'source-over';
      const sky = g.createLinearGradient(0, -160, 0, 2080);
      sky.addColorStop(0, '#07061a'); sky.addColorStop(0.45, '#171245'); sky.addColorStop(0.75, '#110b30'); sky.addColorStop(1, '#05030f');
      g.fillStyle = sky; g.fillRect(-120, -160, 1320, 2240);
      g.globalCompositeOperation = 'lighter';
      W.bloom(g, 478, 660, 900, sp, 0.3 + 0.2 * flip);                              // the screen lights the haze
      W.cone(g, 478, 900, -200, 1160, 2000, sp, 0.1 + 0.06 * flip);
      W.motes(g, 478, 900, -200, 1160, 2000, t, 70, 61, 0.45);
      W.bloom(g, 1140, 80, 560, PAL.rim, 0.36); W.bloom(g, -80, 140, 420, PAL.sodium, 0.2);
      g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#100b20'; g.fillRect(SX + 170, SY + SH, 28, 300); g.fillRect(SX + SW - 198, SY + SH, 28, 300); g.fillRect(SX + 40, SY - 44, SW - 80, 20);   // truss
      // the crowd below, faces and raised phones catching the screen's colour
      for (let r = 0; r < 6; r++) {
        const ry0 = 1330 + r * 120, hr0 = 20 + r * 8, step = 62 + r * 18;
        for (let x0 = -100 + (r % 2) * step / 2; x0 < 1200; x0 += step) {
          const id = r * 113 + Math.round(x0), x = x0 + (H(id * 2.1) - 0.5) * step * 0.6, ry = ry0 + (H(id * 3.7) - 0.5) * 30;
          const hr = hr0 * (0.8 + H(id * 5.3) * 0.4), sway = Math.sin(t * 1.3 + id) * 3;
          g.fillStyle = '#06040d'; g.beginPath(); g.ellipse(x + sway, ry, hr, hr * 1.15, 0, 0, 6.283); g.fill();
          g.fillRect(x + sway - hr * 1.7, ry + hr * 0.85, hr * 3.4, 170);
          g.strokeStyle = W.rgba(sp, 0.3 + 0.35 * flip + 0.1 * Math.sin(t * 2 + id)); g.lineWidth = 2.5;
          g.beginPath(); g.ellipse(x + sway, ry, hr, hr * 1.15, 0, 3.5, 5.9); g.stroke();
          if (H(id * 1.9) > 0.62) {
            const px = x + sway + (H(id) - 0.5) * hr * 2, py = ry - hr * 1.9, pw = 11 + r * 3;
            g.globalCompositeOperation = 'lighter';
            W.bloom(g, px, py, pw * 4, PAL.phone, 0.35);
            g.fillStyle = W.rgba(PAL.phone, 0.85); g.fillRect(px - pw / 2, py - pw * 0.9, pw, pw * 1.8);
            g.globalCompositeOperation = 'source-over';
          }
        }
      }
      const v = g.createRadialGradient(478, 760, 420, 540, 960, 1300); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(3,2,10,.6)');
      g.fillStyle = v; g.fillRect(-120, -160, 1320, 2240);
      W.xfade(ctx.layer, t, T, N);
      // each card scans on (top → bottom) over the last; the previous one is covered
      cards.forEach((k, i) => {
        const s = E.eOut(E.P(t, k.at - 0.06, k.at + 0.28)), next = cards[i + 1] ? E.P(t, cards[i + 1].at + 0.2, cards[i + 1].at + 0.3) : 0;
        E.css(faces[i], { opacity: s > 0 ? 1 - next : 0, clipPath: `inset(0 0 ${(1 - s) * 100}% 0)`, filter: `brightness(${1 + 0.35 * Math.sin(Math.PI * E.P(t, k.at, k.at + 0.4))})` });
      });
      E.css(scr, { boxShadow: `0 0 0 3px ${W.rgba(sp, 0.35)},0 0 ${120 + 80 * flip}px ${W.rgba(sp, 0.45 + 0.2 * flip)},0 40px 120px rgba(0,0,0,.8)` });
    },
  };
});
