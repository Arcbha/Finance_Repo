// @shot {"props": ["words"], "anchors": ["in", "words"]}
// Black card, a small white statement building word by word (spec b), clutter pieces landing on a 0.333 s metronome
// from the frame edges (never in the text band), a still read, then a hard cut or the (e) letter-burst exit.
'use strict';
E.shot('SolStatement', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const times = E.arr(at.words);
  let st, pieces = [];
  const make = (k) => {
    if (k === 'nifty') return S.nifty(p.closes, p.nifty);
    if (k === 'bill') return S.bill();
    if (k === 'icon') return S.icon(150);
    if (k === 'coin') return S.coin(120);
    if (k.startsWith('tile:')) return S.tile(k.slice(5), 150);
    if (k.startsWith('photo:')) return E.el(`<div data-asset="${k.slice(6)}" class="abs" style="width:300px;height:200px;overflow:hidden;border-radius:4px"><img src="${E.asset('assets/' + k.slice(6) + '.jpg')}" style="width:100%;height:100%;object-fit:cover"></div>`);
    if (k === 'pill') return E.el(`<div data-asset="nifty-pill" class="abs" style="padding:12px 20px;border-radius:10px;background:#e5372b;color:#fff;font-weight:600;font-size:30px;white-space:nowrap">NIFTY 50 ${E.esc(S.pct(p.nifty))}</div>`);
    if (k === 'tab') return E.el(`<div data-asset="us-tab" class="abs" style="width:300px;height:210px;background:#fff;border-radius:12px;padding:14px">
        <div style="display:flex;gap:8px;font-weight:600;font-size:17px"><span style="padding:6px 12px;border-radius:7px;color:#888">India</span><span style="padding:6px 12px;border-radius:7px;background:#16181d;color:#fff">US stocks</span></div>
        ${['logo-nvidia', 'logo-meta-platforms', 'logo-tesla-inc'].map(l => `<div style="display:flex;align-items:center;gap:12px;margin-top:12px"><img src="${E.asset('assets/' + l + '.png')}" style="width:74px;height:30px;object-fit:contain"><div style="height:9px;width:120px;border-radius:5px;background:#e6e6e6"></div></div>`).join('')}</div>`);
    if (k === 'order') return E.el(`<div data-asset="order-ticket" class="abs" style="width:280px;height:150px;background:#fffdfb;border-radius:12px;padding:16px">
        <div style="display:flex;align-items:center;gap:10px"><img src="${E.asset('assets/logo-google.png')}" style="width:92px;height:32px;object-fit:contain;object-position:0 50%"></div>
        <div style="margin-top:16px;font-weight:600;font-size:22px;color:#16181d">Buy · ${E.esc(String(p.shares ? p.shares.value : ''))} shares</div>
        <div style="margin-top:12px;height:10px;width:170px;border-radius:5px;background:#eee"></div></div>`);
    return E.el(`<div class="abs"></div>`);
  };
  return {
    win: [T, N],
    events: [...times, ...(p.clutter || []).map((_, i) => (at.clutter ?? T) + i * 0.333)],
    build() {
      const scr = S.screen(cam, '#000');
      (p.clutter || []).forEach((c, i) => { const el = make(c.kind); pieces.push(S.piece(scr, el, c.x, c.y, c.rot, c.from)) });
      st = S.statement(scr, p.words, times, { size: 40 });
    },
    render(t) {
      E.frame.sub = 'off';
      st.render(t);
      pieces.forEach((f, i) => f(t, (at.clutter ?? T) + i * 0.333));
      if (at.burst !== undefined) st.burst(t, at.burst);
    },
  };
});
