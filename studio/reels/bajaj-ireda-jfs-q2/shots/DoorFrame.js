// @shot {"props": ["title", "bench", "marks"], "anchors": ["in", "bench", "benchEnd", "marks", "verdict"]}
// DoorFrame — the price verdict as the pencil height-marks on a door frame. A vertical frame post carries a % scale.
// The benchmark's mark climbs from zero to its move while it counts, landing at the end of its spoken figure. Then the
// three stocks get their marks at their own heights, and on the verdict word a dashed line runs from the benchmark's
// mark across all three, the gap under it shaded: everyone measured against the tallest one.
// props: title, bench {label, s: "prices:SYM"}, marks [{label, s: "prices:SYM"}]
'use strict';
E.shot('DoorFrame', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const MS = E.arr(at.marks), V = at.verdict;
  const TOP = 380, BOT = 1150, HI = 2, LO = -3, Y = v => TOP + (HI - v) / (HI - LO) * (BOT - TOP);
  const PX = 110, PW = 96, LX = PX + PW + 20, RX = 880;
  let post, ticks = [], title, bench, bl, marks = [], ceil, shade, chip;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 800, 1.0], [N, 478, 790, 1.06]],
    fast: [],
    events: [T, at.bench, at.benchEnd, ...MS, V],
    build() {
      post = E.el(`<div class="abs" style="left:${PX}px;top:${TOP - 60}px;width:${PW}px;height:${BOT - TOP + 120}px;border-radius:14px;background:linear-gradient(90deg,var(--surf0),var(--surf1));box-shadow:0 18px 40px rgba(0,0,0,.35);transform-origin:50% 0"></div>`);
      cam.append(post);
      for (let v = HI; v >= LO; v -= 0.5) {
        const major = Number.isInteger(v);
        const tk = E.el(`<div class="abs" style="left:${PX + PW - (major ? 40 : 22)}px;top:${Y(v) - 1}px;width:${major ? 40 : 22}px;height:2px;background:rgba(var(--inkRGB),${major ? .55 : .3})"></div>`);
        cam.append(tk); ticks.push(tk);
        if (major) { const lb = E.el(`<div class="abs" style="left:${PX + 8}px;top:${Y(v) - 15}px;font-size:24px;font-weight:600;color:var(--sub)">${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v)}%</div>`); cam.append(lb); ticks.push(lb) }
      }
      title = E.el(`<div class="abs lbl" style="left:${PX}px;top:256px">${E.esc(p.title)}</div>`); cam.append(title);
      shade = E.el(`<div class="abs" style="left:${LX}px;width:${RX - LX}px;top:0;height:0;background:repeating-linear-gradient(135deg,rgba(var(--lossRGB),.16) 0 10px,transparent 10px 22px);transform-origin:50% 0"></div>`);
      ceil = E.el(`<div class="abs" style="left:${LX}px;width:${RX - LX}px;top:0;height:0;border-top:3px dashed var(--accent);transform-origin:0 50%"></div>`);
      bench = E.el(`<div class="abs" style="left:${LX - 20}px;width:${RX - LX + 20}px;top:0;height:6px;border-radius:3px;background:var(--accent);transform-origin:0 50%"></div>`);
      bl = E.el(`<div class="abs" style="left:${LX + 6}px;top:0;white-space:nowrap"><span class="lbl" style="color:var(--accent)">${E.esc(p.bench.label)}</span><div class="d v" style="font-weight:500;font-size:84px;color:var(--accent)"></div></div>`);
      cam.append(shade, ceil, bench, bl);
      p.marks.forEach(m => {
        const pc = m.s.pct, y = Y(pc);
        const line = E.el(`<div class="abs" style="left:${LX - 20}px;width:${RX - LX + 20}px;top:${y - 2}px;height:4px;border-radius:2px;background:var(--ink);transform-origin:0 50%"></div>`);
        const lab = E.el(`<div class="abs" style="left:${LX + 6}px;top:${y - 54}px;white-space:nowrap;font-size:40px;font-weight:600;letter-spacing:-.02em">${E.esc(m.label)} <span style="color:${pc < 0 ? 'var(--loss)' : 'var(--ink)'};font-weight:500">${E.fig(m.s, 1, 2)}</span></div>`);
        cam.append(line, lab); marks.push({ line, lab, y });
      });
      chip = E.el(`<div class="abs" style="left:${RX - 10}px;top:0;transform:translateX(-100%);padding:10px 20px;border-radius:999px;background:var(--loss);color:#fff;font-weight:600;font-size:30px;white-space:nowrap">All three below the Nifty</div>`);
      cam.append(chip);
    },
    render(t) {
      const out = E.P(t, N, N + 0.4), inn = E.eOut(E.P(t, T, T + 0.4));
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 16 + out * 16}px)` });
      E.css(post, { opacity: inn, transform: `scaleY(${E.lerp(.9, 1, inn)})` });
      ticks.forEach((tk, i) => { tk.style.opacity = E.P(t, T + 0.1 + i * 0.02, T + 0.3 + i * 0.02) });
      E.blurIn(title, t, T + 0.15, .3, 10);
      // benchmark climbs from 0 to its move while counting; lands at the end of the spoken figure
      const kb = E.eOut(E.P(t, at.bench + 0.05, at.benchEnd)), pc = p.bench.s.pct * kb, yb = Y(pc);
      const bOn = E.P(t, at.bench - 0.3, at.bench);
      E.css(bench, { top: (yb - 3) + 'px', opacity: bOn, transform: `scaleX(${E.eOut(bOn)})` });
      E.css(bl, { top: (yb - 128) + 'px', opacity: bOn, filter: `blur(${(1 - bOn) * 12}px)` });
      bl.querySelector('.v').textContent = E.fig(p.bench.s, kb, 1);
      marks.forEach((m, i) => {
        const a = E.P(t, MS[i] - 0.02, MS[i] + 0.3);
        E.css(m.line, { opacity: a, transform: `scaleX(${E.eOut(a)})` });
        E.blurIn(m.lab, t, MS[i] + 0.05, .28, 10);
      });
      // verdict: dashed ceiling from the benchmark mark across, the gap under it shaded, chip lands
      const yB = Y(p.bench.s.pct), yLow = Math.max(...marks.map(m => m.y));
      const kv = E.eOut(E.P(t, V - 0.05, V + 0.35));
      E.css(ceil, { top: (yB - 1) + 'px', opacity: kv > 0 ? 1 : 0, transform: `scaleX(${kv})` });
      E.css(shade, { top: yB + 'px', height: (yLow - yB) + 'px', opacity: kv, transform: `scaleY(${kv})` });
      const kc = E.P(t, V + 0.2, V + 0.45);
      E.css(chip, { top: (yLow + 30) + 'px', opacity: kc, transform: `translateX(-100%) scale(${kc > 0 ? .9 + .1 * E.eBack(kc) : .9})` });
    },
  };
});
