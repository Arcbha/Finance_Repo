"""the reason in the cover's own fact is told on some slide (evening-2026-12-19-v2). Shortened actual words."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clear_copy

FACT = "Patanjali Foods has put its proposed ₹965-crore share buyback on hold and will revisit its terms, citing volatility and a decline in the share price."


def post(last_line):
    return [{"title": "Patanjali Foods pauses its ₹965-crore buyback", "dek": "Shareholders now have to wait.", "cite": "F01"},
            {"heading": "Patanjali Foods set a ₹965-crore ceiling", "dek": "This was the most it proposed to spend.", "block": "para", "copy": [last_line], "cite": "F01"},
            {"heading": "Follow The Rupee Magazine"}]


def test_a_reason_no_slide_tells_is_asked_for():
    got = clear_copy.reason_lost(post("The company will revisit the terms."), {"F01": {"text": FACT}})
    assert "volatility" in got[2][0]
    assert any("no slide says why" in x for x in clear_copy.read(post("The company will revisit the terms."), {"F01": {"text": FACT}})[2])


def test_a_told_reason_or_a_fact_without_one_stays_silent():
    assert not clear_copy.reason_lost(post("It pointed to a volatile and declining share price."), {"F01": {"text": FACT}})
    for fact in ("Patanjali Foods has put its buyback on hold.", "Contracts worth $82 billion are due to mature between December 21 and March 31."):
        assert not clear_copy.reason_lost(post("The company will revisit the terms."), {"F01": {"text": fact}})
