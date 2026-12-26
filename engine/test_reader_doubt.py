"""E-537: a serious reader question in words the saved reviews never used is still no minor one; a plain "what is X" may stay."""
import pytest

import cold_read


@pytest.mark.parametrize("q", [
    "I can't tell what this is a share of",
    "This figure differs from the one two slides earlier",
    "The slide leaves out when this was measured",
    "I had to guess the year",
    "There is nothing here to compare it with",
])
def test_a_serious_question_is_never_minor(q):
    assert cold_read.IN_DOUBT.search(q)


@pytest.mark.parametrize("q", ["What does QIB stand for?", "What is a sponge iron plant?"])
def test_a_plain_word_question_may_stay(q):
    assert not cold_read.IN_DOUBT.search(q)
