// @shot {"props": ["kicker", "head", "accent", "sheetTitle", "sheetSub", "rows", "stamp", "band", "note", "last"], "anchors": ["in", "sheet", "stamp", "band", "note", "last"]}
// TenderStamp: carousel slide 6 (THE TWIST · BODY 2, insight), look `tender-stamp` (a `proof` slot): our own typeset
// sheet of the 2026-27 ethanol tender's feedstock rules (no ministry or oil-company marks), the three sugar routes struck by a
// red rubber stamp NOT ALLOWED (the slide's one impact), an amber date band, then "Sounds bad for a sugar mill? Not so fast."
// Facts: notes.md "ethanol ban" (The Wire, DT Next, The Week). Paper ground after the meme's photo; the next slide is dark green.
// Composed for the 4:5 crop: slide (0..1350) = world y 285..1635; text inside slide y 150..1180, x 72..1008.
'use strict';
E.shot('TenderStamp', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, END = T0 + 5;
  const C = { paper: '#EFE9DD', sheet: '#FFFDF8', ink: '#1C1A17', inkRGB: '28,26,23', sub: '#5E574D', red: '#C8322A', redRGB: '200,50,42', amber: '#F2A93B', deep: '#B8650C' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), slam = E.bez(.2, 1.6, .4, 1), slide = E.bez(.25, .9, .25, 1);
  const DISP = "'Clash Display', Archivo, sans-serif"   // the post's headline + numbers face (has ₹); body = Satoshi;
  const SX = 72, SY = sy(540), SW = 936, ROWH = 46;
  let kick, heads = [], sheet, rows = [], stamp, band, note, last, words = [], strike = [];
  return {
    z: 9,
    win: [T0 - .02, END + .5],
    keys: [[T0, 478, 860, 1], [END, 478, 860, 1]],
    fast: [[at.stamp - .02, at.stamp + .12]],
    events: [T0, T0 + .3, at.sheet, at.sheet + .4, at.stamp, at.stamp + .3, at.band, at.note, at.last, at.last + .5, END - .6],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="tender-paper" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:radial-gradient(ellipse 900px 800px at 540px ${sy(700)}px,#F5F0E6,${C.paper} 70%)"></div>`));
      kick = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;font:600 26px Satoshi,Inter,sans-serif;letter-spacing:.12em;color:${C.sub};z-index:5;opacity:0">${E.esc(p.kicker)}</div>`);
      heads = p.head.map((line, i) => E.el(`<div class="abs" style="left:72px;top:${sy(214 + i * 102)}px;font-family:${DISP};font-weight:600;font-size:88px;line-height:1;color:${C.ink};z-index:5;white-space:nowrap;opacity:0">${
        E.esc(line).replace(E.esc(p.accent), `<span style="background:linear-gradient(180deg,#E9A13A 0%,#D98A22 30%,#C2700F 62%,#A45A09 100%);-webkit-background-clip:text;background-clip:text;color:transparent">${E.esc(p.accent)}</span>`)}</div>`));
      const sh = SY + 0, rowsTop = 120;
      sheet = E.el(`<div class="abs" data-asset="tender-sheet" style="left:${SX}px;top:${sh}px;width:${SW}px;height:${rowsTop + p.rows.length * ROWH + 28}px;background:${C.sheet};border-radius:10px;z-index:3;opacity:0;
        box-shadow:0 1px 0 rgba(${C.inkRGB},.06),0 18px 40px rgba(${C.inkRGB},.14);transform-origin:50% 0">
        <div style="position:absolute;left:44px;top:34px;font:700 28px Satoshi,Inter,sans-serif;letter-spacing:.06em;color:${C.ink}">${E.esc(p.sheetTitle)}</div>
        <div style="position:absolute;left:44px;top:74px;font:600 22px Satoshi,Inter,sans-serif;letter-spacing:.1em;color:${C.sub}">${E.esc(p.sheetSub)}</div>
        <div style="position:absolute;left:44px;right:44px;top:${rowsTop - 14}px;height:2px;background:${C.ink}"></div></div>`);
      rows = p.rows.map((r, i) => {
        const el = E.el(`<div style="position:absolute;left:44px;right:44px;top:${rowsTop + i * ROWH}px;height:${ROWH}px;display:flex;align-items:center;justify-content:space-between;border-bottom:1.5px solid rgba(${C.inkRGB},.12);font:600 26px Satoshi,Inter,sans-serif;color:${C.ink};opacity:0">
          <span>${E.esc(r.name)}</span><span style="font:700 22px Satoshi,Inter,sans-serif;color:${r.ok ? '#2F6B3A' : C.sub}">${r.ok ? '✓ ALLOWED' : ''}</span></div>`);
        if (!r.ok) { const s = E.el(`<div style="position:absolute;left:-6px;top:50%;height:4px;width:0;background:${C.red};border-radius:2px"></div>`); el.firstElementChild.style.position = 'relative'; el.firstElementChild.appendChild(s); strike.push(s) }
        sheet.appendChild(el); return el;
      });
      const sugarRows = p.rows.map((r, i) => r.ok ? -1 : i).filter(i => i >= 0), mid = rowsTop + (sugarRows[0] + sugarRows[sugarRows.length - 1] + 1) / 2 * ROWH;
      stamp = E.el(`<div class="abs" data-asset="rubber-stamp" style="left:${SX + SW - 480}px;top:${sh + mid - 52}px;width:430px;height:118px;z-index:4;opacity:0;display:flex;align-items:center;justify-content:center;
        border:9px solid ${C.red};border-radius:16px;color:${C.red};font-family:${DISP};font-weight:600;font-size:46px;letter-spacing:.04em;white-space:nowrap;mix-blend-mode:multiply;
        -webkit-mask-image:radial-gradient(circle at 30% 40%,#000 60%,rgba(0,0,0,.72) 61%,#000 75%);mask-image:radial-gradient(circle at 30% 40%,#000 60%,rgba(0,0,0,.72) 61%,#000 75%)">${E.esc(p.stamp)}</div>`);
      band = E.el(`<div class="abs" data-asset="date-band" style="left:${SX + 44}px;top:${sh - 22}px;padding:10px 20px;background:${C.amber};color:#2A1810;font:800 24px Satoshi,Inter,sans-serif;letter-spacing:.06em;z-index:4;opacity:0;white-space:nowrap;transform-origin:0 50%;transform:rotate(-2deg)">${E.esc(p.band)}</div>`);
      band.style.left = (SX + SW - 44) + 'px'; band.style.transform = 'translateX(-100%) rotate(-2deg)'; band.style.transformOrigin = '100% 50%';
      note = E.el(`<div class="abs" style="left:72px;width:820px;top:${sy(990)}px;font:600 34px Satoshi,Inter,sans-serif;line-height:1.2;color:${C.sub};z-index:5;opacity:0;text-wrap:balance">${E.esc(p.note)}</div>`);
      last = E.el(`<div class="abs" style="left:72px;width:820px;top:${sy(1048)}px;font:650 46px Satoshi,Inter,sans-serif;line-height:1.15;color:${C.ink};z-index:5;text-wrap:balance"></div>`);
      words = p.last.split(' ').map((w, i, all) => { const s = E.el(`<span style="opacity:0">${E.esc(w)}</span>`); last.appendChild(s); if (i < all.length - 1) last.appendChild(document.createTextNode(' ')); return s });
      [kick, ...heads, sheet, stamp, band, note, last].forEach(el => layer.appendChild(el));
    },
    render(t) {
      E.css(kick, { opacity: String(out(E.P(t, T0, T0 + .3))) });
      heads.forEach((el, i) => { const k = out(E.P(t, T0 + .06 + i * .12, T0 + .46 + i * .12)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)` }) });
      const ks = slide(E.P(t, at.sheet, at.sheet + .45));
      E.css(sheet, { opacity: String(Math.min(1, ks * 2)), transform: `translateX(${(1 - ks) * -60}px) rotate(${-1.2 * ks}deg)` });
      rows.forEach((r, i) => E.css(r, { opacity: String(out(E.P(t, at.sheet + .25 + i * .07, at.sheet + .45 + i * .07))) }));
      const kst = E.P(t, at.stamp, at.stamp + .16);
      E.css(stamp, { opacity: String(kst > 0 ? Math.min(1, kst * 3) * .92 : 0), transform: `rotate(-6deg) scale(${1.9 - .9 * slam(kst)})` });
      strike.forEach((s, i) => s.style.width = (out(E.P(t, at.stamp + .1 + i * .06, at.stamp + .35 + i * .06)) * 104) + '%');
      const kb = slam(E.P(t, at.band, at.band + .2));
      E.css(band, { opacity: String(Math.min(1, kb * 2)), transform: `translateX(-100%) rotate(-2deg) scale(${1.4 - .4 * kb})` });
      E.css(note, { opacity: String(out(E.P(t, at.note, at.note + .35))) });
      words.forEach((w, i) => E.css(w, { opacity: String(out(E.P(t, at.last + i * .08, at.last + .22 + i * .08))) }));
    },
  };
});
