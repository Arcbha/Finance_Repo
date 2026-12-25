"""the public repository never holds a live key (Archit 2026-12-25)"""
import secret_scan


def test_no_tracked_file_holds_a_key():
    assert secret_scan.scan() == []


def test_a_key_is_found_and_never_printed(tmp_path, monkeypatch, capsys):
    fake = "sk-" + "ant-" + "a1B2" * 12                      # built here, so this file holds no key itself
    (tmp_path / "notes.md").write_text(f"x\nANTHROPIC = {fake}\nhttps://news.example/ask-{'q' * 40}\n")
    monkeypatch.setattr(secret_scan, "ROOT", tmp_path)
    assert [(f, n) for f, n, _ in secret_scan.scan(["notes.md"])] == [("notes.md", 2)]
    monkeypatch.setattr("sys.argv", ["secret_scan.py", "notes.md"])
    try:
        secret_scan.main()
    except SystemExit as e:
        assert e.code == 1
    assert fake not in capsys.readouterr().out
