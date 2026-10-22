// Subtitle play, ghost words and the stage camera (rig). Reel-level layers, not shots: they read timeline.captions,
// timeline.ghosts and timeline.moves (compile.py resolves every time to a spoken word).
//   captionStyle "play": each cue is built once; words land on their spoken time. A cue with an *emphasis* splits into
//   a small lead-in line, the emphasised words large in italic serif, and the rest small below. Cues alternate their
//   indent so consecutive lines don't stack in one column. Colours follow the background (E.capCols).
//   ghosts: one huge word behind every scene for the length of its cue, drifting slowly — optional accent band.
//   moves: punch (snap in, hold, ease back) · whip (exponential zoom across a shot change) · pull (snap in, slow
//   release) · push (slow push in, then release). Captions sit outside the rig, so they never zoom.
'use strict';
(() => {
  const { P, eOut, eIO, eExpIn, lerp, css, esc } = E;
  const built = new Map();
  const W = 817, KEYMAX = 136;                      // key word stays under the 140px "display" line (one display size per frame)
  const glow = mode => mode === 'light' ? `0 0 22px rgba(${E.T.capGlow},.95),0 0 4px rgba(${E.T.capGlow},.9)` : '0 2px 16px rgba(0,16,70,.35)';

  // cue styles (timeline.captions[i].style; compile assigns them from captions.rotation / captions.cues):
  //   serif   — small lead-in, the emphasised word huge in italic serif, tail on its baseline (the reference's signature)
  //   karaoke — one line; an accent box fills behind each word as it is spoken
  //   wipe    — a dark bar wipes in, a white slash sweeps across and reveals the words on their time
  //   run     — small words accumulate (the newest bright), the whole line pushes off-frame at the next cue
  //   chips   — every word on its own chip, scattered across the band, popping in on its word
  const STYLES = ['serif', 'karaoke', 'wipe', 'run', 'chips'];
  const keyOf = toks => {                               // contiguous emphasised words form one group; figures stay small
    const grp = [];
    toks.forEach((w, j) => { if (!w.k) return; if (grp.length && grp[grp.length - 1].at(-1) === j - 1) grp[grp.length - 1].push(j); else grp.push([j]) });
    return grp.find(g => E.tl.figureKeys || !g.some(j => /\d/.test(toks[j].t))) || [];
  };
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };   // deterministic jitter

  function build(c, i) {
    if (E.capStyles[c.style]) {                         // a reel's own caption style: def.build(c, i, el) → render(t, {mode, col, glow})
      const el = E.el(`<div class="abs" style="left:0;top:0;width:${W}px;height:264px"></div>`); $('play').appendChild(el);
      return { el, spans: [], style: c.style, custom: E.capStyles[c.style].build(c, i, el) };
    }
    const el = E.el(`<div class="abs" style="left:0;top:0;width:${W}px;height:264px"></div>`);
    const toks = c.words, style = STYLES.includes(c.style) ? c.style : 'serif', right = i % 2 === 1;
    const span = (w, cls, size, wt, extra = '') => `<span class="w ${cls}" style="font-size:${size}px;font-weight:${wt};${extra}">${esc(w.t)}${w.sp ? ' ' : ''}</span>`;
    const side = `${right ? 'right:0' : 'left:0'};text-align:${right ? 'right' : 'left'}`;
    let html, ki = [];
    if (style === 'karaoke') {
      html = `<div style="position:absolute;${side};bottom:30px;max-width:${W}px;line-height:1.3;letter-spacing:-.02em">${toks.map(w => span(w, 'kb', 52, 600, 'padding:2px 10px;margin:0 -4px;border-radius:10px;white-space:pre')).join('')}</div>`;
    } else if (style === 'wipe') {
      // one line: the bar must never jump to a second line mid-cue (reads as a cut) — shrink the type to fit, 40px floor
      const ws = Math.max(40, Math.min(54, Math.floor((W - 36) / Math.max(1, toks.map(w => w.t).join(' ').length * 0.52))));
      html = `<div style="position:absolute;${side};bottom:30px;max-width:${W}px"><div class="bar" style="position:absolute;inset:-10px -18px;background:var(--ink);border-radius:6px;transform-origin:${right ? '100%' : '0'} 50%"></div>
        <div style="position:relative;line-height:1.15;letter-spacing:-.02em;color:var(--surf0)">${toks.map(w => span(w, '', ws, 650, 'white-space:pre')).join('')}</div>
        <div class="slash" style="position:absolute;top:-6px;bottom:-6px;width:22px;background:#fff;transform:skewX(-22deg);border-radius:3px;opacity:0"></div></div>`;
    } else if (style === 'run') {
      html = `<div style="position:absolute;${side};bottom:40px;max-width:${W}px;line-height:1.15;letter-spacing:-.01em">${toks.map(w => span(w, '', 44, 500, 'white-space:pre')).join('')}</div>`;
    } else if (style === 'chips') {
      // flow the chips left to right (wrapping), each nudged off the baseline — scattered, never overlapping
      let cx = 10, row = 0;
      const pos = toks.map((w, j) => { const cw = w.t.length * 36 * 0.56 + 40; if (cx + cw > W) { cx = 10 + hash(j) * 60; row++ } const p = [cx, 40 + row * 100 + hash(j + i * 7) * 26]; cx += cw + 18 + hash(j * 3) * 40; return p });
      html = toks.map((w, j) => { const [x, y] = pos[j];
        return `<span class="w chip" style="position:absolute;left:${x}px;top:${y}px;font-size:36px;font-weight:600;padding:6px 14px;border-radius:8px;background:var(--accent);color:var(--onAccent);white-space:nowrap;box-shadow:0 8px 18px rgba(var(--shadowRGB),.18)">${esc(w.t)}</span>` }).join('');
    } else {
      ki = keyOf(toks);
      if (!ki.length) {
        html = `<div style="position:absolute;${side};bottom:24px;max-width:${W}px;line-height:1.08;letter-spacing:-.025em">${toks.map(w => span(w, '', 58, 600)).join('')}</div>`;
      } else {
        const a = ki[0], b = ki[ki.length - 1], key = toks.slice(a, b + 1).map(w => w.t + (w.sp ? ' ' : '')).join('').trim();
        const ks = Math.min(KEYMAX, Math.floor(W / Math.max(1, key.length * 0.4)));
        const tail = toks.slice(b + 1), tailW = tail.map(w => w.t).join(' ').length * 40 * 0.5 + 16;
        const inline = key.length * ks * 0.42 + tailW <= W;   // tail on the key's baseline when it fits: a two-line cue stays under the content
        html = `<div style="position:absolute;${side};bottom:18px;letter-spacing:-.02em">
          <div style="line-height:1.1;margin-bottom:-6px">${toks.slice(0, a).map(w => span(w, '', 40, 500)).join('')}</div>
          <div class="key" style="line-height:.98;white-space:nowrap">${toks.slice(a, b + 1).map(w => span(w, 'serif', ks, 400)).join('')}${inline && tail.length ? `<span style="display:inline-block;width:14px"></span>${tail.map(w => span(w, '', 40, 500)).join('')}` : ''}</div>
          ${inline ? '' : `<div style="line-height:1.1;margin-top:10px;${right ? 'margin-right' : 'margin-left'}:${Math.round(ks * 1.2)}px">${tail.map(w => span(w, '', 40, 500)).join('')}</div>`}</div>`;
      }
    }
    el.innerHTML = html;
    const spans = [...el.querySelectorAll('.w')];
    $('play').appendChild(el);
    return { el, spans, style, bar: el.querySelector('.bar'), slash: el.querySelector('.slash') };
  }

  E.play = t => {
    const caps = E.tl.captions, mode = E.captionMode(t), col = E.capCols(mode);
    caps.forEach((c, i) => {
      const live = t >= c.in - 0.05 && t < c.out + 0.25;
      let b = built.get(i);
      if (!live) { if (b) b.el.style.display = 'none'; return }
      if (!b) built.set(i, b = build(c, i));
      // the outgoing cue has cleared by the time the next one lands (T6: never two cues on screen)
      const nx = caps[i + 1], o1 = nx ? Math.max(c.out - 0.02 + 0.08, Math.min(c.out + 0.2, nx.in - 0.05)) : c.out + 0.2;
      const out = E.P(t, Math.min(c.out - 0.02, o1 - 0.08), o1), dir = i % 2 ? 1 : -1;
      const push = b.style === 'run' ? 420 : 26;           // a running line is shoved off-frame by the next one
      css(b.el, { display: 'block', opacity: 1 - out, filter: `blur(${out * 14}px)`, transform: `translateX(${dir * push * eIO(out)}px)` });
      if (b.custom) { b.custom(t, { mode, col, glow: glow(mode), out }); return }
      // the plate wipes in with the first word (never an empty plate) and after the previous cue has cleared; width follows the reveal (set below)
      const w0 = Math.max(c.words[0].at, caps[i - 1] ? caps[i - 1].out + 0.15 : 0) - 0.05;
      if (b.bar) css(b.bar, { transform: `scaleX(${eOut(P(t, w0, w0 + 0.22))})` });
      let reach = null, maxX = 0;
      b.spans.forEach((s, j) => {
        const w = c.words[j], big = s.classList.contains('serif'), on = t >= w.at, k = eOut(P(t, w.at - 0.04, w.at + (big ? 0.3 : 0.2)));
        const cur = on && t < (c.words[j + 1] ? c.words[j + 1].at : c.out), tint = w.k === '_' ? col[2] : w.k === '^' ? col[3] : w.k ? col[1] : col[0];
        if (b.style === 'karaoke') {
          const f = eOut(P(t, w.at - 0.03, w.at + 0.1));
          css(s, { opacity: 1, color: f > .5 ? E.T.onAccent : col[0], background: `rgba(${E.T.accentRGB},${f})`, textShadow: f > .5 ? 'none' : glow(mode) });
          return;
        }
        if (b.style === 'wipe') { css(s, { opacity: on ? 1 : 0 }); if (on) { reach = s; maxX = Math.max(maxX, s.offsetLeft + s.offsetWidth) } return }
        if (b.style === 'chips') { const p = P(t, w.at - 0.02, w.at + 0.22); css(s, { opacity: p > 0 ? 1 : 0, transform: `scale(${p > 0 ? E.eBack(p) * .25 + .75 : .75}) rotate(${(hash(j) - .5) * 8}deg)` }); return }
        css(s, { opacity: k * (big || cur || t < w.at ? 1 : b.style === 'run' ? .55 : .78), filter: `blur(${(1 - k) * (big ? 16 : 10)}px)`, transform: `scale(${lerp(big ? 1.14 : 1.06, 1, k)})`,
          color: tint, textShadow: glow(mode), transformOrigin: '0 80%' });
        if (big && E.T.capMarker && mode === 'light') s.style.background = `linear-gradient(transparent 58%,${E.T.accent} 58%,${E.T.accent} 90%,transparent 90%) no-repeat 0 0/${100 * eOut(P(t, w.at + 0.05, w.at + 0.4))}% 100%`;
      });
      if (b.slash) {                                       // the slash sits at the reveal edge while words are still landing
        const last = c.words[c.words.length - 1].at, x = reach ? reach.offsetLeft + reach.offsetWidth : 0;
        css(b.slash, { left: x + 'px', opacity: t < last + 0.25 ? 1 : 1 - P(t, last + 0.25, last + 0.4) });
        // the bar follows the widest revealed line and the lowest one — it grows, never shrinks
        if (b.bar && reach) { const host = b.bar.parentElement; b.bar.style.right = Math.max(-18, host.offsetWidth - maxX - 18) + 'px'; b.bar.style.bottom = Math.max(-10, host.offsetHeight - reach.offsetTop - reach.offsetHeight - 10) + 'px' }
      }
    });
  };

  // ---- ghost words: behind the scenes, inside the canvas
  const ghosts = [];
  E.ghost = t => {
    const G = E.tl.ghosts || [];
    if (!ghosts.length && G.length) G.forEach(g => {
      const el = E.el(`<div class="abs" style="left:0;top:${g.y ?? (g.band ? 1190 : 700)}px;width:1080px;height:360px;display:none">
        ${g.band ? `<div class="abs" style="left:0;top:0;width:1080px;height:360px;background:linear-gradient(90deg,rgba(${E.T.accentRGB},.95),rgba(${E.T.accentRGB},.78))"></div>` : ''}
        <div class="abs" style="left:0;top:-18px;white-space:nowrap;font-weight:800;font-size:380px;letter-spacing:-.06em;line-height:1;color:${g.band ? `rgba(${E.T.onFieldRGB},.30)` : `rgba(${E.T.accentRGB},.13)`}">${esc(g.word)}</div></div>`);
      $('ghost').appendChild(el); ghosts.push(el);
    });
    G.forEach((g, i) => {
      const el = ghosts[i], on = t >= g.in - 0.1 && t < g.out + 0.4; el.style.display = on ? 'block' : 'none'; if (!on) return;
      const a = eOut(P(t, g.in - 0.1, g.in + 0.35)), z = P(t, g.out, g.out + 0.4), word = el.lastElementChild;
      if (g.band) css(el.firstElementChild, { transformOrigin: '0 50%', transform: `scaleX(${eIO(P(t, g.in - 0.1, g.in + 0.3)) * (1 - eIO(z))})` });
      css(word, { opacity: a * (1 - z), filter: `blur(${(1 - a) * 20 + z * 20}px)`, transform: `translateX(${lerp(260, -140, P(t, g.in - 0.1, g.out + 0.4))}px)` });
    });
  };

  // ---- stage camera: zoom about a focal point, summed in log space so moves can overlap
  const zoomOf = (m, t) => {
    const a = m.at, amt = Math.log(1 + m.amt);
    // camera v2 (studio/CAMERA.md): m.rel = the next shot change — a punch / push holds until then and resets under the cut
    if (m.rel !== undefined && m.kind === 'punch') return amt * eOut(P(t, a, a + 0.22)) * (1 - eIO(P(t, m.rel - 0.05, m.rel + 0.4)));
    if (m.from !== undefined && m.kind === 'pull') return amt * (t < a ? eOut(P(t, m.from - 0.4, m.from + 0.05)) : 1 - eIO(P(t, a, a + m.dur)));
    if (m.rel !== undefined && m.kind === 'push') return amt * eIO(P(t, a, a + m.dur)) * (1 - eIO(P(t, m.rel - 0.05, m.rel + 0.4)));
    if (m.kind === 'punch') return amt * eOut(P(t, a, a + 0.2)) * (1 - eIO(P(t, a + 0.2 + m.dur, a + 0.9 + m.dur)));
    if (m.kind === 'whip') return amt * (t < a ? eExpIn(P(t, a - 0.22, a)) : 1 - eOut(P(t, a, a + 0.32)));
    if (m.kind === 'pull') return amt * (t < a ? eOut(P(t, a - 0.2, a)) : 1 - eIO(P(t, a, a + m.dur)));
    if (m.kind === 'push') return amt * eIO(P(t, a, a + m.dur)) * (1 - eIO(P(t, a + m.dur, a + m.dur + 0.6)));
    return 0;
  };
  // step: a phrase re-frame (the reference cuts tighter on every new phrase) — a held zoom level, eased in 0.14 s
  const stepZoom = (S, t) => {
    let z = 0, x = E.AX, y = E.AY;
    for (let k = 0; k < S.length; k++) {
      if (t < S[k].at) break;
      // v2 steps carry an ease (a slow dolly creep, sine in-out); v1 phrase cuts snap in 0.14 s
      const prev = k ? S[k - 1] : { lvl: 0 }, e = S[k].ease ? eIO(P(t, S[k].at, S[k].at + S[k].ease)) : eOut(P(t, S[k].at, S[k].at + 0.14));
      z = lerp(Math.log(1 + prev.lvl), Math.log(1 + S[k].lvl), e); x = S[k].x ?? E.AX; y = S[k].y ?? E.AY;
    }
    return [z, x, y];
  };
  E.moveFast = m => m.kind === 'step' ? (m.ease ? [] : [[m.at, m.at + 0.14]]) : m.kind === 'punch' ? [[m.at, m.at + 0.2]] : m.kind === 'whip' ? [[m.at - 0.22, m.at + 0.32]] : m.kind === 'pull' ? [[m.at - 0.2, m.at + 0.1]] : [];
  E.rig = t => {
    const M = E.tl.moves || []; if (!M.length) return;
    let z = 0, fx = 0, fy = 0, wsum = 0, rot = 0;
    const S = M.filter(m => m.kind === 'step');
    if (S.length) { const [sz, sx, sy] = stepZoom(S, t); if (sz > 0) { z += sz; fx += sx * sz; fy += sy * sz; wsum += sz } }
    // inset: the whole stage shrinks into a framed window on the canvas (words and B-roll can play around it)
    let ins = 0;
    for (const m of M) if (m.kind === 'inset') ins = Math.max(ins, eIO(P(t, m.at, m.at + 0.45)) * (1 - eIO(P(t, m.at + 0.45 + m.dur, m.at + 0.9 + m.dur))) * m.amt);
    for (const m of M) { if (m.kind === 'step' || m.kind === 'inset') continue; const v = zoomOf(m, t); if (v <= 0) continue; z += v; fx += (m.x ?? E.AX) * v; fy += (m.y ?? E.AY) * v; wsum += v; if (m.kind === 'whip') rot += (m.rot ?? 0) * v / Math.log(1 + m.amt) }
    const s = Math.exp(z), x = wsum ? fx / wsum : E.AX, y = wsum ? fy / wsum : E.AY;
    const si = s * (1 - ins), r = $('rig');
    r.style.transform = si === 1 ? '' : `translate(${x}px,${y}px) scale(${si}) rotate(${rot}deg) translate(${-x}px,${-y}px)`;
    // a reel-local background (E.bg) keeps showing through the window — painting the theme canvas would hard-cut it
    css(r, ins > 0.001 ? { background: E.bg ? 'transparent' : `radial-gradient(120% 80% at 50% 38%,var(--canvas0) 0%,var(--canvas1) 55%,var(--canvas2) 100%)`, overflow: 'hidden',
      borderRadius: `${(1 - (1 - ins)) * 120 + 8}px`, boxShadow: `0 0 0 ${10 / Math.max(si, .3)}px var(--surf0),0 40px 90px rgba(var(--shadowRGB),${.35 * Math.min(1, ins * 4)})` }
      : { background: '', overflow: '', borderRadius: '', boxShadow: '' });
  };
})();
