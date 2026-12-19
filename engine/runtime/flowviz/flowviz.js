/* flowviz — flow charts (Sankey family) with drifting dash particles, for 9:16 reels.
 * Spec: engine/FLOWVIZ.md. Design space is 720x1280 px; the capture scales it ×1.5 to 1080x1920.
 * Everything is a pure function of the frame number (no Math.random, no clocks): frame 0 == frame N,
 * so the clip loops without a seam.
 */
(function () {
  "use strict";
  const W = 720, H = 1280;

  // ---------- themes (type ladders measured off the references) ----------
  const THEMES = {
    times: {
      title:    { f: "FV Times", w: 700, s: 40.3, lh: 1.08 },
      subtitle: { f: "FV Times", w: 400, s: 16.1, i: 1, lh: 1.25 },
      valueXL:  { f: "FV Times", w: 700, s: 33.5, lh: 1.05 },
      value:    { f: "FV Times", w: 700, s: 17.2, lh: 1.2 },
      valueL:   { f: "FV Times", w: 700, s: 24, lh: 1.1 },
      name:     { f: "FV Times", w: 700, s: 13.3, lh: 1.2 },
      nameL:    { f: "FV Times", w: 700, s: 15.3, lh: 1.2 },
      nameXL:   { f: "FV Times", w: 700, s: 16, lh: 1.25 },
      note:     { f: "FV Times", w: 400, s: 11.5, i: 1, lh: 1.3 },
      hub:      { f: "FV Times", w: 700, s: 24, lh: 1.1 },
      hubNote:  { f: "FV Times", w: 400, s: 12.1, i: 1, lh: 1.3 },
      axis:     { f: "FV Times", w: 700, s: 16, lh: 1.1 },
      takeaway: { f: "FV Times", w: 700, s: 20.1, lh: 1.2 },
      source:   { f: "FV Times", w: 400, s: 10, i: 1, lh: 1.3 },
      brandA:   { f: "FV Times", w: 700, s: 9.5, lh: 1.2 },
      brandL:   { f: "FV Times", w: 700, s: 22, lh: 1 },
    },
    lora: {
      title:    { f: "FV Lora", w: 700, s: 45, lh: 1.08 },
      subtitle: { f: "FV Lora", w: 400, s: 14.5, i: 1, lh: 1.3 },
      valueXL:  { f: "FV Inter", w: 700, s: 24, lh: 1.1 },
      value:    { f: "FV Lora", w: 700, s: 12.5, lh: 1.2 },
      valueL:   { f: "FV Lora", w: 700, s: 17, lh: 1.15 },
      name:     { f: "FV Lora", w: 700, s: 10.5, lh: 1.25 },
      nameXL:   { f: "FV Inter", w: 600, s: 13, lh: 1.2 },
      note:     { f: "FV Inter", w: 400, s: 11, lh: 1.3 },
      hub:      { f: "FV Inter", w: 700, s: 19, lh: 1.1 },
      hubNote:  { f: "FV Inter", w: 500, s: 11.5, lh: 1.3 },
      axis:     { f: "FV Lora", w: 700, s: 18, lh: 1.1 },
      takeaway: { f: "FV Lora", w: 700, s: 18.5, lh: 1.2 },
      source:   { f: "FV Lora", w: 400, s: 8.5, i: 1, lh: 1.3 },
      brandA:   { f: "FV Lora", w: 700, s: 9.5, lh: 1.2 },
      brandL:   { f: "FV Lora", w: 700, s: 22, lh: 1 },
    },
  };

  // ---------- small helpers ----------
  function mulberry(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hashStr(s) { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
  function hex(c) { c = c.replace("#", ""); if (c.length === 3) c = c.split("").map((x) => x + x).join(""); return [0, 2, 4].map((i) => parseInt(c.substr(i, 2), 16)); }
  function rgba(rgb, a) { return `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${a})`; }

  let SPEC, TH, PAL, COLS = {}, NODES = {}, LINKS = [], PARTS = [];
  const textLayer = () => document.getElementById("text");

  function color(key, part) {
    // key → palette entry {bar, band, dash}, or a literal hex (neutral ink etc.)
    if (!key) return PAL.ink;
    if (key.startsWith && key.startsWith("#")) return key;
    const e = PAL[key];
    if (!e) throw new Error("flowviz: colour '" + key + "' not in palette");
    if (typeof e === "string") return e;
    return e[part || "bar"];
  }

  function styleCss(name, over) {
    const st = Object.assign({}, TH[name] || TH.name, (SPEC.styles || {})[name] || {}, over || {});
    let css = `font-family:'${st.f}',serif;font-weight:${st.w};font-size:${st.s}px;line-height:${st.lh};`;
    if (st.i) css += "font-style:italic;";
    if (st.ls) css += `letter-spacing:${st.ls}px;`;
    return css;
  }

  // a label is a list of lines; a line is a list of runs {t, s, c, img, gap}
  function labelHtml(label, align) {
    if (!label) return "";
    if (typeof label === "string") label = [[{ t: label, s: "name" }]];
    return label.map((line) => {
      if (!Array.isArray(line)) line = [line];
      const runs = line.map((r, i) => {
        if (r.img) return `<img class="flag" src="${r.img}" style="width:${r.size || 11}px;height:${r.size || 11}px;margin:0 ${r.gap == null ? 4 : r.gap}px;">`;
        const c = r.c ? color(r.c, r.cp || "bar") : PAL.ink;
        const ml = i > 0 ? `margin-left:${r.gap == null ? 7 : r.gap}px;` : "";
        let t = r.t;
        if (r.hl) t = `<span class="hl" style="background:linear-gradient(transparent ${r.hlFrom || 52}%, ${color(r.hl)} ${r.hlFrom || 52}%);">${t}</span>`;
        return `<span style="${styleCss(r.s || "name", r.o)}color:${c};${ml}${r.dy ? `position:relative;top:${r.dy}px;` : ""}">${t}</span>`;
      }).join("");
      const lineStyle = `display:flex;align-items:baseline;justify-content:${align === "center" ? "center" : align === "right" ? "flex-end" : "flex-start"};${line.mt ? `margin-top:${line.mt}px;` : ""}`;
      return `<div style="position:static;${lineStyle}">${runs}</div>`;
    }).join("");
  }

  function addText(html, css) {
    const d = document.createElement("div");
    d.innerHTML = html;
    d.style.cssText = css || "";
    textLayer().appendChild(d);
    return d;
  }

  // ---------- layout ----------
  function measureLabel(label, align) {
    const d = addText(labelHtml(label, align), "left:0;top:0;visibility:hidden;");
    const r = { w: d.offsetWidth, h: d.offsetHeight, el: d };
    return r;
  }

  function layoutColumns() {
    const hz = SPEC.orientation !== "v";
    for (const c of SPEC.columns) COLS[c.id] = Object.assign({ thick: 9, gap: 10, align: "center", nodes: [] }, c);
    for (const n of SPEC.nodes) {
      const nn = Object.assign({ in: [], out: [] }, n);
      nn.size = n.value * SPEC.scale;
      NODES[n.id] = nn;
      COLS[n.col].nodes.push(nn);
    }
    // pre-measure labels that sit beside the bar (they push nodes apart)
    for (const n of Object.values(NODES)) {
      if (n.label) {
        const side = n.labelSide || COLS[n.col].labelSide || "right";
        const m = measureLabel(n.label, side === "left" ? "right" : (side === "above" || side === "below") ? "center" : "left");
        n.lw = m.w; n.lh = m.h; m.el.remove();
      }
    }
    for (const c of Object.values(COLS)) {
      const ns = c.nodes;
      const total = ns.reduce((a, n) => a + n.size, 0);
      let gaps = ns.map((_, i) => (i === 0 ? 0 : (ns[i].gapBefore != null ? ns[i].gapBefore : c.gap)));
      if (c.align === "justify") {
        const free = (c.end - c.start) - total;
        gaps = ns.map((_, i) => (i === 0 ? 0 : free / (ns.length - 1)));
      }
      let p = 0;
      ns.forEach((n, i) => { p += gaps[i]; n.a0 = p; p += n.size; });
      const span = p;
      // label-driven spacing: centres at least labelMin (or label sizes) apart
      if (c.labelMin) {
        for (let i = 1; i < ns.length; i++) {
          const prev = ns[i - 1], cur = ns[i];
          const need = Math.max(c.labelMin, ((prev.lh || 0) + (cur.lh || 0)) / 2 + (c.labelGap || 2));
          const dist = (cur.a0 + cur.size / 2) - (prev.a0 + prev.size / 2);
          if (dist < need) { const push = need - dist; for (let j = i; j < ns.length; j++) ns[j].a0 += push; }
        }
      }
      const end = ns.length ? ns[ns.length - 1].a0 + ns[ns.length - 1].size : 0;
      let off;
      if (c.align === "start" || c.align === "justify") off = c.start;
      else if (c.align === "end") off = c.end - end;
      else off = (c.center != null ? c.center : (hz ? H / 2 : W / 2)) - end / 2;
      off += c.offset || 0;
      for (const n of ns) {
        n.a0 = n.at != null ? n.at : n.a0 + off;
        n.a1 = n.a0 + n.size;
        n.p0 = c.pos; n.p1 = c.pos + (n.thick != null ? n.thick : c.thick);
      }
      void span;
    }
  }

  function layoutLinks() {
    for (const l of SPEC.links) {
      const L = Object.assign({}, l);
      L.src = NODES[l.from]; L.tgt = NODES[l.to];
      if (!L.src || !L.tgt) throw new Error("flowviz: link " + l.from + "→" + l.to + " has an unknown node");
      L.w0 = l.value * SPEC.scale;
      L.w1 = (l.valueTo != null ? l.valueTo : l.value) * SPEC.scale;
      L.src.out.push(L); L.tgt.in.push(L);
      LINKS.push(L);
    }
    const mid = (n) => (n.a0 + n.a1) / 2;
    for (const n of Object.values(NODES)) {
      const outs = n.portOrder === "spec" ? n.out : n.out.slice().sort((a, b) => mid(a.tgt) - mid(b.tgt));
      const ins = n.portOrder === "spec" ? n.in : n.in.slice().sort((a, b) => mid(a.src) - mid(b.src));
      // ports are centred in the node when the links don't fill it (rank charts fill exactly)
      let ow = outs.reduce((a, l) => a + l.w0, 0), iw = ins.reduce((a, l) => a + l.w1, 0);
      let p = n.a0 + (n.size - ow) / 2;
      for (const l of outs) { l.s0 = p; l.s1 = p + l.w0; p += l.w0; }
      p = n.a0 + (n.size - iw) / 2;
      for (const l of ins) { l.t0 = p; l.t1 = p + l.w1; p += l.w1; }
    }
    for (const l of LINKS) {
      l.x0 = l.src.p1; l.x1 = l.tgt.p0;
      if (l.trim0) l.x0 += l.trim0;
      if (l.trim1) l.x1 -= l.trim1;
      l.colorKey = l.color || (l.src.hub ? l.tgt.color : l.src.color);
    }
  }

  // ---------- geometry of a band ----------
  // edge(s, k): point at parameter s∈[0,1] along the flow axis, k=0 top/left edge, 1 bottom/right edge
  function bez(p0, p1, s, curv) {
    // cubic ease between p0 and p1 along the cross axis, linear along the flow axis
    const c = curv;
    // Bernstein with control points at c and 1-c of the flow distance
    const u = s, mt = 1 - u;
    const bxs = [0, c, 1 - c, 1];
    const flow = mt * mt * mt * bxs[0] + 3 * mt * mt * u * bxs[1] + 3 * mt * u * u * bxs[2] + u * u * u * bxs[3];
    const cross = (mt * mt * mt + 3 * mt * mt * u) * p0 + (3 * mt * u * u + u * u * u) * p1;
    return [flow, cross];
  }
  function bandPoint(l, s, k) {
    const curv = l.curv != null ? l.curv : (SPEC.curvature != null ? SPEC.curvature : 0.5);
    const a = k === 0 ? l.s0 : l.s1, b = k === 0 ? l.t0 : l.t1;
    const [f, c] = bez(a, b, s, curv);
    const flow = l.x0 + (l.x1 - l.x0) * f;
    return SPEC.orientation === "v" ? [c, flow] : [flow, c];
  }

  // ---------- drawing ----------
  function setupCanvas(id) {
    const cv = document.getElementById(id);
    const dpr = window.devicePixelRatio || 1;
    cv.width = W * dpr; cv.height = H * dpr;
    const ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return ctx;
  }

  function bandFill(l) {
    const P = hex(color(l.colorKey, "band"));
    const a = SPEC.bandAlpha != null ? SPEC.bandAlpha : 0.8;
    if (a >= 1) return rgba(P, 1);
    const B = hex(PAL.bg);
    const F = [0, 1, 2].map((i) => Math.max(0, Math.min(255, Math.round(B[i] + (P[i] - B[i]) / a))));
    return rgba(F, a);
  }

  function drawStatic() {
    const ctx = setupCanvas("bands");
    const N = 48;
    for (const l of LINKS) {
      ctx.beginPath();
      for (let i = 0; i <= N; i++) { const [x, y] = bandPoint(l, i / N, 0); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      for (let i = N; i >= 0; i--) { const [x, y] = bandPoint(l, i / N, 1); ctx.lineTo(x, y); }
      ctx.closePath();
      ctx.fillStyle = bandFill(l);
      ctx.fill();
      if (SPEC.bandEdge) { ctx.strokeStyle = SPEC.bandEdge; ctx.lineWidth = SPEC.bandEdgeW || 1.2; ctx.stroke(); }
    }
    const hz = SPEC.orientation !== "v";
    for (const n of Object.values(NODES)) {
      if (n.bar === false) continue;
      const rect = (a0, a1, col) => {
        ctx.fillStyle = col;
        if (hz) ctx.fillRect(n.p0, a0, n.p1 - n.p0, a1 - a0); else ctx.fillRect(a0, n.p0, a1 - a0, n.p1 - n.p0);
      };
      if (n.segmented) {
        const ls = n.segmented === "out" ? n.out : n.in;
        for (const l of ls) { const a0 = n.segmented === "out" ? l.s0 : l.t0, a1 = n.segmented === "out" ? l.s1 : l.t1; rect(a0, a1, color(l.colorKey, "bar")); }
      } else rect(n.a0, n.a1, n.hub && !n.color ? PAL.hub || PAL.ink : color(n.color, "bar"));
    }
  }

  function buildParticles() {
    const P = Object.assign({ density: 1, speed: 32, len: 11, thick: 3, alpha: [0.55, 0.95], margin: 0.07, laps: null }, SPEC.particles || {});
    const T = SPEC.seconds;
    for (const l of LINKS) {
      if (l.particles === false) continue;
      const rnd = mulberry(hashStr(l.from + ">" + l.to + (SPEC.seed || "")));
      const flowLen = Math.abs(l.x1 - l.x0);
      const crossAvg = (l.w0 + l.w1) / 2;
      const area = flowLen * crossAvg;
      const count = Math.round(area / 520 * P.density * (l.density || 1));
      const pathLen = Math.hypot(flowLen, ((l.t0 + l.t1) - (l.s0 + l.s1)) / 2) || flowLen;
      const laps = Math.max(1, Math.round((P.speed * (l.speed || 1)) * T / pathLen));
      for (let i = 0; i < count; i++) {
        PARTS.push({
          l, u: P.margin + rnd() * (1 - 2 * P.margin), s0: rnd(), laps,
          wob: (rnd() - 0.5) * 0.10, ph: rnd() * Math.PI * 2,
          len: P.len * (0.75 + rnd() * 0.5), thick: P.thick * (0.85 + rnd() * 0.3),
          alpha: P.alpha[0] + rnd() * (P.alpha[1] - P.alpha[0]),
          tilt: (rnd() - 0.5) * 0.12,
          col: hex(color(l.colorKey, "dash")),
        });
      }
    }
  }

  function drawFrame(frame) {
    const ctx = DCTX;
    ctx.clearRect(0, 0, W, H);
    const T = SPEC.seconds, fps = SPEC.fps || 30;
    const NF = Math.round(T * fps), tt = (frame % NF) / NF; // 0..1 over the loop
    for (const p of PARTS) {
      let s = p.s0 + p.laps * tt + p.wob * Math.sin(2 * Math.PI * tt + p.ph) / (2 * Math.PI);
      s = s - Math.floor(s);
      const m = 0.035;
      let fade = 1;
      if (s < m) fade = s / m; else if (s > 1 - m) fade = (1 - s) / m;
      const a = bandPoint(p.l, s, 0), b = bandPoint(p.l, s, 1);
      const x = a[0] + (b[0] - a[0]) * p.u, y = a[1] + (b[1] - a[1]) * p.u;
      const ds = 0.004;
      const a2 = bandPoint(p.l, Math.min(1, s + ds), 0), b2 = bandPoint(p.l, Math.min(1, s + ds), 1);
      const x2 = a2[0] + (b2[0] - a2[0]) * p.u, y2 = a2[1] + (b2[1] - a2[1]) * p.u;
      let ang = Math.atan2(y2 - y, x2 - x) + p.tilt;
      if (s + ds > 1) { const a3 = bandPoint(p.l, s - ds, 0), b3 = bandPoint(p.l, s - ds, 1); ang = Math.atan2(y - (a3[1] + (b3[1] - a3[1]) * p.u), x - (a3[0] + (b3[0] - a3[0]) * p.u)) + p.tilt; }
      ctx.save();
      ctx.translate(x, y); ctx.rotate(ang);
      ctx.fillStyle = rgba(p.col, p.alpha * fade);
      ctx.fillRect(-p.len / 2, -p.thick / 2, p.len, p.thick);
      ctx.restore();
    }
  }

  // ---------- text ----------
  function nodeLabels(n) {
    const out = [];
    if (n.label) out.push({ label: n.label, side: n.labelSide, gap: n.labelGap, dx: n.labelDx, dy: n.labelDy });
    for (const x of n.labels || []) out.push(x);
    return out;
  }

  function placeLabels() {
    const hz = SPEC.orientation !== "v";
    for (const n of Object.values(NODES)) {
      for (const L of nodeLabels(n)) {
        const side = L.side || COLS[n.col].labelSide || "right";
        const gx = L.gap != null ? L.gap : (COLS[n.col].labelGapX != null ? COLS[n.col].labelGapX : 10);
        // "inside-left": inside the band to the left of a right-hand bar, right-aligned
        const align = (side === "left" || side === "inside-left") ? "right" : (side === "above" || side === "below") ? "center" : "left";
        const d = addText(labelHtml(L.label, align), "");
        const w = d.offsetWidth, h = d.offsetHeight;
        const mid = (n.a0 + n.a1) / 2;
        let x, y;
        if (hz) {
          if (side === "left" || side === "inside-left") { x = n.p0 - gx - w; y = mid - h / 2; }
          else if (side === "above") { x = (n.p0 + n.p1) / 2 - w / 2; y = n.a0 - gx - h; }
          else if (side === "below") { x = (n.p0 + n.p1) / 2 - w / 2; y = n.a1 + gx; }
          else { x = n.p1 + gx; y = mid - h / 2; }
        } else {
          if (side === "above") { x = mid - w / 2; y = n.p0 - gx - h; }
          else if (side === "below") { x = mid - w / 2; y = n.p1 + gx; }
          else if (side === "left") { x = n.a0 - gx - w; y = (n.p0 + n.p1) / 2 - h / 2; }
          else { x = n.a1 + gx; y = (n.p0 + n.p1) / 2 - h / 2; }
        }
        if (L.dx) x += L.dx;
        if (L.dy) y += L.dy;
        d.style.left = x + "px"; d.style.top = y + "px";
        d.dataset.node = n.id;
      }
    }
  }

  function placeFree(item, defStyle) {
    // {text|label, x, y, align, style, color, w}
    let label = item.label;
    if (!label) label = String(item.text).split("\n").map((t) => [{ t, s: item.style || defStyle, c: item.color, hl: item.hl }]);
    const align = item.align || "left";
    const d = addText(labelHtml(label, align), "");
    const w = d.offsetWidth;
    let x = item.x;
    if (align === "center") x -= w / 2; else if (align === "right") x -= w;
    d.style.left = x + "px"; d.style.top = item.y + "px";
    return d;
  }

  function richTitle(t) {
    // "**most oil**" → highlighted run (marker under the lower half); "_x_" → regular weight
    const hl = color(SPEC.title.hl || "marker"), T = SPEC.title;
    return t.replace(/\*\*(.+?)\*\*/g, (_, s) => `<span class="hl" style="background:linear-gradient(transparent ${T.hlFrom || 55}%, ${hl} ${T.hlFrom || 55}%, ${hl} ${T.hlTo || 92}%, transparent ${T.hlTo || 92}%);">${s}</span>`)
            .replace(/__(.+?)__/g, (_, s) => `<span style="font-weight:400">${s}</span>`);
  }

  function placeChrome() {
    const t = SPEC.title;
    addText(`<div style="position:static;${styleCss("title", t.o)}color:${PAL.ink};white-space:pre;">${richTitle(t.text)}</div>`, `left:${t.x}px;top:${t.y}px;`);
    if (SPEC.subtitle) {
      const s = SPEC.subtitle;
      addText(`<div style="position:static;${styleCss(s.style || "subtitle", s.o)}color:${color(s.color || "#2e2e2b")};white-space:pre;">${s.text}</div>`, `left:${s.x}px;top:${s.y}px;`);
    }
    for (const f of SPEC.free || []) placeFree(f, "axis");
    for (const c of Object.values(COLS)) {
      if (!c.header || !c.nodes.length) continue;
      const h = c.header, first = c.nodes.reduce((a, n) => (n.a0 < a.a0 ? n : a));
      const end = first.p1 + (h.dx || 0);
      const d = placeFree({ text: h.text, style: h.style || "axis", x: h.align === "left" ? first.p0 : end, y: 0, align: h.align || "right" }, "axis");
      d.style.top = (first.a0 - (h.gap != null ? h.gap : 8) - d.offsetHeight) + "px";
    }
    if (SPEC.footer) {
      const f = SPEC.footer;
      addText(`<div style="position:static;${styleCss("takeaway")}color:${PAL.ink};white-space:pre;">${f.takeaway}</div>`, `left:${f.x}px;top:${f.y}px;`);
      addText(`<div style="position:static;${styleCss("source")}color:${color(f.sourceColor || PAL.ink)};white-space:pre;opacity:0.85;">${f.source}</div>`, `left:${f.x}px;top:${f.y + (f.sourceDy || 34)}px;`);
    }
    if (SPEC.brand && SPEC.brand.show !== false) {
      const b = SPEC.brand, L = SPEC.brandLogo;
      if (L) {
        // the editor's logo in small (editor 2026-12-13): red disc, ₹, a white rule, two lines of serif caps — centred where the
        // old "R" badge + wordmark sat, nothing else on the frame moves
        const R = b.logoR || 30, cx = b.x + 50, cy = b.y + (b.r || 13);
        const lines = (L.lines || ["THE RUPEE", "MAGAZINE"]).join("<br>");
        addText(`<div style="position:static;width:${2 * R}px;height:${2 * R}px;border-radius:50%;background:${L.bg};display:flex;
          flex-direction:column;align-items:center;justify-content:center;gap:${R * 0.07}px;">
          <span style="position:static;font-family:'FV Times',serif;font-weight:700;font-size:${R * 0.5}px;line-height:1;color:${L.ink};">${L.symbol || "₹"}</span>
          <span style="position:static;display:block;width:${R * 1.3}px;height:${Math.max(1, R * 0.035)}px;background:${L.ink};"></span>
          <span style="position:static;font-family:'FV Logo','FV Times',serif;font-weight:400;font-size:${R * 0.235}px;line-height:0.98;
            letter-spacing:-0.01em;text-align:center;color:${L.ink};">${lines}</span></div>`, `left:${cx - R}px;top:${cy - R}px;`);
      } else {
        const r = b.r || 13;
        addText(`<div style="position:static;display:flex;align-items:center;gap:6px;">
          <div style="position:static;width:${2 * r}px;height:${2 * r}px;border-radius:50%;background:${PAL.ink};display:flex;align-items:center;justify-content:center;">
            <span style="${styleCss("brandL", { s: r * 1.25 })}color:${PAL.bg};">${b.letter || "R"}</span></div>
          <div style="position:static;${styleCss("brandA")}color:${PAL.ink};white-space:pre;">${(b.lines || ["The Rupee", "Magazine"]).join("\n")}</div></div>`, `left:${b.x}px;top:${b.y}px;`);
      }
    }
  }

  // ---------- public API ----------
  let DCTX;
  window.flowviz = {
    init(spec) {
      SPEC = spec;
      TH = THEMES[spec.theme || "times"];
      PAL = spec.palette;
      document.body.style.background = PAL.bg;
      const paper = document.getElementById("paper");
      const base = document.getElementById("paperbase");
      if (spec.paper === false) { paper.style.display = "none"; base.style.display = "none"; }
      else {
        base.style.backgroundImage = "url(paper.png)"; base.style.opacity = spec.paperOpacity != null ? spec.paperOpacity : 1;
        paper.style.backgroundImage = "url(paper.png)"; paper.style.opacity = spec.paperTop != null ? spec.paperTop : 0.35;
      }
      layoutColumns();
      layoutLinks();
      drawStatic();
      placeLabels();
      placeChrome();
      DCTX = setupCanvas("dashes");
      buildParticles();
      drawFrame(0);
      return { nodes: Object.values(NODES).map((n) => ({ id: n.id, a0: n.a0, a1: n.a1, p0: n.p0, p1: n.p1 })), particles: PARTS.length, frames: Math.round(spec.seconds * (spec.fps || 30)) };
    },
    frame(f) { drawFrame(f); },
    boxes() {
      // one box per text line fragment (tight glyph runs), so a short title line does not "collide" with a label beside it
      const out = [];
      let el = 0;
      for (const d of document.querySelectorAll("#text > div")) {
        el++;
        const walker = document.createTreeWalker(d, NodeFilter.SHOW_TEXT);
        let t;
        while ((t = walker.nextNode())) {
          if (!t.textContent.trim()) continue;
          const r = document.createRange(); r.selectNodeContents(t);
          for (const q of r.getClientRects()) out.push({ el, node: d.dataset.node || null, x: q.left, y: q.top + q.height * 0.12, w: q.width, h: q.height * 0.76, text: t.textContent.slice(0, 40) });
        }
        for (const im of d.querySelectorAll("img")) { const q = im.getBoundingClientRect(); out.push({ el, node: d.dataset.node || null, x: q.left, y: q.top, w: q.width, h: q.height, text: "[flag]", img: 1 }); }
      }
      return out;
    },
  };
})();
