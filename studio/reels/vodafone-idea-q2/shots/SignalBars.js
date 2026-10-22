// @shot {"props": ["now", "peak", "targets"], "anchors": ["in", "t1", "t2", "peak", "line"]}
// SignalBars — price levels as a phone's signal-strength icon. Four rising bars on one baseline, heights = rupees above
// a floor taken from the data: today's close (filled at entry), two broker targets (rise on their spoken words, in
// the order spoken), and the September high as the fourth bar — drawn only as a dashed outline: the bar that never fills.
// On 'line' a dashed level runs from the high across every bar and the gap above each target shades.
// props: now = prices ref (uses last), peak = prices ref (uses last), targets = [{value: figures ref, label}] × 2 in spoken order
'use strict';
E.shot('SignalBars', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const vNow = p.now.last, vPeak = p.peak.last;
  const d = s => { const [y, m, dd] = s.split('-').map(Number); return `${dd} ${['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m - 1]}` };
  // bars sorted by height; each remembers when it rises
  const bars = [
    { v: vNow, text: E.money(vNow, 'INR'), label: d(p.now.lastDate), at: T + 0.25, kind: 'now' },
    ...p.targets.map((x, i) => ({ v: x.value.value, text: E.figText(x.value), label: x.label, at: [at.t1, at.t2][i] - 0.35, kind: 'target' })),
    { v: vPeak, text: E.money(vPeak, 'INR'), label: `${d(p.peak.lastDate)} high`, at: at.peak - 0.4, kind: 'peak' },
  ].sort((a, b) => a.v - b.v);
  const floor = Math.floor(vNow) - 1, BASE = 1130, MAXH = 600, W = 150, GAP = 40, X0 = 478 - (4 * W + 3 * GAP) / 2;
  const hOf = v => MAXH * (v - floor) / (vPeak - floor);
  const LINE = at.line;
  let cv, g, vals, labs;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 840, 1.0], [LINE, 478, 820, 1.04], [N, 478, 800, 1.09]],
    events: [T, ...bars.map(b => b.at + 0.35), LINE],
    build() {
      cv = E.el('<canvas class="abs" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>'); g = cv.getContext('2d');
      vals = bars.map((b, i) => E.el(`<div class="abs d" style="left:${X0 + i * (W + GAP) - 30}px;width:${W + 60}px;text-align:center;font-size:44px;font-weight:550;letter-spacing:-.03em;white-space:nowrap;color:var(--${b.kind === 'peak' ? 'sub' : b.kind === 'now' ? 'ink' : 'accentText'})">${E.esc(b.text)}</div>`));
      labs = bars.map((b, i) => E.el(`<div class="abs" style="left:${X0 + i * (W + GAP) - 30}px;width:${W + 60}px;top:${BASE + 22}px;text-align:center;font-size:26px;font-weight:550;color:var(--sub);white-space:nowrap">${E.esc(b.label)}</div>`));
      cam.append(cv, ...vals, ...labs);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T, T + 0.35)), out = E.P(t, N - 0.05, N + 0.4);
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 14 + out * 16}px)` });
      g.clearRect(0, 0, 1080, 1920);
      const acc = E.rgb('accentRGB'), ink = E.rgb('inkRGB');
      const lk = E.eOut(E.P(t, LINE, LINE + 0.7));
      // baseline
      g.strokeStyle = `rgba(${ink},.14)`; g.lineWidth = 3; g.beginPath(); g.moveTo(X0 - 20, BASE + 2); g.lineTo(X0 + 4 * W + 3 * GAP + 20, BASE + 2); g.stroke();
      bars.forEach((b, i) => {
        const x = X0 + i * (W + GAP), H = hOf(b.v), k = E.eOut(E.P(t, b.at, b.at + 0.45));
        // empty slot: every bar's ghost outline is there from the start, like an icon with no signal
        g.setLineDash([]); g.lineWidth = 3; g.strokeStyle = `rgba(${ink},.08)`;
        g.beginPath(); g.roundRect(x, BASE - H, W, H, 18); g.stroke();
        if (b.kind === 'peak') {
          g.setLineDash([14, 12]); g.lineWidth = 4; g.strokeStyle = `rgba(${acc},${0.9 * k})`;
          g.beginPath(); g.roundRect(x + 2, BASE - H * k + 2, W - 4, H * k - 4, 16); g.stroke(); g.setLineDash([]);
        } else {
          const h = H * k;
          g.fillStyle = b.kind === 'now' ? E.T.ink : `rgba(${acc},1)`;
          if (h > 2) { g.beginPath(); g.roundRect(x, BASE - h, W, h, 18); g.fill() }
          // gap to the high, shaded once the level line runs
          if (lk > 0) { g.fillStyle = `rgba(${acc},${0.13 * lk})`; g.beginPath(); g.roundRect(x, BASE - hOf(vPeak), W, hOf(vPeak) - H - 8, 18); g.fill() }
        }
        E.css(vals[i], { top: (BASE - H * k - 66) + 'px' }); E.blurIn(vals[i], t, b.at + 0.25, 0.32, 0);
        E.blurIn(labs[i], t, b.at + 0.1, 0.32, 10);
      });
      // level line from the high across every bar
      if (lk > 0) {
        const y = BASE - hOf(vPeak), xr = X0 + 4 * W + 3 * GAP;
        g.setLineDash([10, 10]); g.lineWidth = 3; g.strokeStyle = `rgba(${acc},.85)`;
        g.beginPath(); g.moveTo(xr, y); g.lineTo(E.lerp(xr, X0 - 20, lk), y); g.stroke(); g.setLineDash([]);
      }
    },
  };
});
