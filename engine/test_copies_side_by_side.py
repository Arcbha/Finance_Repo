"""scratch copies made side by side never lose each other's entry in git's list (E-618)"""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import rehearse


def a_repo(tmp_path):
    repo = tmp_path / "src"
    repo.mkdir()
    run = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], cwd=repo, check=True, capture_output=True)  # noqa: E731
    run("init", "-q")
    for n in range(300):
        (repo / f"f{n}").write_text(str(n))
    run("add", "-A")
    run("commit", "-qm", "x")
    return repo.resolve()


def test_no_two_copies_share_a_name(tmp_path, monkeypatch):
    monkeypatch.setattr(rehearse, "ROOT", a_repo(tmp_path))
    monkeypatch.setattr(rehearse.tempfile, "tempdir", str(tmp_path))
    one, two = rehearse.new_copy(), rehearse.new_copy()
    assert str(rehearse.ROOT) in rehearse.git("worktree", "list", cwd=one).stdout             # copies of the small folder, never of the studio
    assert one.name != two.name                                # git files a copy under its last name
    assert rehearse.new_copy(tmp_path / "kept") == tmp_path / "kept" == rehearse.new_copy(tmp_path / "kept")          # a kept one is made again in place


def test_copies_made_and_dropped_side_by_side_all_come_out_whole(tmp_path, monkeypatch):
    """two replays on the card of 31 December broke on "unable to write new index file" with 89 GB free; before this, 58 of 360 such copies did"""
    monkeypatch.setattr(rehearse, "ROOT", a_repo(tmp_path))
    monkeypatch.setattr(rehearse.tempfile, "tempdir", str(tmp_path))

    def make(_):
        sb = rehearse.new_copy()
        r = rehearse.git("checkout", "-q", "HEAD", cwd=sb)
        whole = len(list(Path(sb).glob("f*"))) == 300
        rehearse.git("worktree", "remove", "--force", str(sb))
        return "" if whole and not r.returncode else r.stderr or "not whole"

    with ThreadPoolExecutor(6) as pool:
        assert [x for x in pool.map(make, range(90)) if x] == []
