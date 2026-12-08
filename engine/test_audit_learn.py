"""engine/audit_learn.py: lessons, fix recipes and proposals from a synthetic run history"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_learn as AL


def setup(tmp, monkeypatch):
    for name, rel in {"ROOT": "", "LEDGER": "studio/audit-ledger.jsonl", "STATE": "studio/audit-learn/state",
                      "RECIPES": "studio/audit-learn/recipes.json", "LESSONS": "studio/LESSONS.md",
                      "PROPOSALS": "studio/rule-proposals", "GATES": "studio/gates.json", "RATINGS": "studio/ratings.json",
                      "REQUESTS": "studio/requests.md"}.items():
        monkeypatch.setattr(AL, name, tmp / rel if rel else tmp)
    (tmp / "studio").mkdir()
    (tmp / "studio/gates.json").write_text(json.dumps({"carousel_taste": ["Look rotation"], "poster_taste": []}))
    (tmp / "studio/requests.md").write_text("# requests\n")


def audit(tmp, slug, fails, spec):
    d = tmp / "studio/carousels" / slug
    d.mkdir(parents=True, exist_ok=True)
    head = "PASS" if not fails else f"FAIL — {len(fails)} gate(s)"
    (d / "audit.txt").write_text(head + "\ncarousel x\n✓ Slide count · 8 · want 3–10\n" +
                                 "".join(f"✗ {g} · bad · want good\n" for g in fails))
    (d / "carousel.json").write_text(json.dumps(spec))
    AL.record("carousel", slug, quiet=True)


def test_parse_formats():
    f = AL.parse("FAIL\n✗ Spacing · gap 12 · want ≥ 24 px\n✗ Size: 1080×1080\n✓ Fine · ok")
    assert [x["gate"] for x in f] == ["Spacing", "Size"] and f[0]["want"] == "≥ 24 px"


def test_lessons_recipes_proposals(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch)
    liked = []
    for i in range(4):
        slug = f"post-{i}"
        audit(tmp_path, slug, ["Header contrast (pixels)", "Depth (not flat)"], {"slides": [{"ink": "dark"}]})
        audit(tmp_path, slug, ["Depth (not flat)"], {"slides": [{"ink": "light"}]})        # contrast cleared by ink
        audit(tmp_path, slug, ["Depth (not flat)"], {"slides": [{"ink": "light"}]})
        liked.append({"slug": slug, "published": True})
    (tmp_path / "studio/ratings.json").write_text(json.dumps(liked))
    AL.review(quiet=True)
    lessons = (tmp_path / "studio/LESSONS.md").read_text()
    assert "## Header contrast (pixels) — failed in 4" in lessons
    assert "slides[0].ink` → light" in lessons                                             # the fix recipe
    props = {p.stem: json.loads(p.read_text()) for p in (tmp_path / "studio/rule-proposals").glob("*.json")}
    assert props["taste-depth-not-flat"]["status"] == "pending"                           # failing on posts the editor published
    assert "engine-depth-not-flat" in props                                               # stuck after 3 runs on ≥ 2 posts
    assert "taste-header-contrast-pixels" not in props                                    # cleared, so not too strict
    # a rejected proposal is never re-asked; an accepted engine request is filed once
    p = tmp_path / "studio/rule-proposals/taste-depth-not-flat.json"
    j = json.loads(p.read_text()); j["status"] = "rejected"; p.write_text(json.dumps(j))
    e = tmp_path / "studio/rule-proposals/engine-depth-not-flat.json"
    j = json.loads(e.read_text()); j["status"] = "accepted"; e.write_text(json.dumps(j))
    AL.review(quiet=True); AL.review(quiet=True)
    assert json.loads(p.read_text())["status"] == "rejected"
    assert (tmp_path / "studio/requests.md").read_text().count("audit learn: 'Depth (not flat)'") == 1


def test_lesson_retires(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch)
    for i in range(3):
        audit(tmp_path, f"old-{i}", ["Spacing"], {})
    AL.review(quiet=True)
    assert "## Spacing" in (tmp_path / "studio/LESSONS.md").read_text()
    for i in range(10):
        audit(tmp_path, f"new-{i}", [], {})
    AL.review(quiet=True)
    assert "## Spacing" not in (tmp_path / "studio/LESSONS.md").read_text()


def test_taste_checks_never_become_lessons(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch)
    for i in range(4):
        audit(tmp_path, f"p-{i}", ["Look rotation"], {})
    AL.review(quiet=True)
    assert "Look rotation" not in (tmp_path / "studio/LESSONS.md").read_text()
