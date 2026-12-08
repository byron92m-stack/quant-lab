import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, "/freqtrade/src")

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


if __name__ == "__main__":
    unittest.main()
