// @shot {"props": [], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd"]}
// GlassPick — rows 3–4, the second frames: the same gallery, now the story's world (Google's own AI chip → AMD picked).
//   wipe     a dark glass shard from the burst crosses the lens right → left (0.36 s, motion-blurred); the hook stays in
//            front of its leading edge, the new scene is behind its trailing edge — GOOGLE stands there in the dark
//   "Google" the key lamp swings onto it: GOOGLE is lit into being left → right (0.23 s), cool-white + bloom. GOOGLE stays
//            pinned (the kinetic beat's anchor) while assets arrive beneath it at uneven gaps
//   "makes"  Google's AI chip, a thick etched-glass tile, comes out of the depth of the room into focus (z 2400 → 0, heavy
//            0.5 s, depth-of-field blur → sharp) and stands on the floor (reflection)
//   "own"…   OWN · AI · CHIPS rack into focus on their words (warm-white); on "chips" the chip's cores wake in a diagonal wave
//   "but"    the line and GOOGLE fall into the dark and recede (ease-in 0.13–0.14 s, gone before BUT lands — no overlap);
//            the lamp swings to the other side of the room and BUT arrives from in front of the lens (warm-white, 1.6 → 1)
//   "still"  BUT recedes; the chip slides left (heavy 0.36 s), its tag GOOGLE CLOUD TPU 8tx racks in under it, and the
//            hook's glass comes back: nine pieces fly in from around the lens and re-form an empty vitrine beside the chip
//   "picked" PICKED arrives (cool-white); "AMD": the AMD mark drops into the vitrine, the case lights jade, a lit bridge
//            joins the two — then PICKED recedes and leaves the pair clean for row 5 ("a CPU").
'use strict';
E.shot('GlassPick', ctx => {
  const { at, cam } = ctx, { P, lerp, css } = E, B = E.bez;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  const land = B(.08, .55, .2, 1), heavy = B(.65, 0, .3, 1), ease = B(.25, .1, .25, 1), fade = B(.4, 0, .2, 1), soft = B(.2, 0, 0, 1),
    blurE = B(.5, 1, .89, 1), exitE = B(.5, 0, .8, .4), wipeE = B(.8, 0, .2, 1), lineIn = B(.25, .8, .25, 1);
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const F = 1400, VPX = 478, VPY = 860, FS = 300, capMid = .494 * FS, FSL = 104;
  const tG = at.google, tMK = at.makes, tOWN = at.own, tAI = at.ai, tCH = at.chips, tBUT = at.but, tST = at.still, tPK = at.picked, tAM = at.amd;
  const W0 = T - .08, W1 = T + .34, GOUT = tBUT - .145, BUTOUT = tST - .02, PKOUT = N - .27;
  // layout (screen px at camera z 0)
  const GY = 520, GSC = .95, LY = 720, BUTY = 560, BUTSC = 1.3, PKY = 560, PKSC = .95;
  const LW = { OWN: 1.6963 * FSL, AI: .7119 * FSL, CHIPS: 2.1333 * FSL }, SP = .2344 * FSL;
  const LX0 = 478 - (LW.OWN + LW.AI + LW.CHIPS + 2 * SP) / 2, LXS = [LX0, LX0 + LW.OWN + SP, LX0 + LW.OWN + LW.AI + 2 * SP];
  const CHX = 478, CHX2 = 296, CHY = 1010, CHS = 300, CAX = 680, CAY = 1010, CAW = 280, CAH = 300, CAD = 120;
  const TAGY = 1215;
  // vitrine re-forming from nine pieces (case-local px)
  const CC = [CAW / 2, CAH / 2], NR = 9;
  const rays = [...Array(NR)].map((_, i) => (i + .5 * (H(i * 2.3 + 4) - .5)) * 2 * Math.PI / NR - Math.PI / 2);
  const hit = a => { const dx = Math.cos(a), dy = Math.sin(a); let tt = 1e9;
    if (dx > 1e-6) tt = Math.min(tt, (CAW - CC[0]) / dx); if (dx < -1e-6) tt = Math.min(tt, -CC[0] / dx);
    if (dy > 1e-6) tt = Math.min(tt, (CAH - CC[1]) / dy); if (dy < -1e-6) tt = Math.min(tt, -CC[1] / dy);
    return [CC[0] + dx * tt, CC[1] + dy * tt] };
  const corners = [[0, 0], [CAW, 0], [CAW, CAH], [0, CAH]].map(c => ({ c, a: Math.atan2(c[1] - CC[1], c[0] - CC[0]) }));
  const norm = a => { while (a < rays[0]) a += 2 * Math.PI; while (a >= rays[0] + 2 * Math.PI) a -= 2 * Math.PI; return a };
  const OFF = [0, .03, .07, .1, .12, .16, .19, .22, .26];
  const pieces = rays.map((a0, i) => {
    const j = (i + 1) % NR, a1 = j ? rays[j] : rays[0] + 2 * Math.PI;
    const mid = corners.filter(o => { const a = norm(o.a); return a > a0 && a < a1 }).sort((u, v) => norm(u.a) - norm(v.a)).map(o => o.c);
    const pl = [CC, hit(a0), ...mid, hit(rays[j])];
    let cx = 0, cy = 0; pl.forEach(q => { cx += q[0]; cy += q[1] }); cx /= pl.length; cy /= pl.length;
    const dx = cx - CC[0], dy = cy - CC[1], dl = Math.hypot(dx, dy) || 1;
    return { pl, cx, cy, dir: [dx / dl, dy / dl], d: 300 + 260 * H(i * 3.9), z: H(i * 5.1) < .3 ? 700 : -(300 + 420 * H(i * 7.3)),
      rx: (H(i * 1.9) - .5) * 320, ry: (H(i * 2.7) - .5) * 320, rz: (H(i * 6.1) - .5) * 200, t0: tST + .03 + OFF[i] };
  });
  const ASM = tST + .03 + OFF[NR - 1] + .36;                            // all nine home

  let root, content, world, wipe, gEl, lineEls = [], chip, cores = [], tag, caseG, caseSvg, caseFront, caseGlow, seams, pieceEls = [], butEl, pkEl, logo, bridge;
  const word = (txt, extra = '') => E.el(`<div class="abs" style="left:0;top:0;width:1200px;text-align:center;font-family:Anton,Inter,sans-serif;font-size:${FS}px;line-height:${FS}px;font-weight:400;white-space:pre;color:transparent;-webkit-background-clip:text;background-clip:text;transform-origin:600px ${capMid}px;${extra}">${E.esc(txt)}</div>`);
  const place = (el, cx, cy, sc) => { el.style.transform = `translate(${(cx - 600).toFixed(2)}px,${(cy - capMid).toFixed(2)}px) scale(${sc.toFixed(4)})` };
  const local = (x, cx, sc) => 600 + (x - cx) / sc;

  return {
    win: [W0, N + .45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],
    fast: [[W0, W1]],
    events: [T, T + .2, tG, tG + .23, tMK, tMK + .48, tOWN, tAI, tCH, tCH + .16, GOUT, tBUT, tBUT + .22, tST, tST + .14, ASM, tPK, tAM, tAM + .3, tAM + .7, PKOUT],
    build() {
      document.fonts.load(`400 ${FS}px Anton`);
      root = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden"></div>`);
      content = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      world = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:${VPX}px ${VPY}px"></div>`);
      gEl = word('GOOGLE', '-webkit-text-stroke:1.5px rgba(200,230,240,.24)'); gEl.dataset.asset = 'google-type';
      ['OWN', 'AI', 'CHIPS'].forEach((w, i) => {
        const el = E.el(`<div class="abs" data-asset="${['own-type', 'ai-type', 'chips-type'][i]}" style="left:${LXS[i].toFixed(1)}px;top:${(LY - .494 * FSL).toFixed(1)}px;font-family:Anton,Inter,sans-serif;font-size:${FSL}px;line-height:${FSL}px;font-weight:400;white-space:pre;color:transparent;-webkit-background-clip:text;background-clip:text;transform-origin:50% ${.494 * FSL}px;opacity:0">${w}</div>`);
        lineEls.push({ el, w: LW[w] }); world.append(el);
      });
      // Google's AI chip: a thick etched-glass tile with 4×4 cores and pins
      chip = E.el(`<div class="abs" data-asset="glass-chip" style="left:${CHX - CHS / 2}px;top:${CHY - CHS / 2}px;width:${CHS}px;height:${CHS}px;transform-origin:${VPX - CHX + CHS / 2}px ${VPY - CHY + CHS / 2}px;-webkit-box-reflect:below 6px linear-gradient(transparent 64%,rgba(255,255,255,.16));opacity:0"></div>`);
      const pins = [...Array(7)].map((_, k) => { const o = 48 + k * 34; return `<i style="position:absolute;left:${o}px;top:-12px;width:4px;height:10px;background:rgba(200,225,232,.45)"></i><i style="position:absolute;left:${o}px;bottom:-12px;width:4px;height:10px;background:rgba(200,225,232,.45)"></i><i style="position:absolute;top:${o}px;left:-12px;width:10px;height:4px;background:rgba(200,225,232,.45)"></i><i style="position:absolute;top:${o}px;right:-12px;width:10px;height:4px;background:rgba(200,225,232,.45)"></i>` }).join('');
      chip.innerHTML = `${pins}<div style="position:absolute;left:0;top:0;width:${CHS}px;height:${CHS}px;border-radius:28px;background:radial-gradient(ellipse 80% 60% at 30% 20%,rgba(220,245,255,.22),rgba(220,245,255,0) 70%),linear-gradient(150deg,rgba(210,240,250,.22),rgba(140,190,210,.07) 45%,rgba(210,240,250,.14));box-shadow:inset 0 1.5px 0 rgba(255,255,255,.7),inset 0 0 0 2px rgba(220,245,250,.5),inset 0 0 40px rgba(170,220,235,.12),inset 0 -20px 34px rgba(0,0,0,.35),0 34px 70px rgba(0,0,0,.55),0 0 50px rgba(170,220,235,.10)"></div>
        <div class="sp" style="position:absolute;left:0;top:0;width:${CHS}px;height:${CHS}px;border-radius:28px;overflow:hidden"><div style="position:absolute;left:-120px;top:-120px;width:110px;height:560px;transform:rotate(20deg);background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.22),rgba(255,255,255,0))"></div></div>
        <div style="position:absolute;left:10px;right:10px;bottom:-16px;height:18px;border-radius:0 0 22px 22px;background:linear-gradient(180deg,rgba(120,150,160,.25),rgba(20,30,34,.6))"></div>`;
      for (let r = 0; r < 4; r++) for (let q = 0; q < 4; q++) {
        const el = E.el(`<div class="abs" style="left:${37 + q * 60}px;top:${37 + r * 60}px;width:46px;height:46px;border-radius:9px;background:rgba(185,214,220,.07);box-shadow:inset 0 0 0 1px rgba(200,235,245,.22)"></div>`);
        chip.append(el); cores.push({ el, d: (r + q) * .034 + .012 * H(r * 4 + q) });
      }
      tag = E.el(`<div class="abs" data-asset="tpu-tag" style="left:${CHX2}px;top:${TAGY}px;transform:translate(-50%,-50%);padding:10px 18px 10px 22px;border-radius:12px;font-family:Inter,sans-serif;font-size:28px;line-height:32px;font-weight:600;letter-spacing:.1em;color:#F5EADC;white-space:pre;background:linear-gradient(180deg,rgba(245,234,220,.10),rgba(245,234,220,.04));box-shadow:inset 0 1px 0 rgba(255,255,255,.28),inset 0 0 0 1px rgba(245,234,220,.22);opacity:0">GOOGLE CLOUD TPU 8tx</div>`);
      // the vitrine, re-formed
      caseG = E.el(`<div class="abs" data-asset="glass-case" style="left:${CAX - CAW / 2}px;top:${CAY - CAH / 2}px;width:${CAW}px;height:${CAH}px;transform-origin:${VPX - CAX + CAW / 2}px ${VPY - CAY + CAH / 2}px"></div>`);
      caseSvg = E.el(`<svg class="abs" width="${CAW}" height="${CAH}" style="left:0;top:0;overflow:visible"></svg>`);
      caseGlow = E.el(`<div class="abs" style="left:-40px;top:150px;width:${CAW + 80}px;height:220px;border-radius:50%;background:radial-gradient(ellipse at 50% 70%,rgba(176,124,255,.30),rgba(176,124,255,0) 70%);filter:blur(14px);opacity:0"></div>`);
      caseFront = E.el(`<div class="abs" style="left:0;top:0;width:${CAW}px;height:${CAH}px;background:linear-gradient(135deg,rgba(190,230,240,.12),rgba(190,230,240,.03) 45%,rgba(190,230,240,.09));opacity:0"></div>`);
      seams = E.el(`<svg class="abs" width="${CAW}" height="${CAH}" style="left:0;top:0;overflow:visible;filter:drop-shadow(0 0 3px rgba(220,245,255,.8));opacity:0">${pieces.map(pc => `<line x1="${CC[0]}" y1="${CC[1]}" x2="${pc.pl[1][0].toFixed(1)}" y2="${pc.pl[1][1].toFixed(1)}" stroke="rgba(240,252,255,.9)" stroke-width="1.6"/>`).join('')}</svg>`);
      logo = E.el(`<img data-asset="logo-amd" src="${E.asset('assets/logo-amd.png')}" style="position:absolute;left:${CAW / 2 - 105}px;top:${CAH / 2 - 25}px;width:210px;height:auto;opacity:0">`);
      caseG.append(caseSvg, caseGlow, caseFront, logo, seams);
      const pcs = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
      pieces.forEach(pc => {
        const el = E.el(`<div class="abs" style="left:${CAX - CAW / 2}px;top:${CAY - CAH / 2}px;width:${CAW}px;height:${CAH}px;clip-path:polygon(${pc.pl.map(q => `${q[0].toFixed(1)}px ${q[1].toFixed(1)}px`).join(',')});background:linear-gradient(135deg,rgba(215,242,250,.34),rgba(190,230,240,.10) 50%,rgba(215,242,250,.26));box-shadow:inset 0 0 0 2px rgba(236,250,255,.6);transform-origin:${pc.cx.toFixed(1)}px ${pc.cy.toFixed(1)}px;opacity:0"></div>`);
        pieceEls.push(el); pcs.append(el);
      });
      bridge = E.el(`<div class="abs" data-asset="light-bridge" style="left:${CHX2 + CHS / 2}px;top:${CHY - 3}px;width:${CAX - CAW / 2 - CHX2 - CHS / 2}px;height:6px;border-radius:3px;background:linear-gradient(90deg,rgba(200,240,255,.9),rgba(176,124,255,1));box-shadow:0 0 12px rgba(176,124,255,.7),0 0 30px rgba(176,124,255,.35);transform-origin:0 50%;opacity:0"></div>`);
      butEl = word('BUT'); butEl.dataset.asset = 'but-type'; butEl.style.opacity = 0;
      pkEl = word('PICKED'); pkEl.dataset.asset = 'picked-type'; pkEl.style.opacity = 0;
      world.append(gEl, chip, tag, bridge, caseG, pcs, butEl, pkEl);
      content.append(world);
      // the foreground shard that wipes the hook away
      wipe = E.el(`<svg class="abs" width="1080" height="1920" style="left:0;top:0;overflow:visible"><defs><linearGradient id="gp-wg" x1="0" y1="0" x2="1" y2=".2"><stop offset="0" stop-color="rgb(22,36,42)" stop-opacity=".97"/><stop offset=".22" stop-color="rgb(70,104,114)" stop-opacity=".9"/><stop offset=".34" stop-color="rgb(190,228,236)" stop-opacity=".62"/><stop offset=".42" stop-color="rgb(60,92,102)" stop-opacity=".92"/><stop offset=".7" stop-color="rgb(26,42,48)" stop-opacity=".95"/><stop offset=".86" stop-color="rgb(110,150,160)" stop-opacity=".7"/><stop offset="1" stop-color="rgb(14,22,26)" stop-opacity=".97"/></linearGradient></defs><polygon class="b" fill="url(#gp-wg)" opacity=".86"/><polygon class="r1" fill="rgba(225,248,255,.16)" style="filter:blur(6px)"/><polygon class="r2" fill="rgba(225,248,255,.28)" style="filter:blur(2px)"/><line class="l1" stroke="rgba(236,250,255,.95)" stroke-width="6" style="filter:drop-shadow(0 0 10px rgba(200,240,255,.9))"/><line class="l2" stroke="rgba(236,250,255,.7)" stroke-width="3"/></svg>`);
      root.append(content, wipe);
      cam.append(root);
    },
    render(t) {
      const R = E.room, L = R.lamp(t), cz = t < T + .14 ? 0 : R.cam(t).z, s0 = F / (F - cz);
      world.style.transform = `scale(${s0.toFixed(4)})`;
      // lamp x in world px (inverse of the world scale about the VP)
      const lw = VPX + (L.x - VPX) / s0;

      // ---- the shard wipe (right → left): new scene only behind its trailing edge
      const wp = R.wipe(t), Lx = wp.Lx, Tx = wp.Tx;
      if (t < W1) {
        content.style.clipPath = `polygon(${(Tx + 140).toFixed(1)}px 0px,1400px 0px,1400px 1920px,${(Tx - 140).toFixed(1)}px 1920px,${(Tx + 95).toFixed(1)}px 905px,${(Tx + 40).toFixed(1)}px 760px)`;
        wipe.style.display = 'block';
        wipe.querySelector('.b').setAttribute('points', `${Lx + 140},0 ${Tx + 140},0 ${Tx + 40},760 ${Tx + 95},905 ${Tx - 140},1920 ${Lx - 140},1920`);
        wipe.querySelector('.r1').setAttribute('points', `${Lx + 300},0 ${Lx + 360},0 ${Lx + 90},1920 ${Lx + 30},1920`);
        wipe.querySelector('.r2').setAttribute('points', `${Lx + 470},0 ${Lx + 490},0 ${Lx + 230},1920 ${Lx + 210},1920`);
        const l1 = wipe.querySelector('.l1'), l2 = wipe.querySelector('.l2');
        [['x1', Lx + 140], ['y1', 0], ['x2', Lx - 140], ['y2', 1920]].forEach(([k, v]) => l1.setAttribute(k, v));
        [['x1', Tx + 140], ['y1', 0], ['x2', Tx + 40], ['y2', 760]].forEach(([k, v]) => l2.setAttribute(k, v));
      } else { content.style.clipPath = 'none'; wipe.style.display = 'none' }

      // ---- GOOGLE: dark until the lamp reaches it, pinned, then falls into the dark before BUT
      {
        const out = exitE(P(t, GOUT, GOUT + .13)), sc = GSC * (1 - .1 * out);
        place(gEl, 478, GY, sc);
        const edge = t < tG + .25 ? local(lw - 60, 478, sc) : 1e5;
        gEl.style.backgroundImage = R.litBg({ edge, lx: local(lw, 478, sc), spec: .35, pal: R.pal.NEUT, veil: .92 });
        const litK = fade(P(t, tG, tG + .3));
        gEl.style.filter = `${R.bloomCool(litK)}${out > .01 ? ` blur(${(10 * out).toFixed(2)}px)` : ''}`;
        gEl.style.opacity = (1 - out).toFixed(3); gEl.style.display = out >= 1 ? 'none' : 'block';
      }
      // ---- OWN · AI · CHIPS
      [tOWN, tAI, tCH].forEach((tw, i) => {
        const o = lineEls[i], u = t - tw, out = exitE(P(t, GOUT + .02 + [0, .012, .022][i], GOUT + .15 + [0, .012, .022][i]));
        if (u < 0 || out >= 1) { o.el.style.opacity = 0; return }
        const k = blurE(P(u, 0, .13));
        o.el.style.opacity = (fade(P(u, 0, .07)) * (1 - out)).toFixed(3);
        o.el.style.transform = `scale(${(lerp(1.08, 1, soft(P(u, 0, .2))) * (1 - .1 * out)).toFixed(4)})`;
        o.el.style.backgroundImage = R.litBg({ edge: u < .2 ? lerp(-30, o.w + 60, ease(P(u, 0, .18))) : 1e5, spec: 0, pal: R.pal.WARM, veil: .85 });
        o.el.style.filter = `blur(${(12 * (1 - k) + 10 * out).toFixed(2)}px) ${R.bloomWarm(.7)}`;
      });
      // ---- the chip: out of the room's depth into focus; cores wake on "chips"; slides left on "still"
      {
        const ka = heavy(P(t, tMK - .02, tMK + .48)), z = lerp(2400, 0, ka), r = (F - cz) / (F + z - cz) / ((F - cz) / (F - cz));
        const slide = (CHX2 - CHX) * heavy(P(t, tST + .02, tST + .38));
        chip.style.opacity = t < tMK - .02 ? 0 : fade(P(t, tMK - .02, tMK + .12)).toFixed(3);
        chip.style.transform = `scale(${r.toFixed(4)}) translate(${slide.toFixed(1)}px,0px)`;
        const dim = t > GOUT && t < tST + .1 ? .72 + .28 * fade(P(t, tST - .05, tST + .1)) + .28 * (1 - fade(P(t, GOUT, GOUT + .12))) : 1;
        chip.style.filter = `blur(${Math.min(14, z * .006).toFixed(2)}px) brightness(${Math.min(1, dim).toFixed(3)})`;
        chip.querySelector('.sp').firstChild.style.transform = `translateX(${(lw - (CHX + slide - CHS / 2) + 20).toFixed(1)}px) rotate(20deg)`;
        cores.forEach((cc, i) => {
          const u = t - tCH - cc.d, on = fade(P(u, 0, .1)), hot = 1 - fade(P(u, .1, .45)), sh = .06 * Math.sin(t * 4.3 + i * 1.7);
          const a = u < 0 ? .1 : .1 + .38 * on + .42 * on * hot + sh * on;
          cc.el.style.background = `linear-gradient(160deg,rgba(225,248,255,${Math.min(1, a * 1.15).toFixed(3)}),rgba(150,205,225,${(a * .75).toFixed(3)}))`;
          cc.el.style.boxShadow = `inset 0 0 0 1px rgba(200,235,245,${(.22 + .4 * on).toFixed(3)}),0 0 ${(18 * on * (.4 + hot)).toFixed(1)}px rgba(170,220,235,${(.55 * on).toFixed(3)})`;
        });
      }
      // ---- BUT
      if (t >= tBUT && t < BUTOUT + .15) {
        const u = t - tBUT, kin = land(P(u, 0, .13)), out = exitE(P(t, BUTOUT, BUTOUT + .13)), sc = BUTSC * lerp(1.6, 1, kin) * (1 - .1 * out);
        place(butEl, 478, BUTY, sc);
        butEl.style.opacity = (fade(P(u, 0, .05)) * (1 - out)).toFixed(3);
        butEl.style.backgroundImage = R.litBg({ lx: local(lw, 478, sc), spec: .3, pal: R.pal.WARM });
        butEl.style.filter = `blur(${(6 * (1 - blurE(P(u, 0, .07))) + 10 * out).toFixed(2)}px) ${R.bloomWarm(1 + .3 * Math.exp(-u / .15))}`;
      } else butEl.style.opacity = 0;
      // ---- tag
      if (t >= tST + .12) {
        const u = t - tST - .12, k = soft(P(u, 0, .27));
        css(tag, { opacity: fade(P(u, 0, .13)).toFixed(3), transform: `translate(-50%,-50%) scale(${lerp(.92, 1, k).toFixed(4)})`, filter: `blur(${(10 * (1 - blurE(P(u, 0, .13)))).toFixed(2)}px)` });
      } else tag.style.opacity = 0;
      // ---- the vitrine re-forms (nine pieces home), heals, then AMD drops in and it lights jade
      const rr = (F - cz) / (F + CAD - cz), caseOn = t >= tST;
      caseG.style.display = caseOn ? 'block' : 'none';
      if (caseOn) {
        const heal = fade(P(t, ASM - .04, ASM + .1)), amdK = fade(P(t, tAM + .08, tAM + .4));
        caseFront.style.opacity = heal.toFixed(3);
        seams.style.opacity = (heal * (1 - fade(P(t, ASM + .1, ASM + .5)))).toFixed(3);
        const bk = (x, y) => [VPX - (CAX - CAW / 2) + (x + CAX - CAW / 2 - VPX) * rr, VPY - (CAY - CAH / 2) + (y + CAY - CAH / 2 - VPY) * rr];
        const fc = [[0, 0], [CAW, 0], [CAW, CAH], [0, CAH]], bc = fc.map(q => bk(...q));
        const col = `${Math.round(lerp(230, 53, amdK))},${Math.round(lerp(246, 245, amdK))},${Math.round(lerp(250, 160, amdK))}`;
        caseSvg.innerHTML = `<polygon points="${[fc[3], fc[2], bc[2], bc[3]].map(q => q.join(',')).join(' ')}" fill="rgba(200,235,245,${(.06 * heal).toFixed(3)})"/>` +
          `<polygon points="${bc.map(q => q.join(',')).join(' ')}" fill="rgba(10,16,20,${(.25 * heal).toFixed(3)})" stroke="rgba(${col},${(.22 * heal).toFixed(3)})" stroke-width="2"/>` +
          fc.map((q, i) => `<line x1="${q[0]}" y1="${q[1]}" x2="${bc[i][0].toFixed(1)}" y2="${bc[i][1].toFixed(1)}" stroke="rgba(${col},${(.4 * heal).toFixed(3)})" stroke-width="2"/>`).join('') +
          `<rect x="1" y="1" width="${CAW - 2}" height="${CAH - 2}" fill="none" stroke="rgba(${col},${((.55 + .35 * amdK) * heal).toFixed(3)})" stroke-width="2" rx="2"/>`;
        caseSvg.style.filter = amdK > .01 ? `drop-shadow(0 0 ${(6 * amdK).toFixed(1)}px rgba(176,124,255,${(.8 * amdK).toFixed(3)})) drop-shadow(0 0 ${(22 * amdK).toFixed(1)}px rgba(176,124,255,${(.45 * amdK).toFixed(3)}))` : 'none';
        caseGlow.style.opacity = (amdK * (.85 + .15 * Math.sin(t * 5.1))).toFixed(3);
        caseG.style.transform = `scale(${((F - cz) / (F - cz)).toFixed(4)})`;
        // the AMD mark drops in
        if (t >= tAM) {
          const u = t - tAM, k = land(P(u, 0, .2));
          css(logo, { opacity: fade(P(u, 0, .08)).toFixed(3), transform: `translateY(${lerp(-70, 0, k).toFixed(1)}px)`, filter: `brightness(0) invert(1) blur(${(6 * (1 - blurE(P(u, 0, .14)))).toFixed(2)}px) ${R.bloomJade(.55 * amdK + .2)}` });
        } else logo.style.opacity = 0;
      }
      pieces.forEach((pc, i) => {
        const el = pieceEls[i];
        if (t < pc.t0 || t > ASM + .12) { el.style.opacity = 0; return }
        const k = heavy(P(t, pc.t0, pc.t0 + .36)), m = 1 - k;
        const z = pc.z * m, den = F + z - cz, ss = (F - cz) / Math.max(200, den);
        const wx = CAX - CAW / 2 + pc.cx + pc.dir[0] * pc.d * m, wy = CAY - CAH / 2 + pc.cy + pc.dir[1] * pc.d * m;
        const sx = VPX + (wx - VPX) * ss, sy = VPY + (wy - VPY) * ss;
        css(el, { opacity: (fade(P(t, pc.t0, pc.t0 + .08)) * (1 - fade(P(t, ASM, ASM + .12)))).toFixed(3),
          transform: `translate(${(sx - (CAX - CAW / 2 + pc.cx)).toFixed(1)}px,${(sy - (CAY - CAH / 2 + pc.cy)).toFixed(1)}px) scale(${ss.toFixed(4)}) perspective(900px) rotateX(${(pc.rx * m).toFixed(1)}deg) rotateY(${(pc.ry * m).toFixed(1)}deg) rotateZ(${(pc.rz * m).toFixed(1)}deg)`,
          filter: `blur(${Math.min(16, Math.abs(z) * .014).toFixed(1)}px) brightness(${(1 + .8 * Math.pow(Math.max(0, Math.cos(pc.rx * m * .05 + i)), 10)).toFixed(3)})` });
      });
      // ---- PICKED, the bridge
      if (t >= tPK && t < PKOUT + .15) {
        const u = t - tPK, kin = land(P(u, 0, .14)), out = exitE(P(t, PKOUT, PKOUT + .14)), sc = PKSC * lerp(1.25, 1, kin) * (1 - .1 * out);
        place(pkEl, 478, PKY, sc);
        pkEl.style.opacity = (fade(P(u, 0, .06)) * (1 - out)).toFixed(3);
        pkEl.style.backgroundImage = R.litBg({ edge: u < .2 ? local(lerp(60, 1000, ease(P(u, 0, .17))), 478, sc) : 1e5, lx: local(lw, 478, sc), spec: .35, pal: R.pal.NEUT });
        pkEl.style.filter = `blur(${(10 * (1 - blurE(P(u, 0, .14))) + 10 * out).toFixed(2)}px) ${R.bloomCool(1)}`;
      } else pkEl.style.opacity = 0;
      if (t >= tAM + .3) {
        const k = land(P(t, tAM + .3, tAM + .6));
        css(bridge, { opacity: (.75 + .25 * Math.sin((t - tAM) * 6.2)).toFixed(3), transform: `scaleX(${k.toFixed(4)})` });
      } else bridge.style.opacity = 0;
    },
  };
});
