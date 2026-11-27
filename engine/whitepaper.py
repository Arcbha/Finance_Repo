#!/usr/bin/env python3
"""engine/whitepaper.py — the studio's rulebook as one document for RM Inbox → More → Rulebook (editor 2026-11-27: "a section in More
which details the rules in the repo, rules on agents and how many types of agents there are … a whitepaper of rules: audit rules,
quality rules, creativity etc.").

    python3 engine/whitepaper.py        → studio/WHITEPAPER.md (rebuilt from the sources below; run hourly by .github/workflows/schedule.yml)

Generated, never hand-edited — every line comes from the files that actually govern the studio:
  house rules      AGENTS.md (the sections the agents read)
  agents           .claude/agents/*.md front matter (name, description, model)
  commands         .claude/commands/*.md front matter
  audit gates      engine/carousel.py and engine/poster.py check("…") calls (name + what it wants)
  taste & quality  studio/PLAYBOOK.md P/T rules
"""
import ast, re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "studio/WHITEPAPER.md"


def front(p):
    t = p.read_text(errors="ignore")
    m = re.match(r"---\n(.*?)\n---", t, re.S)
    d = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line:
            k, v = line.split(":", 1); d[k.strip()] = v.strip().strip('"')
    return d


def first(s, n=260):
    s = re.sub(r"\s+", " ", s).strip()
    m = re.match(r"(.{40,%d}?[.!?])(\s|$)" % n, s)
    return (m.group(1) if m else s[:n].rstrip() + ("…" if len(s) > n else ""))


def gates(path):
    tree = ast.parse(path.read_text())
    out, seen = [], set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "check" and node.args and isinstance(node.args[0], ast.Constant):
            name = node.args[0].value
            want = node.args[-1]
            w = want.value if isinstance(want, ast.Constant) and isinstance(want.value, str) else ""
            if name not in seen:
                seen.add(name); out.append((name, first(w, 220)))
    return out


def agents_md_sections():
    t = (ROOT / "AGENTS.md").read_text()
    keep = ["Reply protocol", "Data rules", "Visual rules", "Colour — the colorist's, iron gate", "Script rules",
            "Stories by link", "Schedule · artwork shelf", "Bookmarks", "When something new goes wrong", "References — for learning taste"]
    parts = re.split(r"\n## ", t)
    out = []
    for p in parts:
        title = p.split("\n", 1)[0].strip()
        if any(title.startswith(k) for k in keep):
            body = p.split("\n", 1)[1] if "\n" in p else ""
            bullets = [l for l in body.splitlines() if l.startswith("- ")]
            paras = [l for l in body.split("\n\n") if l.strip() and not l.strip().startswith(("-", "|", "```"))]
            out.append((title, [first(b[2:], 420) for b in bullets] or [first(x, 420) for x in paras[:3]]))
    studio = t.split("## Studio pipeline", 1)[1] if "## Studio pipeline" in t else ""
    sb = [first(l[2:], 420) for l in studio.splitlines() if l.startswith("- **")]
    if sb:
        out.append(("Studio rules (carousels, posters, reels)", sb))
    return out


def playbook():
    p = ROOT / "studio/PLAYBOOK.md"
    if not p.exists():
        return []
    return [first(l[2:], 300) for l in p.read_text().splitlines() if re.match(r"- [PT]\d+ ", l)]


def main():
    ag = []
    for p in sorted((ROOT / ".claude/agents").glob("*.md")):
        f = front(p)
        ag.append((f.get("name", p.stem), f.get("model", ""), first(f.get("description", ""), 300)))
    cmds = []
    for p in sorted((ROOT / ".claude/commands").glob("*.md")):
        cmds.append(("/" + p.stem, first(front(p).get("description", ""), 220)))
    L = ["# Rupee Mechanics — the studio rulebook",
         f"_Generated from the repo by engine/whitepaper.py · {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC · never edited by hand._", "",
         "Rupee Mechanics makes capital-market posts for Indian retail investors: carousels (pre-market, post-market, news), posters and reels. "
         "Claude Code runs a team of specialised agents; every post passes machine audits and the agents' judgement before it reaches Studio. "
         "Nothing is ever posted by itself — the editor posts from RM Inbox.", "",
         "## 1. Principles",
         "- **The library expands the horizon; it never limits creativity.** References teach taste; agents make something of their own (replicate mode only when the editor asks).",
         "- **Colour is the colorist's — iron gate.** Nobody else chooses a colour; `engine/color_gate.py` blocks any colour it never approved.",
         "- **Two sources for every figure**, the news source never named on screen, no buy/sell calls (SEBI).",
         "- **Every editor rule is a check.** A rule that can be missed gets an audit gate and an error-log entry.", "",
         f"## 2. The agents ({len(ag)})", "| agent | model | job |", "|---|---|---|"]
    L += [f"| **{n}** | {m} | {d} |" for n, m, d in ag]
    L += ["", f"## 3. Commands ({len(cmds)})", "| command | what it does |", "|---|---|"]
    L += [f"| `{n}` | {d} |" for n, d in cmds]
    L += ["", "## 4. House rules"]
    for title, items in agents_md_sections():
        L += ["", f"### {title}"] + [f"- {x}" for x in items]
    cg, pg = gates(ROOT / "engine/carousel.py"), gates(ROOT / "engine/poster.py")
    L += ["", f"## 5. Audit gates — carousel ({len(cg)})", "Every carousel render runs these; one ✗ = not ready.", "| gate | wants |", "|---|---|"]
    L += [f"| {n} | {w} |" for n, w in cg]
    L += ["", f"## 6. Audit gates — poster ({len(pg)})", "| gate | wants |", "|---|---|"]
    L += [f"| {n} | {w} |" for n, w in pg]
    pb = playbook()
    L += ["", f"## 7. Taste & quality rules (PLAYBOOK, {len(pb)})", "Learned from the editor's ratings; evidence counts in studio/PLAYBOOK.md."]
    L += [f"- {x}" for x in pb]
    L += ["", "## 8. Where the rules live",
          "- `AGENTS.md` / `CLAUDE.md` — house rules · `.claude/agents/` — agents · `.claude/commands/` — commands",
          "- `engine/CAROUSEL.md`, `studio/VISUAL-MATRIX.md`, `studio/COVER-PLAYBOOK.md`, `studio/SCRIPT-RULEBOOK.md`, `studio/follow/README.md` — carousel rules",
          "- `design-system/guidelines/error-log.md` — every mistake and the rule it became · `studio/schedule/README.md` — schedules and the app contract", ""]
    text = "\n".join(L)
    old = OUT.read_text() if OUT.exists() else ""
    if re.sub(r"_Generated.*?_", "", old) != re.sub(r"_Generated.*?_", "", text):
        OUT.write_text(text)
        print(f"✓ {OUT.relative_to(ROOT)} · {len(ag)} agents · {len(cmds)} commands · {len(cg)}+{len(pg)} gates · {len(pb)} playbook rules")
    else:
        print("· whitepaper unchanged")


if __name__ == "__main__":
    main()
