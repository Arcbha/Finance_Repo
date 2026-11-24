// poster-kit.js — helpers for studio poster pages (engine/poster.py). Deterministic, no animation.
//   <script src="/engine/runtime/poster-kit.js"></script>
//   window.posterReady = async () => { await PK.fonts(); PK.fitWidth('#w2', 1120); PK.matchSize('#w1', '#w2'); PK.capTop('#w1', 222); PK.capTop('#w2', 588); }
// Text roles for the audit: data-t="headline|copy|figure|object|credit|chrome"; data-cite="<source>" on any figure;
// data-bleed on display type allowed to run off the frame; data-hero on the one focal element.
(function () {
  const $ = s => (typeof s === 'string' ? document.querySelector(s) : s);
  const ctx = document.createElement('canvas').getContext('2d');
  const cs = el => getComputedStyle(el);
  const fontOf = (el, px) => { const c = cs(el); return `${c.fontStyle} ${c.fontWeight} ${c.fontStretch} ${px || parseFloat(c.fontSize)}px ${c.fontFamily}`; };
  const runWidth = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect().width; };
  window.PK = {
    async fonts() { await document.fonts.ready; },
    // scale an element's font-size so its text run is exactly `w` CSS px wide (handles variable width axes)
    fitWidth(sel, w) { const el = $(sel); const px = parseFloat(cs(el).fontSize); el.style.fontSize = (px * w / runWidth(el)) + 'px'; return parseFloat(el.style.fontSize); },
    matchSize(sel, from) { $(sel).style.fontSize = cs($(from)).fontSize; },
    // place an absolutely positioned line so the top of its capitals sits at y (line-height must be 1)
    capTop(sel, y, ch = 'H') {
      const el = $(sel), px = parseFloat(cs(el).fontSize);
      ctx.font = fontOf(el, px); try { ctx.fontStretch = cs(el).fontStretch; } catch (e) {}
      const m = ctx.measureText(ch);
      const half = (px - (m.fontBoundingBoxAscent + m.fontBoundingBoxDescent)) / 2;
      el.style.top = (y - (half + m.fontBoundingBoxAscent - m.actualBoundingBoxAscent)) + 'px';
      return m.actualBoundingBoxAscent;
    },
    capHeight(sel, ch = 'H') { const el = $(sel); ctx.font = fontOf(el); return ctx.measureText(ch).actualBoundingBoxAscent; },
  };
})();
