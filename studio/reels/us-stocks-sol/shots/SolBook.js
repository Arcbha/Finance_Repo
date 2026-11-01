// @shot {"props": [], "anchors": ["in", "scroll", "few", "click", "steps"]}
// A grey-white list UI scrolled in 15 Hz steps (reference 28–34 s mail scroll; spec c, one ease-in-out drawn with big
// jumps, then a still read): an order book with a full sellers column and an almost empty buyers column. Then the
// pointer presses Sell, the ask slider snaps down three times, and the button turns red.
'use strict';
E.shot('SolBook', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3, steps = E.arr(at.steps), R = 40, RH = 54;
  let list, hl, btn, knob, fill, cur, spin;
  return {
    win: [T, N],
    events: [T, at.scroll, at.few, at.click, ...steps],
    build() {
      const scr = S.screen(cam, '#eeeeee');
      scr.append(E.el(`<div class="abs" style="left:0;top:0;width:${S.W}px;height:${S.H}px;background:repeating-linear-gradient(115deg,rgba(0,0,0,.018) 0 3px,transparent 3px 9px)"></div>`));
      const head = E.el(`<div class="abs" style="left:60px;top:22px;width:880px;height:70px">
        <div style="font-weight:600;font-size:22px;color:${S.INK}">Order book <span style="font-weight:500;color:${S.GREY}">· a small US stock</span></div>
        <div style="position:absolute;left:0;top:42px;font-weight:600;font-size:18px;color:${S.INK}"><span class="by" style="position:relative;padding:0 4px">Buyers</span></div>
        <div style="position:absolute;left:460px;top:42px;font-weight:600;font-size:18px;color:${S.INK}">Sellers</div></div>`);
      scr.append(head); hl = head.querySelector('.by');
      const vp = E.el(`<div class="abs" style="left:60px;top:100px;width:880px;height:216px;overflow:hidden"></div>`); scr.append(vp);
      list = E.el(`<div data-asset="order-book" class="abs" style="left:0;top:0;width:880px;height:${R * RH}px"></div>`); vp.append(list);
      for (let i = 0; i < R; i++) {
        const has = i === R - 3;                                         // one lone bid near the end of the list
        list.append(E.el(`<div class="abs" style="left:0;top:${i * RH}px;width:420px;height:${RH - 10}px;border-radius:8px;${has ? 'background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.08)' : 'border:2px dashed #d6d6d6'}">${has ? `<div style="position:absolute;left:16px;top:16px;width:${120}px;height:12px;border-radius:6px;background:#1f9d55"></div>` : ''}</div>`));
        list.append(E.el(`<div class="abs" style="left:460px;top:${i * RH}px;width:420px;height:${RH - 10}px;border-radius:8px;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.06)">
          <div style="position:absolute;left:14px;top:10px;padding:2px 10px;border-radius:6px;background:#fde4e1;color:#d33a2c;font-weight:600;font-size:16px">Sell</div>
          <div style="position:absolute;left:80px;top:16px;width:${80 + S.hash(i) * 220}px;height:12px;border-radius:6px;background:#e4e4e4"></div></div>`));
      }
      // bottom bar: ask slider + Sell button
      const bar = E.el(`<div class="abs" style="left:0;top:326px;width:${S.W}px;height:112px;background:#fff;box-shadow:0 -1px 0 #e2e2e2,0 1px 0 #e2e2e2"></div>`); scr.append(bar);
      bar.append(E.el(`<div class="abs" style="left:60px;top:16px;font-weight:500;font-size:16px;color:${S.GREY}">Your asking price</div>`));
      bar.append(E.el(`<div class="abs" style="left:60px;top:52px;width:520px;height:10px;border-radius:5px;background:#e8e8e8"></div>`));
      fill = E.el(`<div class="abs" style="left:60px;top:52px;width:520px;height:10px;border-radius:5px;background:${S.INK};transform-origin:0 50%"></div>`); bar.append(fill);
      knob = E.el(`<div data-asset="ask-knob" class="abs" style="left:0;top:43px;width:28px;height:28px;border-radius:50%;background:#fff;box-shadow:0 0 0 3px ${S.INK},0 2px 6px rgba(0,0,0,.2)"></div>`); bar.append(knob);
      btn = E.el(`<div class="abs" style="left:720px;top:30px;width:220px;height:58px;border-radius:29px;background:${S.INK};color:#fff;font-weight:600;font-size:20px;display:flex;align-items:center;justify-content:center;gap:10px"><span class="sp" style="display:none;width:18px;height:18px;border-radius:50%;border:3px solid rgba(255,255,255,.35);border-top-color:#fff"></span><span class="tx">Sell</span></div>`); bar.append(btn);
      spin = btn.querySelector('.sp');
      cur = S.cursor(); scr.append(cur);
    },
    render(t) {
      E.frame.sub = 'dark';
      const u = S.diveE(P(S.q(t), at.scroll, at.few));
      list.style.transform = `translateY(${-u * (R * RH - 216)}px)`;
      hl.style.background = `linear-gradient(transparent 55%,${S.YEL} 55%) no-repeat 0 0/${E.eOut(P(t, at.few, at.few + 0.3)) * 100}% 100%`;
      const fr = [1, 0.78, 0.6, 0.44], k = steps.reduce((a, c, i) => t >= c ? i + 1 : a, 0);
      const prev = fr[Math.max(0, k - 1)], v = k ? E.lerp(prev, fr[k], E.eBack(P(t, steps[k - 1], steps[k - 1] + 0.2))) : 1;   // 5-frame eased snap
      fill.style.transform = `scaleX(${v})`; knob.style.left = (60 + 520 * v - 14) + 'px';
      fill.style.background = k ? '#d33a2c' : S.INK; knob.style.boxShadow = `0 0 0 3px ${k ? '#d33a2c' : S.INK},0 2px 6px rgba(0,0,0,.2)`;
      const kc = E.eIO(P(t, at.click - 0.55, at.click - 0.05));
      css(cur, { opacity: t >= at.click - 0.55 ? 1 : 0, transform: `translate(${E.lerp(560, 840, kc)}px,${E.lerp(220, 370, kc)}px) scale(${t >= at.click && t < at.click + 0.12 ? .85 : 1})` });
      const wait = t >= at.click && k < 3, sold = k >= 3 && t >= steps[2] + 0.25;
      spin.style.display = wait ? 'inline-block' : 'none'; spin.style.transform = `rotate(${t * 540}deg)`;
      btn.querySelector('.tx').textContent = sold ? 'Sold cheap' : wait ? 'Finding a buyer…' : 'Sell';
      btn.style.background = sold ? '#d33a2c' : wait ? '#5b5f68' : S.INK;
    },
  };
});
