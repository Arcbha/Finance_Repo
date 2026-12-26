"""A headline that opens with the company's name names it (cover call of evening-2026-12-24-v2: "PhonePe’s fintech business
reverses its net loss" was refused as naming nothing a reader can check, and the build ended there)."""
import editorial


def refused(head, lines=(), companies=()):
    return bool(editorial.headline_issues([(1, head)], [head, *lines], companies))


def test_a_capital_inside_a_word_is_a_name():
    assert not refused("PhonePe’s fintech business reverses its net loss")
    assert not refused("PhonePe reverses its net loss")


def test_a_possessive_is_the_same_name():
    line = "Shares of Vedanta fell on Friday."
    assert not refused("Vedanta’s shares fall", [line])
    assert not refused("Vedanta's shares fall", [line])
    assert not refused("Vedanta shares fall", ["Holders of Vedanta’s shares lost money."])


def test_a_mood_still_names_nothing():
    for head in ("Three falls. Now the open.", "Banks did the lifting.", "The bill’s still open.", "It’s a loss on the books"):
        assert refused(head), head


def test_a_first_word_with_a_plain_capital_is_still_no_name():
    assert refused("Freight’s cost burned the profit", ["Freight ate it."])
