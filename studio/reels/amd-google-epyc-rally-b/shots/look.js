// look.js — amd-google-epyc-rally-b (design language: ui-world). Reel-wide look: palette from color.json, the
// daylight product-studio ground and the reel's caption style. Pure functions of t; no randomness, no CSS animation.
'use strict';
(() => {
  // palette = color.json (colorist): true light app theme, gain green only on the gain, ink type
  const css = `
#stage{--ink:#11161C!important;--inkRGB:17,22,28!important;--sub:#5B6573!important;--gain:#00A870!important;--gainRGB:0,168,112!important;
--loss:#E5484D!important;--lossRGB:229,72,77!important;--surf0:#FFFFFF!important;--surf1:#F4F6F9!important;--line:#E3E7EC!important}
.fw-mono{font-family:'JetBrains Mono',monospace;font-feature-settings:"tnum" 1,"zero" 0;letter-spacing:-.02em}
.fw-sans{font-family:Inter,sans-serif}
.fw-sk{position:absolute;border-radius:999px;background:#E6EAEF}
`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  // ground: a daylight product studio — pale cool cyclorama, soft key from the top left, a floor falloff with the
  // seam of the cyc, and two faint window-light bands that drift (ambient, linear)
  E.background('studio-cyc', {
    build(el) {
      el.innerHTML = `
<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:linear-gradient(180deg,#F8FAFC 0%,#F1F4F8 52%,#E6EBF1 74%,#DDE3EA 100%)"></div>
<div class="abs" data-k="key" style="left:-520px;top:-560px;width:1700px;height:1700px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.95),rgba(255,255,255,.55) 45%,rgba(255,255,255,0) 100%)"></div>
<div class="abs" data-k="b1" style="left:-300px;top:-200px;width:260px;height:2600px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.55),rgba(255,255,255,0));transform-origin:0 0"></div>
<div class="abs" data-k="b2" style="left:-300px;top:-200px;width:150px;height:2600px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.4),rgba(255,255,255,0));transform-origin:0 0"></div>
<div class="abs" data-k="sun" style="left:-380px;top:-420px;width:1500px;height:1300px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,206,150,.55),rgba(255,214,170,.22) 55%,rgba(255,220,180,0));transform:rotate(-18deg)"></div>
<div class="abs" style="left:520px;top:1180px;width:900px;height:900px;border-radius:50%;background:radial-gradient(closest-side,rgba(150,180,215,.28),rgba(150,180,215,0))"></div>
<div class="abs" style="left:0;top:1310px;width:1080px;height:160px;background:linear-gradient(180deg,rgba(17,22,28,0),rgba(17,22,28,.035) 60%,rgba(17,22,28,0))"></div>
<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(ellipse 80% 65% at 42% 38%,rgba(0,0,0,0) 55%,rgba(30,40,55,.07) 100%)"></div>`;
    },
    render(el, t) {
      const b1 = el.querySelector('[data-k="b1"]'), b2 = el.querySelector('[data-k="b2"]'), key = el.querySelector('[data-k="key"]');
      b1.style.transform = `translateX(${180 + t * 9}px) rotate(-24deg)`;
      b2.style.transform = `translateX(${430 + t * 6}px) rotate(-24deg)`;
      key.style.transform = `translate(${Math.sin(t * .21) * 14}px,${Math.cos(t * .17) * 10}px)`;
    },
  });

  // caption: 'ui-toast' — the subtitle is an app toast at the top of the frame (white pill, ink type, the emphasised word
  // in ink-on-mint), words joining in their sense groups. Section 1 (0–9.82 s) runs captionless: the UI carries the words.
  E.capStyle('ui-toast', {
    build(c, i, el) {
      el.innerHTML = `<div class="abs" style="left:70px;top:40px;width:817px;display:flex;justify-content:center">
<div data-p style="display:inline-flex;flex-wrap:wrap;gap:0 12px;justify-content:center;max-width:780px;padding:16px 30px;border-radius:30px;background:rgba(255,255,255,.94);box-shadow:0 10px 30px rgba(17,22,28,.12),0 0 0 1px rgba(17,22,28,.06)">
${c.words.map(w => `<span class="fw-sans" style="font-size:44px;font-weight:${w.k ? 700 : 560};color:#11161C;letter-spacing:-.02em;${w.k ? 'background:rgba(0,168,112,.12);border-radius:10px;padding:0 8px;' : ''}opacity:0">${E.esc(w.t)}</span>`).join('')}
</div></div>`;
      const spans = [...el.querySelectorAll('span')], pill = el.querySelector('[data-p]');
      const land = E.bez(.08, .55, .2, 1), fade = E.bez(.4, 0, .2, 1);
      return (t) => {
        if (t < 9.8) { el.style.display = 'none'; return }
        const k0 = land(E.P(t, c.words[0].at - .05, c.words[0].at + .22));
        E.css(pill, { transform: `scale(${E.lerp(.94, 1, k0)})`, opacity: fade(E.P(t, c.words[0].at - .05, c.words[0].at + .1)) });
        spans.forEach((s, j) => { const w = c.words[j], k = land(E.P(t, w.at - .03, w.at + .18)); E.css(s, { opacity: k, filter: `blur(${(1 - k) * 8}px)` }) });
      };
    },
  });
})();
