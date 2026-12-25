"""engine/audit_cases.py: every audit case stays in the list, and a case without a test is never passed over"""
import audit_cases as a


def test_a_case_is_found_where_its_test_names_it(tmp_path):
    (tmp_path / "test_x.py").write_text('''"""R09 in the file's own docstring names no test"""
import pytest
# R04: two rules that disagree
def test_one(): pass
@pytest.mark.parametrize("x", [
    1,  # R07
])
def test_two(x):
    """R05"""
class TestThree:
    def test_in(self): "R11"
''')
    got = a.tests(tmp_path)
    assert got["R04"] == ["test_x.py::test_one"] and got["R05"] == got["R07"] == ["test_x.py::test_two"]
    assert got["R11"] == ["test_x.py::TestThree::test_in"]
    assert got["R09"] == [] and got["R15"] == []                 # a KNOWN test that is not there covers nothing


def test_the_known_tests_exist():
    have = a.tests()
    assert len(a.CASES) >= 25 and all(i in have[c] for c, ids in a.KNOWN.items() for i in ids)


def test_an_uncovered_case_fails_the_run(monkeypatch, capsys):
    monkeypatch.setattr(a.sys, "argv", ["audit_cases.py"])
    monkeypatch.setattr(a, "tests", lambda: {c: [] if c == "R12" else [f"test_x.py::test_{c}"] for c in a.CASES})
    monkeypatch.setattr(a, "failed", lambda ids: {"test_x.py::test_R03": "assert 0"})
    assert a.main() == 1
    out = capsys.readouterr().out
    assert "✗ R12" in out and "not covered yet" in out and "✗ R03" in out and f"{len(a.CASES) - 2} of {len(a.CASES)}" in out


def test_a_listed_test_that_is_gone_fails_its_case(tmp_path):
    (tmp_path / "test_x.py").write_text("def test_here():\n    pass\n")
    bad = a.failed(["test_x.py::test_here", "test_x.py::test_renamed"], tmp_path)
    assert list(bad) == ["test_x.py::test_renamed"]


def test_every_logged_failure_names_a_test_that_is_there():
    """the error log is the case list from E-330 on: a failure logged without its test fails here, before it is merged"""
    assert not [c for c, (_, ids) in a.logged(a.LOG.read_text()).items() if not ids]


def test_an_entry_covers_what_it_names(tmp_path):
    (tmp_path / "test_x.py").write_text("def test_one():\n    pass\n")
    text = ("## E-329 · 2026-12-25 · old\n- Check: none\n## E-901 · 2026-12-25 · A\n- Check: engine/test_x.py (`test_one`)\n"
            "## E-902 · 2026-12-25 · B\n- Check: engine/test_x.py.\n## E-903 · 2026-12-25 · C\n- Check: `test_gone` in engine/test_gone.py\n")
    assert a.logged(text, tmp_path) == {"E-901": ("A", ["test_x.py::test_one"]), "E-902": ("B", ["test_x.py"]), "E-903": ("C", [])}
