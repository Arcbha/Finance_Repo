// @shot {"props": ["name", "root", "fruit", "rootLabel", "fruitLabel"], "anchors": ["in", "root", "rootEnd", "fruit", "fruitEnd"]}
// Taproot — the hook as a cross-section of one company. A ground line splits the frame. Below it, the lending book is a
// lime taproot: it drills down to last year's depth (dashed marker) in the first two seconds, then races past it while
// the growth figure counts and lands at the end of its spoken figure. Above it, profit is a stem with one fruit: the
// stem shrinks against its dashed ghost and the fruit turns loss-red as the fall counts in.
// props: name, root "figures:KEY" (YoY %), fruit "figures:KEY" (YoY %), rootLabel, fruitLabel
'use strict';
E.shot('Taproot', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const R = p.root.value / 100, F = p.fruit.value / 100;
  const GY = 600, RX = 770, L0 = 250, S0 = 230;                 // ground y, root x, last year's root depth / stem height
  const fmt = (v, k) => { const n = Math.round(Math.abs(v) * k); return (n === 0 ? '' : v < 0 ? '−' : '+') + n + '%' };
  const h = n => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x) };
  let cv, g, name, rl, rv, fl, fv, ghostTag, ground;
  // a taproot with laterals, drawn to depth `len` (world px); deterministic wiggle
  const root = (len, w, rgb, al, dash) => {
    g.save(); g.lineCap = 'round'; if (dash) g.setLineDash([10, 12]);
    g.strokeStyle = `rgba(${rgb},${al})`; g.lineWidth = w;
    const xa = y => RX + Math.sin((y - GY) * .021) * 12 + Math.sin((y - GY) * .007 + 1) * 18;
    g.beginPath(); g.moveTo(RX, GY);
    for (let y = GY; y <= GY + len; y += 6) g.lineTo(xa(y), y);
    g.stroke();
    if (!dash) for (let b = 0; b < 14; b++) {                    // laterals appear as the tip passes them
      const by = GY + 40 + b * 52; if (by > GY + len - 20) break;
      const grow = E.clamp((GY + len - by) / 160, 0, 1), dir = b % 2 ? 1 : -1, bl = (50 + h(b) * 90) * grow;
      g.lineWidth = Math.max(1.5, w * .32); g.beginPath(); g.moveTo(xa(by), by);
      g.quadraticCurveTo(xa(by) + dir * bl * .6, by + bl * .15, xa(by) + dir * bl, by + bl * .55); g.stroke();
    }
    g.restore();
  };
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 900, 1.07]],
    fast: [],
    events: [T, T + 0.5, T + 1.6, at.root, (at.root + at.rootEnd) / 2, at.rootEnd, at.fruit, at.fruitEnd],
    build() {
      cv = E.el('<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>');
      g = cv.getContext('2d');
      ground = E.el(`<div class="abs" style="left:40px;top:${GY - 2}px;width:1000px;height:4px;border-radius:2px;background:var(--ink);transform-origin:0 50%"></div>`);
      name = E.el(`<div class="abs" style="left:110px;top:282px;font-weight:600;font-size:44px;letter-spacing:-.02em">${E.esc(p.name)}<span style="color:var(--sub);font-weight:450"> · Q2 FY27</span></div>`);
      fl = E.el(`<div class="abs lbl" style="left:112px;top:384px">${E.esc(p.fruitLabel)} · YoY</div>`);
      fv = E.el(`<div class="abs d" style="left:104px;top:420px;font-weight:500;font-size:150px;white-space:nowrap;color:var(--loss)">${fmt(F * 100, 0)}</div>`);
      rl = E.el(`<div class="abs lbl" style="left:112px;top:${GY + 52}px">${E.esc(p.rootLabel)} · YoY</div>`);
      rv = E.el(`<div class="abs d" style="left:104px;top:${GY + 88}px;font-weight:500;font-size:150px;white-space:nowrap;color:var(--accent)">${fmt(R * 100, 0)}</div>`);
      ghostTag = E.el(`<div class="abs" style="left:${RX + 34}px;top:${GY + L0 - 16}px;font-size:24px;font-weight:600;letter-spacing:.08em;color:var(--sub);white-space:nowrap">LAST YEAR</div>`);
      cam.append(cv, ground, name, fl, fv, rl, rv, ghostTag);
    },
    render(t) {
      const out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: 1 - out, filter: `blur(${out * 16}px)` });
      E.css(ground, { transform: `scaleX(${E.eOut(E.P(t, T + 0.02, T + 0.45))})` });
      E.blurIn(name, t, T + 0.05, .3, 14);
      E.blurIn(rl, t, T + 0.35, .3, 10);
      // root: drill to last year's depth, then race past it with the count
      const kc = E.eOut(E.P(t, at.root + 0.05, at.rootEnd));
      const drill = E.eOut(E.P(t, T + 0.12, Math.min(at.root, T + 2.2)));
      const len = L0 * drill + L0 * R * kc;
      g.clearRect(0, 0, 1080, 1920);
      const acc = E.T.accentRGB, ink = E.T.inkRGB, loss = E.T.lossRGB;
      root(L0, 3, ink, .35 * E.P(t, T + 1.2, T + 1.6), true);              // last year's depth, dashed
      root(len, 16, acc, 1, false);
      E.blurIn(ghostTag, t, T + 1.5, .3, 8);
      // the root leaves last year behind: the tag is struck through mid-count
      const st = E.eOut(E.P(t, (at.root + at.rootEnd) / 2, (at.root + at.rootEnd) / 2 + 0.25));
      ghostTag.style.backgroundImage = `linear-gradient(var(--sub),var(--sub))`; ghostTag.style.backgroundRepeat = 'no-repeat';
      ghostTag.style.backgroundSize = `${st * 100}% 3px`; ghostTag.style.backgroundPosition = '0 55%';
      // soil flecks kicked off the drilling tip
      if (len > 4 && t < at.rootEnd + 0.3) for (let i = 0; i < 10; i++) {
        const q = (t * 3 + i / 10) % 1, a = h(i) * 6.283, d = 18 + q * 70;
        g.fillStyle = `rgba(${ink},${.5 * (1 - q)})`; g.fillRect(RX + Math.cos(a) * d - 2, GY + len + Math.abs(Math.sin(a)) * d * .4 - 2, 4, 4);
      }
      E.blurIn(rv, t, at.root - 0.05, .3, 18);
      rv.textContent = fmt(R * 100, kc);
      // stem + fruit above ground: last year's ghost, then the fall
      const kf = E.eOut(E.P(t, at.fruit + 0.05, at.fruitEnd));
      const stemOn = E.eOut(E.P(t, Math.max(T + 0.6, at.fruit - 1.1), Math.max(T + 1.0, at.fruit - 0.7)));
      const SX = RX, sh = S0 * stemOn * (1 + F * kf), topY = GY - sh;
      g.save(); g.setLineDash([10, 12]); g.strokeStyle = `rgba(${ink},${.35 * stemOn})`; g.lineWidth = 3;
      g.beginPath(); g.moveTo(SX + 46, GY - S0); g.lineTo(SX - 46, GY - S0); g.stroke(); g.restore();
      g.strokeStyle = `rgba(${acc},${stemOn})`; g.lineWidth = 10; g.lineCap = 'round';
      g.beginPath(); g.moveTo(SX, GY); g.lineTo(SX, topY); g.stroke();
      if (stemOn > 0) {
        const mix = kf, col = `rgba(${acc.split(',').map((c, i) => Math.round(+c + (+loss.split(',')[i] - +c) * mix)).join(',')},${stemOn})`;
        g.fillStyle = col; g.beginPath(); g.arc(SX, topY - 30, 30 * (0.6 + 0.4 * stemOn), 0, 6.283); g.fill();
        g.strokeStyle = `rgba(${acc},${stemOn})`; g.lineWidth = 5;            // one leaf on the stem
        g.beginPath(); g.moveTo(SX, GY - 40); g.quadraticCurveTo(SX - 40, GY - 70, SX - 62, GY - 52); g.stroke();
      }
      E.blurIn(fl, t, at.fruit - 0.25, .3, 10);
      E.blurIn(fv, t, at.fruit - 0.05, .3, 18);
      fv.textContent = fmt(F * 100, kf);
    },
  };
});
