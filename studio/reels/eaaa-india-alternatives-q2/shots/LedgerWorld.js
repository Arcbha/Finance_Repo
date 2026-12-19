// LedgerWorld — the reel's own subtitle, "ledger-ink" (explainer-director, fix loop 1). It keeps the engine's serif
// subtitle grammar (small lead-in, the emphasised word large in italic serif, alternating indent, words landing on their
// spoken time, colours from the caption mode: pale on S1's petrol theatre, ink on S2's sage ledger, near-white on S3's
// indigo vault), and adds one rule: V10, one number in one place. A figure the picture owns is dropped from the line
// while that picture shows it, and the words around it stay grammatical:
//   S1 (ShadowShow owns 140%)      "a 140% dividend."   → "a dividend."
//   S2 (the ₹5 coin, 'in'→'so')    "But that's on a ₹5"  → "But that's on a"   (+ "face value," = "on a face value")
//   S2 (the ₹7 coin, 'so'→'The')   "so it's ₹7 a share." → "so it pays a share."
// Windows come from the shots' own anchors in the timeline (they follow a re-timed take), never typed seconds.
'use strict';
(() => {
  const { P, eOut, lerp, css, esc } = E;
  const W = 817, KEYMAX = 136;
  const fig = w => /\d/.test(w.t);
  function windows() {
    const S = (E.tl && E.tl.shots) || [], hook = S.find(s => s.type === 'ShadowShow'), led = S.find(s => s.type === 'LedgerPost');
    if (!led) return [];
    const a = led.at;
    return [
      { from: hook ? hook.at.in : -1, to: a.in, sub: null },          // the 140% puppet
      { from: a.in, to: a.so, sub: null },                             // the ₹5 coin
      { from: a.so, to: a.the, sub: { "it's": 'it pays' } },           // the ₹7 coin (the verb carries the payout)
    ];
  }
  const keyOf = toks => {                                              // contiguous emphasised words; figures stay small
    const grp = [];
    toks.forEach((w, j) => { if (!w.k) return; if (grp.length && grp[grp.length - 1].at(-1) === j - 1) grp[grp.length - 1].push(j); else grp.push([j]) });
    return grp.find(g => E.tl.figureKeys || !g.some(j => fig(toks[j]))) || [];
  };

  E.capStyle('ledger-ink', {
    build(c, i, el) {
      const WIN = windows();
      const own = w => WIN.find(x => fig(w) && w.at >= x.from - 0.05 && w.at < x.to);
      const hidden = c.words.filter(own);
      const subs = Object.assign({}, ...hidden.map(w => own(w).sub || {}));
      const toks = c.words.filter(w => !own(w)).map(w => ({ ...w, t: subs[w.t] || w.t }));
      if (!toks.length) return () => { el.style.opacity = 0 };
      const right = i % 2 === 1, side = `${right ? 'right:0' : 'left:0'};text-align:${right ? 'right' : 'left'}`;
      const span = (w, cls, size, wt, last) => `<span class="w ${cls}" style="font-size:${size}px;font-weight:${wt}">${esc(w.t)}${w.sp && !last ? ' ' : ''}</span>`;
      const n = toks.length, ki = keyOf(toks);
      let html;
      if (!ki.length) {
        html = `<div style="position:absolute;${side};bottom:24px;max-width:${W}px;line-height:1.08;letter-spacing:-.025em">${toks.map((w, j) => span(w, '', 58, 600, j === n - 1)).join('')}</div>`;
      } else {
        const a = ki[0], b = ki[ki.length - 1], key = toks.slice(a, b + 1).map(w => w.t + (w.sp ? ' ' : '')).join('').trim();
        const ks = Math.min(KEYMAX, Math.floor(W / Math.max(1, key.length * 0.4)));
        const tail = toks.slice(b + 1), tailW = tail.map(w => w.t).join(' ').length * 40 * 0.5 + 16;
        const inline = key.length * ks * 0.42 + tailW <= W;
        html = `<div style="position:absolute;${side};bottom:18px;letter-spacing:-.02em">
          <div style="line-height:1.1;margin-bottom:-6px">${toks.slice(0, a).map(w => span(w, '', 40, 500)).join('')}</div>
          <div class="key" style="line-height:.98;white-space:nowrap">${toks.slice(a, b + 1).map((w, j) => span(w, 'serif', ks, 400, a + j === n - 1)).join('')}${inline && tail.length ? `<span style="display:inline-block;width:14px"></span>${tail.map((w, j) => span(w, '', 40, 500, b + 1 + j === n - 1)).join('')}` : ''}</div>
          ${inline ? '' : `<div style="line-height:1.1;margin-top:10px;${right ? 'margin-right' : 'margin-left'}:${Math.round(ks * 1.2)}px">${tail.map((w, j) => span(w, '', 40, 500, b + 1 + j === n - 1)).join('')}</div>`}</div>`;
      }
      el.innerHTML = html;
      const spans = [...el.querySelectorAll('.w')];
      return (t, o) => {
        const col = o.col;
        spans.forEach((s, j) => {
          const w = toks[j], big = s.classList.contains('serif'), on = t >= w.at, k = eOut(P(t, w.at - 0.04, w.at + (big ? 0.3 : 0.2)));
          const cur = on && t < (toks[j + 1] ? toks[j + 1].at : c.out), tint = w.k === '_' ? col[2] : w.k === '^' ? col[3] : w.k ? col[1] : col[0];
          css(s, { opacity: k * (big || cur || t < w.at ? 1 : 0.78), filter: `blur(${(1 - k) * (big ? 16 : 10)}px)`, transform: `scale(${lerp(big ? 1.14 : 1.06, 1, k)})`,
            color: tint, textShadow: o.glow, transformOrigin: '0 80%' });
          if (big) s.style.background = E.T.capMarker && o.mode === 'light'
            ? `linear-gradient(transparent 58%,${E.T.accent} 58%,${E.T.accent} 90%,transparent 90%) no-repeat 0 0/${100 * eOut(P(t, w.at + 0.05, w.at + 0.4))}% 100%` : 'none';
        });
      };
    },
  });
})();
