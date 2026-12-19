// @shot {"props": [], "anchors": ["in"]}
'use strict';
E.shot('LibsDemo', ctx => {
  const T0 = ctx.at.in, N = ctx.next ? ctx.next.at.in : ctx.at.end;
  let g, mesh, pts, emit, tl, word, L, lot;
  return {
    win: [T0, N],
    build() {
      g = E.gl({ parent: ctx.layer, camera: [0, 0, 12], bloom: { strength: .7, radius: .5, threshold: .75 }, grain: .3, vignette: [1, 1.1], env: true });
      const T = g.THREE;
      mesh = new T.Mesh(new g.X.RoundedBoxGeometry(3, 3, 3, 6, .35), new T.MeshStandardMaterial({ color: 0xffb627, metalness: .9, roughness: .25 }));
      g.scene.add(mesh, new T.DirectionalLight(0xffffff, 2));
      emit = E.emitter({ seed: 3, n: 300, from: [T0 + .5, T0 + 1.5], origin: [0, 0, 0], dir: [0, 1, 0], speed: [3, 8], spread: 1.2, gravity: [0, -6, 0], life: 1.5 });
      pts = new T.Points(new T.BufferGeometry(), new T.PointsMaterial({ color: 0xfff1c0, size: .08 }));
      pts.geometry.setAttribute('position', new T.BufferAttribute(new Float32Array(900), 3)); g.scene.add(pts);
      word = E.el('<div class="abs d" style="left:90px;top:300px;font:800 140px Unbounded;color:#fff;z-index:5">BOOM</div>'); ctx.layer.appendChild(word);
      const split = SplitText.create(word, { type: 'chars' });
      tl = E.gsapTL(); tl.from(split.chars, { yPercent: 120, opacity: 0, rotate: 12, stagger: .05, duration: .6, ease: 'expo.out' }, T0 + .2);
      const sp = E.springEase({ stiffness: 220, damping: 14 });
      tl.fromTo(word, { scale: .6 }, { scale: 1, duration: sp.dur, ease: sp.ease }, T0 + .2);
      lot = E.el('<div class="abs" style="left:340px;top:1300px;width:400px;height:400px;z-index:6"></div>'); ctx.layer.appendChild(lot);
      L = E.lottie(lot, 'dot');
    },
    render(t) {
      const k = t - T0;
      mesh.rotation.set(k * .6, k * .9, 0);
      const a = pts.geometry.attributes.position.array; a.fill(0); emit(t).forEach((p, i) => { a[i * 3] = p.x; a[i * 3 + 1] = p.y; a[i * 3 + 2] = p.z }); pts.geometry.attributes.position.needsUpdate = true;
      g.draw(t); E.seek(tl, t); L.at(k);
    },
  };
});
