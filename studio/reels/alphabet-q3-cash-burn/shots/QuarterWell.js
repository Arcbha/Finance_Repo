// @shot {"props": ["header", "sub", "q2", "q3", "hero", "heroSub", "note"], "anchors": ["in", "zero", "q2", "q3", "hero"]}
// QuarterWell — every quarter since the listing as one lamp above a drawn ZERO line (all the same height: the
// fact is "above zero", not how far). The second-last lamp flips red and drops below the line; the last one drops
// deeper — those two are drawn to scale with each other from the 8-K figures. The hero lands on 'deeper'.
// props: header, sub, q2 [label, chip, figures], q3 [label, figures], hero (figures), heroSub, note
// anchors: in, zero (line draws), q2 (first red), q3 (second red), hero (figure lands)
'use strict';
E.shot('QuarterWell', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const { P, eOut, eIO, lerp, css, esc } = E, n = 89, X0 = 122, X1 = 848, Z = 860, UP = 120, DEEP = 300;
  const dQ3 = DEEP, dQ2 = DEEP * Math.abs(p.q2[2].value) / Math.abs(p.q3[1].value);
  const H = p.hero, money = (v, k) => (v < 0 ? '−' : '') + '$' + (Math.abs(v) * k).toFixed(1);
  let bars, line, zl, hd, q2l, q3l, hero, hv, hs, note;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 880, 1.04]],
    capModes: [[T, N, 'dark']],
    events: [T, T + 0.35, at.zero, at.q2, at.q2 + 0.1, at.q3, at.q3 + 0.9, at.q3 + 1.7, at.hero, at.hero + 0.4],
    build() {
      hd = E.el(`<div class="abs" style="left:110px;top:282px;width:740px">
        <div style="font-weight:650;font-size:52px;letter-spacing:-.01em;text-transform:uppercase;color:var(--surf0)">${esc(p.header)}</div>
        <div style="margin-top:10px;font-weight:500;font-size:30px;color:rgba(255,250,243,.72)">${esc(p.sub)}</div></div>`);
      // the latest two quarters stand apart (wider lamps at the right) so their drop reads at a glance
      const xk = k => k < n - 2 ? X0 + k * (750 - X0) / (n - 3) : k === n - 2 ? 800 : 840, wk = k => k < n - 2 ? 5 : 26;
      bars = Array.from({ length: n }, (_, k) => E.el(`<div class="abs" style="left:${xk(k) - wk(k) / 2}px;width:${wk(k)}px;border-radius:${k < n - 2 ? 3 : 8}px"></div>`));
      line = E.el(`<div class="abs" style="left:${X0 - 12}px;top:${Z - 2}px;height:4px;width:0;background:var(--surf0);box-shadow:0 0 16px rgba(255,255,255,.7)"></div>`);
      zl = E.el(`<div class="abs" style="left:${X0 - 12}px;top:${Z + 14}px;font-weight:650;font-size:26px;letter-spacing:.14em;color:var(--surf0)">ZERO</div>`);
      q2l = E.el(`<div class="abs" style="left:440px;top:610px;width:400px;text-align:right">
        <div style="font-weight:600;font-size:26px;letter-spacing:.04em;color:rgba(255,250,243,.75)">${esc(p.q2[0])}</div>
        <div style="margin-top:4px;font-weight:650;font-size:38px;letter-spacing:-.01em;color:var(--lossHi)">${esc(p.q2[1])}</div></div>`);
      hero = E.el(`<div class="abs" style="left:110px;top:930px;width:760px;filter:drop-shadow(0 6px 26px rgba(0,0,0,.65))">
        <div style="display:flex;align-items:baseline;gap:18px"><div class="d" style="font-weight:600;font-size:150px;background-image:linear-gradient(0deg,var(--accentHi),var(--lossHi) 40%,var(--surf0) 100%);-webkit-background-clip:text;background-clip:text;color:transparent"></div>
        <div style="font-weight:600;font-size:56px;letter-spacing:-.02em;color:var(--surf0)">billion</div></div>
        <div style="margin-top:14px;display:flex;gap:16px;align-items:baseline"><span style="font-weight:600;font-size:28px;color:rgba(255,250,243,.75)">${esc(p.q3[0])}</span><span style="font-weight:650;font-size:34px;color:var(--lossHi)">${esc(p.heroSub)}</span></div></div>`);
      hv = hero.querySelector('.d'); hs = hero.children[1];
      note = E.el(`<div class="abs" style="left:110px;top:1180px;width:740px;font-weight:500;font-size:24px;line-height:1.25;color:rgba(255,250,243,.7)">${String(p.note).split(' · ').map(x => `<span>${esc(x)}</span>`).join('<span> · </span>')}</div>`);   // one span per phrase: each reads on its own
      cam.append(hd, ...bars, line, zl, q2l, hero, note);
    },
    render(t) {
      const ex = P(t, N, N + 0.45); css(ctx.layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      E.blurIn(hd, t, T, .36, 0);
      const r2 = eIO(P(t, at.q2, at.q2 + 0.5)), r3 = lerp(0, .82, eIO(P(t, at.q3, at.q3 + 1.6))) + .18 * eOut(P(t, at.hero - 0.1, at.hero + 0.35));
      bars.forEach((b, k) => {
        const on = eOut(P(t, T + 0.05 + k * 0.007, T + 0.25 + k * 0.007));
        let up = UP * on, dn = 0, red = 0;
        if (k === n - 2) { up = UP * on * (1 - r2); dn = dQ2 * r2; red = r2 }
        if (k === n - 1) { up = UP * on * (1 - Math.min(1, r3 * 3)); dn = dQ3 * r3; red = Math.min(1, r3 * 3) }
        const flick = .82 + .18 * Math.sin(t * 3 + k * 1.7);
        css(b, { top: (Z - up) + 'px', height: (up + dn) + 'px', opacity: String(on),
          background: red > .5 ? 'linear-gradient(180deg,var(--lossHi),var(--loss) 70%,var(--accent))' : `linear-gradient(180deg,var(--gainHi),var(--gain))`,
          boxShadow: red > .5 ? `0 0 ${22 + 8 * Math.sin(t * 5)}px rgba(var(--lossRGB),.9)` : `0 0 10px rgba(var(--gainRGB),${.55 * flick})` });
      });
      line.style.width = (X1 - X0 + 24) * eIO(P(t, at.zero, at.zero + 0.4)) + 'px';
      E.blurIn(zl, t, at.zero + 0.2, .3, 0);
      E.blurIn(q2l, t, at.q2 + 0.1, .32, 0);
      // the hero counts on 'deeper' and settles before anything moves the camera (T7)
      const k = eOut(P(t, at.hero, at.hero + 0.38));
      hv.textContent = money(H.value, k);
      E.blurIn(hero, t, at.hero - 0.02, .3, 0); E.blurIn(hs, t, at.hero + 0.1, .3, 0);
      E.blurIn(note, t, T + 0.15, .4, 0);
    },
  };
});
