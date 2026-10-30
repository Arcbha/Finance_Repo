// @shot {"props": ["role", "name", "quote"], "anchors": ["in", "name", "clear", "quote"]}
// QuoteScreen — macro on the cash machine's own screen: the glass fills the frame (LCD pixel grid, scanlines, the
// street's lights reflected in it). The analyst's name prints on it like an account holder; then two words of his
// quote replace it. The full quote is the subtitle.
// props: role (small line), name, quote [line1, line2]
// anchors: in, name, clear (name card wipes), quote (quote lands)
'use strict';
E.shot('QuoteScreen', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const { P, eOut, eIO, lerp, css, esc } = E, h = E.kh;
  let glass, refl, bok, role, name, quote, cur;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 850, 1.06]],
    events: [T, T + 0.3, at.name, at.clear, at.quote, at.quote + 0.4],
    build() {
      glass = E.el(`<div class="abs" style="left:-220px;top:-260px;width:1520px;height:2440px;overflow:hidden;background:radial-gradient(70% 46% at 50% 36%,rgba(var(--accentRGB),.42),rgba(var(--accentRGB),.12) 55%,rgba(6,14,8,.97) 90%),#020403">
        <div class="abs" style="inset:0;background:repeating-linear-gradient(180deg,rgba(0,0,0,0) 0 5px,rgba(0,0,0,.35) 5px 7px),repeating-linear-gradient(90deg,rgba(0,0,0,0) 0 5px,rgba(0,0,0,.22) 5px 7px)"></div>
        <div class="abs bok" style="inset:0"></div>
        <div class="abs refl" style="top:-10%;width:260px;height:120%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.07),rgba(255,255,255,0));transform:rotate(16deg)"></div>
        <div class="abs" style="inset:0;background:radial-gradient(75% 60% at 50% 45%,rgba(0,0,0,0),rgba(0,0,0,.75))"></div></div>`);
      bok = glass.querySelector('.bok'); refl = glass.querySelector('.refl');
      for (let i = 0; i < 9; i++) bok.append(E.el(`<div class="abs" style="width:${200 + h(i) * 240}px;height:${200 + h(i) * 240}px;border-radius:50%;filter:blur(30px);background:rgba(${i % 3 === 0 ? '255,170,80' : i % 3 === 1 ? '90,190,255' : 'var(--accentRGB)'},.22)"></div>`));
      // a bezel edge top and bottom: we are pressed against the machine
      const bz = E.el(`<div class="abs" style="left:-220px;top:-260px;width:1520px;height:2440px;pointer-events:none;box-shadow:inset 0 330px 0 -10px #0b0d10,inset 0 -560px 0 -10px #0b0d10"></div>`);
      role = E.el(`<div class="abs" style="left:110px;top:640px;width:740px;text-align:center;font-weight:600;font-size:32px;letter-spacing:.22em;color:var(--accent);text-shadow:0 0 14px rgba(var(--accentRGB),.8)">${esc(p.role)}</div>`);
      name = E.el(`<div class="abs" style="left:110px;top:694px;width:740px;text-align:center;font-weight:650;font-size:92px;line-height:1;letter-spacing:.01em;color:var(--accentHi);text-shadow:0 0 22px rgba(var(--accentRGB),.9),0 0 2px rgba(var(--accentRGB),1)">${esc(p.name)}</div>`);
      quote = E.el(`<div class="abs" style="left:100px;top:610px;width:760px;text-align:center;font-weight:650;font-size:74px;line-height:1.08;letter-spacing:.005em;color:var(--accentHi);text-shadow:0 0 24px rgba(var(--accentRGB),.9),0 0 2px rgba(var(--accentRGB),1)">${esc(p.quote[0])}<br>${esc(p.quote[1])}</div>`);
      cur = E.el(`<div class="abs" style="left:454px;top:842px;width:48px;height:12px;background:var(--accentHi);box-shadow:0 0 14px rgba(var(--accentRGB),.9)"></div>`);
      cam.append(glass, bz, role, name, quote, cur);
    },
    render(t) {
      const en = eOut(P(t, T, T + 0.4)), ex = P(t, N, N + 0.45);
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${(1 - en) * 16 + ex * 16}px)` });
      [...bok.children].forEach((b, i) => css(b, { left: (200 + h(i + 3) * 1100 + 40 * Math.sin(t * .3 + i)) + 'px', top: (600 + h(i + 4) * 1300) + 'px' }));
      css(refl, { left: (((t * 70) % 1900) - 300) + 'px' });
      const wipe = eIO(P(t, at.clear - 0.05, at.clear + 0.2));
      E.blurIn(role, t, T + 0.15, .3, 0); E.blurIn(name, t, at.name, .32, 0);
      role.style.opacity = String(+role.style.opacity * (1 - wipe)); name.style.opacity = String(+name.style.opacity * (1 - wipe));
      E.blurIn(quote, t, at.quote, .34, 0);
      // a block cursor blinks under whatever is on the glass
      cur.style.opacity = String(Math.sin(t * 6.3) > 0 ? .9 : 0);
      cur.style.top = (t < at.quote ? 812 : 842) + 'px';
    },
  };
});
