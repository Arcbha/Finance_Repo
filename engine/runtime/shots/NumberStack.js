// NumberStack — 2–3 figures compared on one calm card (revenue / profit / margin, YoY). Each figure counts up on its
// spoken word and lands at the end of it; then its change chip pops in gain green or loss red.
// props: title, sub?, rows [{label, value: "figures:KEY"}]  (compile resolves → {value, prev, unit, currency, change, pts})
// anchors: in, values[] (word each count starts on), valuesEnd[] (word end each count lands on), chips[]?
'use strict';
E.shot('NumberStack', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const fromBlur = ctx.in === 'focusPull' || ctx.in === undefined;
  const VS = E.arr(at.values), VE = VS.map((v, i) => E.arr(at.valuesEnd)[i] ?? v + 0.6), CH = at.chips == null ? null : E.arr(at.chips);
  const rows = p.rows, n = rows.length, RH = n === 3 ? 210 : 250, top = 860 - (150 + n * RH) / 2;
  const chipAt = rows.map((_, i) => (CH && CH[i] !== undefined) ? CH[i] : VE[i] + 0.05);
  const show = E.figText;
  const chipText = f => f.unit === '%'
    ? `${f.pts >= 0 ? '+' : '−'}${Math.abs(f.pts).toFixed(1)} pts${f.basis ? ' ' + f.basis : ''}`
    : `${f.change >= 0 ? '+' : '−'}${Math.abs(f.change).toFixed(1)}%${f.basis ? ' ' + f.basis : ''}`;
  const good = f => (f.unit === '%' ? f.pts : f.change) >= 0;
  let card, title, sub, els;
  return {
    win: [T, N + 0.42],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, Math.min(1.12, Math.pow(1.025, Math.max(0.5, N - T)))]],
    fast: fromBlur ? [[T, T + 0.4]] : [],
    events: [T, ...VS, ...VE, ...chipAt],
    build() {
      card = E.el(`<div class="abs surf" style="left:70px;top:${top}px;width:817px;height:${150 + n * RH}px"></div>`);
      title = E.el(`<div class="abs" style="left:118px;top:${top + 48}px;font-weight:600;font-size:42px;letter-spacing:-.025em">${E.esc(p.title)}</div>`);
      sub = E.el(`<div class="abs" style="left:118px;top:${top + 104}px;font-size:28px;color:var(--sub);font-weight:450">${E.esc(p.sub || '')}</div>`);
      cam.append(card, title, sub);
      els = rows.map((r, i) => {
        const y = top + 150 + i * RH;
        const line = E.el(`<div class="abs" style="left:114px;width:729px;top:${y}px;border-top:2px solid rgba(var(--inkRGB),.09)"></div>`);
        const lbl = E.el(`<div class="abs lbl" style="left:118px;top:${y + 36}px">${E.esc(r.label)}</div>`);
        const val = E.el(`<div class="abs d" style="left:112px;top:${y + 78}px;font-weight:500;font-size:96px;white-space:nowrap">${show(r.value, 0)}</div>`);
        const chip = E.el(`<div class="abs" style="right:${1080 - 70 - 817 + 48}px;top:${y + 100}px;padding:12px 22px;border-radius:999px;font-weight:600;font-size:28px;white-space:nowrap;color:#fff;background:${good(r.value) ? 'var(--gain)' : 'var(--loss)'};box-shadow:0 10px 24px ${good(r.value) ? 'rgba(var(--gainRGB),.28)' : 'rgba(var(--lossRGB),.28)'}">${E.esc(chipText(r.value))}</div>`);
        if (r.value.change === undefined && r.value.pts === undefined) chip.style.display = 'none';
        cam.append(line, lbl, val, chip);
        return { line, lbl, val, chip };
      });
    },
    render(t) {
      const inn = E.eOut(E.P(t, T + 0.05, T + 0.45)), out = E.P(t, N, N + 0.4);
      E.css(layer, fromBlur ? { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 16}px)` } : { opacity: 1 - out, filter: `blur(${out * 16}px)` });
      const cd = E.eOut(E.P(t, T, T + 0.4)); E.css(card, { opacity: cd, transform: `scale(${E.lerp(1.04, 1, cd)})` });
      E.blurIn(title, t, T + 0.15, .3, 12); E.blurIn(sub, t, T + 0.3, .3, 10);
      els.forEach((e, i) => {
        const s = VS[i];
        e.line.style.opacity = E.P(t, s - 0.4, s - 0.2);
        E.blurIn(e.lbl, t, s - 0.3, .28, 10); E.blurIn(e.val, t, s - 0.05, .3, 18);
        e.val.textContent = show(rows[i].value, E.eOut(E.P(t, s + 0.05, VE[i])));
        const c = E.P(t, chipAt[i], chipAt[i] + 0.24);
        E.css(e.chip, { opacity: c, transform: `scale(${c > 0 ? E.eBack(c) * .1 + .9 : .9})` });
      });
    },
  };
});
