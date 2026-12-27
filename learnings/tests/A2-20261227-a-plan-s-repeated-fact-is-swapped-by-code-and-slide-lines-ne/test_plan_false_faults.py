"""the stock-split plan of evening-2026-12-27-v3 stopped after two calls on faults that were none, or that the next step settles (E-603)"""
import editorial_coordinator as ec

FACT = "| F09 | Shares touched their 52-week high level of ₹4,160.25 per share on July 22, 2026. | holders | S01 | — | OK · values 09 2026 22 4,160.25 52 ₹4,160.25 |"


def owner_faults(heading):
    slide = {"heading": heading, "dek": "", "copy": []}
    args = {"k": 6, "key": "F09", "fact": FACT, "slide": slide}
    return [x for x in ec.figure_problems(**args) if "keeps its owner" in x]


def test_the_52_of_52_week_is_no_figure_a_word_owns():
    assert not owner_faults("The company touched ₹4,160.25 a share in July")


def test_a_swap_that_leaves_only_wording_is_kept(monkeypatch):
    """moving slide 4 to the untold fact left slide 2 without its group's name, which the slide words call writes"""
    import codex_lean
    import post_budget
    notes = "| F01 | The board approved a 5:1 split. | holders | S01 | — | OK |\n| F08 | The stock rallied nearly 200% in five years. | holders | S01 | — | OK |"
    monkeypatch.setattr(codex_lean, "on", lambda slug: True)
    monkeypatch.setattr(post_budget, "phase_on", lambda *a: True)
    monkeypatch.setattr(ec.edition_plan, "effect_stands", lambda *a: None)
    monkeypatch.setattr(ec.edition_plan, "asks", lambda slug: True)
    monkeypatch.setattr(ec, "fact_index", lambda n: dict(zip(("F01", "F08"), n.splitlines())))
    monkeypatch.setattr(ec, "fact_status", lambda n: {})
    plan = {"slides": [{"n": 1, "cite": "F01"}, {"n": 2, "cite": "F01", "heading": "a", "dek": "b"}, {"n": 3, "cite": "F01", "heading": "c", "dek": "d"}, {"n": 4, "cite": "F01"}]}
    first = ["slide 3: F01 is already slide 2's fact, and F08 has no slide: tell one of those"]
    group = "slide 2: name the affected group (who) in the headline, dek or copy"
    got, left, moved = ec.own_facts(plan, first, 4, lambda p: [group], "x", notes)
    assert got["slides"][2]["cite"] == "F08" and left == [group] and list(moved) == [3]
    kept, same, none = ec.own_facts(plan, first, 4, lambda p: ["slide 2: fact `F01` is dropped in the notes"], "x", notes)
    assert kept is plan and same == first and none == {}
