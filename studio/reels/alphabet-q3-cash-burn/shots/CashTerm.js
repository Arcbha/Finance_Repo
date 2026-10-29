// @shot {"props": ["since", "listing", "term", "parts"], "anchors": ["in", "listed", "term"]}
// CashTerm — the re-hook: a brass year rail runs from the listing year to now ("Since it listed in 2004"), then the
// term the story turns on is written out as a sum on the boiler-room wall: cash coming in − spent on data centres,
// chips = what's left over. Years stay small (the caption already says 2004).
// props: since (figures: listing year), listing (label), term, parts [in, out, left]
// anchors: in, listed (the rail lights), term (the sum lands)
'use strict';
E.shot('CashTerm', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const { P, eOut, eIO, lerp, css, esc } = E, y0 = p.since.value, y1 = 2026, X0 = 130, X1 = 830, RY = 500;
  const xOf = y => lerp(X0, X1, (y - y0) / (y1 - y0));
  let rail, fillB, head, dot, lab, tm, rows;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 850, 1.045]],
    capModes: [[T, N, 'dark']],
    events: [T, at.listed, at.listed + 0.7, at.term, at.term + 0.13, at.term + 0.26],
    build() {
      const ticks = Array.from({ length: y1 - y0 + 1 }, (_, k) => `<div class="abs" style="left:${xOf(y0 + k) - 1}px;top:${RY - (k % 6 ? 8 : 16)}px;width:2px;height:${k % 6 ? 16 : 32}px;background:rgba(var(--accentRGB),.55)"></div>`).join('');
      const yrs = [y0, y0 + 6, y0 + 12, y0 + 18, y1].map(y => `<div class="abs" style="left:${xOf(y) - 50}px;top:${RY + 28}px;width:100px;text-align:center;font-weight:600;font-size:24px;letter-spacing:.06em;color:rgba(255,250,243,.7)">${y}</div>`).join('');
      rail = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px">
        <div class="abs" style="left:${X0}px;top:${RY - 3}px;width:${X1 - X0}px;height:6px;border-radius:3px;background:rgba(var(--accentRGB),.22)"></div>
        <div class="abs fillb" style="left:${X0}px;top:${RY - 3}px;width:0;height:6px;border-radius:3px;background:linear-gradient(90deg,var(--accent),var(--accentHi));box-shadow:0 0 18px rgba(var(--accentRGB),.8)"></div>
        ${ticks}${yrs}
        <div class="abs dot" style="left:${X0 - 14}px;top:${RY - 14}px;width:28px;height:28px;border-radius:50%;background:var(--accentHi);box-shadow:0 0 24px rgba(var(--accentRGB),1)"></div>
        <div class="abs lab" style="left:${X0}px;top:${RY - 96}px;width:720px;font-weight:600;font-size:34px;letter-spacing:-.01em;color:var(--surf0)">${esc(p.listing.replace('{y}', y0))}</div></div>`);
      fillB = rail.querySelector('.fillb'); dot = rail.querySelector('.dot'); lab = rail.querySelector('.lab');
      tm = E.el(`<div class="abs" style="left:110px;top:640px;width:740px;filter:drop-shadow(0 6px 22px rgba(0,0,0,.6))">
        <div style="font-weight:650;font-size:72px;line-height:1;white-space:nowrap;letter-spacing:-.02em;text-transform:uppercase;background-image:linear-gradient(0deg,var(--accentHi),var(--surf0) 60%);-webkit-background-clip:text;background-clip:text;color:transparent">${esc(p.term)}</div></div>`);
      head = tm.firstElementChild;
      const op = ['', '−', '='], tone = ['var(--gainHi)', 'var(--lossHi)', 'var(--surf0)'];
      rows = p.parts.map((s, i) => E.el(`<div class="abs" style="left:110px;top:${760 + i * 96}px;width:740px;display:flex;align-items:baseline;gap:22px">
        <div style="width:44px;text-align:center;font-weight:600;font-size:52px;color:var(--accentHi)">${op[i]}</div>
        <div style="font-weight:600;font-size:46px;letter-spacing:-.02em;color:${tone[i]};${i === 2 ? 'padding-bottom:6px;box-shadow:inset 0 -5px 0 rgba(var(--accentRGB),.85)' : ''}">${esc(s)}</div></div>`));
      cam.append(rail, tm, ...rows);
    },
    render(t) {
      const ex = P(t, N, N + 0.45); css(ctx.layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      E.blurIn(rail, t, T, .4, 0);
      // the rail runs from the listing year to now: 22 years in about a second and a half
      const r = eIO(P(t, at.listed, at.listed + 1.5));
      fillB.style.width = (X1 - X0) * r + 'px'; dot.style.left = (lerp(X0, X1, r) - 14) + 'px';
      E.blurIn(lab, t, at.listed, .34, 0);
      // the sum: the term first, then its three parts in quick succession
      E.blurIn(head, t, at.term, .34, 0);
      rows.forEach((el, i) => E.blurIn(el, t, at.term + 0.13 * (i + 1), .32, 0));
      // the rail steps back once the term takes the frame
      css(rail, { opacity: String(+rail.style.opacity * (1 - .45 * eOut(P(t, at.term, at.term + 0.5)))) });
    },
  };
});
