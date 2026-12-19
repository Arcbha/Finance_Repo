// caption style: sprout — a hairline of soil runs under the cue; every word grows up out of it on its spoken time
// (clipped at the soil line, eased out), and the emphasised word unfurls a small leaf above its last letter.
'use strict';
(() => {
  const W = 817;
  E.capStyle('sprout', {
    build(c, i, el) {
      const right = i % 2 === 1, toks = c.words;
      el.innerHTML = `<div class="sp-wrap" style="position:absolute;${right ? 'right:0' : 'left:0'};bottom:34px;max-width:${W}px;text-align:${right ? 'right' : 'left'};line-height:1.12;letter-spacing:-.02em">
        ${toks.map(w => `<span class="sp-cell" style="display:inline-block;overflow:hidden;vertical-align:bottom;padding:0 0 6px;margin-right:${w.sp ? 14 : 0}px;position:relative">
            <span class="sp-w" style="display:inline-block;font-size:54px;font-weight:600;white-space:pre">${E.esc(w.t)}</span></span>`).join('')}
        <div class="sp-soil" style="position:absolute;left:-6px;right:-6px;bottom:-4px;height:3px;border-radius:2px;transform-origin:${right ? '100%' : '0'} 50%"></div>
      </div>`;
      const cells = [...el.querySelectorAll('.sp-cell')], words = [...el.querySelectorAll('.sp-w')], soil = el.querySelector('.sp-soil');
      // leaf for the emphasised word(s): a two-path SVG pinned to the top-right of the last emphasised word
      const leaves = [];
      toks.forEach((w, j) => {
        if (!w.k || (toks[j + 1] && toks[j + 1].k)) return;
        const lf = E.el(`<svg width="46" height="40" viewBox="0 0 46 40" style="position:absolute;overflow:visible;pointer-events:none">
          <path d="M4 38 C 8 22, 20 8, 42 4 C 38 22, 24 34, 4 38 Z" />
          <path d="M4 38 C 16 26, 26 16, 38 8" fill="none" stroke-width="2" /></svg>`);
        el.appendChild(lf); leaves.push({ lf, j });
      });
      return (t, { col, glow }) => {
        const first = toks[0].at;
        E.css(soil, { background: `rgba(${E.T.accentRGB},.85)`, transform: `scaleX(${E.eOut(E.P(t, first - 0.12, first + 0.25))})` });
        words.forEach((s, j) => {
          const w = toks[j], k = E.eOut(E.P(t, w.at - 0.05, w.at + 0.26));
          const tint = w.k === '_' ? col[2] : w.k === '^' ? col[3] : w.k ? col[1] : col[0];
          E.css(s, { transform: `translateY(${(1 - k) * 105}%)`, color: tint, textShadow: glow, opacity: k > 0 ? 1 : 0 });
        });
        for (const { lf, j } of leaves) {
          const cell = cells[j], w = toks[j], k = E.P(t, w.at + 0.18, w.at + 0.5);
          const host = el.firstElementChild, x = host.offsetLeft + cell.offsetLeft + cell.offsetWidth - 22, y = host.offsetTop + cell.offsetTop - 26;
          lf.style.left = x + 'px'; lf.style.top = y + 'px';
          lf.querySelector('path').setAttribute('fill', E.T.accent);
          lf.querySelectorAll('path')[1].setAttribute('stroke', E.T.onAccent);
          E.css(lf, { opacity: k > 0 ? 1 : 0, transformOrigin: '4px 38px', transform: `scale(${k > 0 ? E.eBack(k) : 0}) rotate(${(1 - k) * -40}deg)` });
        }
      };
    },
  });
})();
