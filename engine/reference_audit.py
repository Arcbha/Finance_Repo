#!/usr/bin/env python3
"""engine/reference_audit.py — did every reference the editor sent reach the studio, get learned and become usable?
(editor 2026-11-10: "audit whatever references have been submitted till now … and that all the future references will be
learned as well without failure and used as inspiration")

For every card in references/index.json (golden-reel-v3 excluded) — read off the files, nothing self-reported:
  downloaded  references/inbox/<id>.json (or a folder) exists and the video/pictures are real files, not LFS pointers
  card        references/cards/<id>/card.md + metrics.json
  studied     index "studied": true and the card's Techniques section is filled
  learned     the agent(s) for its route have it in their store:
                hook / motion / second → pacing-profile + easing-library refs, and HOOKS.md / design-languages.json /
                                         hook-motifs.json / a motion spec names it
                color → color-profile refs · pacing → pacing-profile · transitions → easing-library
                script → studio/script-lab.md · carousel → engine/CAROUSEL.md · auto → any one store
  links       if the reference shows links or the editor asks to follow them: card ## Links, one line per link,
              '- ✓ <url> → <where the lesson went>' or '- ✗ <url> — blocked: <why>' (✗ and '?' are flagged for the editor)
  usable      named in a file the agents read (PLAYBOOK, HOOKS, COLOR, PACING, TRANSITIONS, design-languages,
              hook-motifs, script-lab, CAROUSEL) — so a director or the colorist can actually draw on it
Queue: items waiting, and items with an .error.txt (the editor sees them in RM Inbox → Status).
Exit 1 if any reference is stuck; writes references/audit.txt. /study runs it last; /reel runs it before stage C.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = lambda p: (ROOT / p).read_text() if (ROOT / p).exists() else ""
J = lambda p, d: json.loads(R(p)) if (ROOT / p).exists() else d


def ref_ids(store):
    out = set()
    for r in store.get("refs", []):
        out.add(str(r if isinstance(r, str) else r.get("id", "")).split("/")[0])
    return out


def main():
    ix = J("references/index.json", {"cards": []})["cards"]
    pacing, easing, colour = ref_ids(J("studio/pacing-profile.json", {})), ref_ids(J("studio/easing-library.json", {})), ref_ids(J("studio/color-profile.json", {}))
    langs = J("studio/design-languages.json", {"languages": {}})["languages"]
    lang_refs = {r for l in langs.values() for r in l.get("refs", [])}
    motifs = {k for k in J("studio/hook-motifs.json", {}) if not k.startswith("_")}
    texts = {n: R(n) for n in ["studio/PLAYBOOK.md", "studio/HOOKS.md", "studio/COLOR.md", "studio/PACING.md", "studio/TRANSITIONS.md",
                               "studio/script-lab.md", "engine/CAROUSEL.md", "studio/design-languages.json", "studio/hook-motifs.json"]}
    rows, stuck = [], 0
    for c in sorted(ix, key=lambda c: c.get("added") or ""):
        cid = c["id"]
        if cid == "golden-reel-v3":
            continue
        route = c.get("learn_for") or "auto"
        gaps = []
        inbox = [p for p in [ROOT / f"references/inbox/{cid}.mp4", ROOT / f"references/inbox/{cid}"] if p.exists()]
        media = [m for p in inbox for m in ([p] if p.is_file() else sorted(p.iterdir()))
                 if m.is_file() and m.suffix.lower() in {".mp4", ".mov", ".webm", ".jpg", ".jpeg", ".png", ".webp"}]
        if not (ROOT / f"references/inbox/{cid}.json").exists() and not str(c.get("src", "")).startswith(("golden", "references")):
            gaps.append("no inbox record")
        clip = ROOT / f"references/cards/{cid}/clip.mp4"
        media += [clip] if clip.exists() else []
        if not media or any(m.stat().st_size == 0 for m in media):
            gaps.append("missing or empty reference media")
        if any(m.stat().st_size < 300 and m.read_bytes().startswith(b"version https://git-lfs") for m in media):
            gaps.append("media is an LFS pointer here: git lfs pull -I \"references/inbox/*,references/inbox/*/*,references/cards/*/clip.mp4\"")
        card = R(f"references/cards/{cid}/card.md")
        if not card:
            gaps.append("no card")
        metrics = ROOT / f"references/cards/{cid}/metrics.json"
        try:
            parsed_metrics = json.loads(metrics.read_text())
            valid_metrics = isinstance(parsed_metrics, dict) and bool(parsed_metrics)
        except (OSError, ValueError):
            valid_metrics = False
        if not valid_metrics:
            gaps.append("missing or invalid metrics.json")
        tech = card.split("## Techniques", 1)[1].split("\n## ", 1)[0] if "## Techniques" in card else ""
        if not c.get("studied") or not re.search(r"^\s*[-*] \S", tech, re.M):
            gaps.append("not studied")
        # links the reference shows or the editor asks to follow: every one followed, judged, routed — or flagged blocked
        asks = re.search(r"\b(link|links|repo|repos|github|website|site)\b", " ".join(c.get("tags", [])) + " " + str(c.get("note", "")), re.I)
        links = card.split("## Links", 1)[1].split("\n## ", 1)[0] if "## Links" in card else ""
        lrows = [l for l in links.splitlines() if l.strip().startswith(("- ✓", "- ✗", "- ?"))]
        if asks and not lrows:
            gaps.append("its links were never followed (card has no ## Links)")
        for line in lrows:
            if line.strip().startswith("- ✓") and not re.search(r"https?://\S+\s+→\s+\S", line):
                gaps.append("link evidence incomplete: URL and lesson destination required")
        gaps += [f"link not learned: {l.strip()[2:90]}" for l in lrows if not l.strip().startswith("- ✓")]
        has_spec = (ROOT / f"references/cards/{cid}/motion/spec.md").exists() or "Motion spec" in card
        hookish = cid in lang_refs or cid in motifs or cid in texts["studio/HOOKS.md"] or has_spec
        need = {"hook": [("pacing", cid in pacing), ("transitions", cid in easing), ("hook library", hookish)],
                "motion": [("pacing", cid in pacing), ("transitions", cid in easing), ("languages/motifs", cid in lang_refs or cid in motifs or hookish)],
                "second": [("pacing", cid in pacing), ("transitions", cid in easing), ("HOOKS §7", cid in texts["studio/HOOKS.md"])],
                "color": [("colour", cid in colour)], "pacing": [("pacing", cid in pacing)], "transitions": [("transitions", cid in easing)],
                "script": [("script-lab", cid in texts["studio/script-lab.md"])], "carousel": [("CAROUSEL.md", cid in texts["engine/CAROUSEL.md"])],
                "auto": [("any store", cid in pacing | easing | colour | lang_refs | motifs or any(cid in t for t in texts.values()))]}
        gaps += [f"not learned by {n}" for n, ok in need.get(route, need["auto"]) if not ok]
        usable = [Path(n).name for n, t in texts.items() if cid in t] + (["profiles"] if cid in pacing | easing | colour else [])
        if not usable:
            gaps.append("not named anywhere the agents read")
        stuck += bool(gaps)
        rows.append(f"{'✗' if gaps else '✓'} {cid:24} {route:11} {'; '.join(gaps) if gaps else 'learned · in ' + ', '.join(sorted(set(usable))[:4])}")
    q = ROOT / "references/queue"
    waiting = sorted(p.stem for p in q.glob("*.json")) if q.exists() else []
    errors = sorted(p.name[:-10] for p in q.glob("*.error.txt")) if q.exists() else []
    head = f"{'PASS' if not stuck and not errors and not waiting else 'FAIL'} · reference audit · {len(rows)} references · {stuck} stuck · queue {len(waiting)} waiting, {len(errors)} failed"
    txt = head + "\nEvidence coverage only; aesthetic quality and application to a reel require rendered review.\n" + "\n".join(rows) + ("\n· failed downloads (RM Inbox → Status): " + ", ".join(errors) if errors else "") + "\n"
    (ROOT / "references/audit.txt").write_text(txt)
    print(txt.rstrip())
    return not stuck and not errors and not waiting


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
