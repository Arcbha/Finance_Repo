"""a reader group is never told to have fallen, risen or closed where the company's share or the index did"""
import pytest

import edition
import editorial_coordinator as ec


def found(**s):
    return [x for x in edition.copy_errors(3, {"who": "shareholders", "fact": "", "heading": "Patanjali Foods puts its buyback on hold", "dek": "Shareholders wait for new terms.", **s}) if "own move" in x]


@pytest.mark.parametrize("line", ["On 18 December, shareholders’ shares fell 0.51%.", "Indian retail investors finish below the open across three indices."])
def test_the_company_s_or_index_s_move_is_not_the_reader_s(line):
    assert found(dek=line) and found(copy=[line])
    said = found(heading=line)[0]
    assert next(f for pat, f in ec.REWORD if pat.search(said)) == "heading"              # the slide words call writes it anew, no second plan call
    assert next(f for pat, f in ec.REWORD if pat.search(found(dek=line)[0])) == "dek"


@pytest.mark.parametrize("line", ["Shareholders lost 0.51% on the day.", "Patanjali Foods shares fell 0.51%.", "Traders closed positions before the holiday.",
                                  "Shareholders’ shares may be bought back at ₹425.", "Investors opened 1 crore accounts."])
def test_what_the_reader_does_is_the_reader_s(line):
    assert not found(dek=line)
