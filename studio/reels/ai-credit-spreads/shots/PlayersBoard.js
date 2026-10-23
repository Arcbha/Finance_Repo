// @shot {"props": ["shock", "shockLabel", "title", "rows", "bench"], "anchors": ["in", "shock", "shockEnd", "rows", "bench"]}
// PlayersBoard — the comparison + T13 beat as a station log on certificate paper. Top: the shock reading (Nasdaq, one
// session) counts down in loss red with a short tremor glyph. Below a hairline: the sector's three largest players,
// each row's bar and figure counting on its spoken name (prices.json, never typed); the benchmark lands last as a
// faint row so the gap reads at a glance. Camera: one slow creep in.
'use strict';
E.shot('PlayersBoard', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : at.bench + 1.5;
  const RW = E.arr(at.rows), rows = p.rows, all = [...rows.map(r => r.value), p.bench.value];
  const max = Math.max(...all.map(v => Math.abs(v.pct))) || 1;
  const L = 150, R = 810, BW = 200;
  let card, shock, sv, glyph, list, bars = [], vals = [], rowEls = [], benchEl, bb, bv;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.04]],
    fast: [],
    events: [T, at.shock, at.shockEnd, ...RW, at.bench],
    build() {
      card = E.el(`<div class="abs surf" style="left:${L}px;top:380px;width:${R - L}px;height:800px;border-radius:44px"></div>`);
      shock = E.el(`<div class="abs" style="left:${L + 44}px;top:420px;width:${R - L - 88}px;height:170px">
        <div class="lbl" style="font-size:24px;letter-spacing:.12em;color:var(--sub)">${E.esc(p.shockLabel)}</div>
        <div class="abs" style="left:0;top:52px;font-size:96px;font-weight:500;letter-spacing:-.04em;color:var(--loss)"></div>
        <svg class="abs" width="230" height="90" viewBox="0 0 230 90" style="right:0;top:62px;overflow:visible"><polyline fill="none" stroke="var(--loss)" stroke-width="3.5" stroke-linejoin="round"/></svg></div>`);
      sv = shock.children[1]; glyph = shock.children[2].children[0];
      list = E.el(`<div class="abs" style="left:${L + 44}px;top:640px;width:${R - L - 88}px">
        <div style="border-top:2px solid var(--line);padding-top:26px" class="lbl"><span style="font-size:24px;letter-spacing:.12em;color:var(--sub)">${E.esc(p.title)}</span></div></div>`);
      rows.concat([p.bench]).forEach((r, j) => {
        const isB = j === rows.length;
        const el = E.el(`<div style="position:relative;height:${isB ? 92 : 104}px;margin-top:${j ? 0 : 22}px">
          <div class="abs" style="left:0;top:${isB ? 26 : 30}px;font-size:${isB ? 30 : 38}px;font-weight:${isB ? 500 : 600};letter-spacing:-.02em;color:var(${isB ? '--sub' : '--ink'})">${E.esc(r.name)}</div>
          <div class="abs" style="left:190px;top:${isB ? 40 : 38}px;height:${isB ? 14 : 30}px;width:0;border-radius:15px;background:${isB ? 'rgba(var(--inkRGB),.18)' : 'linear-gradient(90deg,var(--gainHi),var(--gain))'}"></div>
          <div class="abs" style="right:0;top:${isB ? 24 : 24}px;font-size:${isB ? 34 : 50}px;font-weight:500;letter-spacing:-.03em;color:var(${isB ? '--sub' : '--gain'})"></div></div>`);
        list.appendChild(el); rowEls.push(el); bars.push(el.children[1]); vals.push(el.children[2]);
      });
      benchEl = rowEls[rowEls.length - 1];
      cam.append(card, shock, list);
    },
    render(t) {
      const ex = E.P(t, N, N + 0.4); E.css(layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      E.blurIn(card, t, T, .32, 0); E.blurIn(shock, t, T + 0.08); E.blurIn(list.firstElementChild, t, RW[0] - 0.25, .3, 0);
      const k = E.eOut(E.P(t, at.shock, at.shockEnd)); sv.textContent = E.figAny(p.shock, k);
      // tremor glyph draws with the count, then holds
      const pts = []; for (let x = 0; x <= 230 * k; x += 5) { const a = 34 * Math.exp(-Math.pow((x - 95) / 45, 2)); pts.push(`${x},${45 + a * Math.sin(x / 6.5)}`) }
      glyph.setAttribute('points', pts.join(' '));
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
