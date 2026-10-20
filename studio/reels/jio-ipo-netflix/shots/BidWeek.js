// @shot {"props": ["month", "days", "anchorTag", "retailTag", "lotLabel", "lot"], "anchors": ["in", "bid", "retail", "lotIn", "days"]}
// BidWeek — the open loop pays off: the week as five day tiles. The anchor day gets its tag and fills on "bid";
// a retail bracket opens under the last three days, the lot ticket from earlier drops into it, and the three days
// light one by one on their spoken dates.
// props: month (micro), days [{d, wd}] ×5, anchorTag, retailTag, lotLabel, lot (figures:KEY) · anchors: days[] (3, one per lit day)
'use strict';
E.shot('BidWeek', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const DW = 148, GAP = 19, X0 = 70, Y0 = 660, DH = 210;
  const DAYS = E.arr(at.days);
  let mon, tiles = [], aTag, br, rTag, lot;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.07]],
    fast: [[T, T + 0.3]],
    events: [T, at.bid, at.retail, at.lotIn, ...DAYS],
    build() {
      mon = E.el(`<div class="abs" style="left:${X0}px;top:${Y0 - 170}px;color:var(--sub);font-weight:600;font-size:24px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.month)}</div>`);
      cam.append(mon);
      p.days.forEach((d, i) => {
        const el = E.el(`<div class="abs surf" style="left:${X0 + i * (DW + GAP)}px;top:${Y0}px;width:${DW}px;height:${DH}px;border-radius:30px"></div>`);
        const wd = E.el(`<div class="abs" style="left:0;width:${DW}px;top:34px;text-align:center;font-weight:600;font-size:24px;letter-spacing:.12em;text-transform:uppercase;color:var(--sub)">${E.esc(d.wd)}</div>`);
        const dd = E.el(`<div class="abs d" style="left:0;width:${DW}px;top:76px;text-align:center;font-weight:450;font-size:92px;letter-spacing:-.04em;line-height:1;color:var(--ink)">${E.esc(d.d)}</div>`);
        el.append(wd, dd); cam.append(el); tiles.push({ el, wd, dd });
      });
      aTag = E.el(`<div class="abs" style="left:${X0}px;top:${Y0 - 100}px;padding:14px 26px;border-radius:40px;background:var(--ink);color:var(--surf0);font-weight:600;font-size:30px;white-space:nowrap">${E.esc(p.anchorTag)}</div>`);
      const bx = X0 + 2 * (DW + GAP), bw = 3 * DW + 2 * GAP;
      br = E.el(`<div class="abs" style="left:${bx}px;top:${Y0 + DH + 26}px;width:${bw}px;height:34px;border:4px solid var(--accent);border-top:none;border-radius:0 0 22px 22px;box-sizing:border-box"></div>`);
      rTag = E.el(`<div class="abs" style="left:${bx}px;width:${bw}px;top:${Y0 + DH + 80}px;text-align:center;color:var(--accentText);font-weight:600;font-size:34px">${E.esc(p.retailTag)}</div>`);
      lot = E.el(`<div class="abs surf" style="left:${bx + bw / 2 - 190}px;top:${Y0 + DH + 150}px;width:380px;height:120px;border-radius:30px;display:flex;align-items:center;gap:22px;padding:0 30px;box-sizing:border-box"></div>`);
      lot.append(E.el(`<div style="width:56px;height:56px;border-radius:12px;background:var(--accent);flex:none"></div>`));
      const tx = E.el(`<div style="display:flex;flex-direction:column"></div>`);
      tx.append(E.el(`<div style="color:var(--sub);font-weight:600;font-size:22px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.lotLabel)}</div>`));
      tx.append(E.el(`<div class="d" style="color:var(--ink);font-weight:500;font-size:46px;letter-spacing:-.03em;line-height:1.1">${E.esc(E.figAny(p.lot, 1))}</div>`));
      lot.append(tx);
      cam.append(aTag, br, rTag, lot);
    },
    render(t) {
      E.blurIn(mon, t, T, .3, 10);
      tiles.forEach((o, i) => {
        E.blurIn(o.el, t, T + 0.04 * i, .32, 18);
        let fill = 0, mode = null;
        if (i === 0) { fill = E.eOut(E.P(t, at.bid, at.bid + 0.3)); mode = 'ink'; }
        if (i >= 2) { const d0 = DAYS[i - 2]; fill = E.eOut(E.P(t, d0, d0 + 0.28)); mode = 'accent'; }
        if (mode && fill > 0) {
          E.css(o.el, { background: fill > 0.5 ? `var(--${mode})` : '', transform: `scale(${1 + 0.06 * Math.sin(Math.PI * fill)})` });
          E.css(o.dd, { color: fill > 0.5 ? (mode === 'ink' ? 'var(--surf0)' : 'var(--onAccent)') : 'var(--ink)' });
          E.css(o.wd, { color: fill > 0.5 ? (mode === 'ink' ? 'rgba(255,255,255,.7)' : 'rgba(255,255,255,.8)') : 'var(--sub)' });
        }
      });
      E.blurIn(aTag, t, T + 0.08, .3, 12);
      const bo = E.eOut(E.P(t, at.retail, at.retail + 0.35));
      E.css(br, { opacity: bo, transform: `scaleX(${0.3 + 0.7 * bo})` });
      E.blurIn(rTag, t, at.retail + 0.05, .3, 10);
      // the lot ticket drops into the bracket (from above, settling down)
      const lk = E.P(t, at.lotIn - 0.1, at.lotIn + 0.3);
      E.css(lot, { opacity: E.eOut(lk), transform: `translateY(${(1 - E.eOut(lk)) * -60}px) rotate(${(1 - E.eOut(lk)) * -6}deg)`, filter: `blur(${(1 - E.eOut(lk)) * 10}px)` });
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N, N + 0.42);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 14 + out * 16}px)` });
    },
  };
});
