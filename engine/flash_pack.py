#!/usr/bin/env python3
"""engine/flash_pack.py <slug> — the post's context pack: everything a Flash worker would otherwise spend 5-15 calls finding
(editor 2026-12-10: "Is there a way to consume less deepseek tokens … Is there a fix in the system", E-096).

Every Flash call re-sends the stage's whole history, so a call that only discovers where things are costs as much as one that does
work. 2026-12-10 runs averaged 26 k tokens × 30 calls a stage × 17 stages; most early calls were `ls`, `cat carousel.json`, `grep`
for colour tokens and re-reading audit.txt. This prints one block (≤ 6 k chars) that flash_agent.py puts at the top of every stage
brief: the post folder and its files, the job's stage, the colorist's tokens, one line per slide, the failing gates and the commands.

  python3 engine/flash_pack.py <slug>          print the pack (empty output when the slug is not a carousel/poster)
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 5800                # 5 k + the slide grammar line (E-101)
TOKENS = ("accent", "accent_text", "accent_hi", "counter", "counter_hi", "gain", "loss", "ground", "base", "type", "type_soft",
          "scrim", "hairline")


def post_dir(slug):
    for k in ("studio/carousels", "studio/posters"):
        if (ROOT / k / slug).is_dir():
            return ROOT / k / slug
    return None


def load(p):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {}


def short(v, n=70):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = " ".join(s.split())
    return s if len(s) <= n else s[:n - 1] + "…"


def pack(slug, stage=''):
    d = post_dir(slug)
    if not d:
        return ""
    rel = d.relative_to(ROOT)
    out = [f"## Context pack · {slug} (already gathered for you: do not re-list, re-cat or re-grep what is here)",
           f"Post folder: {rel}/"]
    job = load(ROOT / "studio/jobs" / f"{slug}.json")
    if job:
        last = (job.get("history") or [{}])[-1] if isinstance(job.get("history"), list) else {}
        nxt = short(last.get("next") or last.get("note") or "", 120) if isinstance(last, dict) else ""
        out.append(f"Job: status {job.get('status')} · stage {job.get('stage')}" + (f" · next: {nxt}" if nxt else ""))
    phase = stage.lower().split("-")[0]
    if phase in ("facts", "picks", "research"):
        out.append("Available: " + ", ".join(p.name for p in sorted(d.iterdir()) if p.suffix in (".md", ".json")))
        out.append("Keep sources in notes.md. V2 carousel stories need fact, who, cite. No layout or art work.")
        return "\n".join(out)[:1200]
    files = []
    for p in sorted(d.iterdir()):
        if p.is_dir():
            files.append(f"{p.name}/ ({sum(1 for _ in p.iterdir())})")
        else:
            files.append(f"{p.name} {p.stat().st_size // 1024 or 1}k")
    out.append("Files: " + " · ".join(files))
    color = load(d / "color.json")
    if color:
        toks = [f"{k} {short(color[k], 40)}" for k in TOKENS if k in color]
        out.append(f"Colour (color.json, chosen_by {color.get('chosen_by')}; use only these): " + " · ".join(toks))
    car = load(d / "carousel.json")
    if car:
        out.append(f"carousel.json: title {short(car.get('title'), 80)} · kind {car.get('kind')} · {len(car.get('slides') or [])} slides")
        for i, s in enumerate(car.get("slides") or [], 1):
            copy = s.get("copy") or []
            first = s.get("heading") or s.get("title") or (copy[0] if isinstance(copy, list) and copy else copy)
            bits = [s.get("type"), s.get("layout"), s.get("block"), s.get("medium"), s.get("look")]
            if s.get("comparison"):
                bits[-1] = f"insert python3 engine/edition.py {slug} --bars {i} in .g-text"
            src = s.get("src") or s.get("poster") or ""
            out.append(f"  s{i}: " + " · ".join(str(b) for b in bits if b) + f" · \"{short(first, 60)}\"" + (f" · {Path(str(src)).name}" if src else ""))
    poster = load(d / "poster.json")
    if poster and not car:
        out.append(f"poster.json keys: {', '.join(list(poster)[:20])}")
    if phase not in ("cover","art") and (d / "audit.txt").is_file():
        r = subprocess.run([sys.executable, str(ROOT / "engine/audit_digest.py"), str(d)], capture_output=True, text=True)
        lines = r.stdout.strip().splitlines()
        gates, count = lines[:-1], lines[-1:] or ["[audit unreadable]"]
        out.append("Failing gates (last audit; re-run the digest after a render, never read audit.txt): " + count[0])
        out += ["  " + l[:200] for l in gates[:14]] + (["  …"] if len(gates) > 14 else [])
    try:
        from leaders import need_line
        face = need_line(slug)
        if face:
            out.append(face)
    except Exception:          # noqa: BLE001 — a missing list never stops a stage
        pass
    if car and phase != "art":  # the slide grammar (editor 2026-12-14, E-101): the planner's structure, filled, never re-invented
        out.append("Slide grammar (studio/SLIDE-GRAMMAR.md; link engine/runtime/grammar.css, colours as --g-* from color.json): "
                   "nothing above 124 px but the wordmark, text zone from 136 px · headline then `dek` · body = the slide's `block` "
                   "(rows · numbered · bullets · para ≤ 3 lines) · text and picture in separate zones, never art under words · print "
                   "only public copy, never fact/who/cite/art notes · unique picture per slide, never a crop of "
                   "another · `python3 engine/grammar.py <slug>`; a slide failing twice → STOP, the planner re-plans it")
    out.append(f"Commands: render+audit `python3 engine/carousel.py {slug}` · audit only `python3 engine/carousel.py {slug} --audit` · "
               f"failing gates `python3 engine/audit_digest.py {slug}` · checkpoint `python3 engine/jobs.py stage {slug} <name> --agent flash`")
    text = "\n".join(out)
    return text if len(text) <= LIMIT else text[:LIMIT - 40] + "\n… [pack cut]"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print(pack(sys.argv[1]))
