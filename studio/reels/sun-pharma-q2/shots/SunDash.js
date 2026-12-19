// @shot {"props": ["mode", "sales", "india", "us", "net"], "anchors": ["in", "land"]}
// The results dashboard (the reel's repeatable app screen): four stacked tiles in a tall phone window.
// mode "sales": only Sales is live — its value ticks on the 0.40 s grid (spec d) from last year to this quarter and
//   lands on the spoken figure with the green pill; the other tiles wait as grey placeholders.
// mode "us": Sales, India and Net profit are filled; the US tile fills on "US", then on the figure flips red and its
//   bar shrinks from last year's length to this quarter's (E.bez(.24,.26,.18,1), 0.4 s).
'use strict';
E.shot('SunDash', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, L = at.land, us = p.mode === 'us';
  const ticks = [L - 1.2, L - 0.8, L - 0.4, L];
  let win, tiles = {}, hl;
  const ROWS = [['sales', 'Sales', p.sales, S.cr], ['india', 'India sales', p.india, S.cr], ['us', 'US sales', p.us, v => '$' + Math.round(v) + 'M'], ['net', 'Net profit', p.net, S.cr]];
  return {
    win: [T, N],
    events: us ? [T, T + 0.3, L, L + 0.1, L + 0.5] : [T, ...ticks, L + 0.1],
    build() {
      const scr = S.screen(cam, S.PEACH);
      const ph = S.phone(scr, 'Results', 'Results'); win = ph.win;
      const b = ph.body;
      b.append(E.el(`<div class="abs" style="left:0;top:4px;display:flex;align-items:center;gap:18px">${S.logo('logo-sun-pharma', 70, 70, '50% 50%')}<div><div style="font-weight:600;font-size:32px;color:${S.INK}">Sun Pharma</div><div style="margin-top:2px;font-weight:500;font-size:24px;color:${S.GREY}">Jul–Sep 2026 · vs last year</div></div></div>`));
      ROWS.forEach(([k, lab, f, fmt], i) => {
        const el = E.el(`<div data-asset="dash-tile" class="abs" style="left:0;top:${118 + i * 196}px;width:652px;height:176px;border-radius:22px;background:#fff;box-shadow:inset 0 0 0 1.5px #efe7e0;padding:22px 26px;box-sizing:border-box">
          <div class="lab" style="position:relative;display:inline-block;font-weight:500;font-size:26px;color:${S.GREY}">${lab}</div>
          <div style="display:flex;align-items:center;gap:20px;margin-top:10px"><div class="v" style="font-weight:600;font-size:58px;letter-spacing:-.03em;color:#cfc8c1;line-height:1.1">—</div><div class="pl" style="opacity:0">${k === 'net' ? S.pill0(S.chg(f), 28) : S.pill(S.chg(f), 28)}</div></div>
          <div class="bar" style="position:absolute;left:26px;bottom:20px;height:10px;width:600px;border-radius:5px;background:#efe9e3;transform-origin:0 50%"></div></div>`);
        b.append(el); tiles[k] = { el, v: el.querySelector('.v'), pl: el.querySelector('.pl'), bar: el.querySelector('.bar'), lab: el.querySelector('.lab'), f, fmt };
      });
    },
    render(t) {
      E.frame.sub = 'dark';
      css(win, { transform: `scale(${E.lerp(1.04, 1, S.settle(P(S.q(t - T), 0, 0.13)))})`, transformOrigin: '50% 30%' });
      const fill = (x, txt, col, bar) => { x.v.textContent = txt; x.v.style.color = col; x.bar.style.background = bar };
      if (!us) {
        const x = tiles.sales, k = ticks.reduce((a, c, i) => t >= c ? i + 1 : a, 0);
        fill(x, k ? x.fmt(E.lerp(x.f.prev, x.f.value, k / ticks.length)) : x.fmt(x.f.prev), S.INK, S.INK);
        x.bar.style.transform = `scaleX(${E.lerp(x.f.prev / x.f.value, 1, k / ticks.length) * 0.9})`;
        x.pl.style.opacity = t >= L ? 1 : 0;
        x.el.style.boxShadow = `inset 0 0 0 3px ${S.INK}`;
        x.lab.style.background = `linear-gradient(transparent 55%,${S.YEL} 55%) no-repeat 0 0/${E.eOut(P(t, L, L + 0.3)) * 100}% 100%`;
      } else {
        ['sales', 'india', 'net'].forEach(k => { const x = tiles[k]; fill(x, x.fmt(x.f.value), k === 'net' ? S.RED : S.INK, k === 'net' ? S.RED : S.INK); x.pl.style.opacity = 1; x.el.style.opacity = 0.45; x.bar.style.transform = 'scaleX(.9)' });
        const x = tiles.us, on = t >= T + 0.3, red = t >= L;
        fill(x, on ? x.fmt(x.f.value) : '—', red ? S.RED : on ? S.INK : '#cfc8c1', red ? S.RED : S.INK);
        x.pl.style.opacity = red ? 1 : 0;
        x.el.style.background = red ? '#fff4f2' : '#fff';
        x.el.style.boxShadow = `inset 0 0 0 3px ${red ? S.RED : S.INK}`;
        x.bar.style.transform = `scaleX(${0.9 * E.lerp(1, 1 + S.chg(x.f) / 100, S.land(P(t, L + 0.1, L + 0.5)))})`;
        x.bar.style.opacity = on ? 1 : 0;
      }
    },
  };
});
