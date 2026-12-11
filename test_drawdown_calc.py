import unittest

from drawdown_calc import analyze


class TestAnalyze(unittest.TestCase):
    def test_max_drawdown(self):
        series = [("2026-01-02", 100.0), ("2026-02-02", 120.0),
                  ("2026-03-02", 90.0), ("2026-04-02", 110.0)]
        r = analyze(series)
        self.assertAlmostEqual(r["max_drawdown_pct"], -25.0)
        self.assertEqual(r["peak"], ("2026-02-02", 120.0))
        self.assertEqual(r["trough"], ("2026-03-02", 90.0))
        self.assertAlmostEqual(r["current_drawdown_pct"], -8.3333, places=3)
        self.assertFalse(r["recovered"])

    def test_monotonic_up_has_no_drawdown(self):
        r = analyze([("a", 1.0), ("b", 2.0), ("c", 3.0)])
        self.assertEqual(r["max_drawdown_pct"], 0.0)
        self.assertTrue(r["recovered"])


if __name__ == "__main__":
    unittest.main()
