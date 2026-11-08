// @shot {"props": ["subject", "card", "receipt", "seg", "poster", "data"], "anchors": ["in"]}
// RxHook — a 4.0 s visual hook (editor 2026-11-08): the grammar of three references, our story and palette.
//   ig-DfbUZW6Cw1U  PiP poster card with heavy caps rows replacing each other (0.27 s slides, bez(.25,.8,.25,1)),
//                   a serif-italic payoff with ONE accent word, a receipt card that pops on (0.27 s, .92→1) and a price
//                   strike with an overprint; a segmentation cut (checkerboard + scan line + tiny mono label)
//   ig-DeUeBaQiYEl  BOLD poster: giant heavy headline behind the subject, metadata ticks, a ground that carries the mood
//   ig-DfSrDF-Riau  2-frame matte flash (white silhouette from the subject's alpha), text under the matte
// Palette from the story, not the reference: clinical white card · deep "lab indigo" world · Sun-orange accent (the
// company's own swirl), never the reference's green/gold.
//   0.00 indigo world + capsule jar; the white card lands (0.27 s) holding SUN / PHARMA + NSE tag
//   0.36 / 0.62 caps rows replace: PROFIT · FELL 36%.        1.02 rows clear → serif "Shares"   1.30 "rose." in orange
//   1.50 the receipt pops onto the card: NET PROFIT ₹3,118 Cr → strike 1.84 → ₹1,989 Cr −36% overprints → "two one-time bills"
//   2.66 HARD CUT segmentation: stepped zoom, checkerboard above an orange scan line, matte-edge glow, mono label
//   3.00 matte flash (2 frames)   3.067 the finished poster: SHARES / ROSE. behind the jar, the receipt pinned, metadata
// Every word on screen is declared in shotlist.opener.texts (T41–T42); every figure comes from prices.json via data refs.
'use strict';
(() => {
  const { P, eOut, eIO, lerp, clamp, css, esc } = E;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const eSwap = E.bez(.25, .8, .25, 1), eFill = E.bez(.2, 0, 0, 1), slam = E.bez(.16, 1.32, .3, 1), quint = E.bez(.22, 1, .36, 1);
  const MINUS = '−', MONO = "ui-monospace,'DejaVu Sans Mono',monospace", SERIF = "'Instrument Serif','DejaVu Serif',serif", ANTON = "Anton,'Inter',sans-serif";
  const C = { card: '#F6F5F0', ink: '#16186A', sub: '#5B5E8C', sun: '#F7941D', sunInk: '#D96A00', sunHi: '#FFA94A', paper: '#FFFDF8', cream: '#F6F5F0', night: '#070828' };

  const pctOf = r => r == null ? null : r.pct !== undefined ? r.pct : r.change !== undefined ? r.change : null;
  const fmtPct = (v, dp) => (v < 0 ? MINUS : v > 0 ? '+' : '') + Math.abs(v).toFixed(dp) + '%';
  const cr = v => '₹' + Math.round(v).toLocaleString('en-IN') + ' Cr';
  const fmtVal = (r, f) => {
    if (r == null) return '';
    const p = pctOf(r);
    if (f === 'cr') return cr(r.value);
    if (f === 'crPrev') return cr(r.prev);
    if (f === 'abs0') return Math.abs(p).toFixed(0) + '%';
    if (f === 'pct0' || f === 'pct1') return fmtPct(p, +f.slice(3));
    return E.figText(r);
  };
  const hfill = (s, p) => esc(String(s)).replace(/\[([A-F])(?::(\w+))?\]/g, (_, k, f) => esc(fmtVal((p.data || {})[k], f)));
  // "{x}" in a string = the accent span (Sun orange)
  const acc = (s, col) => s.replace(/\{([^}]*)\}/g, `<span style="color:${col}">$1</span>`);

  // beat clock (s from the shot's start); flashes are exactly 2 frames at 30 fps
  const B = { w1: 0.36, w2: 0.62, w3: 1.02, w4: 1.30, rc: 1.50, strike: 1.84, over: 1.97, twist: 2.12, nums: 2.30, seg: 2.66, flash: 3.00, post: 3.067 };

  // signature subtitle: small white bold, ONE emphasised word in Sun-orange serif italic (figures stay bold white)
  E.capStyle('rxLine', {
    build(c, i, el) {
      const words = c.words || [];
      const box = E.el(`<div style="position:absolute;left:0;right:0;bottom:34px;text-align:center;line-height:1.1;letter-spacing:-.01em;filter:drop-shadow(0 2px 10px rgba(4,5,30,.85)) drop-shadow(0 0 2px rgba(4,5,30,.7))"></div>`);
      const sp = words.map(w => {
        const ser = w.k && !/\d/.test(w.t);
        const s = E.el(`<span style="display:inline-block;white-space:pre;transform-origin:50% 80%;${ser
          ? `font-family:${SERIF};font-style:italic;font-weight:400;font-size:60px;color:${C.sunHi};padding:0 .04em`
          : 'font-family:Inter,sans-serif;font-weight:800;font-size:44px;color:#FFFFFF'}">${esc(w.t)}${w.sp !== false ? ' ' : ''}</span>`);
        box.appendChild(s); return s;
      });
      el.appendChild(box);
      return (t) => words.forEach((w, j) => {
        const k = eOut(P(t, w.at - 0.03, w.at + 0.16));
        css(sp[j], { opacity: k, filter: `blur(${((1 - k) * 6).toFixed(1)}px)`, transform: `translateY(${((1 - k) * 8).toFixed(1)}px) scale(${lerp(1.06, 1, k).toFixed(3)})` });
      });
    },
  });

  E.shot('RxHook', ctx => {
    const { props: p, at, cam } = ctx, T = at.in;
    const N = ctx.next ? ctx.next.at.in : T + 4.0;
    const sub = p.subject, SH = sub.h, cd = p.card, rc = p.receipt, sg = p.seg, po = p.poster;
    let root, stage, world, rays, dust = [], checker, scan, alt, card, rows = [], ser1, ser2, tag, tagUp, cardFoot;
    let receipt, rOld, rStrike, rNew, rChip, rTwist, rNums, rLab, subj, subjImg, sil, refl, lab, segLab, segTxt, head1, head2, metas = [], grain, fitted = false;
    const sils = {}, fits = [];

    const grainCanvas = (a) => {
      const cv = E.el('<canvas width="270" height="480" style="position:absolute;left:-40px;top:-40px;width:1160px;height:2000px;pointer-events:none;image-rendering:pixelated"></canvas>');
      const g = cv.getContext('2d'), id = g.createImageData(270, 480);
      for (let i = 0; i < 270 * 480; i++) { const v = hash(i * 1.37) > .5 ? 255 : 0; id.data.set([v, v, v, Math.round(255 * a * hash(i * .71 + 9))], i * 4) }
      g.putImageData(id, 0, 0); return cv;
    };
    const camAt = u => {
      if (u < B.seg) return [lerp(1.0, 1.035, eOut(P(u, 0, B.seg))), 540, 960, 540, 960];
      if (u < B.post) return [lerp(1.14, 1.17, P(u, B.seg, B.post)), sub.x, sub.y + SH * .5, 540, 960];
      return [lerp(1.06, 1.0, quint(P(u, B.post, B.post + 0.6))), 540, 960, 540, 960];
    };

    return {
      win: [T, N + 0.4],
      keys: [[T, E.AX, E.AY, 1.0], [T + 4.0, E.AX, E.AY, 1.0]],
      fast: [],
      events: [T, T + B.w1, T + B.w2, T + B.w3, T + B.w4, T + B.rc, T + B.strike, T + B.over, T + B.twist, T + B.seg, T + 2.85, T + B.flash, T + B.post, T + 3.4],
      build() {
        root = E.el(`<div class="abs" data-asset="rx-hook" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden;background:${C.night}"></div>`);
        cam.append(root);
        stage = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0"></div>`);
        root.append(stage);
        // ---- the world: lab-indigo room, warm Sun-light raking in from the top right, a polished floor
        world = E.el(`<div class="abs" data-asset="lab-world" style="left:-300px;top:-300px;width:1680px;height:2520px">
          <div class="abs" style="left:0;top:0;width:1680px;height:2520px;background:radial-gradient(52% 34% at 60% 36%,#4A4FD0 0%,#2A2D96 36%,#15176A 66%,#090A3C 100%)"></div>
          <div class="abs" style="left:0;top:1560px;width:1680px;height:960px;background:linear-gradient(180deg,rgba(40,44,150,.0) 0%,rgba(18,20,90,.85) 6%,#0B0C44 60%,#06072A 100%)"></div>
          <div class="abs" style="left:0;top:1556px;width:1680px;height:3px;background:linear-gradient(90deg,rgba(255,200,140,0),rgba(255,200,140,.35) 55%,rgba(255,200,140,0));filter:blur(1px)"></div></div>`);
        rays = E.el(`<div class="abs" data-asset="sun-rays" style="left:0;top:0;width:1080px;height:1920px;pointer-events:none;mix-blend-mode:screen">
          <div class="abs r" style="left:520px;top:-420px;width:260px;height:2300px;transform-origin:50% 0;transform:rotate(28deg);background:linear-gradient(90deg,rgba(255,170,90,0),rgba(255,170,90,.16) 50%,rgba(255,170,90,0));filter:blur(30px)"></div>
          <div class="abs r" style="left:820px;top:-420px;width:150px;height:2300px;transform-origin:50% 0;transform:rotate(28deg);background:linear-gradient(90deg,rgba(255,200,140,0),rgba(255,200,140,.12) 50%,rgba(255,200,140,0));filter:blur(22px)"></div></div>`);
        stage.append(world, rays);
        for (let i = 0; i < 34; i++) { const d = E.el(`<div class="abs" style="left:0;top:0;width:${2 + Math.round(hash(i) * 4)}px;height:${2 + Math.round(hash(i) * 4)}px;border-radius:50%;background:#FFE3C2"></div>`); stage.append(d); dust.push(d) }
        // ---- segmentation: checkerboard (above the scan line), the scan line itself
        checker = E.el(`<div class="abs" data-asset="seg-checker" style="left:-300px;top:-300px;width:1680px;height:2520px;background:repeating-conic-gradient(#E4E6F0 0 25%,#FBFBFE 0 50%) 0 0/52px 52px;opacity:0"></div>`);
        stage.append(checker);
        alt = E.el(`<div class="abs" data-asset="matte-ground" style="left:-300px;top:-300px;width:1680px;height:2520px;background:${C.night};opacity:0"></div>`);
        stage.append(alt);
        // ---- the poster headline (behind the jar)
        head1 = E.el(`<div class="abs" data-asset="poster-head" style="left:70px;top:${po.y}px;font-family:${ANTON};font-size:300px;line-height:.86;letter-spacing:.005em;white-space:nowrap;color:${C.cream};opacity:0;transform-origin:0 50%">${hfill(po.head[0], p)}</div>`);
        head2 = E.el(`<div class="abs" data-asset="poster-head" style="left:70px;top:${po.y + 262}px;font-family:${ANTON};font-size:300px;line-height:.86;letter-spacing:.005em;white-space:nowrap;color:${C.sun};opacity:0;transform-origin:0 50%">${hfill(po.head[1], p)}</div>`);
        fits.push([head1, 817], [head2, null, head1]);
        stage.append(head1, head2);
        // ---- the PiP poster card (under the jar: the subject stands in front of it)
        card = E.el(`<div class="abs" data-asset="poster-card" style="left:${cd.x}px;top:${cd.y}px;width:${cd.w}px;height:${cd.h}px;border-radius:34px;background:${C.card};box-shadow:0 34px 70px rgba(3,4,30,.55),0 4px 14px rgba(3,4,30,.3);overflow:hidden;transform-origin:0 0;opacity:0"></div>`);
        const win = E.el(`<div class="abs" style="left:40px;top:44px;width:${cd.w - 80}px;height:250px;overflow:hidden"></div>`);
        // caps rows: [text, row(0|1), start, end] — each row slides 0.27 s on bez(.25,.8,.25,1)
        for (const [txt, row, t0, t1, dir] of cd.rows) {
          const el = E.el(`<div class="abs" data-asset="card-caps" style="left:0;top:${row * 112}px;font-family:${ANTON};font-size:124px;line-height:.9;letter-spacing:.01em;white-space:nowrap;color:${C.ink};opacity:0">${acc(hfill(txt, p), C.sunInk)}</div>`);
          win.append(el); rows.push({ el, t0, t1, dir: dir || -1 });
        }
        ser1 = E.el(`<div class="abs" data-asset="card-serif" style="left:0;top:4px;font-family:${SERIF};font-style:italic;font-size:122px;line-height:.98;white-space:nowrap;color:${C.ink};opacity:0;transform-origin:0 70%">${hfill(cd.serif[0], p)}<div class="s2" style="color:${C.sunInk};opacity:0;padding-left:.35em">${hfill(cd.serif[1], p)}</div></div>`);
        ser2 = ser1.querySelector('.s2');
        win.append(ser1);
        tag = E.el(`<div class="abs" data-asset="card-tag" style="left:42px;top:312px;font:700 22px ${MONO};letter-spacing:.08em;white-space:nowrap;color:${C.ink};opacity:0">${hfill(cd.tag, p)}<span class="up" style="color:${C.sunInk};opacity:0"> ▲ ${hfill(cd.tagUp, p)}</span></div>`);
        tagUp = tag.querySelector('.up');
        cardFoot = E.el(`<div class="abs" data-asset="card-foot" style="left:40px;top:362px;width:${cd.w - 80}px;opacity:0">
          <div style="height:2px;background:${C.ink};opacity:.18"></div>
          <img src="${E.asset(cd.mark)}" style="position:absolute;left:0;top:28px;width:88px;height:auto">
          <div style="position:absolute;left:112px;top:36px;font:700 22px ${MONO};letter-spacing:.12em;line-height:1.45;color:${C.sub};white-space:nowrap">${cd.foot.map(s => `<div>${hfill(s, p)}</div>`).join('')}</div></div>`);
        card.append(win, tag, cardFoot);
        stage.append(card);
        // ---- the subject: full-colour cut-out, floor reflection, label printed by the shot, a flat silhouette for the flash
        refl = E.el(`<div class="abs" data-asset="jar-reflection" style="left:${sub.x - sub.w / 2}px;top:${sub.y + SH}px;width:${sub.w}px;height:${SH}px;transform:scaleY(-1);transform-origin:50% 0;opacity:.0;-webkit-mask-image:linear-gradient(0deg,rgba(0,0,0,.0) 72%,rgba(0,0,0,.9) 100%);mask-image:linear-gradient(0deg,rgba(0,0,0,0) 72%,rgba(0,0,0,.9) 100%)"><img src="${E.asset(sub.src)}" style="display:block;width:100%;height:100%"></div>`);
        subj = E.el(`<div class="abs" data-asset="hero-subject" style="left:${sub.x - sub.w / 2}px;top:${sub.y}px;width:${sub.w}px;height:${SH}px;transform-origin:50% 100%"></div>`);
        subjImg = E.el(`<img src="${E.asset(sub.src)}" style="display:block;width:100%;height:100%;filter:drop-shadow(0 30px 40px rgba(2,3,30,.55)) drop-shadow(0 0 40px rgba(255,160,70,.18))">`);
        sil = E.el(`<div class="abs" data-asset="matte" style="left:0;top:0;width:100%;height:100%;opacity:0"></div>`);
        const L = sub.label;
        lab = E.el(`<div class="abs" style="left:${L.left * 100}%;top:${L.top * 100}%;width:${L.width * 100}%;text-align:center;color:${C.ink};font-family:Inter,sans-serif;line-height:1.05"></div>`);
        for (const [txt, px, wt, ls] of L.lines) lab.append(E.el(`<div style="font-size:${px}px;font-weight:${wt};letter-spacing:${ls ?? -.02}em;text-transform:uppercase;margin-bottom:${px * .35}px">${hfill(txt, p)}</div>`));
        subj.append(subjImg, lab, sil);
        stage.append(refl, subj);
        // ---- the receipt (over the card and the jar)
        receipt = E.el(`<div class="abs" data-asset="receipt" style="left:${rc.x}px;top:${rc.y}px;width:${rc.w}px;height:${rc.h}px;border-radius:18px;background:${C.paper};box-shadow:0 26px 50px rgba(3,4,30,.5),0 3px 10px rgba(3,4,30,.25);transform-origin:30% 50%;opacity:0">
          <div class="abs" style="left:24px;right:24px;top:62px;height:2px;background:repeating-linear-gradient(90deg,#C9CBE0 0 10px,transparent 10px 18px)"></div></div>`);
        rLab = E.el(`<div class="abs" style="left:28px;top:24px;font:700 21px ${MONO};letter-spacing:.14em;white-space:nowrap;color:${C.sub}">${hfill(rc.label, p)}</div>`);
        rOld = E.el(`<div class="abs" data-asset="receipt-old" style="left:26px;top:74px;font-family:${SERIF};font-style:italic;font-size:104px;line-height:1;white-space:nowrap;color:${C.ink}">${hfill(rc.old, p)}</div>`);
        rStrike = E.el(`<div class="abs" data-asset="strike" style="left:18px;top:136px;width:0;height:7px;border-radius:4px;background:${C.sunInk};transform:rotate(-3deg);transform-origin:0 50%"></div>`);
        rNew = E.el(`<div class="abs" data-asset="receipt-new" style="left:30px;top:190px;font:900 58px Inter,sans-serif;letter-spacing:-.03em;white-space:nowrap;color:${C.ink};opacity:0">${hfill(rc.now, p)}</div>`);
        rChip = E.el(`<div class="abs" data-asset="loss-chip" style="left:0;top:198px;padding:6px 12px;border-radius:10px;background:${C.ink};font:800 30px Inter,sans-serif;letter-spacing:-.01em;white-space:nowrap;color:#FFFFFF;opacity:0">${hfill(rc.chip, p)}</div>`);
        rTwist = E.el(`<div class="abs" data-asset="twist" style="left:28px;top:262px;font-family:${SERIF};font-style:italic;font-size:70px;line-height:1.1;white-space:nowrap;color:${C.sunInk};opacity:0">${hfill(rc.twist, p)}</div>`);
        rNums = E.el(`<div class="abs" data-asset="bill-figures" style="left:30px;top:350px;font:700 21px ${MONO};letter-spacing:.1em;white-space:nowrap;color:${C.sub};opacity:0">${hfill(rc.nums, p)}</div>`);
        receipt.append(rLab, rOld, rStrike, rNew, rChip, rTwist, rNums);
        stage.append(receipt);
        // ---- scan line (world space, rides the segmentation boundary)
        scan = E.el(`<div class="abs" data-asset="scan-line" style="left:-300px;top:0;width:1680px;height:8px;margin-top:-4px;background:linear-gradient(90deg,rgba(255,169,74,0),${C.sunHi} 18%,#FFF1DC 50%,${C.sunHi} 82%,rgba(255,169,74,0));box-shadow:0 0 26px 8px rgba(247,148,29,.55),0 0 80px 20px rgba(247,148,29,.25);opacity:0"></div>`);
        stage.append(scan);
        // ---- poster metadata (screen-stable, in the stage so it settles with the pull)
        const meta = (html, x, y, o = {}) => {
          const el = E.el(`<div class="abs" data-asset="meta" style="left:${x}px;top:${y}px;font:${o.wt || 700} ${o.size || 22}px ${o.font || MONO};letter-spacing:${o.ls ?? .1}em;text-transform:uppercase;white-space:nowrap;color:${o.col || C.cream};opacity:0">${html}</div>`);
          if (o.right) css(el, { left: 'auto', right: (1080 - x) + 'px', textAlign: 'right' });
          metas.push(el); stage.append(el); return el;
        };
        meta(hfill(po.tag, p).replace('▲', `<span style="color:${C.sunHi}">▲</span>`), 70, 252);
        meta(esc(po.handle), 887, 252, { right: true, font: 'Inter,sans-serif', ls: .04 });
        meta(po.foot.map(s => hfill(s, p)).join('<br>'), 70, po.footY || 1150, { col: '#C9CBF0', size: 21 });
        // ---- overlay (screen space): the segmentation label
        segLab = E.el(`<div class="abs" data-asset="seg-label" style="left:0;top:300px;width:1080px;text-align:center;font:700 24px ${MONO};letter-spacing:.32em;white-space:pre;color:${C.ink};opacity:0"></div>`);
        root.append(segLab);
        segTxt = hfill(sg.label, p).replace(/&amp;/g, '&');
        grain = grainCanvas(.06); css(grain, { opacity: .5, mixBlendMode: 'overlay' }); root.append(grain);
      },
      render(t) {
        if (!fitted) {
          fitted = true;
          for (const [el, w, like] of fits) {
            if (like) { el.style.fontSize = like.style.fontSize; continue }
            const fs = parseFloat(el.style.fontSize), cur = el.scrollWidth || 1; el.style.fontSize = (fs * w / cur).toFixed(2) + 'px';
          }
          const fs1 = parseFloat(head1.style.fontSize); css(head2, { top: (po.y + fs1 * .86) + 'px' });
          css(rChip, { left: (30 + rNew.scrollWidth + 18) + 'px' });
          for (const r of rows) { const mw = cd.w - 80, cur = r.el.scrollWidth || 1; if (cur > mw) r.el.style.fontSize = (124 * mw / cur).toFixed(2) + 'px' }
        }
        const u = t - T, f = Math.floor(u * 30 + 1e-6);
        const mode = u < B.seg ? 'a' : u < B.flash ? 'seg' : u < B.post ? 'flash' : 'post';
        css(grain, { transform: `translate(${Math.round(hash(f) * 36)}px,${Math.round(hash(f + 99) * 36)}px)` });
        const c = camAt(u);
        css(stage, { transform: `translate(${(c[3] - c[1] * c[0]).toFixed(2)}px,${(c[4] - c[2] * c[0]).toFixed(2)}px) scale(${c[0].toFixed(4)})` });

        // world: rays breathe, dust drifts (seeded), hidden only by the flash
        css(world, { opacity: mode === 'flash' ? 0 : 1 });
        css(rays, { opacity: mode === 'a' || mode === 'post' ? 1 : 0 });
        rays.querySelectorAll('.r').forEach((r, i) => css(r, { transform: `rotate(${(28 + Math.sin(u * .9 + i) * 2.2).toFixed(2)}deg) translateX(${(Math.sin(u * .7 + i * 2) * 30).toFixed(1)}px)` }));
        dust.forEach((d, i) => {
          const x = (hash(i * 3.3) * 1180 - 50 + u * (14 + hash(i) * 22)) % 1180, y = (hash(i * 7.1) * 1500 + 150 - u * (20 + hash(i * 2) * 30));
          css(d, { transform: `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`, opacity: (mode === 'a' || mode === 'post') ? (.18 + .4 * hash(i * 5)) * (0.7 + 0.3 * Math.sin(u * 2 + i)) : 0 });
        });

        // ---- the card: lands 0.27 s (ground fill bez(.2,0,0,1) + a soft overshoot), lives until the segmentation cut
        {
          const k = eFill(P(u, 0, 0.27)), ks = slam(P(u, 0, 0.27)), on = mode === 'a';
          css(card, { opacity: on ? clamp(0.35 + k) : 0, transform: `translate(${((1 - ks) * -24).toFixed(1)}px,${((1 - ks) * -18).toFixed(1)}px) scale(${lerp(.9, 1, ks).toFixed(4)})`, filter: `blur(${((1 - k) * 8).toFixed(2)}px)` });
          // caps rows: in from above (or below), out the other way; the payoff clears them in 2 frames
          for (const r of rows) {
            const kin = r.t0 <= 0 ? 1 : eSwap(P(u, r.t0, r.t0 + 0.27)), kout = r.t1 >= B.w3 ? P(u, r.t1, r.t1 + 0.067) : eSwap(P(u, r.t1, r.t1 + 0.2));
            const vis = u >= r.t0 - 1e-6 && kout < 1 && on;
            const y = (1 - kin) * 120 * r.dir + (r.t1 >= B.w3 ? 0 : kout * -120 * r.dir);
            css(r.el, { opacity: vis ? (r.t1 >= B.w3 ? 1 - kout : clamp(kin * 1.6) * (1 - kout)) : 0, transform: `translateY(${y.toFixed(1)}px)`, filter: `blur(${(((1 - kin) + kout) * 5).toFixed(2)}px)` });
          }
          const k1 = eFill(P(u, B.w3 + 0.067, B.w3 + 0.2)), k2 = eFill(P(u, B.w4, B.w4 + 0.13));
          css(ser1, { opacity: on ? k1 : 0, transform: `scale(${lerp(.96, 1, k1).toFixed(4)})`, filter: `blur(${((1 - k1) * 6).toFixed(2)}px)` });
          css(ser2, { opacity: k2, filter: `blur(${((1 - k2) * 6).toFixed(2)}px)` });
          const kt = eOut(P(u, 0.08, 0.3)), ku = eOut(P(u, B.w4 + 0.06, B.w4 + 0.24));
          css(tag, { opacity: on ? kt : 0, transform: `translateX(${((1 - kt) * 12).toFixed(1)}px)` });
          css(tagUp, { opacity: ku });
          const kf = eOut(P(u, 0.14, 0.4));
          css(cardFoot, { opacity: on ? kf : 0, transform: `translateY(${((1 - kf) * 10).toFixed(1)}px)` });
        }

        // ---- the subject: colour in the card + poster treatments, matte glow in segmentation, white silhouette on the flash
        const colour = mode !== 'flash';
        const pj = mode === 'post' ? Object.assign({ dx: 0, dy: 0, s: 1 }, po.jar) : { dx: 0, dy: 0, s: 1 };
        css(subj, { transform: `translate(${pj.dx}px,${pj.dy}px) scale(${(pj.s * (1 + Math.sin(u * 1.6) * .004)).toFixed(4)})` });
        css(refl, { transform: `translate(${pj.dx}px,${pj.dy}px) scale(${pj.s},${-pj.s})` });
        css(subjImg, { opacity: colour ? 1 : 0, filter: mode === 'seg'
          ? `drop-shadow(0 0 2px ${C.sun}) drop-shadow(0 0 3px ${C.sun}) drop-shadow(0 0 22px rgba(247,148,29,.7))`
          : 'drop-shadow(0 30px 40px rgba(2,3,30,.55)) drop-shadow(0 0 40px rgba(255,160,70,.18))' });
        css(lab, { opacity: colour ? 1 : 0 });
        css(refl, { opacity: mode === 'a' || mode === 'post' ? .22 : 0 });
        css(sil, { opacity: mode === 'flash' ? 1 : 0 });
        if (!sils.w && subjImg.complete && subjImg.naturalWidth) {
          const nw = subjImg.naturalWidth, nh = subjImg.naturalHeight, sc = Math.min(1, 1400 / Math.max(nw, nh));
          const cv = E.el(`<canvas width="${Math.round(nw * sc)}" height="${Math.round(nh * sc)}" style="position:absolute;left:0;top:0;width:100%;height:100%"></canvas>`);
          const g = cv.getContext('2d'); g.drawImage(subjImg, 0, 0, cv.width, cv.height);
          g.globalCompositeOperation = 'source-in'; g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, cv.width, cv.height);
          sil.append(cv); sils.w = cv;
        }
        css(alt, { opacity: mode === 'flash' ? 1 : 0 });

        // ---- the receipt: pops on 0.27 s (.92 → 1), strike draws, the new figure overprints, the twist writes itself in
        {
          const inA = mode === 'a', inP = mode === 'post';
          const k = eFill(P(u, B.rc, B.rc + 0.27));
          const ks = E.bez(.3, 1.4, .4, 1)(P(u, B.rc, B.rc + 0.27));
          const kp = slam(P(u, B.post + 0.12, B.post + 0.36));
          if (inA) css(receipt, { left: rc.x + 'px', top: rc.y + 'px', opacity: clamp(k * 1.4), transform: `rotate(${lerp(-5, -2, k).toFixed(2)}deg) scale(${lerp(.92, 1, ks).toFixed(4)})`, filter: `blur(${((1 - k) * 6).toFixed(2)}px)` });
          else if (inP) css(receipt, { left: rc.px + 'px', top: rc.py + 'px', opacity: clamp(kp * 2), transform: `rotate(${lerp(2, -4, kp).toFixed(2)}deg) scale(${lerp(.9, rc.ps, kp).toFixed(4)})`, filter: `blur(${((1 - clamp(kp * 1.5)) * 8).toFixed(2)}px)` });
          else css(receipt, { opacity: 0 });
          const all = inP ? 1 : 0;
          const kS = Math.max(all, E.bez(.6, 0, .3, 1)(P(u, B.strike, B.strike + 0.12)));
          css(rStrike, { width: ((rOld.scrollWidth + 16) * kS).toFixed(1) + 'px' });
          css(rOld, { opacity: lerp(1, .45, kS) });
          const kN = Math.max(all, eFill(P(u, B.over, B.over + 0.13)));
          css(rNew, { opacity: kN, transform: `scale(${lerp(1.12, 1, kN).toFixed(4)})`, transformOrigin: '0 60%', filter: `blur(${((1 - kN) * 6).toFixed(2)}px)` });
          const kC = Math.max(all, slam(P(u, B.over + 0.08, B.over + 0.26)));
          css(rChip, { opacity: clamp(kC * 2), transform: `scale(${lerp(.6, 1, kC).toFixed(4)})`, transformOrigin: '0 50%' });
          const kT = Math.max(all, eIO(P(u, B.twist, B.twist + 0.3)));
          css(rTwist, { opacity: kT > 0 ? 1 : 0, clipPath: `inset(-20% ${((1 - kT) * 100).toFixed(2)}% -30% -2%)` });
          const kM = Math.max(all, eOut(P(u, B.nums, B.nums + 0.16)));
          css(rNums, { opacity: kM, transform: `translateX(${((1 - kM) * 10).toFixed(1)}px)` });
        }

        // ---- segmentation: checker above the scan line, matte-edge glow on the jar, mono label typed in
        {
          const on = mode === 'seg';
          const s0 = sub.y + SH * .5 - 960 / 1.14, s1 = sub.y + SH * .5 + 960 / 1.14;
          const ky = E.bez(.45, 0, .3, 1)(P(u, B.seg, B.seg + 0.34)), ly = lerp(s0, s1 + 20, ky);
          css(checker, { opacity: on ? 1 : 0, clipPath: `inset(0px 0px ${(2520 - (ly + 300)).toFixed(1)}px 0px)` });
          css(scan, { opacity: on && ky < 1 ? 1 : 0, top: ly.toFixed(1) + 'px' });
          const n = clamp(Math.floor((u - B.seg - 0.02) / 0.006), 0, segTxt.length);
          segLab.textContent = segTxt.slice(0, n);
          css(segLab, { opacity: on ? 1 : 0 });
        }

        // ---- the finished poster: the headline slams in behind the jar, metadata ticks, settle-out pull
        {
          const on = mode === 'post';
          const sl = (el, t0) => { const k = P(u, t0, t0 + 0.22), e = slam(k); css(el, { opacity: on ? clamp(k * 3) : 0, filter: `blur(${((1 - clamp(k * 1.6)) * 12).toFixed(2)}px)`, transform: `scale(${lerp(1.16, 1, e).toFixed(4)})` }) };
          sl(head1, B.post); sl(head2, B.post + 0.06);
          metas.forEach((el, i) => { const k = eOut(P(u, B.post + 0.16 + i * .04, B.post + 0.36 + i * .04)); css(el, { opacity: on ? k : 0, transform: `translateX(${((1 - k) * 14).toFixed(1)}px)`, filter: `blur(${((1 - k) * 5).toFixed(2)}px)` }) });
        }
      },
    };
  });
})();
