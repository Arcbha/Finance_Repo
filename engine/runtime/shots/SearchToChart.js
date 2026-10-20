// SearchToChart — a search pill (with the previous headline as its attachment) types the comparison, a tap sends it,
// the pill morphs into a chart card; bars count to the prices.json moves, the benchmark toggles on, verdict chips land.
// props: title, query, series [prices refs: stock, benchmark], labels [stock, benchmark], verdict [yes, no]
// anchors: in, query, send, bar1, bar1End, toggle, bar2, bar2End, verdict[2], strike
'use strict';
E.shot('SearchToChart', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : at.strike + 1;
  const SD = at.send, TG = at.toggle, [s1, s2] = p.series, [V1, V2] = E.arr(at.verdict);
  const thumb = ctx.prev && ctx.prev.type === 'HeadlineProof' ? ctx.prev.props.image : null;
  const max = Math.max(Math.abs(s1.pct), Math.abs(s2.pct)) || 1;
  // bars hang from the line for losses (golden), rise to it for gains, split around a centre line when mixed
  const allNeg = s1.pct <= 0 && s2.pct <= 0, allPos = s1.pct >= 0 && s2.pct >= 0;
  const BASE = allNeg ? 382 : allPos ? 802 : 592, H = allNeg || allPos ? 420 : 210;
  const barCss = (s, h) => s.pct >= 0 ? { top: (BASE - h) + 'px', height: h + 'px', borderRadius: '22px 22px 0 0' } : { top: BASE + 'px', height: h + 'px', borderRadius: '0 0 22px 22px' };
  const KP = [[T - 0.05, 478, 860, 1.0], [SD - 0.03, 478, 860, 1.07], [SD + 0.52, 478, 780, 1.0], [TG - 0.46, 420, 800, 1.08], [TG + 0.14, 478, 790, 1.0], [at.bar2End, 478, 790, 1.0], [N, 478, 900, 1.12]];
  const bar = s => `linear-gradient(180deg,${s.pct < 0 ? 'var(--lossHi),var(--loss)' : 'var(--gainHi),var(--gain)'})`;
  let morph, pillC, th, typed, send, chartC, tog, togk, nqL, muV, nqV, muB, nqB, nqG, ch1, ch2, strike;
  return {
    win: [T, N + 0.42],
    keys: KP,
    fast: [[T, T + 0.45], [SD + 0.05, SD + 0.52]],
    events: [T, at.query, SD, at.bar1, at.bar1End, TG, at.bar2, at.bar2End, V1, V2, at.strike],
    cursor: [[SD - 0.477, SD + 0.223, t => ctx.camAt(t), 700, 1150, 794, 860, SD], [TG - 0.458, TG + 0.392, t => ctx.camAt(t), 860, 1000, 797, 409, TG]],
    build() {
      morph = E.el(`<div class="abs surf" style="left:98px;top:796px;width:760px;height:128px;border-radius:64px"></div>`);
      pillC = E.el(`<div class="abs" style="left:98px;top:796px;width:760px;height:128px">
        <div class="abs" style="left:20px;top:20px;width:120px;height:88px;border-radius:18px;overflow:hidden;box-shadow:0 0 0 1px rgba(var(--inkRGB),.08)">${thumb ? `<img src="${E.asset(thumb)}" style="width:220px;height:88px;object-fit:cover;object-position:0 0">` : ''}</div>
        <div class="abs" style="left:${thumb ? 164 : 40}px;top:38px;font-size:44px;font-weight:450;letter-spacing:-.02em;white-space:nowrap"></div>
        <div class="abs" style="right:18px;top:18px;width:92px;height:92px;border-radius:50%;background:radial-gradient(circle at 35% 28%,var(--accentHi),var(--accent) 70%);box-shadow:0 10px 24px rgba(var(--accentRGB),.45),inset 0 1px 0 rgba(255,255,255,.4);display:flex;align-items:center;justify-content:center;color:var(--onAccent);font-size:42px;font-weight:600">→</div></div>`);
      [th, typed, send] = pillC.children;
      chartC = E.el(`<div class="abs" style="left:70px;top:330px;width:817px;height:900px">
        <div class="abs" style="left:48px;top:48px;font-weight:600;font-size:${Math.min(42, Math.floor(480 / Math.max(1, p.title.length * 0.5)))}px;letter-spacing:-.025em;white-space:nowrap">${E.esc(p.title)}</div>
        <div class="abs" style="left:48px;top:106px;font-size:28px;color:var(--sub);font-weight:450">${E.esc(s1.symbol)} close ${E.money(s1.first, s1.currency)} → ${E.money(s1.last, s1.currency)}</div>
        <div class="abs" style="right:44px;top:52px;display:flex;align-items:center;gap:14px"><span class="lbl" style="font-size:${E.T.name === 'launch' ? 20 : 22}px">vs ${E.esc(p.labels[1])}</span>
          <div style="width:92px;height:54px;border-radius:27px;background:var(--track);position:relative"><div style="position:absolute;left:4px;top:4px;width:46px;height:46px;border-radius:50%;background:var(--surf0);box-shadow:0 3px 8px rgba(0,0,0,.18)"></div></div></div>
        <div class="abs lbl" style="left:150px;top:200px;width:170px;text-align:center">${E.esc(p.labels[0])}</div>
        <div class="abs lbl" style="left:497px;top:200px;width:170px;text-align:center">${E.esc(p.labels[1])}</div>
        <div class="abs d" style="left:85px;top:256px;width:300px;text-align:center;font-weight:500;font-size:96px;color:var(--${E.tone(s1)})">${E.fig(s1)}</div>
        <div class="abs d" style="left:432px;top:256px;width:300px;text-align:center;font-weight:500;font-size:96px;color:var(--${E.tone(s2)})">${E.fig(s2)}</div>
        <div class="abs" style="left:44px;right:44px;top:${BASE - 2}px;border-top:3px dashed rgba(var(--inkRGB),.18)"></div>
        <div class="abs" style="left:150px;top:382px;width:170px;height:0;border-radius:0 0 22px 22px;background:${bar(s1)};box-shadow:0 22px 40px ${s1.pct < 0 ? 'rgba(var(--lossRGB),.30)' : 'rgba(var(--gainRGB),.28)'}"></div>
        <div class="abs" style="left:497px;top:382px;width:170px;height:0;border-radius:0 0 22px 22px;background:${bar(s2)}"></div>
        <div class="abs" style="left:497px;top:${s2.pct >= 0 ? BASE - Math.min(300, H) : BASE}px;width:170px;height:${Math.min(300, H)}px;border-radius:${s2.pct >= 0 ? '22px 22px 0 0' : '0 0 22px 22px'};border:2.5px dashed rgba(var(--inkRGB),.14)"></div>
        <div class="abs" style="left:105px;top:822px;width:260px;height:64px;border-radius:32px;background:var(--accent);color:var(--onAccent);display:flex;align-items:center;justify-content:center;font-weight:600;font-size:28px">✓ ${E.esc(p.verdict[0])}</div>
        <div class="abs" style="left:452px;top:822px;width:260px;height:64px;border-radius:32px;background:var(--chip);color:var(--sub);display:flex;align-items:center;justify-content:center;font-weight:600;font-size:28px">${E.esc(p.verdict[1])}<div class="abs" style="left:32px;top:31px;height:3px;width:0;background:var(--ink)"></div></div></div>`);
      const k = chartC.children;
      tog = k[2].children[1]; togk = tog.children[0]; nqL = k[4]; muV = k[5]; nqV = k[6]; muB = k[8]; nqB = k[9]; nqG = k[10]; ch1 = k[11]; ch2 = k[12]; strike = ch2.lastElementChild;
      cam.append(morph, pillC, chartC);
    },
    render(t) {
      const ex = E.P(t, N, N + 0.4); E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      const mi = E.eOut(E.P(t, T, T + 0.25)), mo = E.eIO(E.P(t, SD + 0.053, SD + 0.523));
      E.css(morph, { left: E.lerp(98, 70, mo) + 'px', top: E.lerp(796, 330, mo) + 'px', width: E.lerp(760, 817, mo) + 'px', height: E.lerp(128, 900, mo) + 'px', borderRadius: E.lerp(64, 44, mo) + 'px',
        opacity: mi, transform: `scale(${E.lerp(.96, 1, mi)})` });
      E.show(pillC, t < SD + 0.173); pillC.style.opacity = mi * (1 - E.P(t, SD + 0.053, SD + 0.173));
      th.style.opacity = t >= T + 0.41 ? 1 : 0;
      const n = Math.floor(E.clamp((t - at.query) * 17, 0, p.query.length));
      typed.innerHTML = E.esc(p.query.slice(0, n)) + ((Math.floor(t * 3.2) % 2 === 0 && t < SD - 0.027) ? '<span style="color:var(--accent);font-weight:300">|</span>' : '');
      E.css(send, { transform: `scale(${t >= SD && t < SD + 0.12 ? .88 : 1})` });
      E.show(chartC, t >= SD + 0.333); chartC.style.opacity = E.P(t, SD + 0.353, SD + 0.593);
      const g = E.eOut(E.P(t, at.bar1, at.bar1End)); E.css(muB, barCss(s1, H * Math.abs(s1.pct) / max * g)); muV.textContent = E.fig(s1, g);
      const tg = E.eOut(E.P(t, TG, TG + 0.19)); togk.style.left = E.lerp(4, 42, tg) + 'px'; tog.style.background = tg > .5 ? 'var(--accent)' : 'var(--track)';
      nqG.style.opacity = 1 - E.P(t, TG + 0.04, TG + 0.34); nqL.style.opacity = E.lerp(.45, 1, E.P(t, TG + 0.04, TG + 0.34));
      const g2 = E.eOut(E.P(t, at.bar2, at.bar2End)); E.css(nqB, barCss(s2, H * Math.abs(s2.pct) / max * g2));
      nqV.textContent = E.fig(s2, g2); nqV.style.opacity = E.P(t, at.bar2 - 0.12, at.bar2 + 0.03);
      const c1 = E.P(t, V1, V1 + 0.24); E.css(ch1, { opacity: c1, transform: `scale(${c1 > 0 ? E.eBack(c1) * .1 + .9 : .9})` });
      const c2 = E.P(t, V2, V2 + 0.24); E.css(ch2, { opacity: c2 * (1 - .4 * E.P(t, at.strike + 0.12, at.strike + 0.37)), transform: `scale(${c2 > 0 ? E.eBack(c2) * .1 + .9 : .9})` });
      strike.style.width = 196 * E.eOut(E.P(t, at.strike, at.strike + 0.25)) + 'px';
    },
  };
});
