// @shot {"props": ["header", "items", "value", "valueLabel", "by"], "anchors": ["in", "value", "valueEnd", "mark", "label", "by"]}
// OrderBill — the hook as a delivery bill. A thermal receipt feeds out of a printer slot: the brokerage's line items
// print in the first half-second, then the TOTAL prints as a figure too big for the paper — it overflows both
// edges of the bill (the number that outgrows its frame) and counts to its spoken value. A marigold marker loop
// circles it, the label and the brokerage that wrote the estimate print on their words. The reel's open loop:
// a bill that is due Wednesday (ArrivingCard pays it off).
// props: header (text), items [{label, value: figures:KEY}], value (figures:KEY), valueLabel, by
// anchors: in, value (count starts), valueEnd (lands), mark (marker loop), label, by
'use strict';
E.shot('OrderBill', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const X = 198, Wd = 560, SLOT = 318, TOP = SLOT + 8;
  const rows = p.items || [], ROW0 = TOP + 108, RH = 54, RULE2 = ROW0 + rows.length * RH + 8;
  const LBL = RULE2 + 26, FIGY = LBL + 44, FS = 232, FOOT = FIGY + FS + 26, END = FOOT + 74;
  let paper, edge, fig, mk, lbl, by, rowEls;
  const plus = v => (v.value > 0 ? '+' : '');
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 840, 1.06]],
    fast: [],
    events: [T, T + 0.12, T + 0.27, T + 0.42, at.value, at.valueEnd, at.mark, at.label, at.by],
    build() {
      const slot = E.el(`<div class="abs" style="left:${X - 34}px;top:${SLOT - 12}px;width:${Wd + 68}px;height:24px;border-radius:12px;background:var(--ink);box-shadow:0 10px 24px rgba(var(--shadowRGB),.28)"></div>`);
      paper = E.el(`<div class="abs" style="left:${X}px;top:${TOP}px;width:${Wd}px;height:0;overflow:hidden">
        <div style="position:absolute;left:0;top:0;width:${Wd}px;height:${END - TOP}px;background:linear-gradient(var(--surf0),var(--surf1));box-shadow:0 18px 40px rgba(var(--shadowRGB),.12)"></div>
        <div class="abs" style="left:30px;top:30px;width:${Wd - 60}px;height:44px;display:flex;align-items:center;justify-content:space-between">
          <img src="${E.asset('assets/logo-eternal.svg')}" style="height:34px">
          <span style="font-size:24px;font-weight:600;letter-spacing:.12em;color:var(--sub)">${E.esc(p.header || '')}</span></div>
        <div class="abs" style="left:30px;top:90px;width:${Wd - 60}px;border-top:3px dashed var(--track)"></div>
        <div class="abs" style="left:30px;top:${RULE2 - TOP}px;width:${Wd - 60}px;border-top:3px dashed var(--track)"></div>
      </div>`);
      rowEls = rows.map((r, i) => {
        const el = E.el(`<div class="abs" style="left:30px;top:${ROW0 - TOP + i * RH}px;width:${Wd - 60}px;display:flex;justify-content:space-between;align-items:baseline;font-size:34px;font-weight:500;letter-spacing:-.01em;color:var(--ink)">
          <span style="color:var(--sub)">${E.esc(r.label)}</span><span style="flex:1;border-bottom:3px dotted var(--track);margin:0 14px;transform:translateY(-8px)"></span><span style="font-weight:600">${E.esc(E.figAny(r.value))}</span></div>`);
        paper.appendChild(el); return el;
      });
      lbl = E.el(`<div class="abs" style="left:${X}px;top:${LBL}px;width:${Wd}px;text-align:center;font-size:24px;font-weight:600;letter-spacing:.12em;color:var(--sub)">${E.esc(p.valueLabel || '')}</div>`);
      fig = E.el(`<div class="abs d" style="left:${X - 300}px;top:${FIGY}px;width:${Wd + 600}px;text-align:center;font-size:${FS}px;font-weight:450;letter-spacing:-.05em;line-height:1;color:var(--ink);white-space:nowrap"></div>`);
      mk = E.el(`<svg class="abs" style="left:${X - 150}px;top:${FIGY - 40}px;overflow:visible" width="${Wd + 300}" height="${FS + 80}">
        <path d="M ${(Wd + 300) * .52} 18 C ${Wd + 330} 10, ${Wd + 320} ${FS + 70}, ${(Wd + 300) * .5} ${FS + 62} C -30 ${FS + 58}, -20 22, ${(Wd + 300) * .6} 26"
          fill="none" stroke="rgba(var(--accentRGB),.95)" stroke-width="14" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>`);
      by = E.el(`<div class="abs" style="left:${X}px;top:${FOOT}px;width:${Wd}px;text-align:center;font-size:28px;font-weight:550;letter-spacing:-.005em;color:var(--ink)">${E.esc(p.by || '')}</div>`);
      edge = E.el(`<div class="abs" style="left:${X}px;width:${Wd}px;height:14px;background:linear-gradient(var(--surf1),var(--surf1));
        -webkit-mask:conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/28px 14px repeat-x;mask:conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/28px 14px repeat-x"></div>`);
      cam.append(slot, paper, edge, mk, lbl, fig, by);
    },
    render(t) {
      // paper feed: header + rows in the first half second, down to the figure as it counts, the footer on its word
      const feed = E.lerp(0, ROW0 + rows.length * RH - TOP + 16, E.eOut(E.P(t, T - 0.05, T + 0.55)))
        + (FOOT - (ROW0 + rows.length * RH)) * E.eOut(E.P(t, at.value - 0.25, at.value + 0.1))
        + (END - FOOT) * E.eOut(E.P(t, at.by - 0.1, at.by + 0.3));
      paper.style.height = feed + 'px'; edge.style.top = (TOP + feed - 2) + 'px';
      rowEls.forEach((el, i) => E.blurIn(el, t, T + 0.12 + i * 0.15, .26, 8));
      E.blurIn(fig, t, at.value - 0.08, .3, 26);
      const v = p.value, k = E.eOut(E.P(t, at.value, at.valueEnd));
      fig.textContent = plus(v) + E.figAny(v, k);
      fig.style.color = t >= at.valueEnd ? 'var(--gain)' : 'var(--ink)';
      mk.firstElementChild.setAttribute('stroke-dashoffset', (1 - E.eIO(E.P(t, at.mark, at.mark + 0.55))).toFixed(3));
      E.blurIn(lbl, t, at.label - 0.05, .3, 10);
      E.blurIn(by, t, at.by, .3, 10);
      const out = E.P(t, N, N + 0.4);
      E.css(layer, { opacity: 1 - out, filter: `blur(${out * 18}px)` });
    },
  };
});
