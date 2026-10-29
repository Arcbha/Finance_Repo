// @shot {"props": ["value", "rate", "rateFrom", "rateDate"], "anchors": ["in", "count", "countEnd"]}
// OutflowRiver — the money leaving: a river of light (thousands of small rupee sparks) pours out of a warm pool on the
// left — Indian stocks — and runs off the right edge toward a cold lamp: US rates. The stream thickens and speeds up
// as the outflow counts; on "rates" the destination lamp shows the Fed's step (3.50–3.75% → 3.75–4.00%, 16 Sep).
// props: value (figures:… lakh crore), rate / rateFrom / rateDate (two-source strings in notes)
// anchors: in, right, because, funds, pulled, count, countEnd, stocks, year, rates, rose
'use strict';
E.shot('OutflowRiver', ctx => {
  const { P, lerp, eOut, eIO, css, esc } = E;
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const { hash, glow } = E.fed, A = k => at[k] ?? T + 1;
  const SX = 150, SY = 1010, DX = 1010, DY = 560;   // source pool (India) → destination lamp (US rates)
  const NP = 900;
  const parts = Array.from({ length: NP }, (_, i) => ({ u: hash(i * 1.37), off: (hash(i * 2.71) - .5) * 2, sp: .55 + hash(i * 3.33) * .8, r: .9 + hash(i * 4.4) * 2.6, warm: hash(i * 5.5) }));
  let g, lblSrc, lblFunds, eyebrow, fig, sub, ratePill;
  const path = u => {   // a sweeping S from the pool to the lamp
    const x = lerp(SX, DX + 200, u), y = lerp(SY, DY, eIO(u)) + Math.sin(u * 3.1) * 70;
    return [x, y];
  };
  const fmt = k => `₹${k >= 1 ? String(p.value.value) : (p.value.value * k).toFixed(1)}`;

  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.06]],
    fast: [],
    events: [T, A('right'), A('because'), A('funds'), A('pulled'), A('count'), A('countEnd'), A('stocks'), A('year'), A('rates'), A('rose')],
    capModes: [[T, N + 0.2, 'dark']],
    build() {
      [, g] = E.fed.canvas(cam);
      const lab = (x, y, txt, extra = '') => E.el(`<div class="abs" style="left:${x}px;top:${y}px;white-space:nowrap;font-weight:600;font-size:24px;letter-spacing:.16em;color:rgba(var(--onFieldRGB),.86);text-shadow:0 2px 14px rgba(0,0,0,.8);${extra}">${txt}</div>`);
      lblSrc = lab(118, 1100, 'INDIAN STOCKS', 'color:rgb(255,206,140)');
      lblFunds = lab(150, 880, 'FOREIGN FUNDS →');
      eyebrow = lab(112, 300, 'PULLED OUT IN 2026 · OVER', 'font-size:26px');
      fig = E.el(`<div class="abs" style="left:106px;top:350px;white-space:nowrap;line-height:1;color:var(--onField);text-shadow:0 6px 40px rgba(0,0,0,.6)">
        <span class="n" style="font-weight:300;font-size:210px;letter-spacing:-.05em"></span><span style="font-weight:450;font-size:64px;letter-spacing:-.02em;margin-left:18px">lakh crore</span></div>`);
      sub = lab(112, 600, 'NET SELLING BY FOREIGN INVESTORS · NSDL', 'font-size:20px;font-weight:500;letter-spacing:.1em;color:rgba(var(--onFieldRGB),.62)');
      ratePill = E.el(`<div class="abs" style="left:478px;top:680px;width:370px;box-sizing:border-box;padding:18px 22px;border-radius:22px;background:rgba(14,28,56,.82);border:2px solid rgba(150,195,255,.55);box-shadow:0 18px 40px rgba(0,0,0,.5)">
        <div style="white-space:nowrap;font-weight:600;font-size:20px;letter-spacing:.12em;color:rgba(var(--onFieldRGB),.7)">US FED RATE · ${esc(p.rateDate)}</div>
        <div class="from" style="margin-top:8px;white-space:nowrap;font-weight:450;font-size:28px;color:rgba(var(--onFieldRGB),.55);text-decoration:line-through">${esc(p.rateFrom)}</div>
        <div class="to" style="margin-top:2px;white-space:nowrap;font-weight:600;font-size:38px;letter-spacing:-.02em;color:var(--onField)">↑ ${esc(p.rate)}</div></div>`);
      cam.append(lblSrc, lblFunds, eyebrow, fig, sub, ratePill);
    },
    render(t) {
      E.fed.pull(layer, t, T, N);
      const bg = g.createLinearGradient(0, 0, 1080, 1920); bg.addColorStop(0, 'rgb(6,16,34)'); bg.addColorStop(.6, 'rgb(5,11,22)'); bg.addColorStop(1, 'rgb(14,9,6)');
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      // flow strength: wakes on "right", builds through the line, peaks while the figure counts
      const wake = eOut(P(t, A('right') - 0.1, A('right') + 0.6)), build = eIO(P(t, A('pulled'), A('countEnd'))), hot = .35 + .4 * build + .25 * eOut(P(t, A('rates'), A('rose') + 0.3));
      glow(g, SX, SY, 520, '255,170,80', .40 * wake + .1);
      glow(g, SX, SY, 180, '255,220,170', .35 * wake);
      const lamp = eOut(P(t, A('rates') - 0.1, A('rates') + 0.4));
      glow(g, DX + 40, DY, 560, '120,175,255', .12 + .32 * lamp);
      // the river: each spark rides the path, speed and spread grow with the outflow
      const speed = .05 + .13 * wake + .22 * build, spread = 26 + 70 * build;
      g.globalCompositeOperation = 'lighter';
      for (let i = 0; i < NP; i++) {
        const q = parts[i]; if (i > NP * (.25 + .75 * Math.max(wake * .5, build))) break;
        const u = (q.u + t * speed * q.sp) % 1, [x, y] = path(u), nx = Math.sin(u * 3.1 + 1.6);
        const yy = y + q.off * spread * (0.4 + u), xx = x + nx * q.off * 8;
        const a = Math.min(1, u * 6) * (1 - Math.max(0, u - .85) / .15) * hot;
        const c = q.warm > .35 ? `255,${Math.round(lerp(196, 232, u))},${Math.round(lerp(120, 210, u))}` : '170,205,255';
        g.fillStyle = `rgba(${c},${a * .85})`; g.beginPath(); g.arc(xx, yy, q.r * (1.3 - u * .5), 0, 6.283); g.fill();
      }
      g.globalCompositeOperation = 'source-over';
      E.fed.vignette(g, .6); E.fed.grain(g, t, .04);
      // type
      E.blurIn(lblSrc, t, A('because') - 0.02, .3, 0);
      E.blurIn(lblFunds, t, A('funds') - 0.03, .3, 0);
      E.blurIn(eyebrow, t, A('pulled') - 0.03, .3, 0);
      E.blurIn(fig, t, A('count') - 0.08, .34, 20);
      fig.querySelector('.n').textContent = fmt(eOut(P(t, A('count') + 0.02, A('countEnd'))));
      E.blurIn(sub, t, A('year') - 0.05, .3, 0);
      E.blurIn(ratePill, t, A('rates') - 0.05, .34, 0);
      const step = eOut(P(t, A('rose') - 0.05, A('rose') + 0.3));
      css(ratePill.querySelector('.to'), { opacity: String(step), filter: `blur(${(1 - step) * 8}px)` });
    },
  };
});
