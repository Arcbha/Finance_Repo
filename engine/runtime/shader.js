// engine/runtime/shader.js — procedural grounds and textures drawn by the GPU (editor 2026-11-30: "Figure out more ways to do this
// than more SVG"). Materials a hand-written SVG can't make: marbled ink, paper fibre, relief terrain, flow lines, risograph, linocut.
// Deterministic (a seed, no clock). Colours only from color.json tokens (iron gate). E-077, studio/MEDIA.md § Shaders.
//
//   <canvas id="bg" width="1080" height="1350" style="position:absolute;inset:0"></canvas>
//   <script src="/engine/runtime/shader.js"></script>
//   <script> Shader.paint(document.getElementById('bg'), 'marble', { colors: [C.ground[0], C.accent, C.type], seed: 7, scale: 2.2 }); </script>
//
// Presets: marble · paper · terrain · flow · riso · linocut. Add your own with Shader.paint(canvas, { frag: '…GLSL…' }, opts).
(function () {
  const HEAD = `precision highp float; uniform vec2 R; uniform float S, K; uniform vec3 C0, C1, C2, C3;
  float h(vec2 p){ p = fract(p*vec2(123.34, 456.21) + S*0.137); p += dot(p, p+45.32); return fract(p.x*p.y); }
  float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
    return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
  float fbm(vec2 p){ float v=0., a=.5; for(int i=0;i<6;i++){ v+=a*n(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return v; }
  vec3 ramp(float t){ return t<.5 ? mix(C0,C1,t*2.) : mix(C1,C2,(t-.5)*2.); }
  `;
  const P = {
    // marbled endpaper: domain-warped ink bands
    marble: `void main(){ vec2 u=gl_FragCoord.xy/R.y*K; vec2 q=vec2(fbm(u),fbm(u+5.2)); vec2 r=vec2(fbm(u+4.*q+1.7),fbm(u+4.*q+9.2));
      float v=fbm(u+4.*r); float b=sin(v*18.+q.x*6.)*.5+.5; gl_FragColor=vec4(mix(ramp(v), C3, smoothstep(.92,.99,b)*.6),1.); }`,
    // paper: fibres + tooth, a ground with material
    paper: `void main(){ vec2 u=gl_FragCoord.xy; float f=fbm(u*vec2(.004,.03)*K)*.6+fbm(u*.09)*.25+h(u)*.15;
      gl_FragColor=vec4(mix(C0, C1, smoothstep(.35,.85,f)*.18),1.); }`,
    // relief terrain: hill-shaded height field (maps, "the lay of the land")
    terrain: `void main(){ vec2 u=gl_FragCoord.xy/R.y*K; float e=.002; float z=fbm(u), zx=fbm(u+vec2(e,0)), zy=fbm(u+vec2(0,e));
      vec3 nn=normalize(vec3((z-zx)/e*.9,(z-zy)/e*.9,1.)); float l=clamp(dot(nn,normalize(vec3(-.6,.6,.7))),0.,1.);
      gl_FragColor=vec4(mix(ramp(smoothstep(.25,.75,z)), C3, (1.-l)*.7),1.); }`,
    // flow: streamlines along a curl-ish field (money moving, trade lanes)
    flow: `void main(){ vec2 u=gl_FragCoord.xy/R.y*K; vec2 p=u; float acc=0.;
      for(int i=0;i<32;i++){ float a=fbm(p*.7)*6.283; p+=vec2(cos(a),sin(a))*.012; acc+=step(.82,h(floor(p*90.))); }
      float s=smoothstep(.05,.22,acc/32.); gl_FragColor=vec4(mix(C0, C1, s*.85),1.); }`,
    // riso: two inks, halftone dots of a soft field, misregistered, grain
    riso: `void main(){ vec2 u=gl_FragCoord.xy; float f=fbm(u/R.y*K); float d=11.;
      vec2 c=mod(u,d)-d*.5; float dot1=step(length(c), d*.5*sqrt(f));
      vec2 c2=mod(u+vec2(2.,1.),d)-d*.5; float dot2=step(length(c2), d*.5*sqrt(1.-f));
      vec3 col=C0; col=mix(col,C1,dot1*.9); col=mix(col,C2,dot2*.55); col*=.94+.06*h(u); gl_FragColor=vec4(col,1.); }`,
    // linocut: posterised field with carved hatch strokes
    linocut: `void main(){ vec2 u=gl_FragCoord.xy; float f=fbm(u/R.y*K); float lv=floor(f*4.)/3.;
      float hatch=step(.5, fract((u.x+u.y*.35)/9. + f*2.)); float carve=step(lv,.34)*hatch;
      gl_FragColor=vec4(mix(mix(C0,C1,lv), C2, carve),1.); }`,
  };
  const rgb = c => { const x = (c || '#808080').replace('#', ''); return [0, 2, 4].map(i => parseInt(x.slice(i, i + 2), 16) / 255); };
  function paint(cv, preset, o = {}) {
    const gl = cv.getContext('webgl', { preserveDrawingBuffer: true });
    if (!gl) throw new Error('shader: no WebGL');
    const frag = HEAD + (typeof preset === 'string' ? P[preset] : preset.frag);
    if (!frag) throw new Error(`shader: unknown preset ${preset} — ${Object.keys(P).join(', ')}`);
    const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x);
      if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec2 p; void main(){ gl_Position=vec4(p,0.,1.); }'));
    gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, frag)); gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const c = o.colors || [];
    gl.uniform2f(gl.getUniformLocation(pr, 'R'), cv.width, cv.height);
    gl.uniform1f(gl.getUniformLocation(pr, 'S'), o.seed ?? 1); gl.uniform1f(gl.getUniformLocation(pr, 'K'), o.scale ?? 2);
    ['C0', 'C1', 'C2', 'C3'].forEach((k, i) => gl.uniform3fv(gl.getUniformLocation(pr, k), rgb(c[i] || c[c.length - 1])));
    gl.viewport(0, 0, cv.width, cv.height); gl.drawArrays(gl.TRIANGLES, 0, 3);
    return cv;
  }
  window.Shader = { paint, presets: Object.keys(P) };
})();
