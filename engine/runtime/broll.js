// B-roll: cutaways over the A-roll (the shots), driven by timeline.broll. The A-roll keeps running underneath, pulled
// slightly out of focus so the cutaway is the one subject; captions stay on top. Kinds:
//   stack   — photos land one on top of another on their words (printed-photo cards, alternating tilt): a fast pile, no cut
//   cameo   — a person cutout (or photo) slides in from one side with a name + role tag, holds, slides out (Vox-pop)
//   collage — 2–4 photos pin around the frame on their words, then lift away together
// Each item: { kind, at: [times] (one per image), out, images: [assets/…], tone: duo|mono|color, soft?: true|px (blur: a stock photo's
//   legible figures/tickers must not read as data — us-stocks-3-risks), name?, role?, side?, y?,
//   full only: inEase/outEase ([x1,y1,x2,y2] → E.bez) and inDur/outDur (s) — defaults E.eOut over 0.28 s in, E.eIO over 0.4 s out }
'use strict';
(() => {
  const { P, eOut, eIO, eBack, lerp, css, esc } = E;
  const items = [];
  const TILT = [-5, 4, -2.5, 6, -4];
  const toneCss = tone => tone === 'mono' ? 'grayscale(1) contrast(1.12)' : tone === 'duo' ? 'grayscale(1) contrast(1.18) brightness(1.04)' : 'none';
  const card = (src, w, h, tone, cutout, name) => {
    if (cutout) return E.el(`<div class="abs" style="left:0;top:0;width:${w}px;height:${h}px">
      <img src="${E.asset(src)}" style="width:100%;height:100%;object-fit:contain;object-position:50% 100%;filter:${toneCss(tone)} drop-shadow(0 0 0 #fff) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 22px 30px rgba(0,0,0,.35))"></div>`);
    return E.el(`<div class="abs" style="left:0;top:0;width:${w}px;height:${h}px;padding:14px 14px ${name ? 74 : 18}px;background:#fff;border-radius:10px;box-shadow:0 2px 4px rgba(0,0,0,.12),0 26px 50px rgba(0,0,0,.30)">
      <div style="position:relative;width:100%;height:100%;overflow:hidden;border-radius:4px;background:#222">
        <img src="${E.asset(src)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:${toneCss(tone)}">
        ${tone === 'duo' ? `<div style="position:absolute;inset:0;background:var(--accent);mix-blend-mode:multiply;opacity:.55"></div><div style="position:absolute;inset:0;background:var(--ink);mix-blend-mode:screen;opacity:.08"></div>` : ''}
      </div>${name ? `<div style="position:absolute;left:18px;right:18px;bottom:20px;font-weight:600;font-size:30px;letter-spacing:-.01em;color:#0d1222;white-space:nowrap;overflow:hidden">${esc(name)}</div>` : ''}</div>`);
  };

  function build(b) {
    const root = E.el(`<div class="abs" style="inset:0;display:none"></div>`);
    const it = { b, root, els: [] };
    const cut = src => /-cutout\.png$|-launch\.png$/.test(src);
    if (b.kind === 'stack') b.images.forEach((src, i) => {
      const w = 640, h = 800, el = card(src, w, h, b.tone, false, (b.names || [])[i]);   // stacks are prints (a cutout reads as a hole on a card)
      css(el, { left: (540 - w / 2 + (i % 2 ? 26 : -26)) + 'px', top: ((b.y ?? 760) - h / 2 + i * 14) + 'px' }); root.append(el); it.els.push(el);
    });
    if (b.kind === 'collage') {
      const spots = [[70, 300], [500, 380], [120, 860], [520, 900]];
      b.images.forEach((src, i) => { const el = card(src, 420, 520, b.tone, cut(src)); css(el, { left: spots[i % 4][0] + 'px', top: spots[i % 4][1] + 'px' }); root.append(el); it.els.push(el) });
    }
    if (b.kind === 'full') {                         // a full-frame photo beat: slow push across it, optional label; the A-roll waits underneath
      b.images.forEach((src, i) => {
        const el = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden">
          <img src="${E.asset(src)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:${b.focus || '50% 35%'};filter:${toneCss(b.tone)}${b.soft ? ` blur(${b.soft === true ? 5 : b.soft}px)` : ''}">
          ${b.tone === 'duo' ? `<div style="position:absolute;inset:0;background:var(--accent);mix-blend-mode:multiply;opacity:.5"></div>` : ''}
          <div style="position:absolute;inset:0;background:${E.tl.camera === 'v2'
            // v2: a scrim under the caption band (y ≈ 1150–1450): busy photos (datacentre trusses) ate the subtitle — alphabet-q3-cash-burn
            ? 'linear-gradient(180deg,rgba(0,0,0,0) 45%,rgba(0,0,0,.5) 58%,rgba(0,0,0,.6) 76%,rgba(0,0,0,.45) 100%)'
            : 'linear-gradient(180deg,rgba(0,0,0,0) 50%,rgba(0,0,0,.45) 100%)'}"></div></div>`);
        root.append(el); it.els.push(el);
      });
      // camera v2: the tag sits in the upper third, clear of the caption band (it read as one block with the caption)
      // name / role may be arrays (one per image of a pair): each photo then carries its own tag. Camera v2 insets the
      // tag 30 px so it stays in the safe zone under the stage's phrase steps.
      // v2: a soft dark scrim behind the tag (a white logo or sky behind it ate the role line — ai-credit-spreads)
      const tagOf = (nm, rl) => E.el(`<div class="abs" style="left:${E.tl.camera === 'v2' ? 100 : 70}px;top:${b.y ?? (E.tl.camera === 'v2' ? 300 : 1080)}px;max-width:${E.tl.camera === 'v2' ? 760 : 817}px;${E.tl.camera === 'v2' ? 'padding:14px 22px 16px;margin:-14px -22px;border-radius:16px;background:radial-gradient(120% 140% at 30% 50%,rgba(0,0,0,.55) 0%,rgba(0,0,0,.25) 70%,rgba(0,0,0,0) 100%)' : ''}"><div style="font-weight:600;font-size:56px;letter-spacing:-.025em;color:#fff;text-shadow:0 2px 18px rgba(0,0,0,.45)">${esc(nm)}</div>
        ${rl ? `<div style="margin-top:6px;font-weight:500;font-size:30px;color:rgba(255,255,255,.85);text-shadow:0 2px 14px rgba(0,0,0,.45)">${esc(rl)}</div>` : ''}</div>`);
      if (Array.isArray(b.name)) { it.tags = b.name.map((nm, i) => { const tg = tagOf(nm, Array.isArray(b.role) ? b.role[i] : b.role); root.append(tg); return tg }) }
      else if (b.name) { const tag = tagOf(b.name, b.role); root.append(tag); it.tag = tag }
    }
    if (b.kind === 'cameo') {
      const left = (b.side || 'right') === 'left', src = b.images[0], w = 560, h = 760;
      const el = card(src, w, h, b.tone, cut(src));
      css(el, { left: (left ? 40 : 1080 - w - 40) + 'px', top: ((b.y ?? 1180) - h) + 'px' });
      const tag = E.el(`<div class="abs" style="${left ? 'left:70px' : 'right:193px'};top:${(b.y ?? 1180) + 8}px;text-align:${left ? 'left' : 'right'}">
        <div style="font-weight:600;font-size:46px;letter-spacing:-.02em;color:var(--ink);text-shadow:0 0 18px rgba(${E.T.capGlow},.9)">${esc(b.name || '')}</div>
        ${b.role ? `<div style="margin-top:4px;font-weight:500;font-size:28px;color:var(--sub);text-shadow:0 0 14px rgba(${E.T.capGlow},.9)">${esc(b.role)}</div>` : ''}</div>`);
      root.append(el, tag); it.els.push(el); it.tag = tag;
    }
    $('broll').appendChild(root);
    return it;
  }

  E.broll = t => {
    const B = E.tl.broll || []; if (!B.length) return;
    if (!items.length) { let n = 0; B.forEach(b => { const it = build(b); it.idx = n; n += b.images.length; items.push(it) }) }
    let focus = 0;
    for (const it of items) {
      const { b } = it, A = b.at, a0 = A[0], out = b.out;
      const on = t >= a0 - 0.05 && t < out + 0.45; it.root.style.display = on ? 'block' : 'none'; if (!on) continue;
      if (!it.fade) it.fade = { inE: b.inEase ? E.bez(...b.inEase) : eOut, inD: b.inDur ?? 0.28, outE: b.outEase ? E.bez(...b.outEase) : eIO, outD: b.outDur ?? 0.4 };
      const F = it.fade, lift = (b.kind === 'full' ? F.outE : eIO)(P(t, out, out + (b.kind === 'full' ? F.outD : 0.4)));
      focus = Math.max(focus, Math.min((b.kind === 'full' ? F.inE : eOut)(P(t, a0 - 0.05, a0 - 0.05 + (b.kind === 'full' ? F.inD : 0.3))), 1 - lift));
      it.els.forEach((el, i) => {
        const at = A[Math.min(i, A.length - 1)], k = P(t, at - 0.02, at + 0.16);
        if (b.kind === 'full') {
          const nx = A[i + 1] ?? out, k2 = P(t, at - 0.03, at - 0.03 + F.inD), gone = i < A.length - 1 ? P(t, nx, nx + 0.2) : lift, ein = F.inE;
          if (E.tl.camera === 'v2') {
            // camera v2 (studio/CAMERA.md): one Ken Burns direction for the whole hold — photos alternate push-in /
            // pull-out across the reel; the entry is a focus pull (blur + fade), never a scale snap that then reverses
            const n = it.idx + i, d = eIO(P(t, at - 0.03, nx + 0.45)), sc = n % 2 ? lerp(1.09, 1.0, d) : lerp(1.0, 1.08, d);
            css(el, { opacity: (k2 > 0 ? ein(k2) : 0) * (1 - gone), filter: `blur(${(1 - ein(k2)) * 16 + gone * 12}px)`,
              transform: `scale(${sc}) translateX(${(n % 2 ? -1 : 1) * 20 * d}px)` });
          } else
          css(el, { opacity: (k2 > 0 ? ein(k2) : 0) * (1 - gone), filter: `blur(${(1 - ein(k2)) * 18 + gone * 12}px)`,
            transform: `scale(${lerp(1.18, 1.0, ein(k2)) * (1 + 0.03 * eIO(P(t, at, nx + 0.2)))}) translateX(${(i % 2 ? -1 : 1) * 15 * eIO(P(t, at, nx + 0.2))}px)` });
          if (k2 > 0.3 && gone < 0.7) E.frame.brollFull = true;   // captions read white over a photo
          return;
        }
        if (b.kind === 'cameo') {
          const left = (b.side || 'right') === 'left', s = eOut(P(t, at, at + 0.38));
          // slides in once, leaves by focus-pull in place (sliding back out would reverse the motion)
          css(el, { opacity: s * (1 - lift), filter: `blur(${lift * 14}px)`, transform: `translateX(${(left ? -1 : 1) * (1 - s) * 620}px) rotate(${(left ? -1 : 1) * 2.5}deg) scale(${1 - lift * 0.04})` });
          return;
        }
        const tilt = TILT[i % TILT.length], pop = k > 0 ? E.eBack(k) : 0;
        // later photos land on top; earlier ones sink a little; the whole pile lifts away together
        const under = A.slice(i + 1).filter(x => t >= x).length;
        css(el, { opacity: (k > 0 ? 1 : 0) * (1 - lift), filter: `blur(${(1 - Math.min(1, k * 1.6)) * 10 + under * 1.2}px) brightness(${1 - under * 0.08})`,
          transform: `translateY(${lift * -60}px) scale(${lerp(1.12, 1, pop) * (1 - under * 0.03)}) rotate(${tilt + (1 - k) * tilt}deg)` });
      });
      // v2: no name tag while the caption already says the name ("Ken Griffin" tag over "Ken Griffin warns")
      const said = nm => E.tl.camera === 'v2' && (E.tl.captions || []).some(c => t >= c.in && t < c.out && c.words.map(w => w.t).join(' ').toLowerCase().includes(String(nm).toLowerCase().split(' ').pop()));
      if (it.tags) it.tags.forEach((tg, i) => {
        const at = A[Math.min(i, A.length - 1)], nx = A[i + 1] ?? out + 0.4, s = eOut(P(t, at + 0.2, at + 0.5)) * (1 - P(t, nx - 0.05, nx + 0.15));
        if (tg.firstElementChild) tg.firstElementChild.style.display = said(b.name[i]) ? 'none' : '';   // keep the role, drop the repeated name
        css(tg, { opacity: s * (1 - (E.tl.camera === 'v2' ? P(t, out - 0.2, out + 0.02) : lift)), transform: `translateY(${(1 - eOut(P(t, at + 0.2, at + 0.5))) * 16}px)` });
      });
      if (it.tag) {
        const s = eOut(P(t, a0 + 0.2, a0 + 0.5)); if (b.kind === 'full' && it.tag.firstElementChild) it.tag.firstElementChild.style.display = said(b.name) ? 'none' : '';
        css(it.tag, { opacity: s * (1 - (E.tl.camera === 'v2' ? P(t, out - 0.2, out + 0.02) : lift)), transform: `translateY(${(1 - s) * 16}px)` });
        // over a full-frame photo a cameo's name reads white with a dark shadow (T6); on the canvas, theme ink
        if (b.kind === 'cameo') {
          const onPhoto = items.some(x => x.b.kind === 'full' && t >= x.b.at[0] && t < x.b.out + 0.2);
          const [nm, rl] = it.tag.children;
          css(nm, { color: onPhoto ? '#fff' : 'var(--ink)', textShadow: onPhoto ? '0 2px 16px rgba(0,0,0,.55)' : `0 0 18px rgba(${E.T.capGlow},.9)` });
          if (rl) css(rl, { color: onPhoto ? 'rgba(255,255,255,.82)' : 'var(--sub)', textShadow: onPhoto ? '0 2px 14px rgba(0,0,0,.55)' : `0 0 14px rgba(${E.T.capGlow},.9)` });
        }
      }
    }
    // A-roll pulls out of focus under a cutaway (one subject per frame)
    E.frame.brollFocus = focus;                     // the cursor (a tap in the A-roll) hides under a cutaway
    css($('scenes'), { filter: focus > 0.01 ? `blur(${focus * 9}px) brightness(${1 - focus * 0.12})` : '' });
  };
})();
