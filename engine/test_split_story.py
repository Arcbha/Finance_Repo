"""E-508: a cover's two lines tell one story."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_build  # noqa: E402

BOTH = ["National Stock Exchange of India Limited", "BSE Limited"]


def test_a_dek_that_starts_on_another_company_is_refused():
    got = cover_build.split_story("National Stock Exchange of India hits record ₹2,749",
                                  "BSE Limited will cut share trading fees from 1 January 2027.", BOTH)
    assert got and "one story" in got[0]


def test_the_same_company_or_none_passes():
    ok = cover_build.split_story
    assert ok("BSE Limited cuts share fees by 20%", "It starts on 1 January 2027. National Stock Exchange of India shares hit a record.", BOTH) == []
    assert ok("BSE Limited cuts share fees", "BSE will charge less than NSE.", BOTH) == []
    assert ok("Banks run over ₹3 trillion short", "The RBI is asking how they will repay.", BOTH) == []
    assert ok("NSE shares hit a record", "National Stock Exchange of India shares rose 18%.", BOTH) == []
