// @shot {"props": ["words"], "anchors": ["in", "words"]}
// Black frame, a white statement building word by word at the centre (spec b), clutter pieces landing on a 0.333 s
// metronome from the frame edges, above and below the text band (9:16: the tall frame gives them two fields), a still
// read, then a hard cut or the (e) letter-burst exit. A word "%NET%" is the net-profit change, computed.
'use strict';
E.shot('SunStatement', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const times = E.arr(at.words);
  const words = p.words.map(w => w.replace('%NET%', p.net ? S.pct0(S.chg(p.net)).replace('−', '') : ''));
  let st, pieces = [];
  const make = (k) => {
    if (k === 'strip') return S.strip(330, 144);
    if (k === 'icon') return S.icon(170);
    if (k === 'block') return S.block(420, 120, { label: '' });
    if (k === 'ghost') return S.block(420, 120, { ghost: true, label: '' });
    if (k.startsWith('tile:')) return S.tile(k.slice(5), 180);
    if (k === 'hold') return E.el(`<div data-asset="holding-card" class="abs" style="width:360px;height:200px;background:#fffdfb;border-radius:22px;padding:22px 24px;box-sizing:border-box">
        <div style="display:flex;align-items:center;gap:14px">${S.logo('logo-sun-pharma', 54, 54, '50% 50%')}<span style="font-weight:600;font-size:28px;color:${S.INK}">Sun Pharma</span></div>
        <div style="margin-top:22px">${S.pill(p.price.pct, 30)}</div></div>`);
    if (k === 'loss') return E.el(`<div data-asset="profit-pill" class="abs" style="padding:16px 26px;border-radius:14px;background:#e5372b;color:#fff;font-weight:600;font-size:36px;white-space:nowrap">Net profit ${E.esc(S.pct0(S.chg(p.net)))}</div>`);
    if (k === 'doc') return E.el(`<div data-asset="court-doc" class="abs" style="width:300px;height:380px;background:#fff;border-radius:6px;padding:30px 28px;box-sizing:border-box">
        <div style="font-weight:600;font-size:26px;color:${S.INK}">US court</div><div style="margin-top:6px;font-weight:500;font-size:22px;color:${S.GREY}">Settlement</div>
        ${[200, 230, 170, 220, 140, 200].map((w, i) => `<div style="margin-top:${i ? 16 : 30}px;height:11px;width:${w}px;border-radius:6px;background:${i === 3 ? S.YEL : '#e8e8ea'}"></div>`).join('')}</div>`);
    if (k === 'cal') return E.el(`<div data-asset="calendar" class="abs" style="width:250px;height:270px;background:#fff;border-radius:22px;overflow:hidden">
        <div style="height:74px;background:${S.OR};color:#fff;font-weight:600;font-size:30px;display:flex;align-items:center;justify-content:center;letter-spacing:.06em">${E.esc(p.close ? String(p.close.value) : '')}</div>
        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:22px">${Array.from({ length: 12 }, (_, i) => `<div style="height:36px;border-radius:8px;background:${i < 3 ? '#fde0d6' : '#f0f0f2'}"></div>`).join('')}</div></div>`);
    if (k === 'dash') return E.el(`<div data-asset="dash-card" class="abs" style="width:340px;height:230px;background:#fffdfb;border-radius:22px;padding:22px 24px;box-sizing:border-box">
        <div style="font-weight:500;font-size:24px;color:${S.GREY}">Sales</div><div style="margin-top:12px">${S.pill(S.chg(p.sales), 30)}</div>
        <div style="margin-top:22px;height:12px;width:250px;border-radius:6px;background:#efe9e3"></div><div style="margin-top:12px;height:12px;width:180px;border-radius:6px;background:#efe9e3"></div></div>`);
    return E.el(`<div class="abs"></div>`);
  };
  return {
    win: [T, N],
    events: [...times, ...(p.clutter || []).map((_, i) => (at.clutter ?? T) + i * 0.333)],
    build() {
      const scr = S.screen(cam, '#000');
      (p.clutter || []).forEach((c, i) => { const el = make(c.kind); pieces.push(S.piece(scr, el, c.x, c.y, c.rot, c.from)) });
      st = S.statement(scr, words, times, { size: p.size || 52 });
    },
    render(t) {
      E.frame.sub = 'off';
      st.render(t);
      pieces.forEach((f, i) => f(t, (at.clutter ?? T) + i * 0.333));
      if (at.burst !== undefined) st.burst(t, at.burst);
    },
  };
});
