// Caption style "floorlight" — the signature subtitle as title design. Each cue is large display type standing on the
// hall's polished floor: lit from above by the scene's own light (E.hall.light: calm green before the alarm, red after
// "ran", and on the payoff each side of the split lights its own cue), with a mirrored reflection fading into the
// floor under it. One cinematic entrance per sense group: the words track in (a wide horizontal stretch collapsing
// to tight, soft focus to sharp) and a single specular sheen crosses the letters once, like the beacon's beam. The
// emphasised word lands alone and switches on in its tone (gain green / loss red / the scene light) with a glow.
'use strict';
E.capStyle('floorlight', {
  build(c, i, el) {
    const W = 810, right = i % 2 === 1, words = c.words || [];
    const len = ws => ws.map(w => w.t).join(' ').length;
    const L = len(words);
    let lines = [words], fs = Math.floor(W / Math.max(1, L * 0.53));
    if (fs < 74 && words.length > 1) {
      let acc = 0, cut = 1;
      for (let j = 0; j < words.length; j++) { acc += words[j].t.length + 1; if (acc >= L / 2) { cut = Math.max(1, Math.min(words.length - 1, j + 1)); break } }
      lines = [words.slice(0, cut), words.slice(cut)];
      fs = Math.floor(W / Math.max(1, Math.max(len(lines[0]), len(lines[1])) * 0.53));
    }
    fs = Math.max(48, Math.min(lines.length > 1 ? 90 : 112, fs));
    const ks = Math.min(132, Math.round(fs * 1.2));
    const align = `${right ? 'right:0' : 'left:0'};text-align:${right ? 'right' : 'left'}`;
    const mk = () => {
      const box = E.el(`<div style="position:absolute;${align};bottom:66px;width:${W}px;line-height:1.0;letter-spacing:-.035em"></div>`);
      const sp = [];
      for (const ln of lines) {
        const d = E.el(`<div style="white-space:nowrap"></div>`);
        for (const w of ln) {
          const s = E.el(`<span style="display:inline-block;white-space:pre;transform-origin:50% 80%;${w.k
            ? `font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;font-size:${ks}px;letter-spacing:-.01em;padding:0 .06em`
            : `font-size:${fs}px;font-weight:640`};-webkit-background-clip:text;background-clip:text;color:transparent;background-repeat:no-repeat">${E.esc(w.t)}${w.sp !== false ? ' ' : ''}</span>`);
          d.appendChild(s); sp.push(s);
        }
        box.appendChild(d);
      }
      return { box, sp };
    };
    const main = mk(), ref = mk();
    E.css(ref.box, { transformOrigin: '50% 100%', transform: 'scaleY(-0.62)', opacity: '.3', filter: 'blur(2px)',
      webkitMaskImage: 'linear-gradient(to top, rgba(0,0,0,1) 0%, rgba(0,0,0,0) 46%)', maskImage: 'linear-gradient(to top, rgba(0,0,0,1) 0%, rgba(0,0,0,0) 46%)' });
    E.css(main.box, { filter: 'drop-shadow(0 4px 14px rgba(0,0,0,.85)) drop-shadow(0 0 2px rgba(0,0,0,.6))' });
    el.appendChild(ref.box); el.appendChild(main.box);
    const toneOf = k => { const s = String(k || ''); return /loss|_/.test(s) ? E.rgb('lossRGB') : /gain|\^/.test(s) ? E.rgb('gainRGB') : null };
    const rgb = a => `rgb(${a.map(v => Math.round(v)).join(',')})`;
    return (t, o) => {
      const ink = Array.isArray(o.col) ? o.col[0] : (o.col || 'var(--ink)');
      const lt = E.hall ? E.hall.light(t, right ? 1 : -1) : E.rgb('gainRGB');
      const top = rgb(E.hall ? E.hall.mix(lt, [255, 255, 255], .35) : lt);
      words.forEach((w, j) => {
        const k = E.eOut(E.P(t, w.at - 0.04, w.at + 0.48)), sh = E.eIO(E.P(t, w.at + 0.05, w.at + 0.7));
        const tone = w.k ? (toneOf(w.k) || lt) : null, on = w.k ? E.eOut(E.P(t, w.at + 0.02, w.at + 0.3)) : 0;
        const fill = w.k
          ? `linear-gradient(180deg, ${rgb(E.hall.mix(tone, [255, 255, 255], .55))} 0%, ${rgb(tone)} 55%, color-mix(in srgb, ${rgb(tone)} 70%, black) 100%)`
          : `linear-gradient(180deg, ${top} 0%, ${ink} 46%, color-mix(in srgb, ${ink} 74%, black) 100%)`;
        const bgi = `linear-gradient(100deg, rgba(255,255,255,0) 40%, rgba(255,255,255,.95) 50%, rgba(255,255,255,0) 60%), ${fill}`;
        for (const [s, isRef] of [[main.sp[j], false], [ref.sp[j], true]]) {
          E.css(s, { backgroundImage: bgi, backgroundSize: '320% 100%, 100% 100%', backgroundPosition: `${(100 - 100 * sh).toFixed(1)}% 0, 0 0`,
            opacity: String(Math.pow(k, .7)), transform: `scale(${(1 + .24 * (1 - k)).toFixed(3)},${(1 + .05 * (1 - k)).toFixed(3)})`,
            filter: isRef ? 'none' : `blur(${((1 - k) * 12).toFixed(1)}px)${w.k && on > 0 ? ` drop-shadow(0 0 ${(22 * on).toFixed(0)}px rgba(${tone.map(Math.round).join(',')},${(.7 * on).toFixed(2)}))` : ''}` });
        }
      });
    };
  },
});
