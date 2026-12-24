"""The five fresh validation posts run with every compatible switch on together (Archit's optimisation plan, 2026-12-24; the outside
audit through PR 560: the switches had been on for different test stories). studio/model-routing.json `validation` names the posts
and, per kind, every list a post must be in."""
import json
from pathlib import Path

ROUTING = Path(__file__).resolve().parent.parent / "studio/model-routing.json"


def at(tree, path):
    for key in path.split("."):
        tree = tree[key]
    return tree


def test_every_validation_post_has_every_switch():
    routing = json.loads(ROUTING.read_text())
    v = routing["validation"]
    missing = [f"{slug}: {path}" for kind, slugs in v["slugs"].items() for slug in slugs
               for path in v["lists"][kind] if slug not in at(routing, path)]
    assert not missing, "validation posts without a switch:\n" + "\n".join(missing)


def test_every_named_list_exists_and_every_post_has_a_kind():
    routing = json.loads(ROUTING.read_text())
    v = routing["validation"]
    for kind, paths in v["lists"].items():
        for path in paths:
            assert isinstance(at(routing, path), list), path
    assert set(v["slugs"]) <= set(v["lists"])
    for kind, slugs in v["slugs"].items():
        assert not slugs or v["lists"][kind], f"{kind} posts listed, but no switch lists for {kind}"
