import json
import schedule
import studio_prompt
import build_now
import popculture
import flash_agent


def test_fifo(tmp_path, monkeypatch):
    monkeypatch.setattr(schedule, "SCH", tmp_path / "studio/schedule")
    monkeypatch.setattr(build_now, "Q", schedule.SCH / "build")
    (tmp_path / "engine").symlink_to(studio_prompt.ROOT / "engine")
    monkeypatch.setattr(studio_prompt, "ROOT", tmp_path)
    folder = schedule.SCH / "flow-topics"
    for name, topic in (("00", " "), ("02", "Trade"), ("01", "Indian GST")):
        schedule.wj(folder / (name + ".json"), dict(topic=topic, status="queued"))
    for index, topic in enumerate(["Indian GST", "Trade", ""]):
        slug = f"flow-2026-12-{16 + index}"
        schedule.queue_run(slug, dict(kind="flowviz", id="flowviz"), slug)
        (req,) = build_now.Q.glob("*-" + slug + ".json")
        assert schedule.rj(req)["note"] == topic
        monkeypatch.setenv("REQ", req.stem)
        prompt = studio_prompt.build("/dev/null", "planner")
        assert slug in prompt and topic in prompt and "WebFetch" in prompt
        assert "edition.py" not in prompt
    assert schedule.rj(folder / "01.json")["slug"] == "flow-2026-12-16"


def test_used(tmp_path, monkeypatch):
    monkeypatch.setattr(schedule, "ROOT", tmp_path)
    monkeypatch.setattr(schedule, "ART", tmp_path / "studio/artwork")
    slug = "premarket-2026-12-11"
    art = schedule.ART / "art-id/art.json"
    schedule.wj(
        art,
        dict(
            id="art-id",
            bookmark="ref",
            by="choose",
            slot="premarket",
            use_on="2026-12-11",
            status="saved",
        ),
    )
    file = tmp_path / "studio/posters" / (slug + "-cover") / "poster.json"

    def render(chose):
        schedule.wj(
            file, dict(coverTest=dict(artwork=dict(offered=["art-id"], chose=chose)))
        )
        schedule.art_settle(slug)
        return schedule.rj(art)

    assert render(None)["status"] == "saved"
    assert render("ref")["status"] == "used"
    assert "ref" in schedule._taken()
    assert render(None)["status"] == "released"
    schedule.wj(art, dict(schedule.rj(art), released_by="editor"))
    assert render("ref")["status"] == "released"


def test_pop_drop(tmp_path, monkeypatch):
    monkeypatch.setattr(popculture, "ROOT", tmp_path)
    monkeypatch.setattr(popculture, "POP", tmp_path / "studio/popculture")
    popculture.save(
        dict(id="test", name="Fixture", uses=[dict(status="picked", slug="post")])
    )
    schedule.wj(tmp_path / "studio/carousels/post/popculture.json", {"cue": None})
    popculture.settle("post")
    assert popculture.find("test")["uses"] == []


def test_failed_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(build_now, "ROOT", tmp_path)
    schedule.wj(tmp_path / "studio/jobs/example.json", dict(status="blocked"))
    assert not build_now.output_of("resume", "example", ok=True)[0]
    d = tmp_path / "studio/flowviz/flow-test"
    (d / "out").mkdir(parents=True)
    (d / "out/flow-test.mp4").write_bytes(b"fixture")
    (d / "audit.txt").write_text("FAIL")
    assert not build_now.output_of("flowviz", "flow-test")[0]
    (d / "audit.txt").write_text("PASS")
    assert build_now.output_of("flowviz", "flow-test")[0]


def test_trim():
    messages = [
        dict(role="user", content=[dict(type="tool_result", content="x" * 2400)])
        for _ in range(25)
    ]
    tail = json.dumps(messages[-6:])
    flash_agent.trim(messages, target=30000, keep=6)
    assert flash_agent.size(messages) < 30000 and json.dumps(messages[-6:]) == tail


def test_reconcile_resume_and_recovery(tmp_path, monkeypatch):
    monkeypatch.setattr(build_now, "ROOT", tmp_path)
    path = tmp_path / "studio/schedule/runs/2026-12-15-midday.json"
    schedule.wj(path, dict(status="started", slug="midday-2026-12-15"))
    req = dict(
        kind="resume",
        slug="midday-2026-12-15",
        status="failed",
        finished="end",
        error="limit",
    )
    build_now.sync_schedule(req)
    assert schedule.rj(path)["error"] == "limit"
    build_now.sync_schedule(dict(req, status="done", verdict="CHOOSE"))
    assert schedule.rj(path)["status"] == "choose" and "error" not in schedule.rj(path)
    build_now.sync_schedule(dict(req, kind="revise", note="Cover option c", status="done", verdict="PASS"))
    assert schedule.rj(path)["status"] == "done" and "error" not in schedule.rj(path)
