import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, "/freqtrade/src")

from quantlab.config import RESEARCH_START, research_window
from quantlab.portfolio.backtest import metrics, run


class PortfolioTest(unittest.TestCase):
    def test_equal_weights_and_metrics(self):
        dates = pd.date_range("2020-01-01", periods=300, freq="B")
        prices = pd.DataFrame(
            {
                "BTCUSDT": 100 * (1.001 ** np.arange(300)),
                "GLD": 100 * (1.0005 ** np.arange(300)),
                "SHY": 100 * (1.0001 ** np.arange(300)),
            },
            index=dates,
        )
        result = run(prices, "equal", cost_bps=10)
        self.assertAlmostEqual(float(result.weights.iloc[-1].sum()), 1.0, places=6)
        m = metrics(result.returns, "equal")
        self.assertIn("sharpe", m)
        self.assertIn("max_dd", m)

    def test_research_window_pins_start(self):
        dates = pd.date_range("2017-12-01", periods=40, freq="B")
        prices = pd.DataFrame({"BTCUSDT": range(40), "GLD": range(40), "SPY": range(40)}, index=dates)
        filtered = research_window(prices)
        self.assertGreaterEqual(filtered.index.min(), pd.Timestamp(RESEARCH_START))
        self.assertLess(len(filtered), len(prices))


if __name__ == "__main__":
    unittest.main()
