"""an acronym the facts print only in the plural keeps its capitals (midday-2026-12-25-v2, actual fact and line)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preflight

NOTES = "| F01 | Sebi proposed extending the automated freezing of PANs of designated persons to cover all unpublished price sensitive information. | staff | S01 | — | OK |"


def test_a_plural_acronym_counts():
    line = "During the pause, people whose PAN is flagged cannot trade that company’s shares."
    assert preflight._decap(line, preflight.notes_acronyms(NOTES)) == line
    assert preflight._decap("Trades STOP now", preflight.notes_acronyms(NOTES)) == "Trades stop now"
