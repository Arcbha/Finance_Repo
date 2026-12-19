# The Rupee Magazine Studio

A production setup for The Rupee Magazine reels: your design system running on **Remotion** (React → MP4), voice and SFX from the **ElevenLabs API** through scripts, and **OpenCode** agents on **cheap Chinese models** doing the work. It has no 5-hour lockout and no manual download/re-upload loop.

```
news screenshot ─► /script (director) ─► /vo ─► /storyboard (director) ─► /build (builder) ─► npm run studio  (you look)
                                                                                                   │ green-light
                                     /audit (auditor) ◄── /render ◄── /audio (SFX + mix) ◄──────────┘
```

---

## 1 · One-time setup — browser only (GitHub Codespaces)

Everything runs on a cloud Linux machine that you open from any browser. Nothing is installed on your Windows PCs, and your work lives in a private GitHub repo.

1. **Create a private repo** on github.com, e.g. `rupee-mechanics-studio`. Tick *Add a README* so it isn't empty.
2. **Add your two keys once** at github.com → Settings → Codespaces → *New secret*, and give both access to that repo:
   - `OPENROUTER_API_KEY`: from openrouter.ai/keys, after adding ~$10 of credit
   - `ELEVENLABS_API_KEY`: from ElevenLabs → Settings → API keys. Also add **"Lucan Rook – Energetic Male"** to *My Voices* in the Voice Library.
3. **Open a codespace**: in the repo, click Code → Codespaces → *Create codespace on main*. VS Code opens in your browser.
4. **Upload this kit**: drag `rupee-mechanics-studio.zip` into the file panel on the left, then run this in the Terminal panel:
   ```
   unzip -o rupee-mechanics-studio.zip -d /tmp/kit && cp -r /tmp/kit/rupee-mechanics-studio/. . && rm rupee-mechanics-studio.zip
   npm run save -- "add studio kit"
   ```
5. **Rebuild once so the setup runs**: press Ctrl+Shift+P → *Codespaces: Rebuild Container*. This takes about 5 min and installs FFmpeg, OpenCode, Remotion and the render browser.
6. **Open OpenCode**: go to the Ports tab → port **4096** → click the globe icon. OpenCode opens in a new browser tab. Type `/models` and confirm the three models in §3 are listed.
7. **Test with the demo** (spends no credits): in the Terminal, run `npm run studio -- demo-acme`. Port 3000 opens the reel preview with a timeline.

**Every session after that:** open github.com/codespaces → your codespace → Ports → 4096. When you finish, run **`npm run save`**. A codespace stops after 30 min idle and is deleted after 30 days unused, so GitHub is the permanent copy. You can also open a fresh codespace anytime and everything comes back.

**Files in and out:** drag screenshots into `reels/<name>/assets/` in the file panel. To get the finished reel, right-click `out/<name>.mp4` → *Download*.

**Free quota:** personal GitHub accounts get 120 core-hours and 15 GB a month. The default 2-core machine gives about 60 hours. Rendering on 4 cores is faster but uses the hours twice as fast.

> ⚠ Don't run OpenCode's `/init`. It would overwrite `AGENTS.md`, which is the production rulebook.
> ⚠ Keep port 4096 **Private** (the default). Only your GitHub login can open it.

<details><summary>Alternative: run it locally on Windows</summary>

Install Node 22 from nodejs.org, then run `winget install Gyan.FFmpeg`, `npm install -g opencode-ai`, and `npm install` in the folder. Copy `.env.example` to `.env` and fill in both keys. Then run `opencode web` or `npm run studio -- demo-acme`.
</details>

---

## 2 · Making a reel

| Step | Where | What you do |
|---|---|---|
| 1 | OpenCode (director) | `/new-reel hdfc-ceo-exit` → drop the article screenshot(s) and the feature image into `reels/hdfc-ceo-exit/assets/` |
| 2 | director | `/script hdfc-ceo-exit` → it reads the screenshot, cross-checks NSE + Yahoo, finds assets and writes the script. You approve the narration and it locks. |
| 3 | builder | `/vo hdfc-ceo-exit` → one ElevenLabs take plus word timings and captions (this is the clock). |
| 4 | director | `/storyboard hdfc-ceo-exit` |
| 5 | builder (Tab to switch) | `/build hdfc-ceo-exit` → Reel.tsx, checked frame by frame with stills |
| 6 | codespace Terminal | `npm run studio -- hdfc-ceo-exit` → watch it. Ask the builder for fixes ("hook: logo lands too late"). Iterate here. |
| 7 | builder | `/audio hdfc-ceo-exit` (only after you're happy with the visuals) → SFX cue sheet, SFX, master.wav |
| 8 | builder | `/render hdfc-ceo-exit` → `out/hdfc-ceo-exit.mp4` plus the QA pack |
| 9 | auditor | `/audit hdfc-ceo-exit` → the tickmark list, then **READY TO PUBLISH** or **NOT READY** |
| 10 | Terminal | `npm run save`, then download `out/hdfc-ceo-exit.mp4` |

Everything also works without the agents: `npm run vo|sfx|mix|studio|still|render|qa|audit -- <slug>`, and `npm run save` to back up.

**Changing the script after VO** is safe: re-run `/vo`. Beats re-time automatically, and the audit blocks publishing until the storyboard, captions and mix match the new take.

---

## 3 · Models and what they cost

| Agent | Job | Model (OpenRouter) | ≈ price per 1M tokens (in / out) |
|---|---|---|---|
| **director** | story, data, script, storyboard (few calls) | `qwen/qwen3.8-max-0902` | $2 / $6 |
| **builder** | Reel.tsx, fixes, running scripts (most calls) | `deepseek/deepseek-v4.1-flash` | $0.30 / $1.20 |
| **auditor** | looks at the QA images (vision) | `qwen/qwen3.8-flash` | $0.15 / $0.47 |

Prices were read off OpenRouter's model list on 25 Sep 2026 and change often, so check `/models` or openrouter.ai. **Rough estimate per reel: $1–3 in model tokens** (director ≈ $0.30–0.60, builder ≈ $0.50–2, auditor pennies), plus about 500 ElevenLabs characters for the VO and ~8 short SFX. Treat that as a guess until you've made five reels. Then check your OpenRouter activity page and decide whether a flat coding plan (Alibaba Cloud Coding Plan, Z.AI GLM Coding Plan) would be cheaper at your volume.

**Swapping models** means editing one line in `.opencode/agents/<agent>.md` (`model:`). Good alternatives:
- Builder: `z-ai/glm-5.3-flashx` (already declared) or any Qwen coder model
- Director: Kimi (Moonshot) if you want a second opinion on taste

Where the money actually goes is **context**, not the model price. The rules that keep it low are built in: per-phase read lists in AGENTS.md, CATALOG.md instead of source files, stills instead of full renders while iterating, and one reel per session. Start a **new OpenCode session for each reel**.

---

## 4 · What's in the box

```
AGENTS.md                 the production contract (rewritten PRODUCTION.md) — loaded by every agent
opencode.json             models + permissions
.opencode/agents/         director · builder · auditor
.opencode/commands/       /new-reel /script /vo /storyboard /build /audio /render /audit
.devcontainer/            Codespaces setup: FFmpeg, OpenCode, Remotion; OpenCode web auto-starts on port 4096
design-system/            The Rupee Magazine's system: tokens, fonts, guidelines (patched for this pipeline), reference assets
src/ds/                   the component library in Remotion (CATALOG.md = the index)
scripts/                  vo · sfx · mix · remotion (studio/still/render) · qa · audit · new-reel
reels/_template/          what /new-reel copies
reels/demo-acme/          complete worked example (fictional company, DEMO DATA — the audit blocks it on purpose)
```

### What changed from the Claude Design version

- **Export bugs are gone by construction.** The render is real Chrome, frame by frame, so E-001/E-002/E-009/E-010/E-011 can't recur. The new equivalent (CSS animation in a reel) is E-013, and the audit checks for it.
- **No flow-link dance.** VO and SFX are generated by API straight into the reel folder (retires E-004 and E-012).
- **The VO is the clock.** Beats and captions come from ElevenLabs word timestamps. Changing the script re-times everything, and the audit catches anything stale (E-005, E-008).
- **The voice is never split**, so it has no seams. The master is capped at −1 dBFS peak rather than normalised *up* to it, so the voice stays at −16 LUFS and the bed at −31 dBFS.
- **Price % is computed** from the double-checked closes in `prices.json`, never typed by hand.
- **`background-clip: text` works again.** Use `<HeroNumber inkFill>` for the editorial ink-gradient numerals.

### Honest caveats

- This kit was assembled without internet access to the npm registry, so **`npm install` + Remotion haven't been run here**. The components, the demo reel and all the scripts were exercised in a stand-in harness (same React code, real Chrome, real FFmpeg): stills, a full 32s render, the mix, QA and the audit all ran. If the first `npm run studio` shows an error, paste it to the builder agent; it will be a small fix.
- The model IDs are from OpenRouter's catalogue on 25 Sep 2026. Confirm them with `/models`.
- Remotion is free for individuals and companies of up to 3 people. Check remotion.dev/license if The Rupee Magazine grows past that.
- Satoshi is under the ITF Free Font License (free, but read it before commercial use). Inter is OFL.
