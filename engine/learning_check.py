#!/usr/bin/env python3
"""engine/learning_check.py <slug> — does this reel record its learning provenance? (editor 2026-11-10: "check all the learning
including colour palette is being used by director and agents"). Static checks of the reel's files; citations are self-reported until visually reviewed:

  1 Design language   shotlist opener.design_language is in studio/design-languages.json
  2 Colour wired      color.json accent + first ground appear in the reel's shots (tokens, not ad-hoc colours)
  3 Colour cited      color.md names ≥ 1 reference the colorist learned (studio/color-profile.json refs) and a COLOR.md rule
  4 Cards cited       notes.md has a "Learned from:" line naming ≥ 1 studied reference card that exists
  5 Rules cited       notes.md names ≥ 1 PLAYBOOK/HOOKS rule (T43, T45, HOOKS §0 …)
  6 Curves learned    ≥ 50 % of the cubic-beziers in the reel's shots sit near a curve in studio/easing-library.json
  7 Script lessons     notes.md "Script lessons applied:" — ≥ 3 laws/rules, ≥ 1 script-lab reference entry (storyteller)
Exit 1 on any ✗. Writes audit/learning.txt.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(slug):
    reel = ROOT / "studio/reels" / slug
    rows = []
    add = lambda ok, name, seen: rows.append((ok, f"{'✓' if ok else '✗'} {name} · {seen}"))
    sl = json.loads((reel / "shotlist.json").read_text())
    langs = json.loads((ROOT / "studio/design-languages.json").read_text())["languages"]
    lang = (sl.get("opener") or {}).get("design_language")
    add(lang in langs, "Design language", lang or "not declared")
    src = "".join(p.read_text() for p in (reel / "shots").glob("*.js")) if (reel / "shots").exists() else ""
    col = json.loads((reel / "color.json").read_text()) if (reel / "color.json").exists() else {}
    toks = [col.get("accent")] + (col.get("ground") or [])[:1]
    # The accent property cannot prove that the ground is used, and an import
    # alone cannot prove either. Dynamic bindings still need visual review.
    properties = ["accent", "ground"]
    wired = [t for t, prop in zip(toks, properties) if t and (
        t.lower() in src.lower() or ("color.json" in src and re.search(r"\bC\." + prop + r"\b", src)))]
    add(len(wired) == len([t for t in toks if t]) and toks[0], "Colour wired", f"{len(wired)}/{len([t for t in toks if t])} token references found in shot source")
    cmd = (reel / "color.md").read_text() if (reel / "color.md").exists() else ""
    learned = [r["id"] for r in json.loads((ROOT / "studio/color-profile.json").read_text()).get("refs", [])]
    cited = [r for r in learned if r in cmd]
    add(bool(cited) and "COLOR.md" in cmd, "Colour cited", f"refs {cited or 'none'} · COLOR.md {'named' if 'COLOR.md' in cmd else 'not named'}")
    notes = (reel / "notes.md").read_text() if (reel / "notes.md").exists() else ""
    ix = {c["id"]: c for c in json.loads((ROOT / "references/index.json").read_text())["cards"]}
    m = re.search(r"Learned from:(.*)", notes)
    cards = [c for c in re.findall(r"(?:ig|x|upload)-[A-Za-z0-9_-]+", m.group(1)) if c in ix and ix[c].get("studied") and (ROOT / f"references/cards/{c}/card.md").is_file()] if m else []
    add(bool(cards), "Cards cited", f"{cards or 'no \"Learned from:\" line with studied card ids'}")
    rules = sorted(set(re.findall(r"\b(?:T\d{1,2}|P\d{1,2}|V\d{1,2}|HOOKS §\d)\b", notes)))
    add(bool(rules), "Rules cited", ", ".join(rules[:8]) or "none")
    m2 = re.search(r"Script lessons applied:(.*)", notes)
    items = [x for x in re.split(r"[,;·]", m2.group(1)) if x.strip()] if m2 else []
    lab = (ROOT / "studio/script-lab.md").read_text() if (ROOT / "studio/script-lab.md").exists() else ""
    lab_refs = [r for r in re.findall(r"(?:ig|x)-[A-Za-z0-9_-]+", m2.group(1)) if r in lab] if m2 else []
    add(len(items) >= 3 and bool(lab_refs), "Script lessons", f"{len(items)} applied · script-lab references {lab_refs or 'none'}" if m2 else 'no "Script lessons applied:" line in notes.md')
    lib = [tuple(c["bez"]) for c in json.loads((ROOT / "studio/easing-library.json").read_text()).get("curves", []) if c.get("bez")]
    bz = {tuple(float(x) for x in g) for g in re.findall(r"bez\(\s*([\d.]+)\s*,\s*([-\d.]+)\s*,\s*([\d.]+)\s*,\s*([-\d.]+)\s*\)", src)}
    near = [b for b in bz if lib and min(sum(abs(x - y) for x, y in zip(b, l)) for l in lib) <= 0.32]
    share = len(near) / len(bz) if bz else 0
    add(share >= 0.5, "Curves learned", f"{len(near)}/{len(bz)} curves near the easing library ({int(share * 100)} %)")
    fails = sum(1 for ok, _ in rows if not ok)
    txt = f"{'PASS' if not fails else 'FAIL'} · learning used · {slug} · {fails} gap(s)\nCitation and wiring checks only; rendered application requires critic review.\n" + "\n".join(r for _, r in rows) + "\n"
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/learning.txt").write_text(txt)
    print(txt.rstrip())
    return not fails


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
