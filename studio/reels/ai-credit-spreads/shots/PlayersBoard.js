// @shot {"props": ["shock", "shockLabel", "title", "rows", "bench"], "anchors": ["in", "shock", "shockEnd", "rows", "bench"]}
// PlayersBoard — the comparison + T13 beat as a station log on certificate paper. Opens as a compact reading card at
// the optical centre: the shock (Nasdaq, one session) large and centred, a hairline trace under it that throws a
// tremor as the figure counts down in loss red. On the first player's name the card morphs: the reading tucks into
// the header and the card grows one row at a time as the sector's three largest players land (bars + % counting on
// their names, prices.json, never typed); the benchmark lands last as a faint row. Values sit in a fixed column, the
// longest bar stops 24 px short of it. Camera: one slow creep in.
'use strict';
E.shot('PlayersBoard', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : at.bench + 1.5;
  const RW = E.arr(at.rows), rows = p.rows, all = [...rows.map(r => r.value), p.bench.value];
  const max = Math.max(...all.map(v => Math.abs(v.pct))) || 1;
  const L = 150, R = 810, CX = 478;
  const NAMEW = 172, VX = 392, VW = 180, BW = VX - 24 - NAMEW;   // fixed value column; bars end 24 px before it
  const M0 = RW[0] - 0.32, M1 = RW[0] + 0.12;                     // the morph: compact reading → board
  // card bottom per stage (header, each row, bench) — grows as rows land
  const STEP = [[RW[0], 860], [RW[1], 964], [RW[2], 1068], [at.bench, 1180]];
  let card, lab, fig, svg, glyph, list, bars = [], vals = [], rowEls = [];
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.04]],
    fast: [],
    events: [T, at.shock, at.shockEnd, M0, ...RW, at.bench],
    build() {
      card = E.el(`<div class="abs surf" style="left:${L}px;top:640px;width:${R - L}px;height:440px;border-radius:44px"></div>`);
      lab = E.el(`<div class="abs lbl" style="left:0;top:0;font-size:24px;letter-spacing:.12em;color:var(--sub);white-space:nowrap">${E.esc(p.shockLabel)}</div>`);
      fig = E.el(`<div class="abs d" style="left:0;top:0;font-size:150px;font-weight:500;letter-spacing:-.045em;line-height:1;color:var(--loss);white-space:nowrap;transform-origin:0 0"></div>`);
      svg = E.el(`<svg class="abs" width="300" height="90" viewBox="0 0 300 90" style="left:0;top:0;overflow:visible;transform-origin:0 0"><polyline fill="none" stroke="var(--loss)" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/></svg>`);
      glyph = svg.children[0];
      list = E.el(`<div class="abs" style="left:${L + 44}px;top:640px;width:${R - L - 88}px">
        <div style="border-top:2px solid var(--line);padding-top:26px" class="lbl"><span style="font-size:24px;letter-spacing:.12em;color:var(--sub)">${E.esc(p.title)}</span></div></div>`);
      rows.concat([p.bench]).forEach((r, j) => {
        const isB = j === rows.length;
        const el = E.el(`<div style="position:relative;height:${isB ? 92 : 104}px;margin-top:${j ? 0 : 22}px">
          <div class="abs" style="left:0;top:${isB ? 26 : 30}px;font-size:${isB ? 30 : 38}px;font-weight:${isB ? 500 : 600};letter-spacing:-.02em;color:var(${isB ? '--sub' : '--ink'})">${E.esc(r.name)}</div>
          <div class="abs" style="left:${NAMEW}px;top:${isB ? 40 : 38}px;height:${isB ? 14 : 30}px;width:0;border-radius:15px;background:${isB ? 'rgba(var(--inkRGB),.18)' : 'linear-gradient(90deg,var(--gainHi),var(--gain))'}"></div>
          <div class="abs" style="left:${VX}px;width:${VW}px;text-align:right;top:${isB ? 26 : 26}px;font-size:${isB ? 32 : 46}px;font-weight:500;letter-spacing:-.03em;color:var(${isB ? '--sub' : '--gain'})"></div></div>`);
        list.appendChild(el); rowEls.push(el); bars.push(el.children[1]); vals.push(el.children[2]);
      });
      cam.append(card, lab, fig, svg, list);
    },
    render(t) {
      const ex = E.P(t, N, N + 0.4); E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      const m = E.eIO(E.P(t, M0, M1));
      // card: compact reading (640–1080, centred on the optical centre) → board top 380, bottom growing per stage
      let bot = E.lerp(1080, STEP[0][1], m);
      for (let j = 1; j < STEP.length; j++) bot += (STEP[j][1] - STEP[j - 1][1]) * E.eIO(E.P(t, STEP[j][0] - 0.15, STEP[j][0] + 0.3));
      const top = E.lerp(640, 380, m);
      E.css(card, { top: top + 'px', height: (bot - top) + 'px' }); E.blurIn(card, t, T, .32, 0);
      // reading: centred and large → tucked into the header
      fig.textContent = E.figAny(p.shock, E.eOut(E.P(t, at.shock, at.shockEnd)));   // set before measuring (stills render one frame cold)
      const lw = lab.offsetWidth, fw = fig.offsetWidth, sc = E.lerp(1, 96 / 150, m);
      E.css(lab, { left: E.lerp(CX - lw / 2, L + 44, m) + 'px', top: E.lerp(690, 420, m) + 'px' }); E.blurIn(lab, t, T + 0.06, .32, 0);
      E.css(fig, { left: E.lerp(CX - fw / 2, L + 44, m) + 'px', top: E.lerp(752, 472, m) + 'px', transform: `scale(${sc})`,
        opacity: E.eOut(E.P(t, at.shock - 0.12, at.shock + 0.18)), filter: `blur(${(1 - E.P(t, at.shock - 0.12, at.shock + 0.18)) * 10}px)` });
      E.css(svg, { left: E.lerp(CX - 150, R - 44 - 230, m) + 'px', top: E.lerp(940, 482, m) + 'px' });
      { const ss = E.lerp(1, 230 / 300, m); svg.setAttribute('width', (300 * ss).toFixed(1)); svg.setAttribute('height', (90 * ss).toFixed(1)) }   // size, not transform: blurIn owns transform
      E.blurIn(svg, t, T + 0.1, .32, 0);
      // trace: a calm hairline drawing until the figure is spoken, then one tremor that grows with the count and holds
      const draw = E.eOut(E.P(t, T + 0.1, T + 0.9)), k = E.eOut(E.P(t, at.shock, at.shockEnd)), pts = [];
      for (let x = 0; x <= 300 * draw; x += 5) {
        const jit = Math.sin(x * 1.7 + t * 9) * 1.2 * (1 - k);
        const a = 34 * k * Math.exp(-Math.pow((x - 150) / 55, 2));
        pts.push(`${x},${(45 + jit + a * Math.sin(x / 6.5)).toFixed(1)}`);
      }
      glyph.setAttribute('points', pts.join(' '));
      E.blurIn(list.firstElementChild, t, RW[0] - 0.25, .3, 0);
      rows.concat([p.bench]).forEach((r, j) => {
        const t0 = j < rows.length ? RW[j] : at.bench, t1 = t0 + (j < rows.length ? 0.55 : 0.45);
        const c = E.eOut(E.P(t, t0, t1));
        E.blurIn(rowEls[j], t, t0 - 0.12, .3, 0);
        bars[j].style.width = (BW * Math.abs(r.value.pct) / max * c) + 'px';
        vals[j].textContent = E.figAny(r.value, c);
      });
    },
  };
});
