// Caption style "seismo" — the signature subtitle. Each cue sits on a live seismograph trace: a hairline runs under
// the words as their sense group lands, a stylus dot rides at the end of the last spoken word, and the emphasised word
// is recorded as one damped tremor in the line (a short burst that settles and stays drawn). Calm, one move per cue.
'use strict';
E.capStyle('seismo', {
  build(c, i, el) {
    const W = 817, right = i % 2 === 1, words = c.words || [];
    const tone = k => { const s = String(k || ''); return /loss|_/.test(s) ? 2 : /gain|\^/.test(s) ? 3 : 1 };
    const box = E.el(`<div style="position:absolute;${right ? 'right:0' : 'left:0'};bottom:46px;max-width:${W}px;white-space:nowrap;line-height:1.12;letter-spacing:-.025em;text-align:${right ? 'right' : 'left'}"></div>`);
    const fs = Math.max(40, Math.min(54, Math.floor((W - 20) / Math.max(1, words.map(w => w.t).join(' ').length * 0.53))));
    const spans = words.map(w => {
      const s = E.el(`<span style="display:inline-block;font-size:${fs}px;font-weight:${w.k ? 650 : 560};white-space:pre">${E.esc(w.t)}${w.sp === false ? '' : ' '}</span>`);
      box.appendChild(s); return s;
    });
    const svg = E.el(`<svg width="${W}" height="70" viewBox="0 0 ${W} 70" style="position:absolute;left:0;bottom:0;overflow:visible"><polyline fill="none" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/><circle r="7"/></svg>`);
    const pl = svg.children[0], dot = svg.children[1];
    el.appendChild(svg); el.appendChild(box);
    let geo = null;                                       // measured once the fonts have laid out
    const hash = n => { const x = Math.sin(n * 127.1 + i * 311.7) * 43758.5453; return x - Math.floor(x) };
    return (t, o) => {
      const col = Array.isArray(o.col) ? o.col : [o.col || 'var(--ink)', o.col || 'var(--ink)', 'var(--loss)', 'var(--gain)'];
      if (!geo) {
        const bl = box.offsetLeft;
        geo = spans.map(s => [bl + s.offsetLeft, bl + s.offsetLeft + s.offsetWidth - (s.textContent.endsWith(' ') ? fs * 0.26 : 0)]);
      }
      let end = geo.length ? geo[0][0] : 0, shown = 0;
      words.forEach((w, j) => {
        const k = E.P(t, w.at - 0.04, w.at + 0.22), e = E.eOut(k);
        if (k > 0) { shown = j; end = E.lerp(geo[j][0], geo[j][1], e) }
        E.css(spans[j], { opacity: e, filter: `blur(${(1 - e) * 8}px)`, transform: `translateX(${(1 - e) * (right ? 14 : -14)}px)`,
          color: w.k ? col[tone(w.k)] : col[0] });
      });
      const x0 = geo.length ? geo[0][0] : 0, base = 30, pts = [];
      const kj = words.findIndex(w => w.k), kx = kj >= 0 ? (geo[kj][0] + geo[kj][1]) / 2 : -1e4;
      const ka = kj >= 0 ? E.P(t, words[kj].at, words[kj].at + 0.12) : 0, kd = kj >= 0 ? E.P(t, words[kj].at + 0.12, words[kj].at + 0.7) : 0;
      const A = 20 * ka * (1 - 0.45 * E.eOut(kd));          // burst, then settles to the recorded height and holds
      for (let x = x0; x <= end + 0.1; x += 4) {
        const n = Math.floor(x / 4), jit = (hash(n) - 0.5) * 2.2;
        const dx = x - kx, burst = A * Math.exp(-(dx * dx) / (2 * 34 * 34)) * Math.sin(dx / 7.5);
        pts.push(`${x.toFixed(1)},${(base + jit + burst).toFixed(1)}`);
      }
      pl.setAttribute('points', pts.join(' ')); pl.setAttribute('stroke', col[0]); pl.style.opacity = .55;
      dot.setAttribute('cx', end); dot.setAttribute('cy', base); dot.setAttribute('fill', 'var(--accent)');
      dot.style.opacity = words.length && t >= words[0].at - 0.04 ? 1 : 0;
    };
  },
});
