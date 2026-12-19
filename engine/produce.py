"""Opt-in controller for the pre-art handoff. CLI only inspects saved work, never buys art."""
import argparse
import hashlib
import json
import os
import re
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

import autofix
import slide_build

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class StepResult:
    step: str
    status: str
    problems: list = field(default_factory=list)
    calls: list = field(default_factory=list)


def digest(files):
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None for p in files}


def atomic(path, data):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(f.name, path)


def checkpoint(d, name, inputs, outputs, action):
    """Persist intent before dispatch. An interrupted call requires reconciliation, never a blind retry."""
    state = d / f".produce-{name}.json"
    before = digest(inputs)
    if None in before.values():
        return StepResult(name, "blocked", ["Missing input: " + k for k, v in before.items() if v is None])
    old = json.loads(state.read_text()) if state.exists() else {}
    if old.get("status") == "running":
        return StepResult(name, "blocked", ["Reconcile interrupted dispatch before retry"])
    if old.get("inputs") == before and old.get("outputs") == digest(outputs):
        if old["status"] == "done":
            return StepResult(name, "skipped")
        return StepResult(name, "blocked", old["problems"])
    atomic(state, dict(status="running", inputs=before))
    result = action()
    after = digest(outputs)
    if result.status == "done" and (not after or None in after.values() or result.problems):
        result.status = "failed"
        result.problems.append("Incomplete step outputs")
    atomic(state, dict(**asdict(result), inputs=digest(inputs), outputs=after))
    return result


def inspect_post(slug):
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        raise ValueError("invalid slug")
    d = ROOT / "studio/carousels" / slug
    spec = json.loads((d / "carousel.json").read_text())
    slides = spec["slides"]
    missing = [f"slide {i}: missing {s['block']} body" for i, s in enumerate(slides, 1)
               if 1 < i < len(slides) and s.get("block") in slide_build.BLOCKS and slide_build.missing_body(s)]
    gates = list(autofix.failing(d))
    if not (d / "audit.txt").is_file() or not (d / "audit.txt").read_text().startswith("PASS"):
        if not gates:
            gates.append("No passing audit")
    return [StepResult("body", "blocked" if missing else "done", missing),
            StepResult("recorded-audit", "blocked" if gates else "done", gates)]


def structured_slides(slug, ask):
    """Explicit provider injection for isolated trials. No automatic fallback to a shell worker."""
    d = slide_build.folder(slug)
    cj = d / "carousel.json"
    source = d / "facts.json"
    if not source.is_file():
        return StepResult("slides", "blocked", ["Verified fact pack required"])
    spec = slide_build.load(slug)
    if not slide_build.prepared(spec):
        return StepResult("slides", "blocked", ["Coordinator plan required"])
    pack = slide_build.facts(slug)
    for n, s in enumerate(spec["slides"][1:-1], 2):
        if not slide_build.cites(s) or any(pack.get(k, {}).get("status") != "OK" for k in slide_build.cites(s)):
            return StepResult("slides", "blocked", [f"slide {n}: unverified citation"])
    def build():
        calls = []
        def tracked(prompt):
            row = dict(post=slug, step="slides", provider="deepseek", role="body", purpose="testing", rc=1)
            calls.append(row)
            answer, usage = ask(prompt)
            row.update(rc=0, tokens=usage)
            return answer, usage
        try:
            code = slide_build.plan(slug, ask_fn=tracked)
        except (ValueError, RuntimeError, OSError) as exc:
            return StepResult("slides", "failed", [type(exc).__name__], calls)
        final = slide_build.load(slug)
        bad = slide_build.check_all(final, range(2, len(final["slides"])), pack, slide_build.layouts())
        issues = [f"slide {n}: {msg}" for n, lines in bad.items() for msg in lines]
        if code and not issues:
            issues.append("Slide generation incomplete")
        return StepResult("slides", "failed" if issues else "done", issues, calls)
    inputs = [source, d / "notes.md", cj]
    if (d / "cover-strategy.md").is_file():
        inputs.append(d / "cover-strategy.md")
    return checkpoint(d, "slides", inputs, [cj], build)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slugs", nargs="+")
    args = parser.parse_args()
    report = {slug: [asdict(r) for r in inspect_post(slug)] for slug in args.slugs}
    print(json.dumps(report, indent=2))
    raise SystemExit(1 if any(r["problems"] for rows in report.values() for r in rows) else 0)
