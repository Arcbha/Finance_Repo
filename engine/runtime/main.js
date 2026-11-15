// Builds scenes from build/timeline.json and exposes window.render(t), window.mb(t), window.DUR, window.EVENTS, window.ready.
// A scene is one layer + one camera. Card-family shots (StatCard → LinkLine → EntityCard → HeroObject) continue the
// previous scene when they come in by morph (or with no transition); everything else starts a new scene.
'use strict';
const JOINS = { StatCard: ['OpeningFigure'], LinkLine: ['StatCard', 'EntityCard'], EntityCard: ['LinkLine', 'StatCard'], HeroObject: ['EntityCard', 'StatCard'] };

window.ready = (async () => {
  const reel = new URLSearchParams(location.search).get('reel');
  const tl = E.tl = await (await fetch(reel + '/build/timeline.json', { cache: 'no-store' })).json();
  E.asset = p => reel + '/' + p;
  // theme: tokens → CSS custom properties (arrays become --name0, --name1 …) and E.T for canvas drawing
  E.T = tl.theme || { name: 'launch', ...(await (await fetch('../themes.json', { cache: 'no-store' })).json()).launch };
  for (const [k, v] of Object.entries(E.T)) {
    if (Array.isArray(v)) v.forEach((x, i) => document.documentElement.style.setProperty(`--${k}${i}`, x));
    else if (typeof v === 'string') document.documentElement.style.setProperty(`--${k}`, v);
  }
  window.DUR = tl.duration;

  // engine libraries a reel opts into (shotlist.libs → three, gsap, lottie) and files it preloads (engine/runtime/libs.js)
  await E.loadLibs(tl.libs || [], tl.preload || {}, reel);

  // reel-local shots (studio/reels/<slug>/shots/<Type>.js): written for this reel by the director; same contract as engine shots
  for (const name of tl.localFiles || tl.localShots || []) await new Promise((ok, bad) => {
    const s = document.createElement('script'); s.src = reel + '/shots/' + name + '.js'; s.onload = ok;
    s.onerror = () => bad(new Error('reel shot failed to load: ' + name)); document.body.appendChild(s);
  });

  // reel background: a reel-local painter replaces the canvas gradient (E.background(name, {build(el), render(el, t)}))
  if (tl.background && E.backgrounds[tl.background]) {
    const bgEl = $('bgbase'), def = E.backgrounds[tl.background]; def.build && def.build(bgEl);
    E.bg = t => def.render(bgEl, t);
  }

  const scenes = [];
  tl.shots.forEach((s, i) => {
    const prev = tl.shots[i - 1];
    const join = prev && (JOINS[s.type] || []).includes(prev.type) && (!s.in || s.in === 'morph');
    if (!join) {
      const layer = E.el('<div class="layer"><div class="cam"></div></div>');
      $('scenes').appendChild(layer);
      scenes.push({ layer, cam: layer.firstChild, shots: [], keys: [], camMods: [], fade: [] });
    }
    scenes[scenes.length - 1].shots.push(i);
  });

  const ctxs = [];
  for (const sc of scenes) {
    sc.camFn = t => { let c = sc.keys.length ? E.cam(sc.keys, t) : [478, 860, 1]; for (const m of sc.camMods) c = m(t, c); return c };
    for (const i of sc.shots) {
      const s = tl.shots[i], fac = E.shots[s.type];
      if (!fac) throw new Error('unknown shot type ' + s.type);
      const ctx = { ...s, uid: 's' + i + '_', prev: ctxs[i - 1], next: tl.shots[i + 1], scene: sc, layer: sc.layer, cam: sc.cam, camAt: t => sc.camFn(t),
        first: sc.shots[0] === i, last: sc.shots[sc.shots.length - 1] === i };
      ctxs.push(ctx);
      const mod = ctx.mod = fac(ctx);
      mod.build && mod.build();
      sc.keys.push(...(mod.keys || []));
      sc.fade.push(...(ctx.fadeEls || []));
      if (mod.z) sc.layer.style.zIndex = mod.z;
      E.fast.push(...(mod.fast || [])); E.capModes.push(...(mod.capModes || [])); E.cursorSegs.push(...(mod.cursor || []));
      E.events.push(...(mod.events || []).filter(x => typeof x === 'number'));
    }
    sc.keys.sort((a, b) => a[0] - b[0]);
    const w = sc.shots.map(i => ctxs[i].mod.win);
    sc.win = [Math.min(...w.map(x => x[0])), Math.max(...w.map(x => x[1]))];
    const last = sc.shots[sc.shots.length - 1], nx = tl.shots[last + 1];
    sc.handoff = !!(nx && (tl.localShots || []).includes(nx.type) && !(tl.localShots || []).includes(tl.shots[last].type));
  }
  // a render on estimated timings is a visual preview — stamp every frame so it can't be published by mistake
  if (tl.timingsSource === 'estimate') $('stage').appendChild(E.el(`<div style="position:absolute;left:24px;top:24px;z-index:60;padding:8px 16px;border-radius:999px;background:rgba(13,18,34,.72);color:#fff;font:600 22px Inter,sans-serif;letter-spacing:.08em">PREVIEW · ESTIMATED TIMING</div>`));
  for (const m of tl.moves || []) { E.fast.push(...E.moveFast(m)); E.events.push(m.at) }
  for (const b of tl.broll || []) { E.events.push(...b.at); E.fast.push(...b.at.map(a => [a - 0.02, a + 0.16])) }
  for (const g of tl.ghosts || []) { E.events.push(g.in); if (g.band) E.capModes.push([g.in - 0.1, g.out + 0.3, 'blue']) }   // captions read on the band
  window.EVENTS = [...new Set(E.events.map(x => Math.round(x * 1000) / 1000))].sort((a, b) => a - b);

  // camera v2: a full-frame B-roll that ends on a shot change hands straight to the new shot — the scene it covered is
  // gone once the photo starts to lift (ai-credit-spreads: the old card faded behind the new one, two cards stacked)
  const covered = E.tl.camera === 'v2' ? (tl.broll || []).filter(b => b.kind === 'full').flatMap(b => {
    const cut = tl.shots.find(x => Math.abs(x.at.in - b.out) < 0.15 && x.at.in > b.at[0]); if (!cut) return [];
    return scenes.filter(sc => sc.win[0] < b.at[0] && sc.win[1] > b.out && !sc.shots.some(i => tl.shots[i].at.in >= b.out - 0.15)).map(sc => ({ sc, from: b.out - 0.02 }));
  }) : [];
  window.render = t => {
    E.frame = {};
    for (const c of ctxs) c.mod.always && c.mod.always(t);
    for (const sc of scenes) {
      const on = t >= sc.win[0] && t < sc.win[1] && !covered.some(c => c.sc === sc && t >= c.from); E.show(sc.layer, on); if (!on) continue;
      E.setCam(sc.cam, sc.camFn(t));
      for (const i of sc.shots) ctxs[i].mod.render(t);
      // library shots only know how to hand over to library shots; before a reel-local shot, focus-pull out over the window's tail
      if (sc.handoff) { const k = E.P(t, sc.win[1] - 0.42, sc.win[1]); if (k > 0) E.css(sc.layer, { opacity: String((+sc.layer.style.opacity || 1) * (1 - k)), filter: `blur(${k * 16}px)` }) }
    }
    if (E.bg) E.bg(t);
    E.broll(t); E.rig(t); E.ghost(t); E.blueField(t); E.cursor(t); E.caps(t);
  };
  window.mb = t => E.fast.some(([a, b]) => t >= a && t <= b) ? 6 : 1;

  await document.fonts.load("italic 100px 'Instrument Serif'");   // subtitle play builds its cues lazily — load the serif up front
  await document.fonts.ready;
  await Promise.all([...document.images].map(im => im.decode().catch(() => { throw new Error('image failed to load: ' + im.src) })));
  window.render(0);
  return true;
})();
