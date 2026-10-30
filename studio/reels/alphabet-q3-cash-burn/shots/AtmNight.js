// @shot {"props": ["mode"], "anchors": ["in"]}
// AtmNight — signature set piece: a street cash machine at night wearing Google's "G", its slot SWALLOWING ₹ notes
// instead of paying them out. Two appearances, same framing (V11 loop):
//   mode 'open'  (frame 0): notes fly in from the dark foreground and vanish into the slot; the screen asks `ask`.
//   mode 'close' : the camera arrives tight on the slot and pulls back to the frame-0 framing — the notes are 6 % slivers
//                  torn from ₹100 notes riding the tray past the slot (your fund's ₹6 of every ₹100); the screen answers.
// props: mode, ask (screen text, open), answer [line1, line2] (close)
// anchors: in · close: answer (the heading's landing word)
'use strict';
E.shot('AtmNight', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const { P, eOut, eIO, lerp, css, esc } = E, h = E.kh, M = E.atmM, close = p.mode === 'close';
  const ANS = at.answer ?? T + 0.95;   // the answer lands as the subtitle moves on, never under the same words (T23)
  let atm, txt, notes = [], slivers = [], bodies = [];
  // open: a stream of whole notes sucked in from the foreground (already flowing at frame 0)
  const stream = Array.from({ length: Math.ceil((N - T + 1.6) / 0.42) }, (_, i) => ({ a: T - 0.9 + i * 0.42, d: 1.0, i }));
  // close: ₹100 notes ride the tray; each stops under the slot, its 6 % sliver lights, tears off and is swallowed
  const conv = Array.from({ length: Math.ceil((N - T + 1.6) / 1.15) }, (_, j) => ({ e: T - 0.62 + j * 1.15, j }));
  const eatAt = c => c.e + 0.78, flashOf = t => close ? Math.max(0, ...conv.map(c => { const u = (t - (eatAt(c) + 0.22)) / 0.25; return u > 0 && u < 1 ? 1 - u : 0 }))
    : Math.max(0, ...stream.map(s => { const u = (t - (s.a + s.d)) / 0.25; return u > 0 && u < 1 ? 1 - u : 0 }));
  return {
    win: [T, N + 0.45],
    keys: close ? [[T, 478, 1075, 2.0], [T + 1.6, 478, 900, 1.18]] : [[T, 478, 900, 1.18], [N, 478, 900, 1.24]],
    events: close ? [T, ...conv.map(eatAt).filter(x => x > T && x < N), ANS] : [T, 0.35, ...stream.map(s => s.a + s.d).filter(x => x > T && x < N)],
    build() {
      atm = E.atmKit(); cam.append(atm.el);
      if (close) {
        conv.forEach(() => {
          const b = E.note(); const s = E.el(`<div class="abs" style="left:0;top:0;width:18px;height:140px;border-radius:0 6px 6px 0;transform-origin:50% 50%;clip-path:polygon(0 0,100% 0,100% 100%,0 100%,35% 92%,0 84%,40% 76%,0 68%,35% 60%,0 52%,40% 44%,0 36%,35% 28%,0 20%,40% 12%);background:linear-gradient(135deg,#c7b5e6,#a58fd0)"><div class="abs gs" style="inset:0;border-radius:0 6px 6px 0;background:linear-gradient(180deg,${E.G4[0]} 0 25%,${E.G4[1]} 25% 50%,${E.G4[2]} 50% 75%,${E.G4[3]} 75% 100%)"></div></div>`);
          atm.notes.append(b, s); bodies.push(b); slivers.push(s);
        });
        txt = E.scrText(`<div style="font-size:46px;letter-spacing:.04em">${esc(p.answer[0])}</div><div style="margin-top:10px">${esc(p.answer[1])}</div>`, 66);
      } else {
        stream.forEach(() => { const n = E.note(); atm.notes.append(n); notes.push(n) });
        txt = E.scrText(esc(p.ask), 80);
      }
      atm.scr.append(txt);
    },
    render(t) {
      const ex = P(t, N, N + 0.45), en = close ? eOut(P(t, T, T + 0.35)) : 1;
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${(1 - en) * 14 + ex * 16}px)` });
      atm.set(t, { lip: 'eat', flash: flashOf(t) });
      if (close) {
        conv.forEach((c, j) => {
          const b = bodies[j], s = slivers[j], tau = t - c.e, sc = .82;
          if (tau < 0 || tau > 1.6) { b.style.opacity = 0; s.style.opacity = 0; return }
          const x = tau < .45 ? lerp(-260, M.cx, eOut(tau / .45)) : tau < .8 ? M.cx : lerp(M.cx, 1360, E.eExpIn(P(tau, .8, 1.5)));
          const y = M.trayY + 18, tear = P(tau, .78, 1.0);
          E.noteAt(b, x, y, sc, 0, 1, 1);
          b.style.clipPath = tear > 0 ? 'inset(0 6% 0 0)' : 'none';
          // the sliver: rides with the note, lights up, then lifts into the slot and is swallowed edge-on
          const sx0 = x + (150 - 9) * sc, k = eIO(tear), sx = lerp(sx0, M.cx + 40, k), sy = lerp(y, M.slotY, k);
          const col = P(tau, .45, .7), sq = 1 - P(tau, .98, 1.12);
          css(s, { transform: `translate(${sx - 9}px,${sy - 70}px) rotate(${k * 90}deg) scale(${sc},${sc * Math.max(0, sq)})`, opacity: sq > 0 && tau > 0 ? 1 : 0,
            filter: `drop-shadow(0 0 ${18 * col}px rgba(255,255,255,${.9 * col})) brightness(${1 + .35 * col})` });
          s.firstChild.style.opacity = String(col);
        });
        E.blurIn(txt, t, ANS, .4, 0);
      } else {
        stream.forEach((st, i) => {
          const n = notes[i], u = P(t, st.a, st.a + st.d);
          if (t < st.a || u >= 1) { n.style.opacity = 0; return }
          E.noteAt(n, ...E.inPath(i, u));
        });
        // the question flickers on (the hook's one accent, 0.1–0.35 s)
        const fl = t < 0.1 ? 0 : t < 0.35 ? (Math.sin(t * 90) > 0 ? 1 : .35) : 1;
        txt.style.opacity = String(fl);
      }
    },
  };
});
