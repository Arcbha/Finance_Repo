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
LOOKUPS = 10          # editor 2026-12-22: an agent going outside the articles gets 5–10 calls, then the article's figure
CANDIDATES = 8


def run(slug: str, fresh: bool = False, urls: list | None = None, brief: str = "", need: int = MIN_OK) -> str:
    """fresh: the controller's facts stage (engine/produce.py) — today's pack again, whatever notes.md holds (test 11 of
    premarket-2026-12-22: the stage ran fact_pack.draft without the article rule and never wrote notes.md, so the plan cited
    yesterday's keys and the slide words the new ones). urls, brief, need: a deep dive brings its own sources, says what its one
    subject is and how many facts it takes (engine/edition_flow.py); it may stand on one article"""
    import fact_pack
    import post_budget
    if not post_budget.phase_on("3_fact_pack", slug):
        return ""
    d = ROOT / "studio/carousels" / slug
    if not fresh and (d / "notes.md").is_file() and (d / "notes.md").read_text().strip():
        return ""
    more = {} if urls is None else {"brief": brief, "least": 1}
    urls = fact_pack.candidate_urls(slug, CANDIDATES) if urls is None else urls
    if not urls:
        return "Fact pack: no candidate links for today; run one capped facts stage."
    if fresh:
        fact_pack.sources(slug, urls, fresh=True)
    else:
        fact_pack.sources(slug, urls)
    article = post_budget.phase_on("article_figures", slug)
    before = fact_pack.saved_rows(slug) if more else []
    try:
        rows = fact_pack.draft(slug, single_source=article, **more) if article else fact_pack.draft(slug, **more)
    except SystemExit as exc:                 # fewer than two sources fetched
        return f"Fact pack could not draft ({exc}); run one capped facts stage."
    # a deep dive brings its own sources and tells one story: counting different stories is for roundups only
    reserve, enough = more == {} and post_budget.phase_on("12_reserve_stories", slug), None
    if reserve:
        import reserve_stories
        rows, count, enough = reserve_stories.fill(slug, rows, article)
    if more and article and sum(r.get("status") == "OK" for r in rows) <= need:      # one more than the least: five facts for six slides told two of them twice (E-384)
        rows = fact_pack.top_up(slug, rows, before, need + 1)
    if post_budget.phase_on("33_attribution", slug):
        import source_notes
        rows = source_notes.settle(slug, rows)
    ok = [r for r in rows if r.get("status") == "OK"]
    rule = "printed in a fetched article (used as printed, attributed to it)" if article else "confirmed by two sources"
    if reserve and not enough:
        return (f"Fact pack: only {count} different stories qualified, reserve articles included (studio/carousels/{slug}/facts.md); a "
                "post needs more. Nothing further was called.")
    if not reserve and len(ok) < need:
        return (f"Fact pack drafted {len(rows)} rows but only {len(ok)} are {rule} (studio/carousels/{slug}/facts.md). Run ONE "
                f"facts stage of at most {LOOKUPS} calls that fills the gap from those articles and writes notes.md; then use the "
                "article's figure or a reserve story, never a longer search.")
    (d / "notes.md").write_text(notes_table(slug, ok, article))
    if post_budget.phase_on("33_attribution", slug):
        import said_on
        print("\n".join(f"facts: {x}" for x in said_on.settle(slug)) or "facts: every day is the day it was said")
    return (f"FACTS DONE by the one-call fact pack: notes.md holds {len(ok)} rows {rule} (sources in sources.json; the other "
            "candidates are the reserve stories). Do not commission a Flash facts or research stage; go straight to the editorial "
            "coordinator. A figure the plan needs that is not in notes.md is left out or its story swapped for a reserve one. "
            f"Only an angle the editor adds may be looked up outside the articles: one stage, at most {LOOKUPS} calls for the whole "
            "post, then the article's own figure.")


def notes_table(slug, ok, article):
    """only usable rows go into notes.md: the editorial coordinator treats every notes.md key as confirmed"""
    import json
    d = ROOT / "studio/carousels" / slug
    try:
        reg = {r["id"]: r.get("url", "") for r in json.loads((d / "sources.json").read_text())}
    except (OSError, ValueError, KeyError):
        reg = {}
    lines = [f"# Notes · {slug}", "",
             "## Facts (one-call fact pack, engine/fact_pack.py: " +
             ("a figure printed in a fetched article, attributed to that article" if article else "two sources per figure") +
             "; only usable rows are listed)", "",   # never "dropped"/"single source" here: those words make the section uncitable
             "| key | fact (as it goes on screen) | who | source 1 | source 2 | status |", "|---|---|---|---|---|---|"]
    used = set()
    for r in ok:
        src = (r.get("verified_in") or r.get("cited") or []) + ["—", "—"]
        used.update(x for x in src[:2] if x != "—")
        lines.append(f"| {r.get('id', '?')} | {r.get('text', '')} | {r.get('who', '')} | {src[0]} | {src[1]} | OK |")
    lines.append("")
    lines += [f"- {sid} — {reg[sid]}" for sid in sorted(used) if reg.get(sid)]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    fresh = "--fresh" in sys.argv
    d = ROOT / "studio/carousels" / sys.argv[1]
    before = (d / "notes.md").stat().st_mtime if (d / "notes.md").is_file() else None
    note = run(sys.argv[1], fresh)
    if note:
        Path(sys.argv[2]).write_text(note + "\n")
        print(note)
    if fresh and not note.startswith("FACTS DONE"):
        sys.exit(3)                     # the controller stops here: no plan on facts it did not make
