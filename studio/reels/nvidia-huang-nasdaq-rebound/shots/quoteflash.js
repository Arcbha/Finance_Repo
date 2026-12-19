// quoteflash.js — signature subtitle (T10, T39) for nvidia-huang-nasdaq-rebound: the caption is the headline, fixed at
// the top of the frame (y ≈ 270, above the chapter rail). Each 2–3-word group rises into place inside its own line
// mask (TRANSITIONS: replace-line curve E.bez(.25,.8,.25,1), 0.22 s; opacity on a shorter curve; a 0.13 s blur settle),
// followers trail the lead word by uneven offsets. An emphasised word lands in a QUOTE CELL that flashes like a price
// update on a trading terminal — green with an uptick for *^gain*, red with a downtick for *_loss*, blue for a plain
// *accent* — then settles to a pale fill + hairline + four corner handles. Older words grey as the next group lands.
// Variant 'quote-cite': the board's own words, set in serif italic between hairline quote marks.
'use strict';
(() => {
  const { P, lerp, css } = E, B = E.bez;
  const rise = B(.25, .8, .25, 1), fade = B(.4, 0, .2, 1), settle = B(.08, .55, .2, 1), blurE = B(.5, 1, .89, 1);
  const FOLLOW = [0, .06, .13, .17, .24];
  const tick = (up, col) => `<span class="tk" style="display:inline-block;width:0;height:0;margin-left:8px;vertical-align:middle;border-left:9px solid transparent;border-right:9px solid transparent;${up ? 'border-bottom' : 'border-top'}:15px solid ${col}"></span>`;
  const make = cite => ({
    build(c, i, el) {
      css(el, { top: '-984px', height: '160px' });
      const tone = k => k === '^' ? E.T.gainRGB : k === '_' ? E.T.lossRGB : '255,255,255';
      // group rank of each word (words of one reveal group share their landing time)
      let rank = 0; const rk = c.words.map((w, j) => (rank = j && w.at === c.words[j - 1].at ? rank + 1 : 0));
      const html = c.words.map((w, j) => {
        const k = w.k, num = /\d/.test(w.t), serif = cite || (k && !num);
        const face = serif ? `font-family:'Instrument Serif',Inter,serif;font-style:italic;font-weight:400;font-size:58px;letter-spacing:-.005em` : 'font-size:46px;font-weight:600;letter-spacing:-.02em';
        const box = k ? `<span class="bx" style="position:absolute;left:-10px;right:-10px;top:6%;bottom:2%;border-radius:6px;transform-origin:0 50%"></span>${[[0, 0], [1, 0], [0, 1], [1, 1]].map(([x, y]) => `<span class="hd" style="position:absolute;${x ? 'right' : 'left'}:-13px;${y ? 'bottom' : 'top'}:-1px;width:6px;height:6px;background:rgb(${tone(k)})"></span>`).join('')}` : '';
        return `<span style="display:inline-block;overflow:hidden;vertical-align:bottom;padding:2px 12px 4px;margin:0 -6px"><span class="w" style="position:relative;display:inline-block;${face};color:#fff">${box}<span style="position:relative">${E.esc(w.t)}</span>${k === '^' ? tick(true, `rgb(${tone(k)})`) : k === '_' ? tick(false, `rgb(${tone(k)})`) : ''}</span></span>${w.sp ? ' ' : ''}`;
      }).join('');
      const q = cite ? `<span style="font-family:'Instrument Serif',serif;font-style:italic;font-size:50px;color:rgba(255,255,255,.6)">“</span>` : '';
      const q2 = cite ? `<span style="font-family:'Instrument Serif',serif;font-style:italic;font-size:50px;color:rgba(255,255,255,.6)">”</span>` : '';
      el.innerHTML = `<div style="position:absolute;left:0;top:0;width:817px;text-align:center;line-height:1.16;text-shadow:0 2px 18px rgba(0,0,0,.55)">${q}${html}${q2}</div>`;
      const ws = [...el.querySelectorAll('.w')].map((s, j) => ({ s, w: c.words[j], at: c.words[j].at + FOLLOW[Math.min(rk[j], 4)], bx: s.querySelector('.bx'), hd: [...s.querySelectorAll('.hd')], tk: s.querySelector('.tk'), rgb: tone(c.words[j].k) }));
      const groups = [...new Set(c.words.map(w => w.at))];
      return t => {
        ws.forEach((o, j) => {
          const u = t - o.at, m = rise(P(u, 0, .22)), op = fade(P(u, 0, .12)), bl = 1 - blurE(P(u, 0, .13));
          const nextG = groups.find(g => g > o.w.at), old = nextG !== undefined ? fade(P(t, nextG, nextG + .15)) : 0;
          css(o.s, { transform: `translateY(${(1 - m) * 105}%)`, opacity: op, filter: bl > .01 ? `blur(${bl * 6}px)` : 'none', color: o.w.k ? '#fff' : `rgba(255,255,255,${lerp(1, .64, old)})` });
          if (o.bx) {
            const sx = settle(P(u, .02, .2)), fl = 1 - settle(P(u, .1, .55));
            css(o.bx, { transform: `scaleX(${sx})`, background: `rgba(${o.rgb},${((o.w.k === 'a' ? .1 : .2) + (o.w.k === 'a' ? .3 : .55) * fl).toFixed(3)})`, boxShadow: `inset 0 0 0 1px rgba(${o.rgb},.95)` });
            o.hd.forEach(h => h.style.opacity = P(u, .16, .24));
            if (o.tk) { const tk = settle(P(u, .12, .36)); css(o.tk, { transform: `translateY(${(1 - tk) * (o.w.k === '^' ? 10 : -10)}px)`, opacity: tk }) }
          }
        });
      };
    },
  });
  E.capStyle('quote-flash', make(false));
  E.capStyle('quote-cite', make(true));
})();
