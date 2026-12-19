// @shot {"props": ["style", "subject", "head", "meta", "hook", "data"], "anchors": ["in"]}
// PosterHook — a 3.5 s cinematic visual hook (editor 2026-11-04): the poster opener (PosterOpen, T40) re-built with the
// matte effects of reference ig-DfSrDF-Riau (card motion/spec.md), all driven by ONE subject matte (the cut-out's alpha):
//   0.00 poster ground + full-colour subject; the hook word focus-pulls in (serif); 0.07–0.27 opening matte flash decays 100/65/10 %
//   0.40 the hook words ORBIT the subject on a tilted ring, passing BEHIND it on the far arc (depth = layer under the matte)
//   1.00 MATTE FLASH: white silhouette on black, 2 frames (hard cut, never a dissolve)
//   1.067 silhouette on the style's ground; a RIBBON wraps the subject — rear segment under the matte (0.27 s, bez(.25,.1,.25,1)),
//        front band across it (0.27 s, bez(.4,0,.2,1)); a giant serif word lands UNDER the subject (~0.8 W)
//   1.70 flash (white on navy) → TRACKING HUD: stepped zoom onto the subject's "face", corner brackets, crosshairs, mono readout
//        with the story's real figures, the title typed with a block cursor
//   2.30 flash → back to the full-colour subject on the poster ground, the box still on it, the big mono hero number (~0.43 W)
//   2.87 the finished poster (PosterOpen's layout per style) lands and holds to 3.5 s
// Props (as PosterOpen) plus:
//   subject.h   display height (world px) of the cut-out at subject.w
//   hook        {pull:{text,x,y,w}, orbit:{words[],cx,cy,rx,ry,tilt,size}, ribbon:{back,front,w},
//                line:{small,big,x,y,bigY,bigW}, track:{box:[fx,fy,fw,fh], title:[serif, heavy], read:[...], readAt, titleAt:[x,y], zoom},
//                big:{text, sub, x, y}}
//   data        {A,B,C,D: figures:/prices: refs} used in hook strings as [A:fmt] (fmt pct0|pct1|pctv|usdB|val|num|inr)
//   hook.pull.tag  a small ticker line under the company word (T41: the company is on screen by 1.0 s)
// Every word on screen is declared in shotlist.opener.texts with its job in the story (T41-T42; engine/hook_check.py);
// no decorative readouts. Every figure on screen is computed from prices.json; never typed.
'use strict';
(() => {
  const { P, eOut, eIO, lerp, clamp, css, esc } = E;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const quint = E.bez(.22, 1, .36, 1), slam = E.bez(.16, 1.32, .3, 1);
  const eRib = E.bez(.25, .1, .25, 1), eStd = E.bez(.4, 0, .2, 1), ePull = E.bez(.5, 1, .89, 1);
  const MINUS = '−', MONO = "ui-monospace,'DejaVu Sans Mono',monospace", SERIF = "'Instrument Serif',serif";

  const pctOf = r => r == null ? null : r.pct !== undefined ? r.pct : r.change !== undefined ? r.change : r.unit === '%' ? r.value : null;
  const fmtPct = (v, dp) => (v < 0 ? MINUS : v > 0 ? '+' : '') + Math.abs(v).toFixed(dp) + '%';
  const fmtVal = (r, f) => {
    if (r == null) return '';
    const p = pctOf(r);
    if (f === 'absusdB') return `$${Math.abs(r.value).toFixed(1)}B`;
    if (f === 'abs0' || f === 'abs1') return Math.abs(p).toFixed(+f.slice(3)) + '%';
    if (f === 'usdB') return `${r.value < 0 ? MINUS : ''}$${Math.abs(r.value).toFixed(1)}B`;
    if (f === 'val') return E.figText(r);
    if (f === 'num') return String(+r.value);
    if (f === 'inr') return '₹' + String(+r.value);
    if (f === 'pctv') return fmtPct(r.value, 1);
    if (f === 'pct0' || f === 'pct1') return fmtPct(p, +f.slice(3));
    if (p !== null) return fmtPct(p, Math.abs(p) >= 20 ? 0 : 1);
    return E.figText(r);
  };
  const REF = { FIG: 'fig', A: 'metaA', B: 'metaB' };
  const fill = (s, p) => String(s).replace(/%(FIG|A|B)(?::(\w+))?%/g, (_, k, f) => fmtVal(p[REF[k]], f));
  const hfill = (s, p) => String(s).replace(/\[([A-D])(?::(\w+))?\]/g, (_, k, f) => fmtVal((p.data || {})[k], f));

  // the style's colour pair per treatment (poster colours from PosterOpen; flash grounds from the reference card)
  const PAL = {
    bold: { g0: '#DCDCDC', g5: '#E41803', word: '#111111', pull: '#111111',
      s3: { g: '#F3F1ED', s: '#111111', rib: ['#9E0F00', '#E41803', '#FF7A5C'], ink: '#111111' },
      s4: { g: '#DCDCDC', s: '#111111', acc: '#E41803', ink: '#111111', read: '#FBF9F3' },
      c5: { acc: '#FBF9F3', num: '#FBF9F3', sub: '#FBF9F3' } },
    editorial: { word: '#5E2410', pull: '#693808',
      s3: { g: '#F8E6C1', s: '#2B1405', rib: ['#5E3B1C', '#926137', '#D9A56E'], ink: '#693808' },
      s4: { g: '#F3F1ED', s: '#2B1405', acc: '#EFC74E', ink: '#5E2410', read: '#EFC74E' },
      c5: { acc: '#693808', num: '#5E2410', sub: '#693808' } },
    cinematic: { word: '#F2F2F2', pull: '#F2F2F2',
      s3: { g: '#F4C228', s: '#141000', rib: ['#7A120D', '#E02A22', '#FF6A4D'], ink: '#141000' },
      s4: { g: '#141000', s: '#E02A22', acc: '#EFC74E', ink: '#F2F2F2', read: '#EFC74E' },
      c5: { acc: '#EFC74E', num: '#EFC74E', sub: '#F2F2F2' } },
  };
  // beat clock (s from the shot's start): a new treatment every ~0.4–0.6 s; grounds swap on hard 2-frame matte flashes
  const B = { orbit: 0.40, f1: 1.02, s3: 1.08, f2: 1.70, hud: 1.75, f3: 2.30, c5: 2.35, post: 2.867 };   // flashes = exactly 2 frames at 30 fps

  E.capStyle('posterMute', { build(c, i, el) { return () => { el.style.visibility = 'hidden' } } });

  E.shot('PosterHook', ctx => {
    const { props: p, at, cam } = ctx, S = p.style, T = at.in, h = p.hook, pal = PAL[S] || PAL.bold;
    const N = ctx.next ? ctx.next.at.in : T + 3.5;
    const m = p.meta || {}, sub = p.subject, SH = sub.h || sub.w;
    let root, stage, back, front, over, alt, ground, glow, grain, subj, subjImg, sil, lab, fitted = false;
    const words = [], metas = [], extra = {}, fits = [], orb = [], sils = {};
    const PW = {};   // hook pieces

    // ---------- the poster (PosterOpen's layout, end state) ----------
    const meta = (html, x, y, o = {}) => {
      const el = E.el(`<div class="abs" data-asset="meta" style="left:${x}px;top:${y}px;${o.right ? 'transform-origin:100% 0;' : ''}font:${o.wt || 600} ${o.size || 20}px Inter,sans-serif;letter-spacing:${o.ls ?? .14}em;text-transform:uppercase;line-height:1.3;white-space:nowrap;color:${o.col};opacity:0">${html}</div>`);
      if (o.right) css(el, { left: 'auto', right: (1080 - x) + 'px', textAlign: 'right' });
      metas.push(el); return el;
    };
    const cross = (x, y, col, r = 30) => {
      const el = E.el(`<svg class="abs" data-asset="crosshair" style="left:${x - r}px;top:${y - r}px;opacity:0" width="${2 * r}" height="${2 * r}" viewBox="0 0 ${2 * r} ${2 * r}"><circle cx="${r}" cy="${r}" r="${r - 2}" fill="none" stroke="${col}" stroke-width="2"/><path d="M${r} ${r * .45}V${r * 1.55}M${r * .45} ${r}H${r * 1.55}" stroke="${col}" stroke-width="2"/></svg>`);
      metas.push(el); return el;
    };
    const word = (txt, o) => {
      const el = E.el(`<div class="abs" data-asset="${o.asset || 'headline'}" style="left:${o.x}px;top:${o.y}px;transform-origin:${o.origin || '0 0'};font-family:${o.font};font-weight:${o.wt || 400};${o.italic ? 'font-style:italic;' : ''}font-size:${o.size}px;line-height:${o.lh || .86};letter-spacing:${o.ls || 0}em;white-space:nowrap;color:${o.col};opacity:0">${txt}</div>`);
      if (o.fit) fits.push([el, o.fit, o.anchorRight ? o.x : null, o.center ? o.x : null]);
      if (!o.free) words.push(el);
      return el;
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
      stage.append(ground, glow);
      extra.head = word(p.head.map(esc).join('<br> '), { x: 70, y: 300, font: 'Inter,sans-serif', wt: 900, size: 170, lh: .84, ls: -.055, col: '#FBF9F3', fit: 648 });
      extra.fig = word(esc(fill(p.head2 || '%FIG%', p)), { x: 62, y: 1160, font: 'Inter,sans-serif', wt: 900, size: 330, lh: .8, ls: -.06, col: '#0c0c0c', fit: 900, asset: 'giant-figure', origin: '50% 60%' });
    }
    function buildCinematic() {
      ground = E.el(`<div class="abs" style="left:-80px;top:-80px;width:1240px;height:2080px;background:radial-gradient(75% 60% at 48% 46%,#100b02 0%,#141000 45%,#2a2010 76%,#463820 100%)"></div>`);
      glow = E.el(`<div class="abs" style="left:-200px;top:-260px;width:520px;height:1900px;transform-origin:50% 0;transform:rotate(-24deg);background:linear-gradient(90deg,rgba(255,226,168,0),rgba(255,226,168,.20) 50%,rgba(255,226,168,0));filter:blur(40px)"></div>`);
      stage.append(ground, glow);
      extra.w1 = word(esc(p.head[0]), { x: 70, y: 292, font: 'Anton,sans-serif', size: 300, lh: .9, ls: .005, col: '#F4C228', fit: 450 });
      extra.w2 = word(esc(p.head[1]), { x: 968, y: 905, font: 'Anton,sans-serif', size: 300, lh: .9, ls: .005, col: '#F4C228', fit: 420, anchorRight: true, origin: '100% 0' });
    }
    function buildEditorial() {
      ground = E.el(`<div class="abs" style="left:-80px;top:-80px;width:1240px;height:2080px;background:radial-gradient(85% 70% at 50% 42%,#F8E6C1 0%,#F3DDB3 70%,#E6CA98 100%)"></div>`);
      glow = E.el(`<svg class="abs" data-asset="home-hills" style="left:-60px;top:1240px" width="1200" height="800" viewBox="0 0 1200 800">
        <defs><linearGradient id="phh1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8DB262"/><stop offset="1" stop-color="#4F7E33"/></linearGradient>
        <linearGradient id="phh2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4E8A35"/><stop offset=".6" stop-color="#2F5E22"/><stop offset="1" stop-color="#1F4417"/></linearGradient></defs>
        <path d="M0 210 C 200 120 380 120 560 190 C 760 260 960 170 1200 120 L1200 800 L0 800Z" fill="url(#phh1)"/>
        <path d="M0 300 C 260 200 520 230 700 300 C 880 370 1040 300 1200 260 L1200 800 L0 800Z" fill="url(#phh2)"/>
        <g transform="translate(150 150)"><path d="M0 40 L38 8 L76 40 L76 82 L0 82Z" fill="#F4E7CB"/><path d="M-8 44 L38 4 L84 44" fill="none" stroke="#693808" stroke-width="7" stroke-linejoin="round"/><rect x="28" y="52" width="20" height="30" fill="#693808"/><rect x="54" y="50" width="14" height="14" fill="#F4C228"/></g></svg>`);
      stage.append(ground);
      extra.w2 = word(esc(p.head[1]), { x: 70, y: 645, font: 'Anton,sans-serif', size: 300, lh: .92, ls: .01, col: '#5E2410', fit: 840, asset: 'display-word', origin: '50% 50%' });
      extra.w1 = word(esc(p.head[0]), { x: 92, y: 492, font: SERIF, italic: true, size: 150, lh: 1, ls: -.02, col: '#693808', fit: 800, asset: 'serif-line' });
    }

    // ---------- geometry ----------
    // subject fraction → world (the cut-out rotates about its bottom centre)
    const subjPt = (fx, fy) => {
      const r = (sub.rot || 0) * Math.PI / 180, lx = (fx - .5) * sub.w, ly = (fy - 1) * SH;
      return [sub.x + lx * Math.cos(r) - ly * Math.sin(r), sub.y + SH + lx * Math.sin(r) + ly * Math.cos(r)];
    };
    const tb = h.track.box, [bx, by] = subjPt(tb[0], tb[1]), bw = tb[2] * sub.w, bh = tb[3] * SH;
    // stage camera per treatment: world (fx,fy) → screen (sx,sy) at scale s
    const camAt = u => {
      const z = h.track.zoom || 1.32;
      if (u < B.f1) return [lerp(1, 1.06, eOut(P(u, 0, B.f1))), 540, 960, 540, 960];
      if (u < B.f2) { const q = h.line.cam || [1, 540, 960, 540, 960]; return [q[0] * lerp(1.0, 1.025, P(u, B.s3, B.f2)), q[1], q[2], q[3], q[4]] }
      if (u < B.f3) return [lerp(z, z + .05, eOut(P(u, B.hud, B.f3))), bx, by, 540, h.track.sy || 1040];
      if (u < B.post) return [lerp(1.07, 1.04, eOut(P(u, B.c5, B.post))), 540, 960, 540, 960];
      return [lerp(1.0, 1.012, P(u, B.post, 3.5)), 540, 960, 540, 960];
    };
    const toScreen = (c, x, y) => [c[3] + (x - c[1]) * c[0], c[4] + (y - c[2]) * c[0]];

    const ribbonSvg = (d, asset) => {
      const [c0, c1, c2] = pal.s3.rib, W = h.ribbon.w || 76;
      const el = E.el(`<svg class="abs" data-asset="${asset}" style="left:0;top:0;overflow:visible;opacity:0" width="1080" height="1920" viewBox="0 0 1080 1920">
        <g class="rg" style="transform-origin:${sub.x}px ${sub.y + SH / 2}px">
        <path d="${d}" pathLength="1" fill="none" stroke="${c0}" stroke-width="${W}" stroke-linecap="round" stroke-dasharray="1 1"/>
        <path d="${d}" pathLength="1" fill="none" stroke="${c1}" stroke-width="${W * .72}" stroke-linecap="round" stroke-dasharray="1 1"/>
        <path d="${d}" pathLength="1" fill="none" stroke="${c2}" stroke-width="${W * .18}" stroke-linecap="round" stroke-dasharray="1 1" opacity=".55" transform="translate(-${W * .12} -${W * .12})"/></g></svg>`);
      return el;
    };
    const drawRib = (el, k) => {
      css(el, { opacity: k > 0.001 ? 1 : 0 });
      for (const pth of el.querySelectorAll('path')) pth.setAttribute('stroke-dashoffset', (1 - k).toFixed(4));
    };

    return {
      win: [T, N + 0.4],
      keys: [[T, E.AX, E.AY, 1.0], [T + 3.5, E.AX, E.AY, 1.0]],
      fast: [],
      events: [T, T + 0.07, T + B.orbit, T + 0.7, T + B.f1, T + B.s3, T + 1.27, T + B.f2, T + B.hud, T + 2.0, T + B.f3, T + B.c5, T + B.post, T + 3.0],
      build() {
        root = E.el(`<div class="abs" data-asset="poster-hook-${S}" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden;background:#000"></div>`);
        cam.append(root);
        stage = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0"></div>`);
        alt = E.el(`<div class="abs" data-asset="matte-ground" style="left:-2400px;top:-3200px;width:5880px;height:8320px;opacity:0"></div>`);
        root.append(stage);
        ({ bold: buildBold, cinematic: buildCinematic, editorial: buildEditorial }[S] || buildBold)();
        stage.append(alt);
        back = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
        front = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
        // the subject: full-colour cut-out + a flat silhouette from the same matte (alpha of the cut-out)
        subj = E.el(`<div class="abs" data-asset="hero-subject" style="left:${sub.x - sub.w / 2}px;top:${sub.y}px;width:${sub.w}px;height:${SH}px;transform-origin:50% 100%;transform:rotate(${sub.rot || 0}deg)"></div>`);
        subjImg = E.el(`<img src="${E.asset(sub.src)}" style="display:block;width:100%;height:100%">`);
        // flat silhouettes from the cut-out's alpha (canvas 'source-in' fill; CSS mask-image is CORS-blocked on file://)
        sil = E.el(`<div class="abs" data-asset="matte" style="left:0;top:0;width:100%;height:100%;opacity:0"></div>`);
        subj.append(subjImg, sil);
        if (sub.label) {
          const L = sub.label; lab = E.el(`<div class="abs" style="left:${L.left * 100}%;top:${L.top * 100}%;width:${L.width * 100}%;text-align:center;color:#141414;font-family:Inter,sans-serif;line-height:1.05"></div>`);
          for (const [txt, px, wt, ls] of L.lines) lab.append(E.el(`<div style="font-size:${px}px;font-weight:${wt};letter-spacing:${ls ?? -.02}em;text-transform:uppercase;margin-bottom:${px * .35}px">${esc(fill(txt, p))}</div>`));
          subj.append(lab);
        }
        if (S === 'bold') css(subjImg, { filter: 'drop-shadow(0 30px 40px rgba(60,10,0,.30)) drop-shadow(0 6px 10px rgba(0,0,0,.18))' });
        if (S === 'editorial') css(subjImg, { filter: 'drop-shadow(0 26px 30px rgba(70,40,10,.30)) sepia(.12) saturate(.9)' });
        if (S === 'cinematic') css(subj, { webkitMaskImage: 'linear-gradient(180deg,#000 0%,#000 66%,rgba(0,0,0,0) 96%)', maskImage: 'linear-gradient(180deg,#000 0%,#000 66%,rgba(0,0,0,0) 96%)' });

        // poster words behind the subject, the editorial land, then back layer · subject · front layer
        for (const w of words) if (w !== extra.fig) stage.append(w);
        if (S === 'editorial') stage.append(glow);
        stage.append(back, subj, front);
        if (extra.fig) stage.append(extra.fig);

        // ---- hook pieces ----
        // 1) the focus-pull word (serif)
        PW.pull = word(esc(h.pull.text), { x: h.pull.x, y: h.pull.y, font: SERIF, italic: true, size: 150, lh: 1, col: pal.pull, fit: h.pull.w || 300, asset: 'pull-word', free: true, origin: '0 50%' });
        front.append(PW.pull);
        if (h.pull.tag) { PW.tag = E.el(`<div class="abs" data-asset="pull-tag" style="left:${h.pull.x + 6}px;top:0;font:700 24px Inter,sans-serif;letter-spacing:.16em;text-transform:uppercase;white-space:nowrap;color:${pal.pull};opacity:0">${esc(hfill(h.pull.tag, p))}</div>`); front.append(PW.tag) }
        // 2) orbit words: a front copy (over the subject) and a back copy (under the matte)
        const O = h.orbit;
        O.words.forEach((w, i) => {
          const mkw = () => E.el(`<div class="abs" data-asset="orbit-word" style="left:0;top:0;font:900 ${O.size || 64}px Inter,sans-serif;letter-spacing:-.03em;white-space:nowrap;color:${pal.word};opacity:0;transform-origin:50% 50%">${esc(hfill(w, p))}</div>`);
          const f = mkw(), b = mkw(); front.append(f); back.append(b); orb.push([f, b]);
        });
        // 3) ribbon (rear segment under the matte, front band over it) + the serif line, its giant word under the subject
        PW.ribB = ribbonSvg(h.ribbon.back, 'ribbon'); PW.ribF = ribbonSvg(h.ribbon.front, 'ribbon-front');
        const L = h.line;
        PW.small = word(esc(hfill(L.small, p)), { x: L.x, y: L.y, font: SERIF, italic: true, size: 84, lh: 1, col: pal.s3.ink, fit: L.smallW || 420, asset: 'serif-small', free: true });
        PW.big = word(esc(hfill(L.big, p)), { x: L.bigX ?? 540, y: L.bigY, font: SERIF, italic: true, size: 300, lh: .95, ls: -.03, col: pal.s3.ink, fit: L.bigW || 864, center: true, asset: 'serif-giant', free: true, origin: '50% 50%' });
        back.append(PW.small, PW.big, PW.ribB); front.append(PW.ribF);
        // 4) HUD (screen space, unzoomed overlay): brackets, crosshairs, readout, typed title
        over = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
        root.append(over);
        PW.box = E.el(`<div class="abs" data-asset="track-box" style="left:0;top:0;opacity:0"></div>`);
        for (const [a, b] of [['top', 'left'], ['top', 'right'], ['bottom', 'left'], ['bottom', 'right']])
          PW.box.append(E.el(`<div class="abs brk" style="${a}:0;${b}:0;width:30px;height:30px;border-${a}:4px solid;border-${b}:4px solid"></div>`));
        for (const fx of [.34, .66]) PW.box.append(E.el(`<div class="abs crs" style="left:${fx * 100}%;top:40%;width:22px;height:22px;margin:-11px 0 0 -11px"><div class="abs" style="left:10px;top:0;width:2px;height:22px;background:currentColor"></div><div class="abs" style="left:0;top:10px;width:22px;height:2px;background:currentColor"></div></div>`));
        PW.read = E.el(`<div class="abs" data-asset="readout" style="left:0;top:0;font:700 22px ${MONO};letter-spacing:.06em;line-height:1.45;white-space:pre;opacity:0"></div>`);
        PW.readLines = h.track.read.map(s => E.el(`<div>${esc(hfill(s, p))}</div>`));   // the story's figures only (no tracker coordinates)
        PW.readLines.forEach(l => PW.read.append(l));
        const [tx, ty] = h.track.titleAt || [70, 270];
        PW.title = E.el(`<div class="abs" data-asset="track-title" style="left:${tx}px;top:${ty}px;opacity:0"></div>`);
        PW.t1 = E.el(`<div style="font-family:${SERIF};font-style:italic;font-size:76px;line-height:1;white-space:nowrap"><span class="tx"></span><span class="cur" style="display:inline-block;width:.42em;height:.78em;margin-left:.06em;vertical-align:-.06em"></span></div>`);
        PW.t2 = E.el(`<div style="font-family:${S === 'bold' ? 'Inter,sans-serif' : 'Anton,sans-serif'};font-weight:${S === 'bold' ? 900 : 400};letter-spacing:${S === 'bold' ? '.02em' : '.06em'};font-size:120px;line-height:1;white-space:nowrap;margin-top:6px"><span class="tx"></span><span class="cur" style="display:inline-block;width:.62em;height:.8em;margin-left:.04em;vertical-align:-.02em"></span></div>`);
        PW.title.append(PW.t1, PW.t2);
        over.append(PW.box, PW.read, PW.title);
        // 5) the big mono hero number (under the matte) and its small line (over it)
        PW.num = word(esc(hfill(h.big.text, p)), { x: h.big.x ?? 540, y: h.big.y, font: MONO, wt: 700, size: 190, lh: 1, ls: -.04, col: pal.c5.num, fit: 464, center: true, asset: 'hero-number', free: true, origin: '50% 50%' });
        PW.numSub = E.el(`<div class="abs" data-asset="hero-sub" style="left:0;top:0;width:1080px;text-align:center;font:800 34px Inter,sans-serif;letter-spacing:-.01em;color:${pal.c5.sub};opacity:0">${esc(hfill(h.big.sub, p))}</div>`);
        back.append(PW.num); front.append(PW.numSub);

        // poster metadata per style (PosterOpen)
        const M = fill;
        if (S === 'bold') {
          meta(esc(m.handle), 887, 252, { col: '#FBF9F3', right: true, ls: .04, wt: 700 });
          meta((m.block || []).map(s => esc(M(s, p))).join('<br> '), 70, 700, { col: '#FBF9F3', size: 20, ls: .06 });
          cross(830, 760, '#FBF9F3', 26);
          meta(esc(M(m.tags[0], p)), 70, 252, { col: '#FBF9F3', size: 20, ls: .1, wt: 700 });
          meta(esc(M(m.figLabel || '', p)), 70, 1128, { col: '#FBF9F3', size: 20, ls: .1 });
          if (m.date) meta(esc(M(m.date, p)), 887, 1128, { col: '#FBF9F3', right: true, size: 20 });
        } else if (S === 'cinematic') {
          const row = E.el(`<div class="abs" style="left:70px;top:252px;width:817px;display:flex;justify-content:space-between"></div>`);
          for (const c of m.tags) { const el = E.el(`<span style="display:inline-block;font:600 20px Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;white-space:nowrap;color:#CDBF9F;opacity:0">${esc(M(c, p))}</span>`); row.append(el); metas.push(el) }
          stage.append(row);
          cross(862, 1250, '#E8DCC0', 30);
          meta('<span style="font-weight:800;letter-spacing:.02em">' + esc(M(m.year, p)) + '</span>', 70, 1380, { col: '#F2F2F2', size: 30, ls: 0 });
          meta(esc(M(m.date, p)), 70, 1428, { col: '#CDBF9F', size: 20, ls: .14 });
          meta(esc(m.handle), 887, 1386, { col: '#CDBF9F', right: true, size: 20, ls: .06, wt: 600 });
        } else if (S === 'editorial') {
          meta(esc(M(m.tags[0], p)), 70, 262, { col: '#693808', size: 20 });
          meta(esc(M(m.date, p)), 887, 262, { col: '#693808', right: true, size: 20 });
          meta(esc(M(m.tags[1], p)), 70, 1528, { col: '#F8E6C1', size: 20 });
          meta(esc(m.handle), 887, 1528, { col: '#F8E6C1', right: true, size: 20, ls: .06 });
          const R = 96, ring = M(m.ring || '', p);
          extra.stamp = E.el(`<svg class="abs" data-asset="stamp" style="left:${800 - R}px;top:${395 - R}px;opacity:0" width="${2 * R}" height="${2 * R}" viewBox="0 0 ${2 * R} ${2 * R}">
            <defs><path id="phRing" d="M ${R} ${R} m -${R - 26} 0 a ${R - 26} ${R - 26} 0 1 1 ${2 * (R - 26)} 0 a ${R - 26} ${R - 26} 0 1 1 -${2 * (R - 26)} 0"/></defs>
            <circle cx="${R}" cy="${R}" r="${R - 2}" fill="#F8E6C1" stroke="#693808" stroke-width="2"/>
            <g class="spin" style="transform-origin:${R}px ${R}px"><text font-family="Inter" font-weight="700" font-size="20" letter-spacing="2.4" fill="#693808"><textPath href="#phRing">${esc(ring)}</textPath></text></g>
            <path d="M${R} ${R - 22} L${R + 5} ${R - 5} L${R + 22} ${R} L${R + 5} ${R + 5} L${R} ${R + 22} L${R - 5} ${R + 5} L${R - 22} ${R} L${R - 5} ${R - 5}Z" fill="#693808"/></svg>`);
          metas.push(extra.stamp);
        }
        for (const el of metas) if (!(el.parentNode && el.parentNode.nodeType === 1)) stage.append(el);
        grain = grainCanvas(S === 'cinematic' ? .16 : S === 'editorial' ? .10 : .05);
        css(grain, { opacity: S === 'cinematic' ? .35 : .45, mixBlendMode: S === 'cinematic' ? 'overlay' : 'multiply' });
        root.append(grain);
      },
      render(t) {
        if (!fitted) {
          fitted = true;
          // the typed lines are measured at full length (the heavy word ~0.34 W)
          PW.t1.querySelector('.tx').textContent = h.track.title[0];
          PW.t2.querySelector('.tx').textContent = h.track.title[1];
          const w2 = PW.t2.querySelector('.tx').getBoundingClientRect().width || 1;
          PW.t2.style.fontSize = (120 * (h.track.heavyW || 367) / w2).toFixed(2) + 'px';
          for (const [el, w, rightX, cx] of fits) {
            const fs = parseFloat(el.style.fontSize), cur = el.scrollWidth || 1;
            el.style.fontSize = (fs * w / cur).toFixed(2) + 'px';
            if (rightX !== null) css(el, { left: (rightX - el.scrollWidth) + 'px' });
            if (cx !== null) css(el, { left: (cx - el.scrollWidth / 2) + 'px' });
          }
        }
        const u = t - T, f = Math.floor(u * 30 + 1e-6);
        const mode = u < B.f1 ? 'c0' : u < B.s3 ? 'f1' : u < B.f2 ? 's3' : u < B.hud ? 'f2' : u < B.f3 ? 'hud' : u < B.c5 ? 'f3' : u < B.post ? 'c5' : 'post';
        const flash = mode[0] === 'f', colour = mode === 'c0' || mode === 'c5' || mode === 'post', silM = !colour;
        css(grain, { transform: `translate(${Math.round(hash(f) * 36)}px,${Math.round(hash(f + 99) * 36)}px)` });

        // camera: stepped zooms on the cuts, eased drift inside each treatment
        const c = camAt(u);
        css(stage, { transform: `translate(${(c[3] - c[1] * c[0]).toFixed(2)}px,${(c[4] - c[2] * c[0]).toFixed(2)}px) scale(${c[0].toFixed(4)})` });

        // grounds: the poster's in colour treatments, a flat matte ground otherwise (hard cuts, never dissolves)
        css(ground, { opacity: colour ? 1 : 0 });
        if (S === 'bold') css(ground, { background: mode === 'c0' ? pal.g0 : pal.g5 });
        css(glow, { opacity: colour ? (S === 'bold' ? (mode === 'c0' ? 1 : .5) : S === 'cinematic' ? .85 * (0.9 + 0.1 * Math.sin(u * 1.3)) : 1) : 0 });
        const altCol = mode === 'f1' ? '#000000' : (mode === 'f2' || mode === 'f3') ? '#0E1320' : mode === 's3' ? pal.s3.g : mode === 'hud' ? pal.s4.g : 'transparent';
        css(alt, { opacity: silM ? 1 : 0, background: altCol });

        // subject: full colour ↔ flat matte
        const breathe = Math.sin(u * 1.6) * 0.004;
        css(subj, { transform: `rotate(${sub.rot || 0}deg) scale(${1 + breathe})` });
        css(subjImg, { opacity: colour ? 1 : 0 });
        if (lab) css(lab, { opacity: colour ? 1 : 0 });
        if (S === 'cinematic' && colour) {
          const flick = 1 + 0.05 * Math.sin(u * 21) + 0.03 * Math.sin(u * 37 + 1.3);
          css(subjImg, { filter: `grayscale(1) sepia(1) saturate(10) hue-rotate(-33deg) brightness(${.72 * flick}) contrast(1.45) drop-shadow(0 0 30px rgba(224,42,34,.45))` });
        }
        // opening matte flash over the colour frame: 100 → 65 → 10 % (0.07–0.27 s, 2 frames each)
        const open = u < 0.0667 ? 0 : u < 0.1333 ? 1 : u < 0.2 ? .65 : u < 0.2667 ? .1 : 0;
        const silCol = flash ? '#FFFFFF' : mode === 's3' ? pal.s3.s : mode === 'hud' ? pal.s4.s : '#FFFFFF';
        css(sil, { opacity: silM ? 1 : open, filter: mode === 'hud' && S === 'cinematic' ? 'drop-shadow(0 0 40px rgba(224,42,34,.55))' : 'none' });
        let cv = sils[silCol];
        if (!cv && subjImg.complete && subjImg.naturalWidth) {
          const nw = subjImg.naturalWidth, nh = subjImg.naturalHeight, sc = Math.min(1, 1400 / Math.max(nw, nh));
          cv = E.el(`<canvas width="${Math.round(nw * sc)}" height="${Math.round(nh * sc)}" style="position:absolute;left:0;top:0;width:100%;height:100%;opacity:0"></canvas>`);
          const g = cv.getContext('2d'); g.drawImage(subjImg, 0, 0, cv.width, cv.height);
          g.globalCompositeOperation = 'source-in'; g.fillStyle = silCol; g.fillRect(0, 0, cv.width, cv.height);
          sil.append(cv); sils[silCol] = cv;
        }
        for (const k in sils) sils[k].style.opacity = k === silCol ? 1 : 0;

        // 1) the hook word focus-pulls in (blur 24 → 0, bez(.5,1,.89,1)), then eases aside as the orbit starts
        {
          const k = ePull(P(u, 0, 0.36)), kOut = eIO(P(u, 0.55, 0.95));
          css(PW.pull, { opacity: mode === 'c0' ? clamp(k * 2.2) * (1 - .55 * kOut) : 0, filter: `blur(${((1 - k) * 24 + kOut * 5).toFixed(2)}px)`, transform: `translateX(${(-kOut * 40).toFixed(1)}px) scale(${(lerp(1.12, 1, k) - .12 * kOut).toFixed(4)})` });
          if (PW.tag) {
            const kt = eOut(P(u, 0.1, 0.32));
            css(PW.tag, { top: (h.pull.y + PW.pull.offsetHeight + 4).toFixed(1) + 'px', opacity: mode === 'c0' ? kt * (1 - .55 * kOut) : 0, filter: `blur(${((1 - kt) * 8 + kOut * 3).toFixed(2)}px)`, transform: `translateX(${((1 - kt) * 14 - kOut * 40).toFixed(1)}px)` });
          }
        }
        // 2) orbit: each word rides a tilted ring; far arc (z < 0) sits under the matte, smaller and softer
        {
          const O = h.orbit, tilt = (O.tilt || 0) * Math.PI / 180, w0 = O.speed || 330;
          orb.forEach(([fe, be], i) => {
            const ti = B.orbit + i * (O.gap || 0.1), age = u - ti;
            if (mode !== 'c0' || age < 0) { css(fe, { opacity: 0 }); css(be, { opacity: 0 }); return }
            const th = ((O.start ?? 35) - w0 * age) * Math.PI / 180;
            const ex = O.rx * Math.cos(th), ey = O.ry * Math.sin(th);
            const x = O.cx + ex * Math.cos(tilt) - ey * Math.sin(tilt), y = O.cy + ex * Math.sin(tilt) + ey * Math.cos(tilt);
            const z = Math.sin(th), sc = lerp(.66, 1.08, (z + 1) / 2);
            const dx = O.rx * Math.sin(th), dy = -O.ry * Math.cos(th);   // direction of travel (θ decreasing)
            let rot = Math.atan2(dy, dx) * 180 / Math.PI; if (rot > 90) rot -= 180; if (rot < -90) rot += 180;
            rot = clamp(rot + (O.tilt || 0), -28, 28);
            const op = clamp(age / 0.08) * (1 - clamp((age - 0.75) / 0.12)) * (z < 0 ? .78 : 1);
            const tf = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%) rotate(${rot.toFixed(1)}deg) scale(${sc.toFixed(3)})`;
            const bl = `blur(${(z < 0 ? -z * 2.6 : 0).toFixed(2)}px)`;
            css(fe, { opacity: z >= 0 ? op : 0, transform: tf, filter: bl });
            css(be, { opacity: z < 0 ? op : 0, transform: tf, filter: bl });
          });
        }
        // 3) ribbon wrap + the serif line (giant word under the matte)
        {
          const on = mode === 's3';
          const k1 = eRib(P(u, B.s3 + 0.067, B.s3 + 0.337)), k2 = eStd(P(u, B.s3 + 0.337, B.s3 + 0.607));
          drawRib(PW.ribB, on ? k1 : 0); drawRib(PW.ribF, on ? k2 : 0);
          const amb = P(u, B.s3 + 0.6, B.f2 + 0.6) * 2.5;
          for (const g of [PW.ribB, PW.ribF]) g.querySelector('.rg').style.transform = `rotate(${amb.toFixed(3)}deg) translateX(${(amb * 8).toFixed(1)}px)`;
          const ks = ePull(P(u, B.s3, B.s3 + 0.13));
          css(PW.small, { opacity: on ? ks : 0, filter: `blur(${((1 - ks) * 12).toFixed(2)}px)` });
          const kb = eRib(P(u, B.s3 + 0.2, B.s3 + 0.5));
          css(PW.big, { opacity: on ? clamp(kb * 2.5) : 0, filter: `blur(${((1 - kb) * 18).toFixed(2)}px)`, transform: `scale(${lerp(.9, 1, kb).toFixed(4)})` });
        }
        // 4) tracking HUD (screen space): the box follows the world box through the camera, jitters like a tracker
        {
          const hud = mode === 'hud', c5 = mode === 'c5';
          const j = Math.floor(u * 15);   // tracker updates at 15 Hz
          const jx = (hash(j * 3.1) - .5) * 8, jy = (hash(j * 7.7) - .5) * 8;
          const [sx0, sy0] = toScreen(c, bx - bw / 2, by - bh / 2), [sx1, sy1] = toScreen(c, bx + bw / 2, by + bh / 2);
          const kl = eOut(P(u, B.hud, B.hud + 0.14)), sz = hud ? lerp(1.35, 1, kl) : 1;
          const W = (sx1 - sx0) * sz, H = (sy1 - sy0) * sz, cx = (sx0 + sx1) / 2 + jx, cy = (sy0 + sy1) / 2 + jy;
          const acc = hud ? pal.s4.acc : pal.c5.acc;
          css(PW.box, { opacity: hud ? clamp(kl * 3) : c5 ? 1 : 0, left: (cx - W / 2).toFixed(1) + 'px', top: (cy - H / 2).toFixed(1) + 'px', width: W.toFixed(1) + 'px', height: H.toFixed(1) + 'px', color: acc });
          for (const b of PW.box.querySelectorAll('.brk')) b.style.borderColor = acc;
          // readout: the story's figures (line 0 = who/when, stays on the box after the cut back to colour)
          const ra = hud ? (h.track.readAt || 'below') : 'below', rw = PW.read.offsetWidth || 300, rh = PW.read.offsetHeight || 100;
          const rx = ra === 'left' ? cx - W / 2 - 24 - rw : ra === 'right' ? cx + W / 2 + 24 : clamp(cx - rw / 2, 70, 887 - rw);
          const ry = ra === 'above' ? cy - H / 2 - 20 - rh : ra === 'below' ? cy + H / 2 + 20 : cy - rh / 2;
          css(PW.read, { left: rx.toFixed(1) + 'px', top: ry.toFixed(1) + 'px', color: pal.s4.read, opacity: hud ? 1 : 0 });
          PW.readLines.forEach((l, i) => { const k = hud ? eOut(P(u, B.hud + 0.05 + i * 0.07, B.hud + 0.17 + i * 0.07)) : 0; css(l, { opacity: k, transform: `translateX(${((1 - k) * 10).toFixed(1)}px)` }) });
          // the title types on (serif, then the heavy word), block cursor
          const s1 = h.track.title[0], s2 = h.track.title[1], t0 = B.hud + 0.03;
          const n1 = clamp(Math.floor((u - t0) / 0.018), 0, s1.length), t2s = t0 + s1.length * 0.018 + 0.03, cps = Math.min(0.03, 0.16 / s2.length);
          const n2 = clamp(Math.floor((u - t2s) / cps), 0, s2.length);
          PW.t1.querySelector('.tx').textContent = s1.slice(0, n1);
          PW.t2.querySelector('.tx').textContent = s2.slice(0, n2);
          const c1 = PW.t1.querySelector('.cur'), c2 = PW.t2.querySelector('.cur');
          css(c1, { background: pal.s4.ink, opacity: hud && n1 < s1.length && u >= t0 ? 1 : 0 });
          const blink = n2 >= s2.length ? (Math.floor((u - t2s - s2.length * cps) * 8) % 2 === 0 ? 1 : 0) : 1;
          css(c2, { background: pal.s4.acc, opacity: hud && u >= t2s ? blink : 0, width: n2 >= s2.length ? '.18em' : '.62em' });
          css(PW.title, { opacity: hud ? 1 : 0, color: pal.s4.ink });
        }
        // 5) back in colour: the big mono number pulls into focus under the matte
        {
          const k = eRib(P(u, B.c5 + 0.03, B.c5 + 0.28)), on = mode === 'c5';
          css(PW.num, { opacity: on ? clamp(k * 2.5) : 0, filter: `blur(${((1 - k) * 16).toFixed(2)}px)`, transform: `scale(${lerp(1.14, 1, k).toFixed(4)})` });
          const ks = eOut(P(u, B.c5 + 0.16, B.c5 + 0.34));
          css(PW.numSub, { opacity: on ? ks : 0, top: (h.big.subY ?? (h.big.y + 210)) + 'px', transform: `translateY(${((1 - ks) * 12).toFixed(1)}px)`, filter: `blur(${((1 - ks) * 6).toFixed(2)}px)` });
        }
        // 6) the finished poster lands (headline slam, metadata ticks) and holds
        {
          const on = mode === 'post', P0 = B.post;
          const slamIn = (el, t0, from = 1.16, dur = 0.2) => { const k = P(u, t0, t0 + dur), e = slam(k); css(el, { opacity: on ? clamp(k * 3) : 0, filter: `blur(${((1 - clamp(k * 1.6)) * 12).toFixed(2)}px)`, transform: `scale(${lerp(from, 1, e).toFixed(4)})` }) };
          if (S === 'bold') { slamIn(extra.head, P0); slamIn(extra.fig, P0 + 0.06, 1.2, 0.2) }
          else if (S === 'cinematic') { slamIn(extra.w1, P0); slamIn(extra.w2, P0 + 0.05) }
          else if (S === 'editorial') {
            const kw = quint(P(u, P0, P0 + 0.24));
            css(extra.w1, { opacity: on ? clamp(kw * 3) : 0, clipPath: `inset(-20% ${((1 - kw) * 100).toFixed(2)}% -30% -5%)`, filter: `blur(${((1 - kw) * 6).toFixed(2)}px)` });
            slamIn(extra.w2, P0 + 0.04, 1.12, 0.22);
            if (extra.stamp) extra.stamp.querySelector('.spin').style.transform = `rotate(${(u * 14).toFixed(2)}deg)`;
          }
          metas.forEach((el, i) => {
            const k = eOut(P(u, P0 + 0.08 + i * 0.025, P0 + 0.26 + i * 0.025));
            css(el, { opacity: on ? k : 0, filter: `blur(${((1 - k) * 6).toFixed(2)}px)`, transform: `translateX(${((1 - k) * 14).toFixed(1)}px)` });
          });
        }
      },
    };
  });
})();
