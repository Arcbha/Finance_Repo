"""token plan S8c: the flow reel's subject + P&L pack in Python (Screener stubbed, no network)"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import flow_facts  # noqa: E402

QS = ["Sep 2025", "Dec 2025", "Mar 2026", "Jun 2026", "Sep 2026"]
PAGE = ('<div data-company-id="2023"></div><section id="quarters"><table><tr><th></th>' + "".join(f"<th>{q}</th>" for q in QS) + "</tr>"
        + "".join(f"<tr><td>{n} +</td>" + "".join(f"<td>{v}</td>" for v in vals) + "</tr>" for n, vals in [
            ("Sales", ["42,344", "", "", "", "53,356"]), ("Expenses", ["37,264", "", "", "", "48,591"]),
            ("Operating Profit", ["5,080", "", "", "", "4,764"]), ("Interest", ["57", "", "", "", "68"]),
            ("Net Profit", ["3,349", "", "", "", "2,466"])]) + "</table></section>")
SCHED = {"Material Cost %": {"tooltips": {"Sep 2025": "₹30,459 Cr", "Sep 2026": "₹40,590 Cr"}},
         "Employee Cost %": {"tooltips": {"Sep 2025": "₹2,052 Cr", "Sep 2026": "₹2,350 Cr"}},
         "Other Expenses %": {"tooltips": {"Sep 2025": "₹4,747 Cr", "Sep 2026": "₹5,651 Cr"}}}


def fake_get(sched=SCHED, page=PAGE):
    return lambda url, timeout=25: json.dumps(sched) if "/api/" in url else page


def test_pack_per_100(monkeypatch):
    monkeypatch.setattr(flow_facts, "get", fake_get())
    p = flow_facts.pack("MARUTI")
    q = p["quarters"]["Sep 2026"]["per_100"]
    assert p["latest"] == "Sep 2026" and p["basis"] == "consolidated"
    assert (q["Material Cost"], q["Employee Cost"], q["Other Expenses"], q["operating_profit"]) == (76.1, 4.4, 10.6, 8.9)
    assert p["quarters"]["Sep 2025"]["per_100"]["operating_profit"] == 12.0


def test_lines_that_dont_add_up_are_dropped(monkeypatch):
    bad = {**SCHED, "Material Cost %": {"tooltips": {"Sep 2026": "₹10,000 Cr"}}}
    monkeypatch.setattr(flow_facts, "get", fake_get(bad))
    assert flow_facts.pack("MARUTI")["quarters"]["Sep 2026"]["expense_lines"] == {}


def test_broken_arithmetic_is_not_a_pack(monkeypatch):
    monkeypatch.setattr(flow_facts, "get", fake_get(page=PAGE.replace("4,764", "9,999")))
    assert flow_facts.pack("MARUTI") is None


COS = [{"name": "Maruti Suzuki", "symbol": "MARUTI", "match": ["Maruti"]}, {"name": "Swiggy", "symbol": "SWIGGY", "match": ["Swiggy"]},
       {"name": "Titan Company", "symbol": "TITAN", "match": ["Titan"]}]


def test_choose_rests_and_prefers_news():
    recent = [{"date": "2026-12-21", "subject": "Maruti Suzuki"}]
    assert [c["symbol"] for c in flow_facts.choose(date(2026, 12, 23), "", COS, recent, "Titan shares jump")] == ["TITAN", "SWIGGY"]
    assert [c["symbol"] for c in flow_facts.choose(date(2026, 12, 23), "", COS, recent, "")] == ["SWIGGY", "TITAN"]


def test_note_names_the_subject_or_nothing():
    assert [c["symbol"] for c in flow_facts.choose(date(2026, 12, 23), "do Swiggy today", COS, [], "")] == ["SWIGGY"]
    assert flow_facts.choose(date(2026, 12, 23), "do the Budget", COS, [], "") == []


def test_run_off_writes_empty_note(monkeypatch, tmp_path):
    monkeypatch.setattr(flow_facts, "phase_on", lambda slug: False)
    n = tmp_path / "n.txt"
    assert flow_facts.run("flow-2026-12-23", n) == "not handled" and n.read_text() == ""


def test_run_writes_pack_and_note(monkeypatch, tmp_path):
    monkeypatch.setattr(flow_facts, "ROOT", tmp_path)
    monkeypatch.setattr(flow_facts, "phase_on", lambda slug: True)
    monkeypatch.setattr(flow_facts, "get", fake_get())
    monkeypatch.setattr(flow_facts, "choose", lambda today, note="": COS[:1])
    n = tmp_path / "n.txt"
    line = flow_facts.run("flow-2026-12-23", n)
    assert "Maruti Suzuki" in line
    text = n.read_text()
    assert "Do NOT run a topic stage" in text and "--max-turns 15" in text and "flow-2026-12-23/facts-pack.json" in text
    assert json.loads((tmp_path / "studio/flowviz/flow-2026-12-23/facts-pack.json").read_text())["latest"] == "Sep 2026"


def test_routing_trial_is_tomorrow_only():
    r = json.loads((Path(__file__).resolve().parents[1] / "studio/model-routing.json").read_text())
    b = r["primary"]["economics"]["budget"]
    assert b["phases"]["9_flow_facts"].startswith("off") and b["phase_slugs"]["9_flow_facts"] == ["flow-2026-12-23"]
