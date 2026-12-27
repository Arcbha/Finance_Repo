"""the news Action's reading of saved links (engine/article.py --pending). No network."""
import json

import article


def test_a_lead_that_is_no_link_does_not_end_the_run(tmp_path, monkeypatch, capsys):
    # news/inbox/evening-2026-12-08 has the lead "article-lead.md": every run after it died there and saved nothing (E-595)
    (tmp_path / "a").mkdir()
    (tmp_path / "a/meta.json").write_text(json.dumps({"url": "https://x.example/1", "read": True, "leads": ["article-lead.md", "https://x.example/2"]}))
    asked = []

    def read(url):
        asked.append(url)
        raise article.ReadError("offline")
    monkeypatch.setattr(article, "NEWS", tmp_path)
    monkeypatch.setattr(article, "read", read)
    article.pending()
    assert asked == ["https://x.example/2"] and "not a link" in capsys.readouterr().out
