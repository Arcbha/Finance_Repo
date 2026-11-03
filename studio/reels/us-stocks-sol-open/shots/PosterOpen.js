// @shot {"props": ["style", "subject", "head", "meta"], "anchors": ["in", "head"]}
// PosterOpen — a 3-second poster opener (editor 2026-11-03, reference ig-DeUeBaQiYEl, PLAYBOOK T40).
// One cut-out hero subject, the headline at exaggerated scale partly BEHIND it, one colour pair, tiny corner metadata.
// Five styles of one grammar (props.style): bold · minimal · brutalist · cinematic · editorial.
// Build order (the reference's): ground → subject lands → headline slams → second text slides behind the subject →
// metadata ticks in (one new element every ~0.7–1.0 s), built by ~2 s, then a held, breathing read to 3 s.
// Sampled values (studier card ig-DeUeBaQiYEl): BOLD grey #DCDCDC → red #E41803, headline #FBF9F3, giant black figure;
// CINEMATIC #141000 → #463820 edges, subject #B3201A–#E02A22, condensed words white #F2F2F2 → yellow #F4C228;
// EDITORIAL cream #F8E6C1, serif italic brown #693808, heavy condensed word behind the subject, green land at the base.
// Fonts for posters only: Inter 900 (BOLD/MINIMAL), Anton (condensed display), Instrument Serif italic.
// Props:
//   style    'bold' | 'minimal' | 'brutalist' | 'cinematic' | 'editorial'
//   subject  {src, x, y, w, rot?}  cut-out PNG (assets/…), centre x, top y, display width
//   head     headline words, e.g. ["SHARES", "UP."] (bold: stacked; cinematic: [top-left, bottom-right];
//            editorial/minimal: [serif/left line, display/right word]); a word may be "%FIG%" → props.fig
//   fig      optional figures:/prices: ref for the hero figure (bold's giant number)
//   meta     {handle, date, block[], tags[], ring?} tiny metadata strings; "%A%" / "%B%" are filled from metaA / metaB
//   metaA/B  optional figures:/prices: refs used inside meta strings
// Subtitles are off for the poster (capStyle 'posterMute'): the poster is the text.
'use strict';
(() => {
  const { P, eOut, eIO, lerp, clamp, css, esc } = E;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const quint = E.bez(.22, 1, .36, 1), slam = E.bez(.16, 1.32, .3, 1);   // ease-out quint · one soft overshoot
  const mixc = (a, b, k) => a.map((v, i) => Math.round(lerp(v, b[i], k)));
  const rgb = c => `rgb(${c[0]},${c[1]},${c[2]})`;
  const MINUS = '−';

  // figures — computed from prices.json (figures:KEY → change %, prices:SYM → pct), never typed
  const pctOf = r => r == null ? null : r.pct !== undefined ? r.pct : r.change !== undefined ? r.change : r.unit === '%' ? r.value : null;
  const fmtPct = (v, dp) => (v < 0 ? MINUS : v > 0 ? '+' : '') + Math.abs(v).toFixed(dp) + '%';
  // "%FIG%", "%A%", "%B%" (auto) or with a format: "%A:pct0%", "%A:pct1%", "%A:usdB%", "%A:val%", "%A:pctv%"
  const fmtVal = (r, f) => {
    if (r == null) return '';
    const p = pctOf(r);
    if (f === 'usdB') return `${r.value < 0 ? MINUS : ''}$${Math.abs(r.value).toFixed(1)}B`;
    if (f === 'val') return E.figText(r);
    if (f === 'pctv') return fmtPct(r.value, 1);                       // a figure whose value is itself a %
    if (f === 'pct0' || f === 'pct1') return fmtPct(p, +f.slice(3));
    if (p !== null) return fmtPct(p, Math.abs(p) >= 20 ? 0 : 1);
    return E.figText(r);
  };
  const REF = { FIG: 'fig', A: 'metaA', B: 'metaB' };
  const fill = (s, p) => String(s).replace(/%(FIG|A|B)(?::(\w+))?%/g, (_, k, f) => fmtVal(p[REF[k]], f));

  // subtitles off while the poster owns the frame
  E.capStyle('posterMute', { build(c, i, el) { return () => { el.style.visibility = 'hidden' } } });

  E.shot('PosterOpen', ctx => {
    const { props: p, at, cam } = ctx, S = p.style, T = at.in, H = at.head;
    const N = ctx.next ? ctx.next.at.in : T + 3.2;
    const m = p.meta || {}, sub = p.subject;
    let root, ground, glow, grain, subj, subjImg, words = [], metas = [], extra = {}, fitted = false;
    const fits = [];   // [el, targetWidth] measured once fonts are live (first render)

    // a tiny metadata element; k = its tick-in order
    const meta = (html, x, y, o = {}) => {
      const el = E.el(`<div class="abs" style="left:${x}px;top:${y}px;${o.right ? 'transform-origin:100% 0;' : ''}font:${o.wt || 600} ${o.size || 20}px Inter,sans-serif;letter-spacing:${o.ls ?? .14}em;text-transform:uppercase;line-height:1.3;white-space:nowrap;color:${o.col};opacity:0">${html}</div>`);
      if (o.right) css(el, { left: 'auto', right: (1080 - x) + 'px', textAlign: 'right' });
      metas.push(el); return el;
    };
    const cross = (x, y, col, r = 30) => {
      const el = E.el(`<svg class="abs" data-asset="crosshair" style="left:${x - r}px;top:${y - r}px;opacity:0" width="${2 * r}" height="${2 * r}" viewBox="0 0 ${2 * r} ${2 * r}"><circle cx="${r}" cy="${r}" r="${r - 2}" fill="none" stroke="${col}" stroke-width="2"/><path d="M${r} ${r * .45}V${r * 1.55}M${r * .45} ${r}H${r * 1.55}" stroke="${col}" stroke-width="2"/></svg>`);
      metas.push(el); return el;
    };
    const word = (txt, o) => {
      const el = E.el(`<div class="abs" data-asset="${o.asset || 'headline'}" style="left:${o.x}px;top:${o.y}px;transform-origin:${o.origin || '0 0'};font-family:${o.font};font-weight:${o.wt || 400};${o.italic ? 'font-style:italic;' : ''}font-size:${o.size}px;line-height:${o.lh || .86};letter-spacing:${o.ls || 0}em;white-space:nowrap;color:${o.col};opacity:0">${txt}</div>`);
      if (o.fit) fits.push([el, o.fit, o.anchorRight ? o.x : null]);
      words.push(el); return el;
    };
    const grainCanvas = (a) => {
      const cv = E.el('<canvas width="270" height="480" style="position:absolute;left:-40px;top:-40px;width:1160px;height:2000px;pointer-events:none;image-rendering:pixelated"></canvas>');
      const g = cv.getContext('2d'), id = g.createImageData(270, 480);
      for (let i = 0; i < 270 * 480; i++) { const v = hash(i * 1.37) > .5 ? 255 : 0; id.data.set([v, v, v, Math.round(255 * a * hash(i * .71 + 9))], i * 4) }
      g.putImageData(id, 0, 0); return cv;
    };

    function buildBold() {
      ground = E.el(`<div class="abs" style="left:-80px;top:-80px;width:1240px;height:2080px;background:#DCDCDC"></div>`);
      glow = E.el(`<div class="abs" style="left:-80px;top:-80px;width:1240px;height:2080px;background:radial-gradient(70% 45% at 30% 30%,rgba(255,255,255,.55),rgba(255,255,255,0) 70%),radial-gradient(90% 60% at 60% 90%,rgba(0,0,0,.10),rgba(0,0,0,0) 70%)"></div>`);
      root.append(ground, glow);
      extra.head = word(p.head.map(esc).join('<br>'), { x: 70, y: 300, font: 'Inter,sans-serif', wt: 900, size: 170, lh: .84, ls: -.055, col: '#111', fit: 648 });
      extra.fig = word(esc(fill(p.head2 || '%FIG%', p)), { x: 62, y: 1160, font: 'Inter,sans-serif', wt: 900, size: 330, lh: .8, ls: -.06, col: '#0c0c0c', fit: 900, asset: 'giant-figure', origin: '50% 60%' });
    }
    function buildCinematic() {
      ground = E.el(`<div class="abs" style="left:-80px;top:-80px;width:1240px;height:2080px;background:radial-gradient(75% 60% at 48% 46%,#100b02 0%,#141000 45%,#2a2010 76%,#463820 100%)"></div>`);
      glow = E.el(`<div class="abs" style="left:-200px;top:-260px;width:520px;height:1900px;transform-origin:50% 0;transform:rotate(-24deg);background:linear-gradient(90deg,rgba(255,226,168,0),rgba(255,226,168,.20) 50%,rgba(255,226,168,0));filter:blur(40px);opacity:0"></div>`);
      root.append(ground, glow);
      extra.w1 = word(esc(p.head[0]), { x: 70, y: 292, font: 'Anton,sans-serif', size: 300, lh: .9, ls: .005, col: '#F2F2F2', fit: 450 });
      extra.w2 = word(esc(p.head[1]), { x: 968, y: 905, font: 'Anton,sans-serif', size: 300, lh: .9, ls: .005, col: '#F2F2F2', fit: 420, anchorRight: true, origin: '100% 0' });
    }
    function buildEditorial() {
      ground = E.el(`<div class="abs" style="left:-80px;top:-80px;width:1240px;height:2080px;background:radial-gradient(85% 70% at 50% 42%,#F8E6C1 0%,#F3DDB3 70%,#E6CA98 100%)"></div>`);
      // the land: two soft hills and a small lit house — the place the gain comes home to
      glow = E.el(`<svg class="abs" data-asset="home-hills" style="left:-60px;top:1240px;opacity:0" width="1200" height="800" viewBox="0 0 1200 800">
        <defs><linearGradient id="poh1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8DB262"/><stop offset="1" stop-color="#4F7E33"/></linearGradient>
        <linearGradient id="poh2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4E8A35"/><stop offset=".6" stop-color="#2F5E22"/><stop offset="1" stop-color="#1F4417"/></linearGradient></defs>
        <path d="M0 210 C 200 120 380 120 560 190 C 760 260 960 170 1200 120 L1200 800 L0 800Z" fill="url(#poh1)"/>
        <path d="M0 300 C 260 200 520 230 700 300 C 880 370 1040 300 1200 260 L1200 800 L0 800Z" fill="url(#poh2)"/>
        <g transform="translate(150 150)"><path d="M0 40 L38 8 L76 40 L76 82 L0 82Z" fill="#F4E7CB"/><path d="M-8 44 L38 4 L84 44" fill="none" stroke="#693808" stroke-width="7" stroke-linejoin="round"/><rect x="28" y="52" width="20" height="30" fill="#693808"/><rect x="54" y="50" width="14" height="14" fill="#F4C228"/></g></svg>`);
      root.append(ground);
      extra.w2 = word(esc(p.head[1]), { x: 70, y: 645, font: 'Anton,sans-serif', size: 300, lh: .92, ls: .01, col: '#5E2410', fit: 840, asset: 'display-word', origin: '50% 50%' });
      extra.w1 = word(esc(p.head[0]), { x: 92, y: 492, font: "'Instrument Serif',serif", italic: true, size: 150, lh: 1, ls: -.02, col: '#693808', fit: 800, asset: 'serif-line' });
      root.append(glow);
    }

    return {
      win: [T, N + 0.4],
      keys: [[T, E.AX, E.AY, 1.0], [T + 3.2, E.AX, E.AY, 1.03]],
      fast: [],
      events: [T, T + 0.45, H, H + 0.55, H + 0.8, H + 1.05, H + 1.3],
      build() {
        root = E.el(`<div class="abs" data-asset="poster-${S}" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden"></div>`);
        cam.append(root);
        ({ bold: buildBold, cinematic: buildCinematic, editorial: buildEditorial }[S] || buildBold)();
        // the hero subject (cut-out), in front of the headline
        subj = E.el(`<div class="abs" data-asset="hero-subject" style="left:${sub.x - sub.w / 2}px;top:${sub.y}px;width:${sub.w}px;transform-origin:50% 100%;opacity:0"></div>`);
        subjImg = E.el(`<img src="${E.asset(sub.src)}" style="display:block;width:100%;height:auto">`);
        subj.append(subjImg);
        // an optional printed label on the object (props.subject.label: {lines: [[text, px, weight], …], top, left, width} in fractions of the cut-out)
        if (sub.label) {
          const L = sub.label, lab = E.el(`<div class="abs" style="left:${L.left * 100}%;top:${L.top * 100}%;width:${L.width * 100}%;text-align:center;color:#141414;font-family:Inter,sans-serif;line-height:1.05"></div>`);
          for (const [txt, px, wt, ls] of L.lines) lab.append(E.el(`<div style="font-size:${px}px;font-weight:${wt};letter-spacing:${ls ?? -.02}em;text-transform:uppercase;margin-bottom:${px * .35}px">${esc(fill(txt, p))}</div>`));
          subj.append(lab);
        }
        if (S === 'bold') css(subjImg, { filter: 'drop-shadow(0 30px 40px rgba(60,10,0,.30)) drop-shadow(0 6px 10px rgba(0,0,0,.18))' });
        if (S === 'editorial') css(subjImg, { filter: 'drop-shadow(0 26px 30px rgba(70,40,10,.30)) sepia(.12) saturate(.9)' });
        if (S === 'cinematic') css(subj, { webkitMaskImage: 'linear-gradient(180deg,#000 0%,#000 66%,rgba(0,0,0,0) 96%)', maskImage: 'linear-gradient(180deg,#000 0%,#000 66%,rgba(0,0,0,0) 96%)' });
        // z: ground · back words · subject · front words (bold's giant figure) · metadata · grain
        for (const w of words) if (w !== extra.fig) root.append(w);
        if (S === 'editorial') root.append(glow);
        root.append(subj);
        if (extra.fig) root.append(extra.fig);
        // metadata per style
        const M = fill;
        if (S === 'bold') {
          meta(esc(m.handle), 887, 252, { col: '#111', right: true, ls: .04, wt: 700 });
          meta((m.block || []).map(s => esc(M(s, p))).join('<br>'), 70, 700, { col: "#FBF9F3", size: 20, ls: .06 });
          cross(830, 760, "#FBF9F3", 26);
          meta(esc(M(m.tags[0], p)), 70, 252, { col: '#FBF9F3', size: 20, ls: .1, wt: 700 });
          meta(esc(M(m.figLabel || '', p)), 70, 1128, { col: '#FBF9F3', size: 20, ls: .1 });
          if (m.date) meta(esc(M(m.date, p)), 887, 1128, { col: "#FBF9F3", right: true, size: 20 });
        } else if (S === 'cinematic') {
          // a credits row across the top (the reference's film-poster billing); each credit ticks in on its own
          const row = E.el(`<div class="abs" style="left:70px;top:252px;width:817px;display:flex;justify-content:space-between"></div>`);
          for (const c of m.tags) { const el = E.el(`<span style="display:inline-block;font:600 20px Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;white-space:nowrap;color:#CDBF9F;opacity:0">${esc(M(c, p))}</span>`); row.append(el); metas.push(el) }
          root.append(row);
          cross(862, 1250, '#E8DCC0', 30);
          meta('<span style="font-weight:800;letter-spacing:.02em">' + esc(M(m.year, p)) + '</span>', 70, 1380, { col: '#F2F2F2', size: 30, ls: 0 });
          meta(esc(M(m.date, p)), 70, 1428, { col: '#CDBF9F', size: 20, ls: .14 });
          meta(esc(m.handle), 887, 1386, { col: '#CDBF9F', right: true, size: 20, ls: .06, wt: 600 });
        } else if (S === 'editorial') {
          meta(esc(M(m.tags[0], p)), 70, 262, { col: '#693808', size: 20 });
          meta(esc(M(m.date, p)), 887, 262, { col: '#693808', right: true, size: 20 });
          meta(esc(M(m.tags[1], p)), 70, 1528, { col: '#F8E6C1', size: 20 });
          meta(esc(m.handle), 887, 1528, { col: '#F8E6C1', right: true, size: 20, ls: .06 });
          // a round stamp: ring text with a four-point star — the worked example in one glance
          const R = 96, ring = M(m.ring || '', p);
          extra.stamp = E.el(`<svg class="abs" data-asset="stamp" style="left:${800 - R}px;top:${395 - R}px;opacity:0" width="${2 * R}" height="${2 * R}" viewBox="0 0 ${2 * R} ${2 * R}">
            <defs><path id="poRing" d="M ${R} ${R} m -${R - 26} 0 a ${R - 26} ${R - 26} 0 1 1 ${2 * (R - 26)} 0 a ${R - 26} ${R - 26} 0 1 1 -${2 * (R - 26)} 0"/></defs>
            <circle cx="${R}" cy="${R}" r="${R - 2}" fill="#F8E6C1" stroke="#693808" stroke-width="2"/>
            <g class="spin" style="transform-origin:${R}px ${R}px"><text font-family="Inter" font-weight="700" font-size="20" letter-spacing="2.4" fill="#693808"><textPath href="#poRing">${esc(ring)}</textPath></text></g>
            <path d="M${R} ${R - 22} L${R + 5} ${R - 5} L${R + 22} ${R} L${R + 5} ${R + 5} L${R} ${R + 22} L${R - 5} ${R + 5} L${R - 22} ${R} L${R - 5} ${R - 5}Z" fill="#693808"/></svg>`);
          metas.push(extra.stamp);
        }
        for (const el of metas) if (!(el.parentNode && el.parentNode.nodeType === 1)) root.append(el);   // E.el children sit in a template fragment until placed
        grain = grainCanvas(S === 'cinematic' ? .16 : S === 'editorial' ? .10 : .05);
        css(grain, { opacity: S === 'cinematic' ? .35 : .45, mixBlendMode: S === 'cinematic' ? 'overlay' : 'multiply' });
        root.append(grain);
      },
      render(t) {
        if (!fitted) {   // fonts are live by the first render: fit each display line to its target width once
          fitted = true;
          for (const [el, w, rightX] of fits) {
            const fs = parseFloat(el.style.fontSize), cur = el.scrollWidth || 1;
            el.style.fontSize = (fs * w / cur).toFixed(2) + 'px';
            if (rightX !== null) css(el, { left: (rightX - el.scrollWidth) + 'px' });
          }
        }
        const u = t - T;
        // grain: a new deterministic offset every frame (film), never random
        const f = Math.floor(u * 25);
        css(grain, { transform: `translate(${Math.round(hash(f) * 36)}px,${Math.round(hash(f + 99) * 36)}px)` });
        // 1) ground
        css(ground, { opacity: 1 });
        // 2) subject lands (falls a little into place, focus pulls in)
        const ks = quint(P(t, T - 0.22, T + 0.62)), breathe = Math.sin(Math.max(0, u - 0.7) * 1.6) * 0.006;
        const rot = sub.rot || 0;
        if (S === 'cinematic') {
          const flick = 1 + 0.05 * Math.sin(u * 21) + 0.03 * Math.sin(u * 37 + 1.3);
          css(subj, { opacity: Math.min(1, ks * 1.4), transform: `translateY(${(1 - ks) * -30}px) scale(${lerp(1.07, 1, ks) + breathe})` });
          css(subjImg, { filter: `grayscale(1) sepia(1) saturate(10) hue-rotate(-33deg) brightness(${(0.22 + 0.5 * ks) * flick}) contrast(1.45) drop-shadow(0 0 ${30 * ks}px rgba(224,42,34,.45))` });
          css(glow, { opacity: 0.85 * eOut(P(t, T + 0.15, T + 0.9)) * (0.9 + 0.1 * Math.sin(u * 1.3)) });
        } else {
          css(subj, { opacity: ks, filter: `blur(${(1 - ks) * 16}px)`, transform: `translateY(${(1 - ks) * -70}px) rotate(${lerp(rot - 7, rot, ks)}deg) scale(${lerp(1.1, 1, ks) + breathe})` });
        }
        // 3) headline slams in (scale down onto the page with one soft overshoot), 4) second text slides behind
        const slamIn = (el, t0, from = 1.35, dur = 0.3) => { const k = P(t, t0, t0 + dur), e = slam(k); css(el, { opacity: clamp(k * 3), filter: `blur(${(1 - clamp(k * 1.6)) * 14}px)`, transform: `scale(${lerp(from, 1, e)})` }) };
        const slideIn = (el, t0, dx, dur = 0.5) => { const k = quint(P(t, t0, t0 + dur)); css(el, { opacity: clamp(k * 2), filter: `blur(${(1 - k) * 12}px)`, transform: `translateX(${(1 - k) * dx}px)` }) };
        if (S === 'bold') {
          slamIn(extra.head, H, 1.3);
          // the ground flips grey → pink → red; the headline turns from ink to paper-white with it
          const kf = eIO(P(t, H + 0.35, H + 0.85));
          const g = kf < .5 ? mixc([220, 220, 220], [236, 168, 170], kf * 2) : mixc([236, 168, 170], [228, 24, 3], (kf - .5) * 2);
          css(ground, { background: rgb(g) });
          css(glow, { opacity: 1 - 0.5 * kf });
          extra.head.style.color = rgb(mixc([17, 17, 17], [251, 249, 243], clamp((kf - .35) / .4)));
          metas[0].style.color = rgb(mixc([17, 17, 17], [251, 249, 243], clamp((kf - .35) / .4)));
          // the giant figure slams in late (6 frames), in front of the subject
          slamIn(extra.fig, H + 0.8, 1.22, 0.26);
        } else if (S === 'cinematic') {
          slamIn(extra.w1, H, 1.32);
          slideIn(extra.w2, H + 0.45, 220, 0.55);
          // white → yellow, word by word (the reference's late colour turn)
          const y1 = eIO(P(t, H + 1.3, H + 1.5)), y2 = eIO(P(t, H + 1.42, H + 1.62));
          extra.w1.style.color = rgb(mixc([242, 242, 242], [244, 194, 40], y1));
          extra.w2.style.color = rgb(mixc([242, 242, 242], [244, 194, 40], y2));
        } else if (S === 'editorial') {
          css(glow, { opacity: eOut(P(t, T, T + 0.45)), filter: `blur(${(1 - eOut(P(t, T, T + 0.45))) * 10}px)` });
          // the serif line writes on left → right; the display word slides in behind the note
          const kw = quint(P(t, H, H + 0.6));
          css(extra.w1, { opacity: clamp(kw * 3), clipPath: `inset(-20% ${(1 - kw) * 100}% -30% -5%)`, filter: `blur(${(1 - kw) * 6}px)` });
          slideIn(extra.w2, H + 0.4, 180, 0.55);
          if (extra.stamp) { const sp = extra.stamp.querySelector('.spin'); sp.style.transform = `rotate(${u * 14}deg)` }
        }
        // 5) metadata ticks in (stagger 0.07 s), then holds
        const t0 = H + (S === 'bold' ? 1.05 : 1.0);
        metas.forEach((el, i) => {
          if (S === 'bold' && i === 0) { const k = eOut(P(t, H + 0.15, H + 0.45)); css(el, { opacity: k, transform: `translateX(${(1 - k) * 14}px)` }); return }
          const k = eOut(P(t, t0 + i * 0.07, t0 + i * 0.07 + 0.3));
          css(el, { opacity: k, filter: `blur(${(1 - k) * 6}px)`, transform: `translateX(${(1 - k) * 14}px)` });
        });
      },
    };
  });
})();
