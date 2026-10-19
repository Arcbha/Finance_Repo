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

  function build(c, i) {
    const el = E.el(`<div class="abs" style="left:0;top:0;width:${W}px;height:264px"></div>`);
    // the emphasis goes big unless it is a figure — figures belong to the shot (one hero per frame); figureKeys: true overrides
    const toks = c.words, grp = [];                      // contiguous emphasised words form one group ("₹2,500 Cr" is one figure)
    toks.forEach((w, j) => { if (!w.k) return; if (grp.length && grp[grp.length - 1].at(-1) === j - 1) grp[grp.length - 1].push(j); else grp.push([j]) });
    const ki = (grp.find(g => E.tl.figureKeys || !g.some(j => /\d/.test(toks[j].t))) || []);
    const span = (w, cls, size, wt) => `<span class="w ${cls}" style="font-size:${size}px;font-weight:${wt}">${esc(w.t)}${w.sp ? ' ' : ''}</span>`;
    const right = i % 2 === 1;
    let html;
    if (!ki.length) {
      html = `<div style="position:absolute;${right ? 'right:0' : 'left:0'};bottom:24px;max-width:${W}px;text-align:${right ? 'right' : 'left'};line-height:1.08;letter-spacing:-.025em">${toks.map(w => span(w, '', 58, 600)).join('')}</div>`;
    } else {
      const a = ki[0], b = ki[ki.length - 1], key = toks.slice(a, b + 1).map(w => w.t + (w.sp ? ' ' : '')).join('').trim();
      const ks = Math.min(KEYMAX, Math.floor(W / Math.max(1, key.length * 0.4)));
      const tail = toks.slice(b + 1), tailW = tail.map(w => w.t).join(' ').length * 40 * 0.5 + 16;
      // the tail sits on the key's baseline when it fits (two lines: the cue stays under the content, top ≥ ~1300px);
      // only a long tail drops to a third line
      const inline = key.length * ks * 0.42 + tailW <= W;
      html = `<div style="position:absolute;${right ? 'right:0' : 'left:0'};bottom:18px;text-align:${right ? 'right' : 'left'};letter-spacing:-.02em">
        <div style="line-height:1.1;margin-bottom:-6px">${toks.slice(0, a).map(w => span(w, '', 40, 500)).join('')}</div>
        <div class="key" style="line-height:.98;white-space:nowrap">${toks.slice(a, b + 1).map(w => span(w, 'serif', ks, 400)).join('')}${inline && tail.length ? `<span style="display:inline-block;width:14px"></span>${tail.map(w => span(w, '', 40, 500)).join('')}` : ''}</div>
        ${inline ? '' : `<div style="line-height:1.1;margin-top:10px;${right ? 'margin-right' : 'margin-left'}:${Math.round(ks * 1.2)}px">${tail.map(w => span(w, '', 40, 500)).join('')}</div>`}</div>`;
    }
    el.innerHTML = html;
    const spans = [...el.querySelectorAll('.w')];
    $('play').appendChild(el);
    return { el, spans };
  }

  E.play = t => {
    const caps = E.tl.captions, mode = E.captionMode(t), col = E.capCols(mode);
    caps.forEach((c, i) => {
      const live = t >= c.in - 0.05 && t < c.out + 0.25;
      let b = built.get(i);
      if (!live) { if (b) b.el.style.display = 'none'; return }
      if (!b) built.set(i, b = build(c, i));
      const out = E.P(t, c.out - 0.02, c.out + 0.2);
      css(b.el, { display: 'block', opacity: 1 - out, filter: `blur(${out * 14}px)`, transform: `translateX(${(i % 2 ? 1 : -1) * 26 * eIO(out)}px)` });
      b.spans.forEach((s, j) => {
        const w = c.words[j], big = s.classList.contains('serif'), k = eOut(P(t, w.at - 0.04, w.at + (big ? 0.3 : 0.2)));
        const cur = t >= w.at && t < (c.words[j + 1] ? c.words[j + 1].at : c.out);
        css(s, { opacity: k * (big || cur || t < w.at ? 1 : .78), filter: `blur(${(1 - k) * (big ? 16 : 10)}px)`, transform: `scale(${lerp(big ? 1.14 : 1.06, 1, k)})`,
          color: w.k === '_' ? col[2] : w.k === '^' ? col[3] : w.k ? col[1] : col[0], textShadow: glow(mode), transformOrigin: '0 80%' });
        if (big && E.T.capMarker && mode === 'light') s.style.background = `linear-gradient(transparent 58%,${E.T.accent} 58%,${E.T.accent} 90%,transparent 90%) no-repeat 0 0/${100 * eOut(P(t, w.at + 0.05, w.at + 0.4))}% 100%`;
      });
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
    if (m.kind === 'punch') return amt * eOut(P(t, a, a + 0.2)) * (1 - eIO(P(t, a + 0.2 + m.dur, a + 0.9 + m.dur)));
    if (m.kind === 'whip') return amt * (t < a ? eExpIn(P(t, a - 0.22, a)) : 1 - eOut(P(t, a, a + 0.32)));
    if (m.kind === 'pull') return amt * (t < a ? eOut(P(t, a - 0.2, a)) : 1 - eIO(P(t, a, a + m.dur)));
    if (m.kind === 'push') return amt * eIO(P(t, a, a + m.dur)) * (1 - eIO(P(t, a + m.dur, a + m.dur + 0.6)));
    return 0;
  };
  E.moveFast = m => m.kind === 'punch' ? [[m.at, m.at + 0.2]] : m.kind === 'whip' ? [[m.at - 0.22, m.at + 0.32]] : m.kind === 'pull' ? [[m.at - 0.2, m.at + 0.1]] : [];
  E.rig = t => {
    const M = E.tl.moves || []; if (!M.length) return;
    let z = 0, fx = 0, fy = 0, wsum = 0, rot = 0;
    for (const m of M) { const v = zoomOf(m, t); if (v <= 0) continue; z += v; fx += (m.x ?? E.AX) * v; fy += (m.y ?? E.AY) * v; wsum += v; if (m.kind === 'whip') rot += (m.rot ?? 0) * v / Math.log(1 + m.amt) }
    const s = Math.exp(z), x = wsum ? fx / wsum : E.AX, y = wsum ? fy / wsum : E.AY;
    $('rig').style.transform = s === 1 ? '' : `translate(${x}px,${y}px) scale(${s}) rotate(${rot}deg) translate(${-x}px,${-y}px)`;
  };
})();
