#!/usr/bin/env python3
"""engine/trial_facts.py <slug> <note-file> — the one-call fact pack for a trial post, before the planner starts (2026-12-22).

premarket-2026-12-22 blocked at its facts stage: a Flash agent loop ran its 60-call trial cap without writing notes.md. For a post
whose `3_fact_pack` phase is on (studio/model-routing.json economics.budget.phase_slugs, or controller.trial_slugs) the engine
fetches the day's candidate links once (engine/fact_pack.py sources) and makes ONE tool-free DeepSeek call (fact_pack.py draft);
the engine then checks every figure against the fetched texts (two sources → OK, one → HOLD, never on screen). The table goes into
notes.md and the planner is told not to commission a facts stage. Too few OK rows → notes.md is left alone and the planner gets the
pack as leads for one capped facts stage. Exit 0 either way (it never blocks the build); 1 only on a crash.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
MIN_OK = 4
CANDIDATES = 8


def run(slug: str) -> str:
    import fact_pack
    import post_budget
    if not post_budget.phase_on("3_fact_pack", slug):
        return ""
    d = ROOT / "studio/carousels" / slug
    if (d / "notes.md").is_file() and (d / "notes.md").read_text().strip():
        return ""
    urls = fact_pack.candidate_urls(slug, CANDIDATES)
    if not urls:
        return "Fact pack: no candidate links for today; run one capped facts stage."
    fact_pack.sources(slug, urls)
    try:
        rows = fact_pack.draft(slug)
    except SystemExit as exc:                 # fewer than two sources fetched
        return f"Fact pack could not draft ({exc}); run one capped facts stage."
    ok = [r for r in rows if r.get("status") == "OK"]
    table = (d / "facts.md").read_text() if (d / "facts.md").is_file() else ""
    if len(ok) < MIN_OK:
        return (f"Fact pack drafted {len(rows)} rows but only {len(ok)} are confirmed by two sources (studio/carousels/{slug}/"
                "facts.md). Run ONE facts stage that confirms the missing figures from those leads and writes notes.md.")
    (d / "notes.md").write_text(f"# Notes · {slug}\n\n## Facts (one-call fact pack, engine/fact_pack.py; OK = two sources, "
                                "HOLD and DROPPED never go on screen)\n\n" + table)
    return (f"FACTS DONE by the one-call fact pack: notes.md holds {len(ok)} two-source rows (sources in sources.json). Do not "
            "commission a Flash facts or research stage; go straight to the editorial coordinator. A figure the plan needs that is "
            "not OK in notes.md is left out, not researched.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    note = run(sys.argv[1])
    if note:
        Path(sys.argv[2]).write_text(note + "\n")
        print(note)
