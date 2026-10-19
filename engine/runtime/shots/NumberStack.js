// NumberStack — 2–3 figures compared on one calm card (revenue / profit / margin, YoY). Each figure counts up on its
// spoken word and lands at the end of it; then its change chip pops in gain green or loss red.
// props: title, sub?, rows [{label, value: "figures:KEY"}]  (compile resolves → {value, prev, unit, currency, change, pts})
// anchors: in, values[] (word each count starts on), valuesEnd[] (word end each count lands on), chips[]?
'use strict';
E.shot('NumberStack', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const fromBlur = ctx.in === 'focusPull' || ctx.in === undefined;
  const rows = p.rows, n = rows.length, RH = n === 3 ? 210 : 250, top = 860 - (150 + n * RH) / 2;
  const chipAt = rows.map((_, i) => (at.chips && at.chips[i] !== undefined) ? at.chips[i] : at.valuesEnd[i] + 0.05);
  const inr = c => c === 'INR';
  const num = (v, c, dp) => v.toLocaleString(inr(c) ? 'en-IN' : 'en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp });
  const show = (f, k) => {                         // f = resolved figure, k = count progress
    const dp = f.dp ?? (Math.abs(f.value) < 100 ? 1 : 0);
    const sym = inr(f.currency) ? '₹' : f.currency === 'USD' ? '$' : '';
    const v = num(+(f.value * k).toFixed(dp), f.currency, dp);
    return f.unit === '%' ? `${v}%` : `${sym}${v}${f.unit ? ' ' + f.unit : ''}`;
  };
  const chipText = f => f.unit === '%'
    ? `${f.pts >= 0 ? '+' : '−'}${Math.abs(f.pts).toFixed(1)} pts${f.basis ? ' ' + f.basis : ''}`
    : `${f.change >= 0 ? '+' : '−'}${Math.abs(f.change).toFixed(1)}%${f.basis ? ' ' + f.basis : ''}`;
  const good = f => (f.unit === '%' ? f.pts : f.change) >= 0;
  let card, title, sub, els;
  return {
    win: [T, N + 0.42],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, Math.min(1.12, Math.pow(1.025, Math.max(0.5, N - T)))]],
    fast: fromBlur ? [[T, T + 0.4]] : [],
    events: [T, ...at.values, ...at.valuesEnd, ...chipAt],
    build() {
      card = E.el(`<div class="abs surf" style="left:70px;top:${top}px;width:817px;height:${150 + n * RH}px"></div>`);
      title = E.el(`<div class="abs" style="left:118px;top:${top + 48}px;font-weight:600;font-size:42px;letter-spacing:-.025em">${E.esc(p.title)}</div>`);
      sub = E.el(`<div class="abs" style="left:118px;top:${top + 104}px;font-size:28px;color:var(--sub);font-weight:450">${E.esc(p.sub || '')}</div>`);
      cam.append(card, title, sub);
      els = rows.map((r, i) => {
        const y = top + 150 + i * RH;
        const line = E.el(`<div class="abs" style="left:114px;width:729px;top:${y}px;border-top:2px solid rgba(13,18,34,.07)"></div>`);
        const lbl = E.el(`<div class="abs lbl" style="left:118px;top:${y + 36}px">${E.esc(r.label)}</div>`);
        const val = E.el(`<div class="abs d" style="left:112px;top:${y + 78}px;font-weight:500;font-size:96px;white-space:nowrap">${show(r.value, 0)}</div>`);
        const chip = E.el(`<div class="abs" style="right:${1080 - 70 - 817 + 48}px;top:${y + 100}px;padding:12px 22px;border-radius:999px;font-weight:600;font-size:28px;white-space:nowrap;color:#fff;background:${good(r.value) ? '#1f9d6b' : '#ff3b30'};box-shadow:0 10px 24px ${good(r.value) ? 'rgba(31,157,107,.28)' : 'rgba(255,59,48,.28)'}">${E.esc(chipText(r.value))}</div>`);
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
        const s = at.values[i];
        e.line.style.opacity = E.P(t, s - 0.4, s - 0.2);
        E.blurIn(e.lbl, t, s - 0.3, .28, 10); E.blurIn(e.val, t, s - 0.05, .3, 18);
        e.val.textContent = show(rows[i].value, E.eOut(E.P(t, s + 0.05, at.valuesEnd[i])));
        const c = E.P(t, chipAt[i], chipAt[i] + 0.24);
        E.css(e.chip, { opacity: c, transform: `scale(${c > 0 ? E.eBack(c) * .1 + .9 : .9})` });
      });
    },
  };
});
