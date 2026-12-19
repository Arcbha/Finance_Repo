// @shot {"props": ["shares", "buy", "fx", "paid"], "anchors": ["in", "buy", "qty", "price", "fx", "pay", "click"]}
// The product UI (reference 59–70 s): a white app window on a peach ground. Fields pop on their spoken words;
// the share count ticks at 15 Hz while ten share tiles drop in one per grid frame (spec a, map-tile stack).
'use strict';
E.shot('SolOrder', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  let win, tab, co, f = {}, tiles = [], pay, btn, cur;
  const n = p.shares.value;
  return {
    win: [T, N],
    events: [T, at.buy, at.qty, at.qty + 0.6, at.price, at.fx, at.pay, at.click],
    build() {
      const scr = S.screen(cam, 'linear-gradient(90deg,#f39a52 0%,#f8c79c 9%,#fbe7d6 18%,#fbf1e8 100%)');
      win = S.window(scr, 'Orders');
      const m = E.el(`<div class="abs" style="left:240px;top:0;width:640px;height:580px"></div>`); win.append(m);
      tab = E.el(`<div class="abs" style="left:0;top:22px;display:flex;gap:26px;font-weight:600;font-size:18px;color:#a39a92"><span class="b" style="padding-bottom:8px">Buy</span><span>Sell</span></div>`); m.append(tab);
      m.append(E.el(`<div class="abs" style="left:0;top:58px;width:640px;height:1px;background:#efe7e0"></div>`));
      co = E.el(`<div class="abs" style="left:0;top:78px;display:flex;align-items:center;gap:14px"><img src="${E.asset('assets/logo-google.png')}" style="width:104px;height:36px;object-fit:contain;object-position:0 50%"><span style="font-weight:500;font-size:18px;color:${S.GREY}">Alphabet Inc. · GOOGL · Nasdaq</span></div>`); m.append(co);
      [['qty', 'Quantity'], ['price', 'Price per share'], ['fx', 'Dollar rate']].forEach(([k, l], i) => {
        const b = E.el(`<div class="abs" style="left:${i * 212}px;top:134px;width:198px;height:98px;border-radius:12px;background:#fff;box-shadow:inset 0 0 0 1.5px #efe7e0;padding:14px 16px">
          <div style="font-weight:500;font-size:16px;color:${S.GREY}">${l}</div><div class="v" style="margin-top:8px;font-weight:600;font-size:34px;letter-spacing:-.02em;color:#c9c2bb">—</div></div>`);
        m.append(b); f[k] = b.querySelector('.v');
      });
      for (let i = 0; i < n; i++) { const tl = E.el(`<div data-asset="share-tile" class="abs" style="left:${i * 50}px;top:252px;width:42px;height:42px;border-radius:10px;background:#fff;box-shadow:0 2px 6px rgba(0,0,0,.12);display:none;align-items:center;justify-content:center;font-weight:700;font-size:22px;color:#4285F4">G</div>`); m.append(tl); tiles.push(tl) }
      m.append(E.el(`<div class="abs" style="left:0;top:322px;width:640px;height:1px;background:#efe7e0"></div>`));
      m.append(E.el(`<div class="abs" style="left:0;top:344px;font-weight:500;font-size:18px;color:${S.GREY}">You pay</div>`));
      pay = E.el(`<div class="abs" style="left:0;top:372px;font-weight:650;font-size:52px;letter-spacing:-.03em;color:${S.INK};opacity:0">${S.inr(p.paid.value)}</div>`); m.append(pay);
      btn = E.el(`<div class="abs" style="left:470px;top:378px;width:150px;height:54px;border-radius:27px;background:${S.INK};color:#fff;font-weight:600;font-size:20px;display:flex;align-items:center;justify-content:center">Buy</div>`); m.append(btn);
      cur = S.cursor(); win.append(cur);
    },
    render(t) {
      E.frame.sub = 'dark';
      const u = S.settle(P(S.q(t - T), 0, 0.13));                          // first-frame settle (spec a)
      css(win, { transform: `scale(${E.lerp(1.04, 1, u)})`, transformOrigin: '50% 30%' });
      css(tab.firstChild, { color: t >= at.buy ? S.INK : '#a39a92', borderBottom: t >= at.buy ? `3px solid ${S.INK}` : '3px solid transparent' });
      co.style.opacity = t >= at.buy ? 1 : 0;
      const q = t < at.qty ? 0 : Math.min(n, 1 + Math.floor((t - at.qty) * 15));
      f.qty.textContent = q ? String(q) : '—'; f.qty.style.color = q ? S.INK : '#c9c2bb';
      tiles.forEach((tl, i) => { const on = q > i; tl.style.display = on ? 'flex' : 'none'; tl.style.transform = `rotate(${(S.hash(i) - .5) * 14}deg)` });
      f.price.textContent = t >= at.price ? S.usd(p.buy.value) : '—'; f.price.style.color = t >= at.price ? S.INK : '#c9c2bb';
      f.fx.textContent = t >= at.fx ? S.inr(p.fx.value) : '—'; f.fx.style.color = t >= at.fx ? S.INK : '#c9c2bb';
      pay.style.opacity = t >= at.pay ? 1 : 0;
      // pointer travels to Buy and clicks (eased, then a press)
      const k = E.eIO(P(t, at.click - 0.5, at.click - 0.05)), x = E.lerp(820, 240 + 545, k), y = E.lerp(560, 400, k);
      css(cur, { opacity: t >= at.click - 0.5 ? 1 : 0, transform: `translate(${x}px,${y}px) scale(${t >= at.click && t < at.click + 0.12 ? .85 : 1})` });
      const done = t >= at.click + 0.12;
      btn.textContent = done ? 'Bought ✓' : 'Buy'; btn.style.background = done ? '#1f9d55' : S.INK;
    },
  };
});
