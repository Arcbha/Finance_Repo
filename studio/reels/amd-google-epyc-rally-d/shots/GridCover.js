// @shot {"props": ["fig"], "anchors": ["in", "amd", "in2", "your", "nasdaq", "fund", "it", "just", "jumped", "thirteen", "percent", "exit", "google", "until"]}
// GridCover — editorial-swiss hook (0 – ~5.1 s). A magazine cover in motion: a strict 12-column grid of grey rules
// draws itself, AMD sits in its cell as the masthead, a deck line builds word by word, a cell closes round AMD on
// "fund"; empty figure cells open on "jumped" and the digits of +13.3% roll once into their own cells on "thirteen"
// (whole in 0.13 s, never a count-up), bleeding off the right edge. Chartreuse arrives late and owns only the figure.
// Exit = regrid: the twelve columns glide into a two-column spread, the masthead shrinks to the right column head and
// the giant figure shrinks into that column as its folio; the elements stay on as the second frames' spread.
'use strict';
E.shot('GridCover', ctx => {
  const { props: p, at, cam } = ctx, S = E.SW, L = S.L, CW = S.CW;
  const UNTIL = at.until || (at.google + 4.6);
  const X0 = at.exit;                                   // regrid starts
  // house curves (studio/TRANSITIONS.md) — one per property
  const expo = E.bez(.16, 1, .3, 1), land = E.bez(.08, .55, .2, 1), heavy = E.bez(.65, 0, .3, 1), soft = E.bez(.2, 0, 0, 1),
    std = E.bez(.4, 0, .2, 1), sym = E.bez(.54, 0, .44, 1), exitIn = E.bez(.5, 0, .8, .4), wipe = E.bez(.25, .8, .25, 1),
    op = E.bez(.4, 0, .2, 1);
  const P = E.P, lerp = E.lerp;
  const figStr = String((p.fig && p.fig.display) || E.figAny(p.fig, 1));   // "+13.3%" from prices.json figures (never typed)
  // ---- grid ----
  const VX = Array.from({ length: 13 }, (_, i) => L + i * CW);
  const VT = [-.06, .03, .08, .17, .2, .29, .36, .41, .5, .55, .67, .73, .86];          // irregular lead + reactions
  const VTX = VX.map((x, i) => i === 0 ? 70 : i < 6 ? 70 : i === 6 ? 540 : 1010);      // regrid targets: 2-col spread
  const VTA = VX.map((x, i) => (i === 0 || i === 6 || i === 12) ? 1 : 0);
  const HY = [250, 655, 990, 1420, 1500], HT = [.1, .62, 2.4, 3.12, 1.05], HTY = [250, 470, 1060, 1420, 1500], HTA = [1, 1, 1, 0, 1];
  // ---- figure cells ----
  const FS = 330, FX = 28, FY = 1010, CH = 404;
  const em = ch => ch === '+' ? .57 : ch === '.' ? .27 : ch === '%' ? .8 : ch === '−' || ch === '-' ? .57 : .585;
  const chars = [...figStr], cellW = chars.map(c => em(c) * FS);
  const cellX = cellW.map((_, i) => cellW.slice(0, i).reduce((a, b) => a + b, 0)), TOTW = cellW.reduce((a, b) => a + b, 0);
  const CE = [.74, .81, .9, .97, 1.08, 1.16], CT = [2.55, 2.63, 2.7, 2.755, 2.8, 2.84], ROFF = [0, .03, .05, .08, .1, .13];
  // spread targets (shared with SpreadPick)
  const MAST_T = { x: 562, y: 316, s: .4 }, FIG_T = { x: 566, y: 452, s: .27 };
  let grid, vr = [], hr = [], mast, mastIn, deck, dws = [], box, sides = [], date, dps = [], idx, i01, i02, tick, tps = [], lab, labIn, row, frames = [], gl = [], gs = [];
  const roll = (el, k, from = -110) => { el.style.transform = `translateY(${(1 - k) * from}%)` };
  return {
    z: 5,
    win: [-1e9, UNTIL + .35],
    keys: [[0, 478, 860, 1.0], [X0, 478, 860, 1.022]],
    fast: [],
    events: [0, .12, .3, .58, .74, 1.08, at.in2, at.your, at.nasdaq, at.fund, 1.99, 2.4, 2.47, at.jumped, 3.12, at.thirteen, at.percent, X0, X0 + .56, at.google],
    build() {
      grid = E.el(`<div class="abs" data-asset="column-grid" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      VX.forEach((x, i) => { const d = E.el(`<div class="abs" style="left:${x}px;top:0;width:1px;height:1920px;background:rgba(${S.greyRGB},.34);transform-origin:50% ${i % 2 ? '100%' : '0'}"></div>`); grid.append(d); vr.push(d) });
      HY.forEach((y, i) => { const d = E.el(`<div class="abs" style="left:0;top:${y}px;width:1080px;height:1px;background:rgba(${S.greyRGB},.34);transform-origin:${i === 3 ? '100%' : '0'} 50%"></div>`); grid.append(d); hr.push(d) });
      // index mark 01 → 02 (rolls in place in its own cell)
      idx = E.el(`<div class="abs" data-asset="index-mark" style="left:${L + 2}px;top:262px;width:70px;height:40px;overflow:hidden;font:600 30px/40px ${S.face};color:${S.type};letter-spacing:.02em"></div>`);
      i01 = E.el(`<div class="abs" style="left:0;top:0">01</div>`); i02 = E.el(`<div class="abs" style="left:0;top:0">02</div>`); idx.append(i01, i02);
      // dateline (each part rolls in its own cell)
      date = E.el(`<div class="abs" data-asset="dateline" style="left:${L + 3 * CW + 4}px;top:262px;height:40px;white-space:nowrap;font:500 30px/40px ${S.face};color:${S.grey};letter-spacing:.06em"></div>`);
      ['MON', '09', 'NOV', '2026'].forEach(w => { const m = E.el(`<span style="display:inline-block;overflow:hidden;height:40px;vertical-align:top;margin-right:.42em"><span style="display:inline-block">${w}</span></span>`); date.append(m); dps.push(m.firstChild) });
      // ticker code
      tick = E.el(`<div class="abs" data-asset="ticker-code" style="left:${L + 8 * CW + 4}px;top:262px;height:40px;white-space:nowrap;font:600 30px/40px ${S.face};color:${S.type};letter-spacing:.04em"></div>`);
      ['NASDAQ:', 'AMD'].forEach(w => { const m = E.el(`<span style="display:inline-block;overflow:hidden;height:40px;vertical-align:top;margin-right:.3em"><span style="display:inline-block">${w}</span></span>`); tick.append(m); tps.push(m.firstChild) });
      // masthead AMD
      mast = E.el(`<div class="abs" data-asset="amd-masthead" style="left:${L - 10}px;top:318px;transform-origin:0 0;white-space:nowrap"></div>`);
      mastIn = E.el(`<div style="font:700 300px/300px ${S.face};letter-spacing:-.045em;color:${S.type}">AMD</div>`); mast.append(mastIn);
      // the fund cell that closes round AMD
      box = E.el(`<div class="abs" data-asset="fund-cell" style="left:${L - 8}px;top:300px;width:${9 * CW + 8}px;height:340px"></div>`);
      const sd = [['left:0;top:0;width:100%;height:2px', '0 50%'], ['right:0;top:0;width:2px;height:100%', '50% 0'], ['left:0;bottom:0;width:100%;height:2px', '100% 50%'], ['left:0;top:0;width:2px;height:100%', '50% 100%']];
      sd.forEach(([st, o]) => { const d = E.el(`<div class="abs" style="${st};background:rgba(${S.typeRGB},.78);transform-origin:${o}"></div>`); box.append(d); sides.push(d) });
      // deck line, subtitle size, word by word
      deck = E.el(`<div class="abs" data-asset="deck-line" style="left:${L}px;top:684px;white-space:nowrap;font:500 50px/62px ${S.face};color:${S.type};letter-spacing:-.01em"></div>`);
      ['In', 'your', 'Nasdaq-100', 'fund.'].forEach((w, j) => { const m = E.el(`<span style="display:inline-block;overflow:hidden;height:64px;vertical-align:top;margin-right:.26em"><span style="display:inline-block;${j === 1 ? 'font-weight:700' : ''}">${w}</span></span>`); deck.append(m); dws.push(m.firstChild) });
      // basis label above the figure
      lab = E.el(`<div class="abs" data-asset="basis-label" style="left:${L}px;top:944px;height:40px;overflow:hidden;white-space:nowrap"></div>`);
      labIn = E.el(`<div style="font:500 30px/40px ${S.face};color:${S.grey};letter-spacing:.06em">FRI → MON CLOSE</div>`); lab.append(labIn);
      // figure cells: each glyph in its own masked cell, a white layer and a chartreuse layer
      row = E.el(`<div class="abs" data-asset="gain-figure" style="left:${FX}px;top:${FY}px;width:${TOTW}px;height:${CH}px;transform-origin:0 50%"></div>`);
      chars.forEach((c, j) => {
        const cell = E.el(`<div class="abs" style="left:${cellX[j]}px;top:0;width:${cellW[j]}px;height:${CH}px;overflow:hidden"></div>`);
        const fr = E.el(`<div class="abs" style="left:0;top:0;right:0;bottom:0;border:1px solid rgba(${S.greyRGB},.6);border-right-width:${j === chars.length - 1 ? 1 : 0}px"></div>`);
        const gw = E.el(`<div class="abs" style="left:0;top:0;width:100%;height:100%;text-align:center;font:600 ${FS}px/${CH}px ${S.face};font-variant-numeric:tabular-nums;color:${S.type};letter-spacing:-.02em">${E.esc(c)}</div>`);
        const gc = E.el(`<div class="abs" style="left:0;top:0;width:100%;height:100%;text-align:center;font:600 ${FS}px/${CH}px ${S.face};font-variant-numeric:tabular-nums;color:${S.sig};letter-spacing:-.02em">${E.esc(c)}</div>`);
        cell.append(fr, gw, gc); row.append(cell); frames.push(fr); gl.push(gw); gs.push(gc);
      });
      cam.append(grid, box, mast, idx, date, tick, deck, lab, row);
      ctx.morphEls = { mast, row };
    },
    render(t) {
      const g = sym(P(t, X0, X0 + .6));                                  // regrid progress (rules)
      const gPos = heavy(P(t, X0, X0 + .56)), gSc = soft(P(t, X0, X0 + .72));  // position / scale curves
      // rules: draw on, then glide into the spread
      vr.forEach((d, i) => {
        const k = expo(P(t, VT[i], VT[i] + .62));
        const a = lerp(1, VTA[i], g);
        E.css(d, { transform: `translateX(${lerp(VX[i], VTX[i], g) - VX[i]}px) scaleY(${k})`, opacity: a });
      });
      hr.forEach((d, i) => {
        const k = expo(P(t, HT[i], HT[i] + (i === 3 ? .34 : .55)));
        E.css(d, { transform: `translateY(${lerp(HY[i], HTY[i], g) - HY[i]}px) scaleX(${k})`, opacity: lerp(1, HTA[i], g) });
      });
      // index 01 → 02
      roll(i01, wipe(P(t, .1, .32)));
      const sw = wipe(P(t, at.google - .06, at.google + .18));
      if (sw > 0) { i01.style.transform = `translateY(${sw * 110}%)`; }
      roll(i02, sw);
      // dateline + ticker: each part rolls in its cell; ticker leaves on the regrid, dateline dims
      [.22, .3, .37, .47].forEach((tt, j) => roll(dps[j], wipe(P(t, tt, tt + .2))));
      E.css(date, { opacity: lerp(1, .55, op(P(t, X0, X0 + .3))) });
      [.58, .645].forEach((tt, j) => roll(tps[j], wipe(P(t, tt, tt + .2))));
      E.css(tick, { opacity: 1 - exitIn(P(t, X0, X0 + .26)) });
      // masthead: mask wipe left → right while it slides exactly one column; then shrinks to the right column head
      const mk = expo(P(t, -.1, .27));
      E.css(mastIn, { clipPath: `inset(-20px ${(1 - mk) * 100}% -20px 0)`, transform: `translateX(${-(1 - mk) * CW}px)` });
      E.css(mast, { transform: `translate(${(MAST_T.x - (L - 10)) * gPos}px, ${(MAST_T.y - 318) * gPos}px) scale(${lerp(1, MAST_T.s, gSc)})` });
      // fund cell closes on "fund", leaves on the regrid
      const F = at.fund + .02, st = [[F, .16], [F + .07, .13], [F + .14, .16], [F + .21, .12]];
      sides.forEach((d, j) => { const k = std(P(t, st[j][0], st[j][0] + st[j][1])); d.style.transform = j % 2 ? `scaleY(${k})` : `scaleX(${k})` });
      E.css(box, { opacity: 1 - exitIn(P(t, X0, X0 + .24)) });
      // deck words land on their spoken words (from below, inside the line mask); out = right-to-left wipe
      [at.in2, at.your, at.nasdaq, at.fund].forEach((a, j) => { const k = wipe(P(t, a - .03, a + .2)); dws[j].style.transform = `translateY(${(1 - k) * 105}%)` });
      const dOut = exitIn(P(t, X0, X0 + .22));
      E.css(deck, { clipPath: `inset(0 ${dOut * 100}% 0 0)` });
      // basis label slides one column inside its mask
      const lk = land(P(t, 2.47, 2.75));
      E.css(labIn, { transform: `translateX(${-(1 - lk) * CW}px)`, opacity: op(P(t, 2.47, 2.6)) });
      E.css(lab, { opacity: 1 - exitIn(P(t, X0, X0 + .2)) });
      // figure cells: frames open (accelerating), the row snaps open on "jumped", digits roll on "thirteen"
      const J = expo(P(t, at.jumped, at.jumped + .3));
      const rs = lerp(.58, 1, J) * lerp(1, FIG_T.s, gSc);
      const drift = -9 * P(t, at.percent, X0);                           // ambient drift during the read
      E.css(row, { transform: `translate(${(FIG_T.x - FX) * gPos + drift * (1 - gPos)}px, ${(FIG_T.y + 0.5 * CH * FIG_T.s - (FY + CH / 2)) * gPos}px) scale(${rs})` });
      const front = std(P(t, at.percent, at.percent + .36)) * (TOTW + 40) - 20;
      chars.forEach((c, j) => {
        const fo = (.42 * op(P(t, CE[j], CE[j] + .14)) + .2 * op(P(t, CT[j], CT[j] + .09))) * lerp(1, .32, op(P(t, at.percent + .1, at.percent + .4))) * (1 - op(P(t, X0, X0 + .22)));
        E.css(frames[j], { opacity: fo, transform: `scaleY(${lerp(.4, 1, land(P(t, CE[j], CE[j] + .18)))})` });
        const a = at.thirteen + ROFF[j], k = soft(P(t, a, a + .2));
        const tf = `translateY(${(1 - k) * -112}%)`, bl = `blur(${(1 - k) * 9}px)`;
        const fill = E.clamp((front - cellX[j]) / cellW[j], 0, 1);
        E.css(gl[j], { transform: tf, filter: bl });
        E.css(gs[j], { transform: tf, filter: bl, clipPath: `inset(0 ${(1 - fill) * 100}% 0 0)` });
      });
    },
  };
});
