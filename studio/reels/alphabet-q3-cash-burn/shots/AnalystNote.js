// @shot {"props": ["name", "role", "source", "lead", "quote"], "anchors": ["in", "name", "lead", "quote"]}
// AnalystNote — the attributed view, lit like a title card in the boiler room: who he is (name + role + where he
// said it) lands on his name; the lead on 'paying for AI'; his own words land phrase by phrase, the key word hot.
// props: name, role, source, lead, quote [lines…, "*word*" marks the hot word]
// anchors: in, name, lead, quote [one per line]
'use strict';
E.shot('AnalystNote', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const { P, eOut, css, esc } = E, Q = E.arr(at.quote);
  let nm, rl, src, lead, mark, lines;
  const hot = s => esc(s).replace(/\*([^*]+)\*/g, (m, w) => `<span style="background-image:linear-gradient(0deg,var(--lossHi),var(--accentHi) 60%);-webkit-background-clip:text;background-clip:text;color:transparent">${w}</span>`);
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 820, 1.045]],
    capModes: [[T, N, 'dark']],
    events: [T, at.name, at.name + 0.3, at.lead, ...Q],
    build() {
      nm = E.el(`<div class="abs" style="left:130px;top:300px;font-weight:650;font-size:72px;letter-spacing:-.02em;color:var(--surf0)">${esc(p.name)}</div>`);
      rl = E.el(`<div class="abs" style="left:132px;top:386px;font-weight:500;font-size:32px;color:var(--accentHi)">${esc(p.role)}</div>`);
      src = E.el(`<div class="abs" style="left:132px;top:432px;font-weight:500;font-size:26px;color:rgba(255,250,243,.62)">${esc(p.source)}</div>`);
      lead = E.el(`<div class="abs" style="left:132px;top:516px;font-weight:600;font-size:34px;color:rgba(255,250,243,.82)">${esc(p.lead)}</div>`);
      mark = E.el(`<div class="abs" style="left:112px;top:566px;font-family:Inter;font-weight:600;font-size:200px;line-height:1;color:var(--accent);opacity:.9">“</div>`);
      lines = p.quote.map((s, i) => E.el(`<div class="abs" style="left:132px;top:${740 + i * 92}px;width:720px;white-space:nowrap;font-weight:650;font-size:68px;letter-spacing:-.025em;color:var(--surf0);filter:drop-shadow(0 6px 22px rgba(0,0,0,.6))">${hot(s)}</div>`));
      cam.append(nm, rl, src, lead, mark, ...lines);
    },
    render(t) {
      const ex = P(t, N, N + 0.45); css(ctx.layer, { opacity: 1 - ex, filter: `blur(${ex * 16}px)` });
      E.blurIn(nm, t, at.name, .34, 0); E.blurIn(rl, t, at.name + 0.18, .32, 0); E.blurIn(src, t, at.name + 0.34, .32, 0);
      E.blurIn(lead, t, at.lead, .32, 0);
      E.blurIn(mark, t, Q[0] - 0.12, .3, 0);
      lines.forEach((el, i) => E.blurIn(el, t, Q[Math.min(i, Q.length - 1)], .34, 0));
      // the quote glows a little warmer as it completes
      mark.style.textShadow = `0 0 ${30 + 20 * eOut(P(t, Q[0], Q[Q.length - 1] + 0.6))}px rgba(var(--accentRGB),.8)`;
    },
  };
});
