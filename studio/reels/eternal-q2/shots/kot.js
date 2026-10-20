// kot — caption style (captions.cues {"i": "kot"}): a kitchen-order-ticket strip.
// A narrow thermal-paper strip hangs from a dark printer slot; its zig-zag torn edge feeds down line by line as the
// words are spoken. Each word prints on its own time (ink darkens from pale to full — never a scramble), the
// *accent* word gets a marigold marker swipe, loss/gain words print in their tone. Order-ticket micro row on top.
'use strict';
E.capStyle('kot', {
  build(c, i, el) {
    // the ticket fits its cue: as wide as the words need, up to the full content column (817), wrapping between words
    const right = i % 2 === 1, MAXW = 805;
    const len = c.words.map(w => w.t).join(' ').length;
    const W = Math.min(MAXW, Math.max(380, Math.ceil(len * 46 * 0.55) + 70));
    const tone = w => w.k === '_' ? 'var(--loss)' : w.k === '^' ? 'var(--gain)' : 'var(--ink)';
    el.innerHTML = `<div class="kot" style="position:absolute;${right ? 'right:6px' : 'left:6px'};top:6px;width:${W}px">
      <div class="slot" style="position:absolute;left:-14px;right:-14px;top:0;height:14px;border-radius:7px;background:var(--ink);box-shadow:0 6px 14px rgba(var(--shadowRGB),.3)"></div>
      <div class="paper" style="position:absolute;left:0;top:7px;width:${W}px;overflow:hidden;clip-path:inset(0 0 100% 0)">
        <div class="body" style="background:var(--surf0);padding:16px 26px 30px;box-shadow:0 14px 30px rgba(var(--shadowRGB),.16);
          -webkit-mask:linear-gradient(#000,#000) top/100% calc(100% - 12px) no-repeat, conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/24px 12px repeat-x;
          mask:linear-gradient(#000,#000) top/100% calc(100% - 12px) no-repeat, conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) bottom/24px 12px repeat-x">
          <div style="font-size:22px;font-weight:600;letter-spacing:.14em;color:var(--sub);border-bottom:2px dashed var(--track);padding-bottom:8px;margin-bottom:10px">ORDER NOTE · ${String(i + 1).padStart(2, '0')}</div>
          <div class="txt" style="font-size:46px;font-weight:600;line-height:1.16;letter-spacing:-.02em">${c.words.map(w =>
            `<span class="kw" style="color:${tone(w)};white-space:nowrap;${w.k && w.k !== '_' && w.k !== '^' ? 'background-repeat:no-repeat;background-size:0% 100%;background-image:linear-gradient(transparent 55%,rgba(var(--accentRGB),.9) 55%,rgba(var(--accentRGB),.9) 92%,transparent 92%)' : ''}">${E.esc(w.t)}</span>${w.sp ? ' ' : ''}`).join('')}</div>
        </div></div></div>`;
    const paper = el.querySelector('.paper'), body = el.querySelector('.body'), spans = [...el.querySelectorAll('.kw')];
    const t0 = c.words[0].at;
    return (t) => {
      // the strip feeds: reveal down to the lowest printed line (+ header), eased
      let reach = 40;
      spans.forEach((s, j) => {
        const w = c.words[j], k = E.eOut(E.P(t, w.at - .03, w.at + .16));
        s.style.opacity = (.12 + .88 * k).toFixed(3);
        s.style.filter = `blur(${((1 - k) * 3).toFixed(2)}px)`;
        if (k > 0) reach = Math.max(reach, s.offsetTop + s.offsetHeight + 16 + 30 * k);
        if (s.style.backgroundImage) s.style.backgroundSize = `${100 * E.eOut(E.P(t, w.at + .05, w.at + .4))}% 100%`;
      });
      const full = body.offsetHeight, feed = E.eOut(E.P(t, t0 - .08, t0 + .12));
      const shown = Math.min(full, reach + 14) * feed;
      paper.style.clipPath = `inset(0 0 ${Math.max(0, full - shown)}px 0)`;
      paper.style.height = full + 'px';
    };
  },
});
