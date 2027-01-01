#!/usr/bin/env python3
"""engine/dry_run.py <slug> — the whole render with stand-in pictures, before a real one is bought. Free.

    python3 engine/dry_run.py <slug> [--report FILE]
    python3 engine/dry_run.py <slug> --gate        the controller's `dry` stage, between the cover plan and the first purchase

Once the words and the cover plan exist, everything the final audit reads except the pictures themselves is decided. This runs the
real stages (cover options → art → compose → render → audit) in a scratch copy, with saved pictures answering for Seedream, and
prints what the audit refuses. So the check is the audit itself, never a second copy of its rules: tests 13 to 20 (2026-12-22/23)
each found one word or spacing problem at the render, after the pictures were paid.

Exit 0 nothing open · 1 the audit refuses something no picture can change (printed, one line each) · 2 the dry run itself could not
finish (never a reason to stop a post). --gate stops the post only for what its one repair round after the render could not mend
either (a missing fact, the plan, a preflight refusal: buying the pictures first is $0.15 for the same stop); words and layout the
round owns are printed and the post goes on. On for posts named in economics.budget.phase_slugs "17_early_checks".
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import rehearse  # noqa: E402

# what the stand-in pictures decide, not this post: judged on the real ones after they are bought
PICTURES = re.compile(r"^(Art|Artwork 60/40|Artwork shelf|Business face|Cover (moves|motion|loops|family)|Depth|Editor art kept|Fresh build"
                      r"|Grid thumbnail|Header (band clear|contrast)|Medium mix|No SVG|One picture|Photo resolution|Picture resolution"
                      r"|Composition echo|Sameness|Same artist|Shareable)", re.I)


STOPS = []


def bring(sb, slug):
    """this run's own files: a live post is not committed yet, and the scratch copy holds the last commit"""
    for rel in (f"studio/carousels/{slug}", f"studio/posters/{slug}-cover"):
        if (ROOT / rel).is_dir():
            shutil.rmtree(sb / rel, ignore_errors=True)
            shutil.copytree(ROOT / rel, sb / rel, ignore=shutil.ignore_patterns("out", "*.mp4"))
    d = sb / "studio/carousels" / slug
    for old in ("audit.txt", "sameness.md"):
        (d / old).unlink(missing_ok=True)


def unbought(sb, slug):
    """the post as it stands before the first purchase: a dry run of a finished post buys its stand-ins too"""
    p = sb / "studio/carousels" / slug / "carousel.json"
    spec = json.loads(p.read_text())
    for s in spec["slides"][1:]:
        s.pop("seedreamAssets", None)
    for k in ("clip", "loop"):         # the cover's bought film, made two stages later
        spec["slides"][0].pop(k, None)
    p.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")


# a cover refused for its words is refused with any picture: test 41's dry run read "2 % appears in both" on 24 December, called itself
# "not finished", and two pictures were bought for the same stop the next morning (E-293)
WORDS = re.compile(r"appears in both|replace the metaphor|remove the detached Fed")


MORE_PICTURES = 3


def picture_only(said):
    """the cover options failed, each for contrast on the picture lent to it: that says nothing about this post's own picture (E-526)"""
    refused = [x for x in said if "✗ cover option" in x]
    return bool(refused) and all("local contrast below" in x for x in refused)


def without_options(sb, slug):
    """the drawn cover options and their lent pictures go, so the next run of the stage is lent others"""
    cover = sb / "studio/posters" / f"{slug}-cover"
    shutil.rmtree(cover / "concepts", ignore_errors=True)
    for f in (cover / "assets/seedream").glob("option-*"):
        f.unlink()


def open_lines(audit):
    """the ✗ rows no picture can change, without their "want" half"""
    rows = [ln[2:] for ln in audit.splitlines() if ln.startswith("✗ ")]
    return [ln.split(" · want ")[0] for ln in rows if not PICTURES.match(ln)]


def hopeless(sb, slug, bad):
    """the open rows no repair after the render would own (engine/repair_round.py's own sorting)"""
    import repair_round
    d = sb / "studio/carousels" / slug
    mine = [f["what"] for f in repair_round.audit_findings(d, json.loads((d / "carousel.json").read_text())) if f["owner"] in ("facts", "plan", "art or engine")]
    return [b for b in bad if any(w.split(" · ")[0] == b.split(" · ")[0] for w in mine)]


# the render's own copy check, for a run a lent picture ended before the render: after its mechanical fixes, as carousel.py does
READ = ("import json,sys; sys.path.insert(0,'engine'); import preflight as p; p.fix(sys.argv[1]); f=p.check(sys.argv[1]) or {}; "
        "print(json.dumps(p.copy_blockers({'Edition copy': f.get('Edition copy')})))")


def settled(lines):
    """the copy refusals the stages between here and the render leave as they are: slide 1 takes the picked cover's words, the rest is final (E-616)"""
    return [x for x in lines if (n := re.match(r"Edition copy: slide (\d+):", x)) and int(n.group(1)) > 1]


def unread_words(sb, slug, env):
    """what the render would refuse in the words, when the dry run could not get that far. Free, about a second; a check that breaks says nothing"""
    r = subprocess.run([sys.executable, "-c", READ, slug], cwd=sb, env=env, capture_output=True, text=True)
    try:
        return ["preflight (copy): " + x for x in settled(json.loads(r.stdout.strip().splitlines()[-1]))]
    except (ValueError, IndexError):
        return []


def run(slug, keep=None, edit=None):
    """→ (exit code, [lines], seconds); STOPS holds the lines nothing later mends; edit(folder) may change the scratch copy first (to prove a fault is caught)"""
    t0 = time.time()
    STOPS.clear()
    sb, studio, was = rehearse.scratch(slug, keep), None, list(sys.path)
    try:
        bring(sb, slug)
        unbought(sb, slug)
        if edit:
            edit(sb / "studio/carousels" / slug)
        rehearse.on_controller(sb, slug)
        plan = json.loads((sb / "studio/posters" / f"{slug}-cover/cover-spec.json").read_text())
        (sb / "studio/carousels" / slug / ".cover-pick").write_text(str(plan["chosen"]) + "\n")
        studio = rehearse.Studio(sb, slug, {}, ([], ""))
        import produce
        env = rehearse.clean_env(studio.sock)
        env["PATH"] = f"{Path(sys.executable).parent}:{env.get('PATH', '')}"
        for st in (s for s in produce.stages_for(slug) if s.name in ("options", "art", "render")):
            cmd = [produce.fill(x, slug) for x in st.cmd]
            cmd[0] = sys.executable if cmd[0] == "python3" else cmd[0]
            for left in range(MORE_PICTURES if st.name == "options" else 0, -1, -1):
                r = subprocess.run(cmd, cwd=sb, env=env, capture_output=True, text=True)
                if not left or not r.returncode or not picture_only(rehearse.lines_of(sb, slug, st.name, r.stdout + r.stderr)):
                    break
                without_options(sb, slug)
            if r.returncode and st.name != "render":
                said = rehearse.lines_of(sb, slug, st.name, r.stdout + r.stderr)[-4:]
                words = unread_words(sb, slug, env)
                STOPS.extend([x for x in said if WORDS.search(x)] + words)
                return (1 if STOPS else 2), [f"{st.name}: {x}" for x in said] + words, time.time() - t0
        audit = sb / "studio/carousels" / slug / "audit.txt"
        if not audit.is_file():
            said = rehearse.lines_of(sb, slug, "render", r.stdout + r.stderr)[-6:]
            STOPS.extend(x for x in said if "preflight" in x)
            return (1 if STOPS else 2), [x.removeprefix("✗ ") for x in said], time.time() - t0
        bad = open_lines(audit.read_text(errors="ignore"))
        STOPS.extend(hopeless(sb, slug, bad))
        return (1 if bad else 0), bad, time.time() - t0
    finally:
        sys.path[:] = was
        if studio:
            studio.close()
        if not keep:
            rehearse.git("worktree", "remove", "--force", str(sb))
            shutil.rmtree(sb.parent, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--report", help="write {ok, lines, seconds} here as JSON")
    ap.add_argument("--keep", help="keep the scratch copy at this path")
    ap.add_argument("--gate", action="store_true")
    a = ap.parse_args()
    if a.gate and (ROOT / "studio/posters" / f"{a.slug}-cover/concepts/concepts.json").is_file():
        saved(a.slug, {"rc": 0, "lines": ["the cover pictures are bought already: nothing left to save"]})
        return 0
    os.environ.setdefault("REQ", "dry-run")
    try:
        rc, lines, secs = run(a.slug, a.keep)
    except (Exception, SystemExit) as exc:  # noqa: BLE001 — a dry run that breaks says so and lets the post go on
        rc, lines, secs = 2, [f"{type(exc).__name__}: {str(exc)[:300]}"], 0
    print("\n".join(("✗ " if rc == 1 else "· ") + x for x in lines))
    print(f"dry run {a.slug}: " + {0: "the audit refuses nothing a picture cannot change", 1: f"{len(lines)} problem(s) before any picture is bought",
                                   2: "not finished, so it says nothing about the post"}[rc] + f" · {secs:.0f} s · 0 bought")
    if a.report:
        Path(a.report).write_text(json.dumps({"slug": a.slug, "rc": rc, "lines": lines, "seconds": round(secs)}, ensure_ascii=False) + "\n")
    if a.gate:
        saved(a.slug, {"rc": rc, "lines": lines, "stops": STOPS, "seconds": round(secs)})
        if STOPS:
            print("stopped before any picture is bought: " + "; ".join(STOPS)[:600])
        return 1 if STOPS else 0
    return rc


def saved(slug, data):
    (ROOT / "studio/carousels" / slug / ".dry-run.json").write_text(json.dumps({"slug": slug, **data}, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    sys.exit(main())
