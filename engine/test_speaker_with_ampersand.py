"""who speaks may be a firm with "&", "and" or "of" in its name: its fact was refused as unsupported although the article says it word for word (E-315, midday-2026-12-21-v2)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fact_pack  # noqa: E402

ARTICLE = ("# Lock-ins worth $103 billion are about to expire\n2026-12-21T11:51:16+05:30\n\n"
           "The dates were compiled by {who}, a research firm. Trading volumes stayed steady through the week.\n\n"
           "“It is important to note that not all of these shares will come for sale as a sizable portion of these shares are also held by Promoter & Group,” {short} said.")
FACT = "{who} said not all of the shares will come for sale, as a sizable portion of these shares are also held by Promoter & Group."


def verdict(who, short, said_by):
    rows = [{"id": "F01", "text": FACT.format(who=said_by), "who": "retail investors", "sources": ["S01"]}]
    return fact_pack.check(rows, {"S01": ARTICLE.format(who=who, short=short)}, True, dates=True)[0]


@pytest.mark.parametrize("who,short", [("Nuvama Alternative & Quantitative Research", "Nuvama"), ("Bank of Baroda", "Baroda"), ("Nuvama Research", "Nuvama")])
def test_a_named_speaker_is_found_anywhere_in_the_article(who, short):
    assert verdict(who, short, who)["reason"] == "stated"          # not swapped for another sentence, nor held


def test_a_speaker_the_article_never_names_is_still_refused():
    row = verdict("Nuvama Alternative & Quantitative Research", "Nuvama", "Kotak Alternative & Quantitative Research")
    assert "Kotak" not in row["text"] or row["status"] != "OK"
