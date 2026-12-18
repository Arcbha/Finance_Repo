"""fig_meaning: rounding, aliases and sentence-level owners (2026-12-18 discovery bench: 0 of 9 facts verified)."""
import unittest
import fig_meaning as fm


class Backs(unittest.TestCase):
    def test_rounded_figure_is_the_same_figure(self):
        self.assertTrue(fm.backs("Nasdaq jumped 4.1%", "The Nasdaq Composite rose 4.14% to 24,420.18."))
        self.assertFalse(fm.backs("Nasdaq jumped 4.2%", "The Nasdaq Composite rose 4.14% to 24,420.18."))
        self.assertFalse(fm.backs("Nasdaq jumped 4.14%", "The Nasdaq Composite rose 4.1% to 24,420."))   # never invents digits

    def test_alias_names(self):
        self.assertTrue(fm.backs("FIIs sold ₹3,000 crore", "Foreign portfolio investors sold shares worth ₹3,000 crore."))
        self.assertTrue(fm.backs("Nifty fell 0.4%", "The Nifty50 fell 0.4% to end at 25,800."))

    def test_owner_named_a_clause_away(self):
        self.assertTrue(fm.backs("FIIs sold ₹3,000 crore", "Foreign investors were net sellers, offloading ₹3,000 crore on Tuesday."))

    def test_meaning_still_guarded(self):
        self.assertFalse(fm.backs("Micron rose 5%", "Micron fell 5% after results."))
        self.assertFalse(fm.backs("Micron fell 5%", "Micron fell 3% while Nvidia fell 5%."))
        self.assertTrue(fm.backs("Nifty fell 5%", "Nifty fell 5.4%"))     # 5.4 rounds to 5
        self.assertFalse(fm.backs("Nifty fell 5%", "Nifty fell 5.6%"))


if __name__ == "__main__":
    unittest.main()
