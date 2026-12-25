"""A close is judged by its own date, whatever other date the sentence holds (S&P 500, 17 December 2026)"""
import second_source

Q = [{"name": "S&P 500", "date": "2026-12-17", "close": "7196.60", "change": "+3.19%", "url": "u"}]


def read(text):
    row = {"text": text, "status": "OK", "verified_in": ["S04"]}
    second_source.corroborate([row], Q)
    return row


def test_a_later_date_does_not_hide_the_close():
    r = read("The S&P 500 closed at 7196.60 on Thu 17 Dec 2026, its best day since 23 Nov.")
    assert "7,196.60" in r["text"] and "up 3.19% from the previous close" in r["text"] and "M01" in r["verified_in"]


def test_an_intraday_level_called_the_close_is_dropped():
    assert read("The S&P 500 closed at 7174.92 on Thu 17 Dec 2026, its best day since 23 Nov.")["status"] == "DROPPED"


def test_another_sessions_close_is_not_judged():
    assert read("The S&P 500 closed at 6974.08 on Wed 16 Dec 2026, its best day since 17 Dec.")["status"] == "OK"
