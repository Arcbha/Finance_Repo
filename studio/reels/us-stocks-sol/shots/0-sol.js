// us-stocks-sol — reel kit in the visual language of references/inbox/x-sol-launch-1m.mp4 (editor 2026-11-01:
// "use this video as the sole inspiration"). The frame: light-grey canvas, a rounded 16:9 screen with the film inside,
// a strip of story-section chips (active one orange) with a playhead, a tick ruler. Small yellow subtitles inside the
// screen. Every frame is a pure function of t. Curves are the card's measured E.bez fits (motion/spec.md).
'use strict';
(() => {
  const S = E.SOL = {};
  const { P, lerp, css, esc } = E;
  S.X = 40; S.Y = 430; S.W = 1000; S.H = 563;                 // the screen in the 1080×1920 world
  S.YEL = '#ECF647'; S.OR = '#F04E23'; S.INK = '#16181d'; S.GREY = '#8a8f98';
  S.hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  S.q = (t, hz = 15) => Math.floor(t * hz + 1e-6) / hz;        // the reference updates content on a 15 fps grid
  S.settle = E.bez(.2, 0, 0, 1);                               // (a) first-image settle
  S.land = E.bez(.24, .26, .18, 1);                            // (b) clutter piece lands
  S.glide1 = E.bez(.21, .99, .39, .86);                        // (b) statement glide, stage 1
  S.glide2 = E.bez(.21, .18, .20, .87);                        // (b) statement glide, stage 2
  S.burstE = E.bez(.60, 0, 1, .50);                            // (e) letter-burst zoom (ln scale)
  S.swellE = E.bez(.77, 0, .91, 1.02);                         // (d) icon swell-through (ln scale)
  S.diveE = E.bez(.54, 0, .44, 1);                             // (c) stepped dive (ln scale)
  S.inr = v => '₹' + Math.round(v).toLocaleString('en-IN');
  S.usd = v => '$' + Math.round(v).toLocaleString('en-US');
  S.pct = f => (f.value > 0 ? '+' : f.value < 0 ? '−' : '') + Math.abs(f.value).toFixed(1) + '%';

  S.screen = (cam, bg = '#000') => {
    const el = E.el(`<div class="abs" style="left:${S.X}px;top:${S.Y}px;width:${S.W}px;height:${S.H}px;overflow:hidden;border-radius:24px;background:${bg}"></div>`);
    cam.append(el); return el;
  };

  // ---- statement: white words appended on their spoken times, the line gliding to centre (spec b)
  S.statement = (parent, words, times, o = {}) => {
    const size = o.size || 40, y = o.y ?? S.H / 2, gap = size * 0.27;
    const line = E.el(`<div class="abs" style="left:0;top:${y - size * 0.62}px;white-space:nowrap;font-weight:500;font-size:${size}px;letter-spacing:-.02em;color:${o.color || '#fff'};line-height:1.24"></div>`);
    words.forEach((w, i) => line.append(E.el(`<span style="display:inline-block;opacity:0;margin-right:${i < words.length - 1 ? gap : 0}px;will-change:transform">${esc(w)}</span>`)));
    parent.append(line);
    const spans = [...line.children];
    let wid = null, groups = null;
    const measure = () => {
      wid = spans.map(s => s.offsetWidth);
      groups = []; times.forEach((tt, i) => { if (!groups.length || tt - times[i - 1] > 0.5) groups.push({ t: tt, last: i }); else groups[groups.length - 1].last = i });
    };
    const widthTo = k => { let w = 0; for (let i = 0; i <= k; i++) w += wid[i] + (i < k ? gap : 0); return w };
    const leftAt = t => {
      let from = S.W / 2 + 0.035 * S.W - wid[0] * 0.15, to = from, t0 = times[0], d = 1, ease = S.glide1;
      groups.forEach((g, gi) => {
        if (g.t > t) return;
        const cur = lerp(from, to, ease(P(g.t, t0, t0 + d)));
        from = gi === 0 ? from : cur; to = (S.W - widthTo(g.last)) / 2; t0 = g.t; d = gi === 0 ? 1.54 : 0.67; ease = gi === 0 ? S.glide1 : S.glide2;
      });
      return lerp(from, to, ease(P(t, t0, t0 + d)));
    };
    const st = {
      line, spans,
      render(t) {
        if (!wid) measure();
        spans.forEach((s, i) => { s.style.opacity = t >= times[i] - 1e-4 ? 1 : 0 });
        st.left = leftAt(t);
        line.style.transformOrigin = `${widthTo(spans.length - 1) / 2}px 50%`;
        line.style.transform = `translateX(${st.left}px)`;
      },
      // (e) zoom-blur letter burst: slow start, ×2.75 by +0.53 s, words split, then a ×7 fragment frame
      burst(t, t0) {
        if (t < t0) return;
        const k = P(S.q(t), t0, t0 + 0.53), s = t > t0 + 0.55 ? 7 : Math.exp(Math.log(2.75) * S.burstE(k)), sp = P(S.q(t), t0 + 0.3, t0 + 0.55);
        line.style.transform = `translateX(${st.left}px) scale(${s})`;
        line.style.filter = t > t0 + 0.43 ? `blur(${t > t0 + 0.55 ? 7 : 2.5}px)` : 'none';
        line.style.opacity = t > t0 + 0.55 ? 0.45 : 1;
        spans.forEach((x, i) => { const dy = [0, -14, 18, -8, 12][i % 5] * sp * 2, r = [7.5, 0, -3, 4, -7][i % 5] * sp; x.style.transform = `translateY(${dy}px) rotate(${r}deg)` });
      },
    };
    return st;
  };

  // ---- clutter piece (spec b): lands from an edge in 0.40 s, tilted at rest, opaque, no shadow
  S.piece = (parent, el, x, y, rot, from) => {
    css(el, { left: x + 'px', top: y + 'px' }); parent.append(el);
    const off = { b: [0, S.H - y + 40], l: [-x - 420, 0], t: [0, -y - 360], r: [S.W - x + 60, 0], tl: [-x - 420, -y - 300], tr: [S.W - x + 60, -y - 300] }[from];
    return (t, t0) => {
      if (t < t0) { el.style.display = 'none'; return } el.style.display = 'block';
      const k = S.land(P(t, t0, t0 + 0.4));
      el.style.transform = `translate(${(1 - k) * off[0]}px,${(1 - k) * off[1]}px) rotate(${rot}deg)`;
    };
  };

  // ---- the repeatable asset: the ₹ app icon (blue like the reference's mail icon; turns orange at the end)
  S.iconBg = tone => tone === 'orange' ? 'linear-gradient(160deg,#ff9a5c 0%,#F04E23 55%,#cf3610 100%)' : 'linear-gradient(160deg,#7cc8ff 0%,#2f8cf0 52%,#1a5fd6 100%)';
  S.icon = (size, tone = 'blue') => E.el(`<div data-asset="rupee-icon" class="abs" style="width:${size}px;height:${size}px;border-radius:${size * .23}px;background:${S.iconBg(tone)};box-shadow:inset 0 ${Math.max(1, size * .015)}px 0 rgba(255,255,255,.45),0 ${size * .05}px ${size * .14}px rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:600;font-size:${size * .6}px;line-height:1"><span style="transform:translateY(${size * .01}px)">₹</span></div>`);
  S.coin = d => E.el(`<div data-asset="rupee-coin" class="abs" style="width:${d}px;height:${d}px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff3c4 0%,#f3c94f 34%,#c38c22 74%,#8a5a12 100%);box-shadow:inset 0 0 0 ${d * .06}px rgba(120,75,10,.35);color:#7a4c0c;font-weight:700;font-size:${d * .5}px;display:flex;align-items:center;justify-content:center;line-height:1">₹</div>`);
  S.stack = (w) => E.el(`<div data-asset="coin-stack" class="abs" style="width:${w}px;height:0;bottom:0;background:repeating-linear-gradient(180deg,#f6d77a 0,#e7b94a 6px,#b8841e 11px,#8a5a12 12px);border-radius:${w / 2}px ${w / 2}px 4px 4px / 10px 10px 4px 4px"></div>`);
  S.bill = () => E.el(`<div data-asset="dollar-bill" class="abs" style="width:250px;height:112px;background:linear-gradient(135deg,#dfead6,#bcd3b0);border:3px solid #6f8f63;border-radius:6px">
      <div style="position:absolute;inset:9px;border:2px solid rgba(70,100,60,.6);border-radius:4px"></div>
      <div style="position:absolute;left:92px;top:14px;width:66px;height:80px;border-radius:50%;background:#a9c39c;border:2px solid #6f8f63;color:#2f4a28;font-weight:700;font-size:46px;display:flex;align-items:center;justify-content:center">$</div></div>`);
  S.nifty = (closes, fig) => {
    const w = 300, h = 120, lo = Math.min(...closes), hi = Math.max(...closes);
    const pts = closes.map((c, i) => `${12 + i * (w - 24) / (closes.length - 1)},${10 + (hi - c) / (hi - lo) * (h - 20)}`).join(' ');
    return E.el(`<div data-asset="nifty-card" class="abs" style="width:330px;height:200px;background:#fff;border-radius:10px;padding:16px 15px">
      <div style="display:flex;justify-content:space-between;font-weight:600;font-size:20px;color:${S.INK}"><span>NIFTY 50</span><span style="color:#e5372b">${esc(S.pct(fig))}</span></div>
      <svg width="${w}" height="${h}" style="margin-top:14px;display:block"><polyline points="${pts}" fill="none" stroke="#e5372b" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/></svg></div>`);
  };
  S.tile = (logo, size) => E.el(`<div data-asset="tile-${logo}" class="abs" style="width:${size}px;height:${size}px;border-radius:${size * .23}px;background:#fff;box-shadow:inset 0 0 0 1px rgba(0,0,0,.06),0 ${size * .05}px ${size * .12}px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;overflow:hidden">
      <img src="${E.asset('assets/' + logo + '.png')}" style="width:${size * .78}px;height:${size * .6}px;object-fit:contain"></div>`);
  // iridescent ring glow (the reference's AI aura): conic colours through a blurred ring mask, turning slowly
  S.ring = (parent, w = 960, h = 600) => {
    const el = E.el(`<div class="abs" style="left:${(S.W - w) / 2}px;top:${(S.H - h) / 2}px;width:${w}px;height:${h}px;border-radius:50%;filter:blur(16px);-webkit-mask-image:radial-gradient(closest-side,transparent 64%,#000 78%,#000 88%,transparent 100%);mask-image:radial-gradient(closest-side,transparent 64%,#000 78%,#000 88%,transparent 100%)"></div>`);
    parent.append(el);
    return (t, k = 1) => css(el, { opacity: k, background: `conic-gradient(from ${(t * 40) % 360}deg,#f8a8ff,#a8eeff,#cfe9ff,#ffd0f6,#b3b0ff,#9ff0ff,#f8a8ff)`, transform: `scale(${1 + 0.02 * Math.sin(t * 2.2)})` });
  };
  // a white app window (the reference's product UI): traffic lights, a peach sidebar with the ₹ icon
  S.window = (parent, active = 'Orders') => {
    const win = E.el(`<div class="abs" style="left:70px;top:30px;width:900px;height:580px;background:#fffdfb;border-radius:18px;box-shadow:0 0 0 1px rgba(0,0,0,.05),0 20px 50px rgba(120,60,20,.18);overflow:hidden"></div>`);
    win.append(E.el(`<div class="abs" style="left:0;top:0;width:210px;height:580px;background:#fcf3ec"></div>`));
    ['#ff5f57', '#febc2e', '#28c840'].forEach((c, i) => win.append(E.el(`<div class="abs" style="left:${22 + i * 24}px;top:20px;width:14px;height:14px;border-radius:50%;background:${c}"></div>`)));
    const ic = S.icon(36); css(ic, { left: '22px', top: '58px' }); win.append(ic);
    win.append(E.el(`<div class="abs" style="left:68px;top:63px;font-weight:600;font-size:20px;color:${S.INK}">US stocks</div>`));
    ['Home', 'Orders', 'Holdings', 'Statements'].forEach((n, i) => win.append(E.el(`<div class="abs" style="left:14px;top:${124 + i * 44}px;width:180px;height:36px;border-radius:8px;padding:6px 12px;font-weight:500;font-size:18px;color:${n === active ? S.INK : '#9a8f86'};background:${n === active ? '#fff' : 'transparent'};${n === active ? 'box-shadow:0 1px 3px rgba(0,0,0,.08)' : ''}">${n}</div>`)));
    parent.append(win);
    return win;
  };
  // macOS pointer, drawn
  S.cursor = () => E.el(`<svg class="abs" width="34" height="44" viewBox="0 0 17 22" style="left:0;top:0;overflow:visible"><path d="M1 1 L1 17 L5 13 L8 20 L11 19 L8 12 L14 12 Z" fill="#111" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg>`);

  // ---- the frame: grey canvas, screen border, section chips + playhead, tick ruler (persistent, whole reel)
  const LABELS = ['Hook + Setup', 'Demo', 'Pivot', 'Problem', 'Reveal', 'Outro'];
  const CW = [158, 186, 188, 182, 136, 110], CY = 1066, CH = 84;
  let chips = [], head = null;
  E.background('solFrame', {
    build(el) {
      css(el, { background: '#d9d9d9' });
      const stage = E.$('stage');
      stage.append(E.el(`<div style="position:absolute;left:${S.X}px;top:${S.Y}px;width:${S.W}px;height:${S.H}px;border:3px solid #2a2a2c;border-radius:24px;z-index:45;pointer-events:none;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)"></div>`));
      let x = S.X;
      chips = CW.map((w, i) => {
        const c = E.el(`<div style="position:absolute;left:${x}px;top:${CY}px;width:${w}px;height:${CH}px;border-radius:12px;background:#2a2a2c;color:#fff;font:500 21px Inter,sans-serif;letter-spacing:-.005em;display:flex;align-items:center;justify-content:center;z-index:44">${LABELS[i]}</div>`);
        c.dataset.x = x; c.dataset.w = w; x += w + 8; stage.append(c); return c;
      });
      head = E.el(`<div style="position:absolute;left:0;top:${CY - 18}px;width:22px;height:${CH + 18}px;z-index:46">
        <svg width="22" height="16" style="position:absolute;left:0;top:0"><path d="M1 1H21L11 15Z" fill="#1d1d1f"/></svg>
        <div style="position:absolute;left:9px;top:10px;width:4px;height:${CH + 8}px;background:#1d1d1f;border-radius:2px"></div></div>`);
      stage.append(head);
      for (let i = 0; i < 16; i++) stage.append(E.el(`<div style="position:absolute;left:${S.X + 8 + i * (S.W - 20) / 15}px;top:1222px;width:5px;height:34px;border-radius:3px;background:#222;z-index:44"></div>`));
      css(E.$('play'), { left: S.X + 'px', top: S.Y + 'px', width: S.W + 'px', height: S.H + 'px', overflow: 'hidden', borderRadius: '24px' });
    },
    render(el, t) {
      const st = [0, 1, 2, 3, 4, 5].map(k => { const s = E.tl.shots.find(x => x.props && x.props.chip === k); return s ? s.at.in : null });
      const bounds = st.map((s, k) => [k === 0 ? 0 : s, k < 5 ? st[k + 1] : E.tl.duration]);
      const k = Math.max(0, bounds.findIndex(([a, b]) => t >= a && t < b) === -1 ? 5 : bounds.findIndex(([a, b]) => t >= a && t < b));
      chips.forEach((c, i) => { c.style.background = i === k ? S.OR : '#2a2a2c' });
      const c = chips[k], [a, b] = bounds[k], u = P(t, a, b);
      head.style.left = (+c.dataset.x + 6 + u * (+c.dataset.w - 12) - 11) + 'px';
    },
  });

  // ---- subtitle: small yellow line at 90 % of the screen height, whole line from its first frame (spec b);
  // shots set E.frame.sub = 'off' (a statement owns the words) or 'dark' (white product UI)
  E.capStyle('solsub', {
    build(c, i, el) {
      css(el, { width: S.W + 'px', height: S.H + 'px' });
      const line = E.el(`<div class="abs" style="left:30px;right:30px;top:${S.H * 0.904 - 21}px;text-align:center;font-weight:500;font-size:32px;line-height:1.3;letter-spacing:-.01em;white-space:nowrap"></div>`);
      line.textContent = c.words.map(w => w.t).join(' ');
      el.append(line);
      return t => {
        const m = E.frame.sub, on = t >= c.in - 1e-4 && t < c.out && m !== 'off';
        css(el, { transform: 'none', filter: 'none', opacity: on ? 1 : 0 });
        css(line, { color: m === 'dark' ? S.INK : S.YEL, textShadow: m === 'dark' ? 'none' : '0 1px 4px rgba(0,0,0,.55)' });
      };
    },
  });
})();
