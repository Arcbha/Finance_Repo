import json

import fact_pack

ROWS = [{"id": f"F0{i}", "text": f"TCS rose {i}%", "sources": ["S01", "S02"]} for i in (1, 2, 3)]
WHOLE = json.dumps({"facts": ROWS})


def test_a_whole_answer_is_read_as_before():
    assert fact_pack.facts_in(WHOLE) == ROWS and fact_pack.facts_in("```json\n" + WHOLE + "\n```") == ROWS


def test_a_cut_off_answer_keeps_its_whole_facts():
    for end in range(WHOLE.index("TCS rose 3") + 3, len(WHOLE) - 3):
        got = fact_pack.facts_in(WHOLE[:end])
        assert got[:2] == ROWS[:2] and all(f["text"] in WHOLE for f in got)


def test_nothing_readable_is_no_facts_and_no_crash():
    for text in ("", "Sorry, I cannot.", "{", '{"facts": "none"}', '{"facts": [null, 3, {"text": 5}]}'):
        assert fact_pack.facts_in(text) == []


def test_odd_sources():
    odd = [{"text": "A", "sources": "S01"}, {"text": "B", "sources": [["S01"], {"id": 1}, "S02"]}, {"text": "C"}]
    assert [f["sources"] for f in fact_pack.facts_in(json.dumps({"facts": odd}))] == [["S01"], ["S02"], []]
