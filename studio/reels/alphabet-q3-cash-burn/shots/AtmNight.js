// @shot {"props": ["mode"], "anchors": ["in"]}
// AtmNight — signature set piece: a street cash machine at night wearing Google's "G", its slot SWALLOWING ₹ notes
// instead of paying them out. Two appearances, same framing (V11 loop):
//   mode 'open'  (frame 0): notes fly in from the dark foreground and vanish into the slot; the screen asks `ask` at the
//                 subtitle size (T29: the signature's type matches the subtitle, which then carries the line).
//   mode 'close' : the camera arrives tight on the slot and pulls back to the frame-0 framing — ₹100 notes ride the tray,
//                  each one's 6 % sliver (your fund's ₹6 of every ₹100) tears off in Google's colours and is swallowed.
//                  Your debit card slides into the machine's reader on `card`; the glass (data-glass) then carries the
//                  question as the subtitle itself (capStyle 'glass'); ENTER / CANCEL keys light on `yes` / `no`.
// props: mode, ask (screen text, open)
// anchors: in · close: card, comment, yes, no
'use strict';
E.shot('AtmNight', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const { P, eOut, eIO, eBack, lerp, css, esc } = E, M = E.atmM, close = p.mode === 'close';
  const CARD = at.card ?? T + 1.2, COM = at.comment ?? T + 3.4, YES = at.yes ?? COM + 0.5, NO = at.no ?? COM + 0.95;
  let atm, txt, card, keys, kY, kN, notes = [], slivers = [], bodies = [];
  // open: a stream of whole notes sucked in from the foreground (already flowing at frame 0)
  const stream = Array.from({ length: Math.ceil((N - T + 1.6) / 0.42) }, (_, i) => ({ a: T - 0.9 + i * 0.42, d: 1.0, i }));
  // close: ₹100 notes ride the tray; each stops under the slot, its 6 % sliver lights, tears off and is swallowed
  const conv = Array.from({ length: Math.ceil((N - T + 1.6) / 1.15) }, (_, j) => ({ e: T - 0.62 + j * 1.15, j }));
  const eatAt = c => c.e + 0.78, flashOf = t => close ? Math.max(0, ...conv.map(c => { const u = (t - (eatAt(c) + 0.22)) / 0.25; return u > 0 && u < 1 ? 1 - u : 0 }))
    : Math.max(0, ...stream.map(s => { const u = (t - (s.a + s.d)) / 0.25; return u > 0 && u < 1 ? 1 - u : 0 }));
  return {
    win: [T, N + 0.45],
    keys: close ? [[T, 478, 1075, 2.0], [T + 1.1, 478, 900, 1.18]] : [[T, 478, 900, 1.18], [N, 478, 900, 1.24]],
    events: close ? [T, ...conv.map(eatAt).filter(x => x > T && x < N), CARD, CARD + 0.4, COM, YES, NO] : [T, 0.35, ...stream.map(s => s.a + s.d).filter(x => x > T && x < N)],
    build() {
      atm = E.atmKit(); cam.append(atm.el);
      if (close) {
        conv.forEach(() => {
          const b = E.note(); const s = E.el(`<div class="abs" data-asset="rupee-sliver" style="left:0;top:0;width:18px;height:140px;border-radius:0 6px 6px 0;transform-origin:50% 50%;clip-path:polygon(0 0,100% 0,100% 100%,0 100%,35% 92%,0 84%,40% 76%,0 68%,35% 60%,0 52%,40% 44%,0 36%,35% 28%,0 20%,40% 12%);background:linear-gradient(135deg,#c7b5e6,#a58fd0)"><div class="abs gs" style="inset:0;border-radius:0 6px 6px 0;background:linear-gradient(180deg,${E.G4[0]} 0 25%,${E.G4[1]} 25% 50%,${E.G4[2]} 50% 75%,${E.G4[3]} 75% 100%)"></div></div>`);
          atm.notes.append(b, s); bodies.push(b); slivers.push(s);
        });
        // the glass the hand-off subtitle lands on (empty: the caption layer draws the words, in screen light)
        atm.scr.append(E.el(`<div class="abs" data-glass="atm" style="left:14px;top:20px;right:14px;bottom:20px"></div>`));
        // your debit card: graphite with lime foil, chip, contactless arcs, raised number dots (no words)
        card = E.el(`<div class="abs" data-asset="debit-card" style="left:0;top:0;width:160px;height:100px;border-radius:9px;overflow:hidden;background:linear-gradient(125deg,#1c2126 0%,#2c343c 38%,rgba(var(--accentRGB),.85) 39%,rgba(var(--accentRGB),.55) 52%,#1c2126 53%);box-shadow:0 8px 20px rgba(0,0,0,.7),inset 0 1px 0 rgba(255,255,255,.35)">
          <div class="abs" style="left:16px;top:30px;width:28px;height:21px;border-radius:4px;background:linear-gradient(135deg,#f3dc8a,#b8973c);box-shadow:inset 0 0 0 1px rgba(90,70,20,.6)"></div>
          <div class="abs" style="left:54px;top:30px;width:18px;height:21px;border:3px solid rgba(255,255,255,.55);border-left:none;border-radius:0 12px 12px 0"></div>
          ${Array.from({ length: 4 }, (_, g) => `<div class="abs" style="left:${16 + g * 34}px;top:66px;width:28px;height:6px;background:radial-gradient(circle,rgba(255,255,255,.75) 1.6px,rgba(255,255,255,0) 2px) 0 0/7px 6px repeat-x"></div>`).join('')}
          <div class="abs" style="inset:0;background:linear-gradient(105deg,rgba(255,255,255,0) 30%,rgba(255,255,255,.25) 45%,rgba(255,255,255,0) 60%)"></div></div>`);
        // ENTER / CANCEL: the two lit keys a real machine has, under the keypad
        keys = E.el(`<div class="abs" data-asset="yes-no-keys" style="left:258px;top:1020px;width:198px;height:34px">
          <div class="abs ky" style="left:0;top:0;width:92px;height:34px;border-radius:7px;background:linear-gradient(180deg,#5fd27a,#1f7a3a);box-shadow:0 3px 0 #0d2a15"></div>
          <div class="abs kn" style="left:106px;top:0;width:92px;height:34px;border-radius:7px;background:linear-gradient(180deg,#ff7a6a,#9a2418);box-shadow:0 3px 0 #2e0c08"></div></div>`);
        kY = keys.querySelector('.ky'); kN = keys.querySelector('.kn');
        atm.notes.append(card, keys);
      } else {
        stream.forEach(() => { const n = E.note(); atm.notes.append(n); notes.push(n) });
        txt = E.scrText(esc(p.ask), E.TY.sub, 'letter-spacing:.04em');
        atm.scr.append(txt);
      }
    },
    render(t) {
      const ex = P(t, N, N + 0.45), en = close ? eOut(P(t, T, T + 0.35)) : 1;
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${(1 - en) * 14 + ex * 16}px)` });
      const cardIn = close ? P(t, CARD, CARD + 0.36) : 0;
      atm.set(t, { lip: 'eat', flash: Math.max(flashOf(t), close ? (t > CARD + .3 && t < CARD + .6 ? 1 - P(t, CARD + .3, CARD + .6) : 0) : 0) });
      if (close) {
        conv.forEach((c, j) => {
          const b = bodies[j], s = slivers[j], tau = t - c.e, sc = .82;
          if (tau < 0 || tau > 1.6) { b.style.opacity = 0; s.style.opacity = 0; return }
          const x = tau < .45 ? lerp(-260, M.cx, eOut(tau / .45)) : tau < .8 ? M.cx : lerp(M.cx, 1360, E.eExpIn(P(tau, .8, 1.5)));
          const y = M.trayY + 18, tear = P(tau, .78, 1.0);
          E.noteAt(b, x, y, sc, 0, 1, .82);
          b.style.clipPath = tear > 0 ? 'inset(0 6% 0 0)' : 'none';
          // the sliver: rides with the note, lights up, then lifts into the slot and is swallowed edge-on
          const sx0 = x + (150 - 9) * sc, k = eIO(tear), sx = lerp(sx0, M.cx + 40, k), sy = lerp(y, M.slotY, k);
          // lit from the moment it rides in: the 6 % strip must read at thumbnail size on the last frame (critic v4-1, V11/T28)
          const col = P(tau, .02, .25), sq = 1 - P(tau, .98, 1.12);
          css(s, { transform: `translate(${sx - 9}px,${sy - 70}px) rotate(${k * 90}deg) scale(${sc * (1 + .25 * col)},${sc * Math.max(0, sq)})`, opacity: sq > 0 && tau > 0 ? 1 : 0,
            filter: `drop-shadow(0 0 ${12 * col}px rgba(255,255,255,${.95 * col})) drop-shadow(0 0 ${38 * col}px rgba(255,214,120,${.75 * col})) brightness(${1 + .6 * col}) saturate(${1 + .5 * col})` });
          s.firstChild.style.opacity = String(col);
        });
        // the card glides in from the right with one soft overshoot and stops under the reader; its LED answers
        const kc = eBack(cardIn);
        css(card, { transform: `translate(${lerp(1000, 549, kc)}px,919px) rotate(${(1 - kc) * -8}deg)`, opacity: t >= CARD ? 1 : 0 });
        const ki = eBack(P(t, COM, COM + 0.3));
        css(keys, { opacity: t >= COM ? 1 : 0, transform: `scale(${lerp(.6, 1, ki)})`, transformOrigin: '50% 50%' });
        const gy = t >= YES ? 1 - .5 * P(t, YES + .3, YES + 1.2) : 0, gn = t >= NO ? 1 - .5 * P(t, NO + .3, NO + 1.2) : 0;
        css(kY, { filter: `brightness(${1 + .6 * gy})`, boxShadow: `0 3px 0 #0d2a15,0 0 ${30 * gy}px rgba(95,210,122,${.9 * gy})` });
        css(kN, { filter: `brightness(${1 + .6 * gn})`, boxShadow: `0 3px 0 #2e0c08,0 0 ${30 * gn}px rgba(255,122,106,${.9 * gn})` });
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
