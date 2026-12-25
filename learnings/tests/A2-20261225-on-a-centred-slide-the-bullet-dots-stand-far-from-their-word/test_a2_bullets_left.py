"""Account 2: a list keeps its text beside its dots or numbers on a centred slide. The saved case is evening-2026-12-21-v5 slide 4."""
import re
from pathlib import Path


def test_a_list_on_a_centred_slide_is_set_from_the_left():
    css = (Path(__file__).parent / "compose.py").read_text()
    assert ".cz-text.center{text-align:center}" in css
    rule = re.search(r"\.cz-text\.center \.g-bul,\.cz-text\.center \.g-num\{([^}]*)\}", css)
    assert rule and "text-align:left" in rule[1]
