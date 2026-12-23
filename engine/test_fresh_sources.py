"""A stage redone on request reads today's links, not the ones an earlier run left behind (test 11 of premarket-2026-12-22)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import article  # noqa: E402
import fact_pack  # noqa: E402


@pytest.fixture
def post(tmp_path, monkeypatch):
    monkeypatch.setattr(fact_pack, "folder", lambda slug: tmp_path)
    monkeypatch.delenv("RM_PAID_FRESH", raising=False)
    read = []

    def fake(url):
        read.append(url)
        if "refuse" in url:
            raise OSError("403")
        return {"headline": url, "published": "today", "paragraphs": [f"text {len(read)} of {url}"], "domain": "x"}, "html"
    monkeypatch.setattr(article, "read", fake)
    fact_pack.sources("p", ["old1", "old2", "refuse", "keep"])
    read.clear()
    return tmp_path, read


def test_fresh_registry_holds_only_todays_links(post):
    d, read = post
    reg = fact_pack.sources("p", ["new", "keep"], fresh=True)
    assert [(r["id"], r["url"]) for r in reg] == [("S01", "new"), ("S02", "keep")] and read == ["new", "keep"]
    assert sorted(p.name for p in (d / "sources").iterdir()) == ["S01.md", "S02.md"]
    assert "of new" in fact_pack.source_texts("p")["S01"] and len(fact_pack.source_texts("p")) == 2


def test_a_refusal_now_keeps_the_earlier_text_marked(post, monkeypatch):
    def refuse(url):
        raise OSError("403")
    monkeypatch.setattr(article, "read", refuse)
    reg = fact_pack.sources("p", ["keep", "new"], fresh=True)
    assert reg[0]["cached"] and reg[0]["ok"] and "of keep" in fact_pack.source_texts("p")["S01"]
    assert not reg[1]["ok"]


def test_resuming_a_crash_does_not_download_again(post, monkeypatch):
    d, read = post
    monkeypatch.setenv("RM_PAID_FRESH", "0")
    fact_pack.sources("p", ["keep", "refuse"], fresh=True)
    assert read == ["refuse"]                      # a link that refused earlier is tried again


def test_an_ordinary_run_still_fetches_once(post):
    d, read = post
    fact_pack.sources("p", ["old1", "new"])
    assert read == ["new"] and [r["id"] for r in json.loads((d / "sources.json").read_text())][-1] == "S05"


def test_the_top_stories_are_the_ones_kept(post):
    d, read = post
    reg = fact_pack.sources("p", [f"u{i}" for i in range(fact_pack.MAX_SOURCES + 3)], fresh=True)
    assert sorted(fact_pack.source_texts("p")) == [f"S{i:02d}" for i in range(1, fact_pack.MAX_SOURCES + 1)]
    assert [r["id"] for r in reg if r.get("reserve")] == [f"S{fact_pack.MAX_SOURCES + i}" for i in (1, 2, 3)]


def test_a_build_request_reads_each_page_once(post, monkeypatch):
    """a crash after the paid answer: the next run must send the same words, reserve articles and refusals included, also in a redo"""
    d, read = post
    monkeypatch.setenv("REQ", "build-1")
    monkeypatch.setenv("RM_PAID_FRESH", "1")

    def stage():
        fact_pack.sources("p", ["keep", "refuse", "new"], fresh=True)
        fact_pack.sources("p", ["reserve"])
        return fact_pack.source_texts("p")
    first = stage()
    assert read == ["keep", "refuse", "new", "reserve"] and len(first) == 3
    assert stage() == first and len(read) == 4
    monkeypatch.setenv("REQ", "build-2")
    assert stage() != first and len(read) == 8
