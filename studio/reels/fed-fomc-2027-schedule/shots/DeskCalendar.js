// @shot {"props": ["mode"], "anchors": ["in"]}
// DeskCalendar — the viewer's own calendar: a tear-off desk calendar under a lamp at night, city bokeh through the
// window behind, a walnut desk, a pen. The reel's open loop: it opens on YOUR SIP and pays off on 9 December.
//   mode "sip":  the page reads YOUR SIP · Nifty 50 index fund · monthly; a brass FED VOTES tab clips onto it on
//                "votes", the fund's 2026 line draws across the page on "move".  props: points (closes, for shape only)
//   mode "date": the SIP page lifts on its rings and flips over the top; under it: DECEMBER band, the 9, WEDNESDAY,
//                "Next Fed vote", the IST line; a red marker circles the day.  props: day (figures:…), month, weekday, note
// anchors (sip): in, votes, move, your, sip · (date): in, yours, say, day, month, monthEnd
'use strict';
E.shot('DeskCalendar', ctx => {
  const { P, lerp, eOut, eIO, css } = E;
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4, D = p.mode === 'date';
  const { hash, glow } = E.fed, A = k => at[k] ?? T + 1;
  const PX = 168, PY = 400, PW = 620, PH = 720;
  let g, sipPage, datePage, tab, spark, sparkLen = 1, ring;
  const bokeh = Array.from({ length: 16 }, (_, i) => ({ x: hash(i * 2.1) * 1080, y: 80 + hash(i * 3.7) * 560, r: 26 + hash(i * 5.3) * 60, warm: hash(i * 7.9) > .45, ph: hash(i) * 6.28 }));
  const grain = Array.from({ length: 34 }, (_, i) => ({ y: 1200 + i * 22 + hash(i) * 14, a: hash(i * 4.1) * 6.28, f: .004 + hash(i * 2.3) * .006 }));

  const sipHTML = () => {
    const pts = p.points || [], lo = Math.min(...pts), hi = Math.max(...pts);
    const xy = pts.map((v, i) => `${(i / Math.max(1, pts.length - 1)) * 480},${10 + (1 - (v - lo) / Math.max(1, hi - lo)) * 110}`).join(' ');
    return `<div style="position:absolute;left:60px;top:150px;font-weight:600;font-size:26px;letter-spacing:.18em;color:var(--sub)" class="ey">YOUR</div>
      <div style="position:absolute;left:52px;top:182px;font-weight:300;font-size:200px;letter-spacing:-.05em;line-height:1;color:var(--ink)" class="big">SIP</div>
      <div style="position:absolute;left:60px;top:420px;font-weight:500;font-size:32px;letter-spacing:-.01em;color:var(--ink)" class="sub">Nifty 50 index fund · monthly</div>
      <svg style="position:absolute;left:60px;top:500px;overflow:visible" width="480" height="140"><polyline class="spark" points="${xy}" fill="none" stroke="var(--accent)" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/></svg>
      <div style="position:absolute;left:60px;top:650px;font-weight:500;font-size:22px;letter-spacing:.08em;color:var(--sub)" class="ax">NIFTY 50 · 2026</div>`;
  };
  const dateHTML = () => `<div style="position:absolute;left:0;right:0;top:34px;height:104px;background:var(--accent);display:flex;align-items:center;justify-content:center;font-weight:650;font-size:46px;letter-spacing:.24em;color:var(--onAccent)" class="mo">${E.esc(p.month)}</div>
      <div style="position:absolute;left:0;right:0;top:150px;text-align:center;font-weight:300;font-size:360px;letter-spacing:-.05em;line-height:1;color:var(--ink)" class="day">${E.esc(String(p.day.value))}</div>
      <svg style="position:absolute;left:150px;top:160px;overflow:visible" width="320" height="350"><ellipse class="ring" cx="160" cy="180" rx="150" ry="168" fill="none" stroke="var(--loss)" stroke-width="7" stroke-linecap="round" transform="rotate(-8 160 180)"/></svg>
      <div style="position:absolute;left:0;right:0;top:520px;text-align:center;font-weight:600;font-size:26px;letter-spacing:.2em;color:var(--sub)" class="wd">${E.esc(p.weekday)}</div>
      <div style="position:absolute;left:0;right:0;top:572px;text-align:center;font-weight:600;font-size:40px;letter-spacing:-.015em;color:var(--ink)" class="nv">Next Fed vote</div>
      <div style="position:absolute;left:0;right:0;top:634px;text-align:center;font-weight:450;font-size:24px;color:var(--sub)" class="ist">${E.esc(p.note)}</div>`;
  const pageEl = (html, z) => E.el(`<div class="abs" style="left:${PX}px;top:${PY}px;width:${PW}px;height:${PH}px;z-index:${z};transform-origin:50% 0;border-radius:6px 6px 14px 14px;overflow:hidden;
      background:linear-gradient(180deg,rgb(252,250,244) 0%,rgb(240,236,226) 100%);box-shadow:0 2px 0 rgba(0,0,0,.08),0 30px 60px rgba(0,0,0,.55)">
      <div style="position:absolute;left:0;right:0;top:0;height:3px;background:repeating-linear-gradient(90deg,rgba(13,18,34,.2) 0 7px,transparent 7px 14px)"></div>${html}</div>`);

  return {
    win: [T - 0.05, N + 0.45],
    keys: D ? [[T, 478, 860, 1.02], [N + 0.4, 478, 820, 1.09]] : [[T, 478, 860, 1.0], [N + 0.4, 478, 830, 1.06]],
    fast: D ? [[A('say') - 0.02, A('say') + 0.5]] : [],
    events: D ? [T, A('yours'), A('say'), A('day'), A('month'), A('monthEnd')] : [T, A('votes'), A('move'), A('your'), A('sip')],
    capModes: [[T, N + 0.2, 'dark']],
    build() {
      [, g] = E.fed.canvas(cam);
      const wrap = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;perspective:1400px;perspective-origin:478px 300px"></div>`);
      // binding: dark bar with two brass rings, above the pages
      const bind = E.el(`<div class="abs" style="left:${PX - 10}px;top:${PY - 34}px;width:${PW + 20}px;height:44px;z-index:5;border-radius:14px;background:linear-gradient(180deg,rgb(30,26,24),rgb(12,10,9));box-shadow:0 10px 22px rgba(0,0,0,.5)">
        ${[0.3, 0.7].map(f => `<div style="position:absolute;left:${f * 100}%;top:-26px;width:26px;height:62px;margin-left:-13px;border-radius:13px;border:5px solid rgb(214,178,106);box-shadow:0 3px 6px rgba(0,0,0,.5)"></div>`).join('')}</div>`);
      sipPage = pageEl(sipHTML(), 3);
      if (D) { datePage = pageEl(dateHTML(), 2); wrap.append(datePage) }
      wrap.append(sipPage, bind);
      tab = E.el(`<div class="abs" style="left:${PX + PW - 176}px;top:${PY + 120}px;z-index:4;padding:12px 22px 12px 34px;border-radius:0 12px 12px 0;background:linear-gradient(180deg,rgb(226,190,118),rgb(186,148,78));font-weight:650;font-size:24px;letter-spacing:.12em;color:rgb(30,22,10);box-shadow:0 8px 16px rgba(0,0,0,.4)">FED VOTES</div>`);
      wrap.append(tab);
      cam.append(wrap);
      spark = sipPage.querySelector('.spark');
      if (spark) { sparkLen = spark.getTotalLength ? spark.getTotalLength() || 900 : 900; spark.style.strokeDasharray = sparkLen }
      if (D) { ring = datePage.querySelector('.ring'); ring.style.strokeDasharray = 1020 }
    },
    render(t) {
      E.fed.pull(layer, t, T, N);
      // room: dark wall, city bokeh through the window, a warm lamp from the upper right, walnut desk
      const wall = g.createLinearGradient(0, 0, 0, 1200); wall.addColorStop(0, 'rgb(16,20,30)'); wall.addColorStop(1, 'rgb(20,13,9)');
      g.fillStyle = wall; g.fillRect(0, 0, 1080, 1200);
      for (const b of bokeh) { const x = b.x + Math.sin(t * .15 + b.ph) * 12; glow(g, x, b.y, b.r, b.warm ? '255,180,96' : '120,170,255', .16 + .06 * Math.sin(t * .7 + b.ph)) }
      const desk = g.createLinearGradient(0, 1180, 0, 1920); desk.addColorStop(0, 'rgb(74,44,24)'); desk.addColorStop(.4, 'rgb(46,27,15)'); desk.addColorStop(1, 'rgb(16,10,6)');
      g.fillStyle = desk; g.fillRect(0, 1180, 1080, 740);
      g.lineWidth = 2;
      for (const l of grain) { g.strokeStyle = 'rgba(20,10,4,.35)'; g.beginPath(); for (let x = 0; x <= 1080; x += 40) { const y = l.y + Math.sin(x * l.f + l.a) * 6; x ? g.lineTo(x, y) : g.moveTo(x, y) } g.stroke() }
      g.fillStyle = 'rgba(255,214,160,.10)'; g.fillRect(0, 1180, 1080, 3);
      // block shadow, page edges under the top page, base
      g.fillStyle = 'rgba(0,0,0,.55)'; g.beginPath(); g.ellipse(PX + PW / 2 + 60, PY + PH + 70, PW * .62, 46, 0, 0, 6.283); g.fill();
      for (let k = 6; k >= 1; k--) { g.fillStyle = `rgb(${226 - k * 9},${220 - k * 9},${206 - k * 9})`; g.fillRect(PX + 4, PY + PH - 8 + k * 6, PW - 8, 6) }
      g.fillStyle = 'rgb(22,16,12)'; g.fillRect(PX - 18, PY + PH + 40, PW + 36, 34);
      // pen
      g.save(); g.translate(820, 1420); g.rotate(-0.38); g.fillStyle = 'rgb(14,18,30)'; g.fillRect(-170, -11, 300, 22); g.fillStyle = 'rgb(214,178,106)'; g.fillRect(118, -11, 46, 22); g.fillRect(-60, -14, 8, 28); g.restore();
      glow(g, 1000, 160, 1250, '255,196,120', .34);
      glow(g, PX + PW * .6, PY + 300, 620, '255,214,160', .16);
      E.fed.vignette(g, .58); E.fed.grain(g, t, .04);

      if (!D) {
        const q = s => sipPage.querySelector(s);
        E.blurIn(q('.ey'), t, A('your') - 0.02, .3, 10); E.blurIn(q('.big'), t, A('sip') - 0.03, .34, 18); E.blurIn(q('.sub'), t, A('sip') + 0.25, .3, 10);
        E.blurIn(q('.ax'), t, A('move'), .3, 0);
        if (spark) spark.style.strokeDashoffset = sparkLen * (1 - eIO(P(t, A('move'), A('move') + 1.0)));
        const k = eOut(P(t, A('votes') - 0.04, A('votes') + 0.32));
        css(tab, { opacity: String(k), transform: `translateX(${(1 - k) * 60}px)`, filter: `blur(${(1 - k) * 8}px)` });
      } else {
        css(tab, { opacity: '1' });
        // the SIP page (and its tab) lift on the rings and turn over the top
        const f = eIO(P(t, A('say') - 0.05, A('say') + 0.55));
        css(sipPage, { transform: `rotateX(${f * 172}deg)`, opacity: String(f > .55 ? 0 : 1), filter: `brightness(${1 - f * .35})` });
        css(tab, { opacity: String(1 - P(t, A('say') - 0.1, A('say') + 0.15)) });
        const q = s => datePage.querySelector(s);
        E.blurIn(q('.mo'), t, A('say') + 0.25, .3, 0);
        E.blurIn(q('.day'), t, A('day') - 0.03, .36, 26);
        E.blurIn(q('.wd'), t, A('month'), .3, 10); E.blurIn(q('.nv'), t, A('month') + 0.12, .3, 10);
        E.blurIn(q('.ist'), t, A('monthEnd') + 0.1, .3, 8);
        ring.style.strokeDashoffset = 1020 * (1 - eOut(P(t, A('monthEnd') - 0.05, A('monthEnd') + 0.55)));
      }
    },
  };
});
