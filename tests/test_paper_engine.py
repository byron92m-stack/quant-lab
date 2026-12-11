import sys
import unittest

sys.path.insert(0, "/freqtrade/src")

from quantlab.portfolio import paper_engine


class PaperEngineTest(unittest.TestCase):
    def setUp(self):
        self.assets = ["BTCUSDT", "GLD", "SPY"]
        self.target = {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30}
        self.prices = {"BTCUSDT": 100.0, "GLD": 100.0, "SPY": 100.0}
        self.zero = {"BTCUSDT": 0.0, "GLD": 0.0, "SPY": 0.0}

    def test_initial_rebalance(self):
        result = paper_engine.process_day(
            1000.0,
            self.zero,
            self.prices,
            self.target,
            10.0,
            self.assets,
            True,
            "2024-01-02",
        )

        self.assertEqual(result.rebalance, True)
        self.assertAlmostEqual(result.turnover, 1.0, places=12)
        self.assertAlmostEqual(result.cost, 1.0, places=12)
        self.assertAlmostEqual(result.equity, 999.0, places=9)
        self.assertAlmostEqual(result.cash, 0.0, places=6)
        for asset, weight in self.target.items():
            self.assertAlmostEqual(result.units[asset], 9.99 * weight, places=9)
            self.assertAlmostEqual(result.weights[asset], weight, places=9)
        self.assertEqual(len(result.trades), 3)
        self.assertEqual({trade.side for trade in result.trades}, {"buy"})
        self.assertAlmostEqual(sum(trade.cost for trade in result.trades), 1.0, places=9)

    def test_non_rebalance_day(self):
        units = {"BTCUSDT": 1.998, "GLD": 4.995, "SPY": 2.997}
        cash = 0.0
        prices = {"BTCUSDT": 110.0, "GLD": 90.0, "SPY": 105.0}
        result = paper_engine.process_day(
            cash,
            units,
            prices,
            self.target,
            10.0,
            self.assets,
            False,
            "2024-01-03",
        )

        self.assertEqual(result.rebalance, False)
        self.assertEqual(result.turnover, 0.0)
        self.assertEqual(result.cost, 0.0)
        self.assertEqual(result.trades, [])
        expected = sum(units[a] * prices[a] for a in self.assets)
        self.assertAlmostEqual(result.equity, expected, places=9)
        self.assertAlmostEqual(sum(result.weights.values()), 1.0, places=9)

    def test_rebalance_from_drift(self):
        units = {"BTCUSDT": 2.0, "GLD": 4.0, "SPY": 3.0}
        cash = 10.0
        prices = {"BTCUSDT": 100.0, "GLD": 100.0, "SPY": 100.0}
        result = paper_engine.process_day(
            cash,
            units,
            prices,
            self.target,
            10.0,
            self.assets,
            True,
            "2024-02-01",
        )
        self.assertGreater(result.turnover, 0.0)
        self.assertGreater(result.cost, 0.0)
        self.assertAlmostEqual(sum(result.weights.values()), 1.0, places=9)
        self.assertTrue(all(trade.notional > 0 for trade in result.trades))

    def test_non_positive_equity_raises(self):
        with self.assertRaises(RuntimeError):
            paper_engine.process_day(
                -1.0,
                self.zero,
                self.prices,
                self.target,
                10.0,
                self.assets,
                False,
                "2024-01-02",
            )

    def test_invalid_prices_and_weights_raise(self):
        bad_prices = dict(self.prices, GLD=0.0)
        with self.assertRaises(ValueError):
            paper_engine.process_day(
                1000.0,
                self.zero,
                bad_prices,
                self.target,
                10.0,
                self.assets,
                True,
                "2024-01-02",
            )
        bad_target = dict(self.target, SPY=0.40)
        with self.assertRaises(ValueError):
            paper_engine.process_day(
                1000.0,
                self.zero,
                self.prices,
                bad_target,
                10.0,
                self.assets,
                True,
                "2024-01-02",
            )


if __name__ == "__main__":
    unittest.main()
