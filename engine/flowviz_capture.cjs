// flowviz capture: node engine/flowviz_capture.js <spec.json> <outdir> stills <f1,f2,...> | video <out.mp4>
// Opens engine/runtime/flowviz/index.html at 720x1280 × 1.5 (= 1080x1920) and captures frames.
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const fs = require("fs");
const path = require("path");

(async () => {
  const [specPath, outDir, mode, arg] = process.argv.slice(2);
  const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
  // asset paths in the spec are relative to the spec's folder
  const base = path.dirname(path.resolve(specPath));
  const fix = (o) => {
    if (Array.isArray(o)) return o.forEach(fix);
    if (o && typeof o === "object") for (const k of Object.keys(o)) {
      if (k === "img" && typeof o[k] === "string" && !/^(file|https?|data):/.test(o[k]) && !o[k].startsWith("flags/")) o[k] = "file://" + path.join(base, o[k]);
      else fix(o[k]);
    }
  };
  fix(spec);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ args: ["--allow-file-access-from-files", "--font-render-hinting=none"] });
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 }, deviceScaleFactor: spec.scaleFactor || 1.5 });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto("file://" + path.join(__dirname, "runtime/flowviz/index.html"));
  await page.evaluate(() => document.fonts.ready);
  const info = await page.evaluate(async (s) => { await document.fonts.load('700 20px "FV Times"'); await document.fonts.load('700 20px "FV Lora"'); await document.fonts.load('italic 400 20px "FV Lora"'); await document.fonts.load('italic 400 20px "FV Times"'); await document.fonts.load('700 20px "FV Inter"'); return window.flowviz.init(s); }, spec);
  await page.waitForTimeout(150);
  if (errors.length) { console.error("page errors:\n" + errors.join("\n")); process.exit(2); }
  const boxes = await page.evaluate(() => window.flowviz.boxes());
  fs.writeFileSync(path.join(outDir, "layout.json"), JSON.stringify({ info, boxes }, null, 1));
  if (mode === "stills") {
    for (const f of (arg || "0").split(",").map(Number)) {
      await page.evaluate((f) => window.flowviz.frame(f), f);
      await page.screenshot({ path: path.join(outDir, `frame-${String(f).padStart(4, "0")}.png`) });
    }
  } else if (mode === "video") {
    const fps = spec.fps || 30, N = info.frames;
    const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-i", "-",
      "-f", "lavfi", "-i", `anullsrc=channel_layout=stereo:sample_rate=48000`,
      "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium", "-tune", "grain", "-profile:v", "high",
      "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", arg], { stdio: ["pipe", "inherit", "inherit"] });
    for (let f = 0; f < N; f++) {
      await page.evaluate((f) => window.flowviz.frame(f), f);
      const buf = await page.screenshot({ type: "png" });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    }
    ff.stdin.end();
    await new Promise((r) => ff.on("close", r));
  }
  await browser.close();
  console.log(JSON.stringify(info));
})().catch((e) => { console.error(e); process.exit(1); });
