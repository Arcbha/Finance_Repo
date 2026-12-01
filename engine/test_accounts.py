"""python3 -m unittest engine.test_accounts — the account ranking (editor 2026-11-30: weekly deadline first, equal → balance,
5-hour windows staggered)."""
import sys, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import accounts

T = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
iso = lambda h: (T + timedelta(hours=h)).isoformat()


def acct(label, s_left, w_left, s_in=3.0, w_in=100.0):
    return {"label": label, "ok": True, "session": {"left": s_left, "resets_at": iso(s_in) if s_left < 100 else None},
            "weekly": {"left": w_left, "resets_at": iso(w_in)}}


def order(*rows):
    u = {r["label"]: r for r in rows}
    return accounts.rank(list(u), u, T)[0]


class Rank(unittest.TestCase):
    def test_weekly_deadline_first(self):       # same weekly left, one refills in 10 h, the other in 5 days → the 10 h one
        self.assertEqual(order(acct("main", 80, 60, w_in=120), acct("B", 80, 60, w_in=10))[0], "B")

    def test_less_left_but_resetting_soon_wins(self):
        self.assertEqual(order(acct("main", 90, 70, w_in=140), acct("B", 90, 35, w_in=8))[0], "B")

    def test_equal_balances_to_more_weekly_left(self):
        self.assertEqual(order(acct("main", 70, 55, w_in=50), acct("B", 70, 50, w_in=50))[0], "main")
        self.assertEqual(order(acct("main", 70, 48, w_in=50), acct("B", 70, 52, w_in=50))[0], "B")

    def test_equal_prefers_the_open_window(self):    # never open two 5-hour windows together
        self.assertEqual(order(acct("main", 100, 60, w_in=50), acct("B", 70, 60, w_in=50))[0], "B")

    def test_low_window_hands_over(self):
        self.assertEqual(order(acct("main", 18, 80, w_in=10), acct("B", 90, 40, w_in=150)), ["B", "main"])

    def test_low_window_stays_if_other_is_no_better(self):
        self.assertEqual(order(acct("main", 18, 80, w_in=10), acct("B", 30, 40, w_in=150))[0], "main")   # B has no room either → stay

    def test_spent_goes_last(self):
        self.assertEqual(order(acct("main", 2, 90, w_in=5), acct("B", 60, 20, w_in=150)), ["B", "main"])

    def test_no_reading_keeps_the_given_order(self):
        self.assertEqual(accounts.rank(["main", "B"], {}, T)[0], ["main", "B"])

    def test_three_accounts(self):
        o = order(acct("A", 60, 50, w_in=30), acct("B", 60, 50, w_in=100), acct("main", 5, 90, w_in=10))
        self.assertEqual(o[0], "A")


if __name__ == "__main__":
    unittest.main()
