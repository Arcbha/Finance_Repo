"""E-734: "puts in money in return for shares" stood as lines on a white card, the same card as in the post before. Who gives what to whom is drawn. Written before the first run."""
import pytest

import marks
import told_pages as T

F = lambda t: [{"text": t}]  # noqa: E731
YES = "Sumitomo Mitsui Banking Corporation will invest up to ₹53,180 crore in Yes Bank for new shares."


@pytest.fixture(autouse=True)
def shelf(monkeypatch):
    monkeypatch.setattr(marks, "named", lambda text: [n for n in ("Yes Bank", "PhonePe", "Paytm") if n in text])


@pytest.mark.parametrize("head,dek,fact,want", [
    ("Yes Bank would receive fresh capital", "Sumitomo Mitsui Banking, the Japanese group’s banking arm, would put in money in return for shares.", YES, ("Sumitomo Mitsui Banking", "Yes Bank", "money", "shares", True)),
    ("Yes Bank gets new money", "Zen Group invested ₹900 crore in exchange for new shares.", "Zen Group invested ₹900 crore in Yes Bank for new shares.", ("Zen Group", "Yes Bank", "₹900 crore", "new shares", False)),
    ("Paytm raises cash", "Zen Group will pay $20 million for its bonds.", "Zen Group will pay Paytm $20 million for bonds.", ("Zen Group", "Paytm", "$20 million", "bonds", True)),
    ("Yes Bank would receive fresh capital", "Sumitomo Mitsui Banking would put in money.", YES, None),                       # nothing comes back: no exchange
    ("Yes Bank would receive fresh capital", "Zen Group would put in money in return for shares.", YES, None),                # the fact names another giver
    ("The bank would receive fresh capital", "Sumitomo Mitsui Banking would put in money in return for shares.", YES, None),      # to whom?
    ("Yes Bank and Paytm seek capital", "Zen Group would put in money in return for shares.", "Zen Group talks to Yes Bank and Paytm.", None),      # which of two?
    ("Yes Bank pays for its past", "Yes Bank paid ₹90 crore in fines for late reports.", "Yes Bank paid ₹90 crore.", None),
])
def test_who_gives_what_to_whom(head, dek, fact, want):
    got = T.swap({"heading": head, "dek": dek}, F(fact))
    assert (got and (got["giver"], got["other"], got["gives"], got["back"], got["open"])) == want


def test_an_open_deal_is_dashed_and_a_wordmark_stands_once(tmp_path):
    from test_told_pages import COLOR
    s = {"heading": "Yes Bank would receive fresh capital", "dek": "Sumitomo Mitsui Banking would put in money in return for shares."}
    for dek, dashes in ((s["dek"], 2), (s["dek"].replace("would put in", "put in"), 0)):
        j = {**T.swap({**s, "dek": dek}, F(YES)), "moved": ()}
        page = T.make({"job": "SWAP", **j}, 2, [{"heading": "x"}, {**s, "dek": dek}, {"type": "end"}], COLOR, tmp_path)["html"]
        assert page.count("stroke-dasharray") == dashes and ">Yes Bank</b>" not in page and "Money" in page and "Shares" in page
