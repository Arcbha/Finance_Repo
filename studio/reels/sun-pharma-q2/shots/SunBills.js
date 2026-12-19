// @shot {"props": ["net", "bill1", "bill2"], "anchors": ["in", "drop1", "v1", "tag1", "hl1", "drop2", "v2", "tag2", "logo2", "lift", "out"]}
// 03 TWO BILLS — the PROFIT card (the host) on the grey list-UI ground; two dark ₹ blocks drop onto it in 15 Hz
// steps and stack. Each block's value counts on the 15 Hz grid and lands at the end of its spoken figure, then its tag
// writes on (a yellow highlighter sweeps the words that matter). 04 TAKE THEM OUT — both blocks lift off (ease-in,
// staggered 0.12 s) and leave the frame; the card alone holds through the pause.
'use strict';
E.shot('SunBills', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const BW = 680, BH = 190, CY0 = 1010;                       // block size; card top
  const rest = [CY0 - BH - 24, CY0 - 2 * BH - 48];             // block 1 sits on the card, block 2 on block 1
  let card, blocks = [], vals = [], tags = [], hls = [], plate;
  const B = [{ f: p.bill1, drop: at.drop1, v: at.v1, tag: at.tag1, hl: at.hl1 }, { f: p.bill2, drop: at.drop2, v: at.v2, tag: at.tag2, hl: at.logo2 }];
  return {
    win: [T, N],
    events: [T, at.drop1, at.v1, at.tag1, at.hl1, at.drop2, at.v2, at.tag2, at.logo2, at.lift, at.lift + 0.12, at.out],
    build() {
      const scr = S.screen(cam, '#eeeeee');
      scr.append(E.el(`<div class="abs" style="left:0;top:0;width:${S.W}px;height:${S.H}px;background:repeating-linear-gradient(115deg,rgba(0,0,0,.018) 0 3px,transparent 3px 9px)"></div>`));
      card = E.el(`<div data-asset="profit-card" class="abs" style="left:${S.CX - 360}px;top:${CY0}px;width:720px;height:330px;border-radius:30px;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.08),0 18px 40px rgba(0,0,0,.06);padding:36px 46px;box-sizing:border-box">
        <div style="display:flex;align-items:center;gap:16px">${S.logo('logo-sun-pharma', 56, 56, '50% 50%')}<span style="font-weight:500;font-size:28px;color:${S.GREY}">Net profit · Jul–Sep 2026</span></div>
        <div style="margin-top:26px;display:flex;align-items:center;gap:22px"><span style="font-weight:600;font-size:92px;letter-spacing:-.045em;color:${S.RED};line-height:1">${S.cr(p.net.value)}</span>${S.pill0(S.chg(p.net), 30)}</div>
        <div style="margin-top:30px;height:18px;width:${620 * p.net.value / p.net.prev}px;border-radius:9px;background:${S.RED}"></div></div>`);
      scr.append(card);
      B.forEach((b, i) => {
        const el = S.block(BW, BH, { label: '', vs: .42 }); css(el, { left: (S.CX - BW / 2) + 'px', top: rest[i] + 'px' });
        const v = el.querySelector('.bv');
        const tag = E.el(`<div style="position:absolute;left:${BH * .26 + BH * .56 + BH * .2}px;top:${BH * .66}px;font-weight:500;font-size:28px;color:#c9ccd3;white-space:nowrap"></div>`);
        el.append(tag); css(v, { transform: `translateY(-${BH * .1}px)` });
        scr.append(el); blocks.push(el); vals.push(v); tags.push(tag);
      });
      tags[0].innerHTML = `Settled a US lawsuit over <span class="h" style="padding:0 6px;border-radius:4px">drug prices</span>`;
      tags[1].innerHTML = `Deal to buy US drugmaker <span class="h" style="padding:0 6px;border-radius:4px">Organon</span>`;
      hls = tags.map(x => x.querySelector('.h'));
      plate = E.el(`<div class="abs" style="right:28px;top:-34px;width:230px;height:68px;border-radius:16px;background:#fff;box-shadow:0 6px 16px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center">${S.logo('logo-organon', 180, 30, '50% 50%')}</div>`);
      blocks[1].append(plate);
    },
    render(t) {
      E.frame.sub = 'dark';
      const tq = S.q(t);
      B.forEach((b, i) => {
        const el = blocks[i];
        if (t < b.drop) { el.style.display = 'none'; return } el.style.display = 'flex';
        // drop: from above the frame in 15 Hz steps, landing in 0.4 s, a 2-grid-frame squash on contact
        const k = S.land(P(tq, b.drop, b.drop + 0.4)), squash = tq >= b.drop + 0.4 && tq < b.drop + 0.53 ? 0.96 : 1;
        let y = (1 - k) * -(rest[i] + BH + 80), r = (1 - k) * (i ? -9 : 7), x = 0;
        // lift-off (top block first), ease-in, quantised to the 15 Hz grid
        const l0 = at.lift + (1 - i) * 0.12, lu = S.inEase(P(tq, l0, l0 + 0.5));
        y -= lu * (rest[i] + BH + 260); r += lu * (i ? 10 : -12); x += lu * (i ? 60 : -50);
        css(el, { transform: `translate(${x}px,${y}px) rotate(${r}deg) scaleY(${squash})`, transformOrigin: '50% 100%' });
        // value counts on the 15 Hz grid from the landing to the end of the spoken figure
        const c = P(tq, b.drop + 0.4, b.v);
        vals[i].textContent = tq < b.drop + 0.4 ? '₹ ?' : S.cr(b.f.value * (c >= 1 ? 1 : Math.round(c * 12) / 12));
        tags[i].style.opacity = t >= b.tag ? 1 : 0;
        hls[i].style.background = `linear-gradient(${S.YEL},${S.YEL}) no-repeat 0 0/${E.eOut(P(t, b.hl, b.hl + 0.3)) * 100}% 100%`;
        hls[i].style.color = t >= b.hl + 0.15 ? S.INK : '#c9ccd3';
      });
      plate.style.opacity = t >= at.logo2 ? 1 : 0;
      plate.style.transform = `scale(${t >= at.logo2 ? E.lerp(0.8, 1, E.eBack(P(t, at.logo2, at.logo2 + 0.27))) : 0.8})`;
      // the card breathes up once the weight is gone (one soft overshoot)
      const cu = E.eBack(P(t, at.out, at.out + 0.4));
      card.style.transform = `translateY(${-28 * cu}px)`;
    },
  };
});
