// sun-pharma-q2 — the us-stocks-sol language (x-sol-launch-1m) recomposed for a NATIVE 9:16 film (editor 2026-11-01:
// "Yes this is the visual style I want. Now only 1 change, it needs to be done 9:16"). No grey canvas, no inner 16:9
// screen, no chip strip / playhead / ruler: every scene is full-bleed 1080×1920. Content centres on the safe column
// (x 70–887 + a little, y 250–1500); small yellow subtitles sit near the bottom inside the safe area.
// Every frame is a pure function of t. Curves are the card's measured E.bez fits (motion/spec.md).
'use strict';
(() => {
  const S = E.SUN = {};
  const { P, lerp, css, esc } = E;
  S.W = 1080; S.H = 1920; S.CX = 540; S.CY = 860;              // the film is the frame; content centre
  S.YEL = '#ECF647'; S.OR = '#F04E23'; S.INK = '#16181d'; S.GREY = '#8a8f98'; S.RED = '#d33a2c'; S.GRN = '#14864a';
  S.PEACH = 'linear-gradient(180deg,#f39a52 0%,#f8c79c 6%,#fbe7d6 14%,#fbf1e8 100%)';
  S.hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  S.q = (t, hz = 15) => Math.floor(t * hz + 1e-6) / hz;        // content updates on a 15 fps grid
  S.settle = E.bez(.2, 0, 0, 1);                               // (a) first-image settle
  S.land = E.bez(.24, .26, .18, 1);                            // (b) clutter piece lands
  S.glide1 = E.bez(.21, .99, .39, .86);                        // (b) statement glide, stage 1
  S.glide2 = E.bez(.21, .18, .20, .87);                        // (b) statement glide, stage 2
  S.burstE = E.bez(.60, 0, 1, .50);                            // (e) letter-burst zoom (ln scale)
  S.swellE = E.bez(.77, 0, .91, 1.02);                         // (d) swell-through (ln scale)
  S.diveE = E.bez(.54, 0, .44, 1);                             // (c) stepped dive (ln scale)
  S.inEase = E.bez(.32, 0, .67, 0);                            // ease-in (lift-off, collapse)
  // figures: always computed from the props (prices.json), never typed
  S.cr = v => '₹' + Math.round(v).toLocaleString('en-IN') + ' Cr';
  S.rs = v => '₹' + v.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  S.chg = f => (f.change !== undefined ? f.change : f.pct);
  S.pct = (v, d = 1) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d) + '%';
  S.pct0 = v => S.pct(Math.round(v), 0);
  S.tri = (up, s = 18, col = 'currentColor') => `<svg width="${s}" height="${s}" viewBox="0 0 10 10" style="display:inline-block;vertical-align:middle;margin-right:${s * .35}px;transform:translateY(-${s * .06}px)"><path d="${up ? 'M5 1 L9.5 9 L0.5 9 Z' : 'M5 9 L9.5 1 L0.5 1 Z'}" fill="${col}"/></svg>`;
  S.pill = (v, size = 26, extra = '') => { const up = v >= 0; return `<span style="display:inline-flex;align-items:center;padding:${size * .28}px ${size * .55}px;border-radius:${size * .4}px;background:${up ? '#e3f6ea' : '#fde4e1'};color:${up ? S.GRN : S.RED};font-weight:600;font-size:${size}px;white-space:nowrap">${S.tri(up, size * .7)}${esc(S.pct(v))}${extra}</span>` };
  S.pill0 = (v, size = 26) => { const up = v >= 0; return `<span style="display:inline-flex;align-items:center;padding:${size * .28}px ${size * .55}px;border-radius:${size * .4}px;background:${up ? '#e3f6ea' : '#fde4e1'};color:${up ? S.GRN : S.RED};font-weight:600;font-size:${size}px;white-space:nowrap">${S.tri(up, size * .7)}${esc(S.pct0(v))}</span>` };

  S.screen = (cam, bg = '#000') => {
    const el = E.el(`<div class="abs" style="left:0;top:0;width:${S.W}px;height:${S.H}px;overflow:hidden;background:${bg}"></div>`);
    cam.append(el); return el;
  };

  // ---- statement: white words appended on their spoken times, the line gliding to centre (spec b)
  S.statement = (parent, words, times, o = {}) => {
    const size = o.size || 52, y = o.y ?? S.CY, gap = size * 0.27;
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
      width: () => { if (!wid) measure(); return widthTo(spans.length - 1) },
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
    const off = { b: [0, S.H - y + 60], l: [-x - 520, 0], t: [0, -y - 420], r: [S.W - x + 80, 0], tl: [-x - 520, -y - 360], tr: [S.W - x + 80, -y - 360], bl: [-x - 520, S.H - y + 60], br: [S.W - x + 80, S.H - y + 60] }[from];
    return (t, t0) => {
      if (t < t0) { el.style.display = 'none'; return } el.style.display = 'block';
      const k = S.land(P(t, t0, t0 + 0.4));
      el.style.transform = `translate(${(1 - k) * off[0]}px,${(1 - k) * off[1]}px) rotate(${rot}deg)`;
    };
  };

  // ---- the house app icon (₹), blue → orange at the end (the reference's mail → Sol icon)
  S.iconBg = tone => tone === 'orange' ? 'linear-gradient(160deg,#ff9a5c 0%,#F04E23 55%,#cf3610 100%)' : 'linear-gradient(160deg,#7cc8ff 0%,#2f8cf0 52%,#1a5fd6 100%)';
  S.icon = (size, tone = 'blue') => E.el(`<div data-asset="rupee-icon" class="abs" style="width:${size}px;height:${size}px;border-radius:${size * .23}px;background:${S.iconBg(tone)};box-shadow:inset 0 ${Math.max(1, size * .015)}px 0 rgba(255,255,255,.45),0 ${size * .05}px ${size * .14}px rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:600;font-size:${size * .6}px;line-height:1"><span style="transform:translateY(${size * .01}px)">₹</span></div>`);
  S.tile = (logo, size) => E.el(`<div data-asset="tile-${logo}" class="abs" style="width:${size}px;height:${size}px;border-radius:${size * .23}px;background:#fff;box-shadow:inset 0 0 0 1px rgba(0,0,0,.06),0 ${size * .05}px ${size * .12}px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;overflow:hidden">
      <img src="${E.asset('assets/' + logo + '.png')}" style="width:${size * .78}px;height:${size * .7}px;object-fit:contain"></div>`);
  S.logo = (logo, w, h, pos = '0 50%') => `<img src="${E.asset('assets/' + logo + '.png')}" style="width:${w}px;height:${h}px;object-fit:contain;object-position:${pos}">`;

  // ---- the ₹ block (a one-time bill): dark slab, value + tag; ghost = dashed outline (costs still to come)
  S.block = (w, h, o = {}) => E.el(`<div data-asset="rupee-block" class="abs" style="width:${w}px;height:${h}px;border-radius:${h * .12}px;${o.ghost ? `background:rgba(255,255,255,.10);border:3px dashed rgba(255,255,255,.85)` : `background:linear-gradient(180deg,#30333b 0%,#1b1d23 60%,#121318 100%);box-shadow:inset 0 2px 0 rgba(255,255,255,.14),0 ${h * .08}px ${h * .2}px rgba(0,0,0,.25)`};color:#fff;display:flex;align-items:center;padding:0 ${h * .26}px;gap:${h * .2}px;box-sizing:border-box">
      <div style="flex:none;width:${h * .56}px;height:${h * .56}px;border-radius:50%;background:${o.ghost ? 'transparent' : S.OR};${o.ghost ? 'border:3px dashed rgba(255,255,255,.85);' : ''}display:flex;align-items:center;justify-content:center;font-weight:600;font-size:${h * .34}px">₹</div>
      <div class="bv" style="font-weight:600;font-size:${h * (o.vs || .4)}px;letter-spacing:-.02em;white-space:nowrap">${esc(o.label || '')}</div></div>`);

  // ---- blister strip (the pharma prop)
  S.strip = (w = 320, h = 140) => {
    const dots = []; for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++) dots.push(`<div style="position:absolute;left:${22 + c * (w - 44) / 5 + 4}px;top:${18 + r * (h - 36) / 2 + 4}px;width:${(w - 44) / 5 - 8}px;height:${(h - 36) / 2 - 8}px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ffffff 0%,#f1f2f4 40%,#c9ccd2 100%);box-shadow:0 2px 4px rgba(0,0,0,.25)"></div>`);
    return E.el(`<div data-asset="pill-strip" class="abs" style="width:${w}px;height:${h}px;border-radius:14px;background:linear-gradient(135deg,#eef0f3 0%,#c5cad2 45%,#f4f5f7 60%,#aeb4bd 100%)">${dots.join('')}</div>`);
  };

  // iridescent ring glow (the reference's AI aura) around the hero card
  S.ring = (parent, cx = S.CX, cy = S.CY, w = 1060, h = 1000) => {
    const el = E.el(`<div class="abs" style="left:${cx - w / 2}px;top:${cy - h / 2}px;width:${w}px;height:${h}px;border-radius:50%;filter:blur(20px);-webkit-mask-image:radial-gradient(closest-side,transparent 64%,#000 78%,#000 88%,transparent 100%);mask-image:radial-gradient(closest-side,transparent 64%,#000 78%,#000 88%,transparent 100%)"></div>`);
    parent.append(el);
    return (t, k = 1) => css(el, { opacity: k, background: `conic-gradient(from ${(t * 40) % 360}deg,#f8a8ff,#a8eeff,#cfe9ff,#ffd0f6,#b3b0ff,#9ff0ff,#f8a8ff)`, transform: `scale(${1 + 0.02 * Math.sin(t * 2.2)})` });
  };

  // ---- a tall phone-proportion app window (the reference's product UI, stood upright): peach header with the ₹
  // icon and the app name, content area, a tab bar at the bottom
  S.WX = 170; S.WY = 240; S.WW = 740; S.WH = 1110;
  S.phone = (parent, title, active, tabs = ['Home', 'Holdings', 'Results', 'Orders']) => {
    const win = E.el(`<div data-asset="app-window" class="abs" style="left:${S.WX}px;top:${S.WY}px;width:${S.WW}px;height:${S.WH}px;background:#fffdfb;border-radius:46px;box-shadow:0 0 0 1px rgba(0,0,0,.05),0 30px 70px rgba(120,60,20,.20);overflow:hidden"></div>`);
    win.append(E.el(`<div class="abs" style="left:0;top:0;width:${S.WW}px;height:130px;background:#fcf3ec"></div>`));
    const ic = S.icon(62); css(ic, { left: '40px', top: '36px' }); win.append(ic);
    win.append(E.el(`<div class="abs" style="left:122px;top:46px;font-weight:600;font-size:32px;letter-spacing:-.01em;color:${S.INK}">${esc(title)}</div>`));
    win.append(E.el(`<div class="abs" style="right:40px;top:50px;width:44px;height:44px;border-radius:50%;background:#efe2d6"></div>`));
    const bar = E.el(`<div class="abs" style="left:0;top:${S.WH - 120}px;width:${S.WW}px;height:120px;background:#fcf3ec;display:flex;align-items:center;justify-content:space-around;padding:0 20px;box-sizing:border-box"></div>`);
    tabs.forEach(n => bar.append(E.el(`<div style="padding:12px 22px;border-radius:14px;font-weight:500;font-size:26px;color:${n === active ? S.INK : '#9a8f86'};background:${n === active ? '#fff' : 'transparent'};${n === active ? 'box-shadow:0 1px 3px rgba(0,0,0,.08)' : ''}">${n}</div>`)));
    win.append(bar);
    const body = E.el(`<div class="abs" style="left:44px;top:160px;width:${S.WW - 88}px;height:${S.WH - 300}px"></div>`); win.append(body);
    parent.append(win);
    return { win, body };
  };
  S.cursor = () => E.el(`<svg class="abs" width="44" height="58" viewBox="0 0 17 22" style="left:0;top:0;overflow:visible"><path d="M1 1 L1 17 L5 13 L8 20 L11 19 L8 12 L14 12 Z" fill="#111" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg>`);

  // ---- the frame: nothing but the film. The subtitle layer is moved to cover the whole frame.
  E.background('sunFrame', {
    build(el) {
      css(el, { background: '#000' });
      css(E.$('play'), { left: '0px', top: '0px', width: S.W + 'px', height: S.H + 'px', overflow: 'visible' });
    },
    render() {},
  });

  // ---- subtitle: small yellow line(s) near the bottom of the frame, whole cue from its first frame (spec b);
  // shots set E.frame.sub = 'off' (a statement owns the words) or 'dark' (white product UI behind)
  E.capStyle('sunsub', {
    build(c, i, el) {
      css(el, { width: S.W + 'px', height: S.H + 'px' });
      const line = E.el(`<div class="abs" style="left:130px;width:760px;bottom:440px;text-align:center;font-weight:500;font-size:40px;line-height:1.28;letter-spacing:-.01em"></div>`);
      line.textContent = c.words.map(w => w.t).join(' ');
      el.append(line);
      return t => {
        const m = E.frame.sub, on = t >= c.in - 1e-4 && t < c.out && m !== 'off';
        css(el, { transform: 'none', filter: 'none', opacity: on ? 1 : 0 });
        css(line, { color: m === 'dark' ? S.INK : S.YEL, textShadow: m === 'dark' ? 'none' : '0 1px 5px rgba(0,0,0,.6)' });
      };
    },
  });
})();
