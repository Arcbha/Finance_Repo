"""E-729: a headline that counts its companies ("Two apps handled …") lost their real marks, though the line under it names both"""
import pytest

import marks as M

FACTS = [{"text": "In November 2026, PhonePe had a 44.9% share of UPI transactions, Google Pay 31.4% and Paytm 7.8%.", "status": "OK"}]
lead = lambda h, d: M.subjects({"slides": [{"heading": h, "dek": d}, {"heading": "x"}]}, FACTS)["lead"]  # noqa: E731


@pytest.mark.parametrize("h,d,want", [
    ("Two apps handled *three in four* UPI payments", "PhonePe and Google Pay, November 2026.", ["PhonePe", "Google Pay"]),
    ("Both payment apps sit above the limit", "PhonePe and Google Pay have until 2027.", ["PhonePe", "Google Pay"]),
    ("Three apps handle most UPI payments", "PhonePe, Google Pay and Paytm, November 2026.", ["PhonePe", "Google Pay", "Paytm"]),
    ("PhonePe gets another year", "Google Pay gets it too.", ["PhonePe"]),                      # the headline names its own subject
    ("Two apps handled three in four UPI payments", "PhonePe, Google Pay and Paytm compete.", []),     # which two?
    ("Two apps handled three in four UPI payments", "PhonePe leads.", []),
    ("UPI payments hit a record", "PhonePe and Google Pay lead.", []),                          # not about the two
    ("UPI gives apps two more years", "PhonePe and Google Pay have to shrink.", []),            # two counts years
    ("Two apps handled three in four UPI payments", "Yes Bank and PhonePe, November 2026.", []),        # one of them stands in no confirmed fact: one mark would take sides
])
def test_who_the_cover_is_about(h, d, want):
    assert lead(h, d) == want
