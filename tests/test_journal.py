import unittest

import pandas as pd

from journal_stats import enrich, summarize


def journal(rows):
    return pd.DataFrame(rows)


class JournalTest(unittest.TestCase):
    def test_long_pnl_and_r_multiple_are_computed(self):
        frame = journal(
            [
                {
                    "trade_id": "T1",
                    "date_open": "2026-01-01",
                    "date_close": "2026-01-03",
                    "side": "long",
                    "entry": 100,
                    "stop": 90,
                    "take_profit": 120,
                    "exit": 120,
                    "size_units": 10,
                    "fees": 5,
                    "setup": "breakout",
                    "rule_id": "R1",
                }
            ]
        )
        row = enrich(frame).iloc[0]
        self.assertAlmostEqual(row["pnl"], 195.0, places=6)
        self.assertAlmostEqual(row["risk_amount"], 100.0, places=6)
        self.assertAlmostEqual(row["r_multiple"], 1.95, places=6)
        self.assertAlmostEqual(row["hold_days"], 2.0, places=6)

    def test_short_pnl_is_computed(self):
        frame = journal(
            [
                {
                    "trade_id": "T1",
                    "side": "short",
                    "entry": 100,
                    "stop": 110,
                    "exit": 90,
                    "size_units": 10,
                    "fees": 0,
                }
            ]
        )
        row = enrich(frame).iloc[0]
        self.assertAlmostEqual(row["pnl"], 100.0, places=6)
        self.assertAlmostEqual(row["risk_amount"], 100.0, places=6)

    def test_stats_exclude_open_trades_and_compute_drawdown(self):
        frame = journal(
            [
                {
                    "trade_id": "T1",
                    "side": "long",
                    "entry": 100,
                    "stop": 90,
                    "exit": 120,
                    "size_units": 10,
                    "fees": 0,
                    "setup": "breakout",
                    "rule_id": "R1",
                    "pnl": 200,
                    "r_multiple": 2.0,
                },
                {
                    "trade_id": "T2",
                    "side": "long",
                    "entry": 100,
                    "stop": 90,
                    "exit": 90,
                    "size_units": 10,
                    "fees": 0,
                    "setup": "pullback",
                    "rule_id": "R1",
                    "pnl": -100,
                    "r_multiple": -1.0,
                },
                {
                    "trade_id": "T3",
                    "side": "long",
                    "entry": 100,
                    "stop": 90,
                    "exit": 110,
                    "size_units": 10,
                    "fees": 0,
                    "setup": "breakout",
                    "rule_id": "R2",
                    "pnl": 100,
                    "r_multiple": 1.0,
                },
                {
                    "trade_id": "T4",
                    "side": "long",
                    "entry": 100,
                    "stop": 90,
                    "exit": None,
                    "size_units": 1,
                },
            ]
        )
        report = summarize(frame)
        self.assertEqual(report["closed"]["n"], 3)
        self.assertEqual(report["open"], 1)
        self.assertAlmostEqual(report["closed"]["win_rate"], 2 / 3, places=6)
        self.assertAlmostEqual(report["closed"]["expectancy_r"], 2 / 3, places=6)
        self.assertAlmostEqual(report["closed"]["profit_factor"], 3.0, places=6)
        self.assertAlmostEqual(report["closed"]["total_pnl"], 200.0, places=6)
        self.assertAlmostEqual(report["closed"]["max_drawdown"], -100.0, places=6)
        self.assertEqual(report["by_setup"]["breakout"]["n"], 2)

    def test_drawdown_includes_initial_capital(self):
        frame = journal(
            [
                {
                    "trade_id": "T1",
                    "side": "long",
                    "entry": 100,
                    "stop": 90,
                    "exit": 90,
                    "size_units": 10,
                    "fees": 0,
                }
            ]
        )
        report = summarize(frame)
        self.assertAlmostEqual(report["closed"]["max_drawdown"], -100.0, places=6)


if __name__ == "__main__":
    unittest.main()
