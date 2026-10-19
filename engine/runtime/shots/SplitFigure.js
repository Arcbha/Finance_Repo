// SplitFigure — a total that divides: the big figure counts up on its word, its digits drift apart on the "split"
// word while share chips pop in around it (one per spoken beat), then (optionally) everything settles calm:
// the total rises and shrinks, the chips line up beneath it. Dividend per share, bonus/split ratios, per-holder payouts.
// props: total (figures:KEY), part (figures:KEY), chips (2–6, how many share chips to show), caption?, partLabel?
// anchors: in, total, totalEnd, split, chips[] (one word per chip, or one word → 0.14s stagger), settle?
'use strict';
E.shot('SplitFigure', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const fromBlur = ctx.in === 'focusPull' || ctx.in === undefined;
  const n = Math.max(2, Math.min(6, p.chips || 4));
  const ca = at.chips == null ? [at.split + 0.2] : E.arr(at.chips);
  const chipT = [...Array(n)].map((_, i) => ca.length >= n ? ca[i] : ca[0] + i * 0.14);
  const S = at.split, ST = at.settle;
  // the total is sized so it fits the content column even with its digits spread apart
  const full = E.figText(p.total), GAP = 34;
  const FS = Math.min(300, Math.floor(780 / (full.length * 0.56 + (full.length - 1) * GAP / 300)));
  const figTop = 820 - FS * 0.5;
  // chip slots: alternating above and below the figure (never across its digits), then centred rows of ≤4 when settled
  const rowW = 180, per = Math.min(4, n);
  const ring = [...Array(n)].map((_, i) => { const k = Math.floor(i / 2), m = Math.ceil(n / 2), up = i % 2 === 0;
    return [140 + (m > 1 ? k * (560 / (m - 1)) : 280) + (up ? 0 : 60), up ? figTop - 110 - (k % 2) * 40 : figTop + FS * 1.05 + 20 + (k % 2) * 40] });
  const row = [...Array(n)].map((_, i) => { const r = Math.floor(i / per), c = i % per, cnt = Math.min(per, n - r * per);
    return [478 - (cnt * rowW + (cnt - 1) * 16) / 2 + c * (rowW + 16), 900 + r * 84] });
  const hues = ['var(--accent)', '#1f9d6b', '#ff9f0a', '#af52de', '#ff3b30', '#5ac8fa'];
  let cap, fig, chips, lbl;
  return {
    win: [T, N + 0.42],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, Math.min(1.12, Math.pow(1.025, Math.max(0.5, N - T)))]],
    fast: fromBlur ? [[T, T + 0.4]] : [],
    events: [T, at.total, at.totalEnd, S, ...chipT, ...(ST !== undefined ? [ST] : [])],
    build() {
      cap = E.el(`<div class="abs" style="left:0;width:956px;top:540px;text-align:center;font-size:30px;color:var(--sub);font-weight:500">${E.esc(p.caption || '')}</div>`);
      fig = E.el(`<div class="abs d" style="left:0;width:956px;top:${figTop}px;text-align:center;font-weight:500;font-size:${FS}px;white-space:nowrap"></div>`);
      chips = chipT.map((_, i) => E.el(`<div class="abs" style="left:0;top:0;width:${rowW}px;height:64px;border-radius:32px;background:var(--surf0);display:flex;align-items:center;gap:12px;padding:0 18px 0 8px;
        box-shadow:0 0 0 1px rgba(var(--shadowRGB),.06),0 10px 24px rgba(var(--shadowRGB),.12);font-weight:600;font-size:28px;white-space:nowrap">
        <span style="width:48px;height:48px;border-radius:50%;flex:none;background:radial-gradient(circle at 35% 30%,#fff8,${hues[i % hues.length]} 70%)"></span>${E.esc(E.figText(p.part))}</div>`));
      lbl = E.el(`<div class="abs" style="left:0;width:956px;top:${900 + Math.ceil(n / per) * 84 + 10}px;text-align:center;font-size:30px;color:var(--sub);font-weight:500">${E.esc(p.partLabel || '')}</div>`);
      cam.append(cap, fig, ...chips, lbl);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T + 0.05, T + 0.45)), out = E.P(t, N, N + 0.4);
      E.css(layer, fromBlur ? { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 16}px)` } : { opacity: 1 - out, filter: `blur(${out * 16}px)` });
      E.blurIn(cap, t, T + 0.1, .3, 10);
      const sp = E.eIO(E.P(t, S, S + 0.6)), se = ST === undefined ? 0 : E.eIO(E.P(t, ST, ST + 0.55));
      // the total: counts on its word, digits part on the split word, closes and rises when settled
      const txt = E.figText(p.total, E.eOut(E.P(t, at.total + 0.05, at.totalEnd)));
      const gap = GAP * sp * (1 - se), mid = (txt.length - 1) / 2;
      fig.innerHTML = [...txt].map((c, i) => `<span style="display:inline-block;transform:translate(${(i - mid) * gap}px,${Math.sin(i * 1.7) * 14 * sp * (1 - se)}px)">${E.esc(c)}</span>`).join('');
      const fe = E.eOut(E.P(t, at.total - 0.05, at.total + 0.3));
      E.css(fig, { opacity: fe * E.lerp(1, .9, sp * (1 - se)), filter: `blur(${(1 - fe) * 16}px)`, fontSize: E.lerp(FS, Math.min(150, FS), se) + 'px', top: E.lerp(figTop, 700, se) + 'px', transform: `translateY(${(1 - fe) * 24}px)` });
      chips.forEach((c, i) => {
        const k = E.P(t, chipT[i], chipT[i] + 0.24), [rx, ry] = ring[i], [qx, qy] = row[i];
        const x = E.lerp(rx, qx, se), y = E.lerp(ry, qy, se) + (1 - se) * 6 * Math.sin(t * 1.6 + i);
        E.css(c, { left: x + 'px', top: y + 'px', opacity: k, transform: `scale(${k > 0 ? E.eBack(k) * .1 + .9 : .9})` });
      });
      if (ST !== undefined) E.blurIn(lbl, t, ST + 0.35, .3, 10); else lbl.style.opacity = 0;
    },
  };
});
