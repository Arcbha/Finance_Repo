// caption-ais — the reel's signature subtitle (captions.rotation ["ais"]): a ship-tracking (AIS) readout.
// Words sit on a dotted track line; a small chevron vessel marker glides along the track and each word surfaces
// (soft focus → sharp) as the marker passes it. The track behind the marker turns solid — the wake; under the
// emphasised word the wake is the accent and the word takes the accent tone. An AIS ping ring breathes on the
// marker while it holds. Variety stays inside the style: the track alternates dotted / dashed / hairline per cue,
// and a gain/loss word gets a heavier wake bar than an accent word. Calm, one line, Inter 54/600. Pure function of t.
'use strict';
E.capStyle('ais', {
  build(c, i, el) {
    const right = i % 2 === 1, W = 817;
    const words = c.words;
    const fs = Math.max(42, Math.min(54, Math.floor((W - 40) / Math.max(1, words.map(w => w.t).join(' ').length * 0.53))));
    const row = E.el(`<div style="position:absolute;${right ? 'right:0' : 'left:0'};bottom:58px;white-space:nowrap;line-height:1.1;letter-spacing:-.02em"></div>`);
    const spans = words.map(w => { const s = E.el(`<span style="font-size:${fs}px;font-weight:600;white-space:pre;display:inline-block">${E.esc(w.t)}${w.sp ? ' ' : ''}</span>`); row.appendChild(s); return s });
    const track = E.el(`<div style="position:absolute;left:0;right:0;top:${Math.round(fs * 1.22)}px;height:0;border-top:${['3px dotted', '2px dashed', '2px solid'][i % 3]} currentColor;opacity:${[.38, .32, .22][i % 3]}"></div>`);
    const wake = E.el(`<div style="position:absolute;left:0;top:${Math.round(fs * 1.22) - 1}px;height:4px;border-radius:2px;width:0"></div>`);
    const hot = E.el(`<div style="position:absolute;top:${Math.round(fs * 1.22) - (words.some(w => w.k === '_' || w.k === '^') ? 4 : 2)}px;height:${words.some(w => w.k === '_' || w.k === '^') ? 10 : 6}px;border-radius:3px;width:0;opacity:0"></div>`);
    const mk = E.el(`<div style="position:absolute;top:${Math.round(fs * 1.22) - 11}px;left:0;width:30px;height:22px;margin-left:-15px">
      <svg width="30" height="22" viewBox="0 0 30 22" style="position:absolute;left:0;top:0"><path d="M2 2 L28 11 L2 20 L8 11 Z" fill="currentColor"/></svg>
      <div class="ping" style="position:absolute;left:3px;top:-4px;width:30px;height:30px;border-radius:50%;border:2px solid currentColor"></div></div>`);
    row.append(track, wake, hot, mk);
    el.appendChild(row);
    let ends = null;
    const measure = () => { ends = spans.map(s => [s.offsetLeft, s.offsetLeft + s.offsetWidth - (s.textContent.endsWith(' ') ? fs * 0.26 : 0)]) };
    const ki = words.findIndex(w => w.k && !/\d/.test(w.t));
    return (t, { col, glow }) => {
      if (!ends) measure();
      const tint = w => w.k === '_' ? col[2] : w.k === '^' ? col[3] : w.k ? col[1] : col[0];
      row.style.color = col[0];
      // marker position: eases to the right edge of the newest spoken word
      let x = 0;
      words.forEach((w, j) => {
        const k = E.eOut(E.P(t, w.at - 0.04, w.at + 0.26));
        const s = spans[j];
        E.css(s, { opacity: k, filter: `blur(${(1 - k) * 10}px)`, transform: `translateY(${(1 - k) * 10}px)`, color: tint(w), textShadow: glow });
        const prev = j ? ends[j - 1][1] : -8;
        if (t >= w.at - 0.04) x = E.lerp(prev, ends[j][1], E.eIO(E.P(t, w.at - 0.04, w.at + 0.22)));
      });
      const last = words[words.length - 1].at;
      x += Math.max(0, t - last - 0.3) * 6;                      // the vessel keeps under way, slowly
      const on = E.eOut(E.P(t, words[0].at - 0.12, words[0].at + 0.1));
      E.css(mk, { left: `${x + 14}px`, opacity: on, color: col[1] });
      E.css(wake, { width: `${Math.max(0, x)}px`, background: col[0], opacity: 0.55 * on });
      if (ki >= 0) {
        const kk = E.eOut(E.P(t, words[ki].at, words[ki].at + 0.35));
        E.css(hot, { left: `${ends[ki][0]}px`, width: `${(ends[ki][1] - ends[ki][0]) * kk}px`, opacity: kk, background: tint(words[ki]) });
      }
      const ph = ((t - words[0].at) % 1.4 + 1.4) % 1.4 / 1.4;     // AIS ping, every 1.4 s
      E.css(mk.querySelector('.ping'), { transform: `scale(${0.4 + ph * 1.5})`, opacity: (1 - ph) * 0.5 * on });
    };
  },
});
