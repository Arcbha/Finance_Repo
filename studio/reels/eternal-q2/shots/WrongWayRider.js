// @shot {"props": ["series", "labels", "window"], "anchors": ["in", "card1", "bar1", "bar1End", "card2", "bar2", "bar2End", "verdict"]}
// WrongWayRider — the price verdict as a road seen from above. The market is traffic: a lane of ink cars streaming
// DOWN the frame while the benchmark's move counts in loss red. The stock is one marigold delivery rider in the
// other lane, riding UP against the flow while its move counts in gain green, leaving a marigold trail. On the
// verdict word the lane arrows light (down = loss, up = gain) and the stock's card gets the marker underline.
// props: series [benchmark prices:SYM, stock prices:SYM], labels [benchmark, stock], window (e.g. "2026 so far")
// anchors: in, card1, bar1, bar1End, card2, bar2, bar2End, verdict
'use strict';
E.shot('WrongWayRider', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 7;
  const [S1, S2] = p.series, [L1, L2] = p.labels;
  const RX = 430, LW = 175, TOPY = 250, BOT = 1230, CARDX = 72, CARDW = 336;
  const riderY0 = 1150, riderY1 = 470;
  const riderY = t => E.lerp(riderY0, riderY1, E.eIO(E.P(t, at.bar2 - 0.1, at.bar2End + 1.6)));
  let cv, g, c1, c2, f1, f2, u2;
  const card = (y, label) => E.el(`<div class="abs surf" style="left:${CARDX}px;top:${y}px;width:${CARDW}px;height:214px;border-radius:44px">
      <div class="abs" style="left:34px;top:30px;font-size:24px;font-weight:600;letter-spacing:.12em;color:var(--sub);white-space:nowrap">${E.esc(label.toUpperCase())}</div>
      <div class="abs" style="left:34px;top:62px;font-size:24px;font-weight:500;color:var(--sub)">${E.esc(p.window || '')}</div>
      <div class="abs d f" style="left:28px;top:98px;font-size:86px;font-weight:450;letter-spacing:-.045em;line-height:1;white-space:nowrap;color:var(--ink)"></div>
      <div class="abs u" style="left:30px;top:192px;height:12px;width:0;border-radius:6px;background:rgba(var(--accentRGB),.95)"></div></div>`);
  return {
    win: [T - 0.1, N + 0.45],
    keys: [[T, 478, 860, 1.0], [at.verdict, 478, 820, 1.03], [N + 0.4, 478, 815, 1.04]],
    fast: [],
    events: [T, at.card1, at.bar1, at.bar1End, at.card2, at.bar2, at.bar2End, at.verdict],
    build() {
      cv = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0"></canvas>`); cam.append(cv); g = cv.getContext('2d');
      c1 = card(860, L1); c2 = card(392, L2); cam.append(c1, c2);
      f1 = c1.querySelector('.f'); f2 = c2.querySelector('.f'); u2 = c2.querySelector('.u');
    },
    render(t) {
      const ink = E.rgb('inkRGB').join(','), acc = E.rgb('accentRGB').join(','), loss = E.rgb('lossRGB').join(','), gain = E.rgb('gainRGB').join(',');
      const v = E.eOut(E.P(t, at.verdict, at.verdict + 0.4));
      g.clearRect(0, 0, 1080, 1920);
      // road surface + kerbs
      g.fillStyle = `rgba(${ink},.06)`; g.beginPath(); g.roundRect(RX, TOPY, LW * 2, BOT - TOPY, 36); g.fill();
      g.strokeStyle = `rgba(${ink},.18)`; g.lineWidth = 4; g.beginPath(); g.roundRect(RX, TOPY, LW * 2, BOT - TOPY, 36); g.stroke();
      g.setLineDash([34, 26]); g.lineDashOffset = 0; g.lineWidth = 5; g.strokeStyle = `rgba(${ink},.28)`;
      g.beginPath(); g.moveTo(RX + LW, TOPY + 20); g.lineTo(RX + LW, BOT - 20); g.stroke(); g.setLineDash([]);
      // lane arrows (light on the verdict)
      const chev = (x, y, up, col, a) => { g.strokeStyle = `rgba(${col},${a})`; g.lineWidth = 9; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
        const d = up ? -1 : 1; g.moveTo(x - 30, y - 16 * d); g.lineTo(x, y + 16 * d); g.lineTo(x + 30, y - 16 * d); g.stroke() };
      for (let y = TOPY + 120; y < BOT - 60; y += 190) {
        chev(RX + LW / 2, y + 60, false, v > 0 ? loss : ink, .14 + .5 * v);
        chev(RX + LW * 1.5, y, true, v > 0 ? gain : ink, .14 + .5 * v);
      }
      // traffic: ink cars streaming down the left lane, forever
      g.save(); g.beginPath(); g.rect(RX, TOPY, LW, BOT - TOPY); g.clip();
      const sp = 230, gap = 205;
      for (let i = -1; i < 7; i++) {
        const y = TOPY - 140 + ((t * sp + i * gap) % (gap * 6 + 0.001));
        const x = RX + LW / 2 + Math.sin(i * 2.3) * 10;
        g.fillStyle = `rgba(${ink},${.78 - .2 * v})`; g.beginPath(); g.roundRect(x - 40, y, 80, 132, 22); g.fill();
        g.fillStyle = `rgba(255,255,255,.28)`; g.beginPath(); g.roundRect(x - 28, y + 82, 56, 28, 8); g.fill();
        g.fillStyle = `rgba(${loss},.85)`; g.fillRect(x - 32, y + 4, 14, 6); g.fillRect(x + 18, y + 4, 14, 6);
      }
      g.restore();
      // the rider: marigold, riding up the right lane against the flow, trail behind
      const ry = riderY(t), rx = RX + LW * 1.5, bob = Math.sin(t * 9) * 2, live = E.P(t, at.card2 - 0.2, at.card2 + 0.2);
      if (ry < riderY0 - 2) { g.strokeStyle = `rgba(${acc},.85)`; g.lineWidth = 10; g.lineCap = 'round'; g.beginPath(); g.moveTo(rx, riderY0 + 40); g.lineTo(rx, ry + 60); g.stroke() }
      g.globalAlpha = .35 + .65 * live;
      g.fillStyle = `rgba(${acc},.22)`; g.beginPath(); g.arc(rx, ry + bob, 74, 0, Math.PI * 2); g.fill();
      g.fillStyle = `rgba(${ink},.9)`; g.beginPath(); g.roundRect(rx - 26, ry - 8 + bob, 52, 110, 20); g.fill();      // scooter
      g.fillStyle = `rgba(${acc},1)`; g.beginPath(); g.roundRect(rx - 40, ry + 34 + bob, 80, 72, 14); g.fill();       // delivery box
      g.strokeStyle = `rgba(${ink},.9)`; g.lineWidth = 4; g.strokeRect(rx - 40, ry + 34 + bob, 80, 72);
      g.fillStyle = `rgba(${acc},1)`; g.beginPath(); g.arc(rx, ry + 8 + bob, 26, 0, Math.PI * 2); g.fill();           // helmet
      g.strokeStyle = `rgba(${ink},.9)`; g.lineWidth = 4; g.beginPath(); g.arc(rx, ry + 8 + bob, 26, 0, Math.PI * 2); g.stroke();
      g.globalAlpha = 1;
      // cards: benchmark first, then the stock
      const inn = E.eOut(E.P(t, T - 0.1, T + 0.3)), out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 14 + out * 18}px)` });
      E.blurIn(c1, t, at.card1 - 0.1, .32, 20); E.blurIn(c2, t, at.card2 - 0.1, .32, 20);
      const k1 = E.eOut(E.P(t, at.bar1, at.bar1End)), k2 = E.eOut(E.P(t, at.bar2, at.bar2End));
      f1.textContent = E.figAny(S1, k1); f2.textContent = E.figAny(S2, k2);
      f1.style.opacity = E.eOut(E.P(t, at.bar1 - 0.12, at.bar1 + 0.1)).toFixed(3); f2.style.opacity = E.eOut(E.P(t, at.bar2 - 0.12, at.bar2 + 0.1)).toFixed(3);
      f1.style.color = k1 >= 1 ? `var(--${E.tone(S1)})` : 'var(--ink)';
      f2.style.color = k2 >= 1 ? `var(--${E.tone(S2)})` : 'var(--ink)';
      c1.style.opacity = (+c1.style.opacity * (1 - .4 * v)).toFixed(3);
      u2.style.width = (200 * E.eOut(E.P(t, at.verdict + 0.05, at.verdict + 0.45))) + 'px';
    },
  };
});
