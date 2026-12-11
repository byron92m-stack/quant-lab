import math
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, "/freqtrade/src")

from quantlab.portfolio.metrics import (
    CRYPTO_DAYS,
    TRADING_DAYS,
    annualized_vol,
    cagr,
    calmar,
    equity_curve,
    max_drawdown,
    sharpe,
)


class MetricsTest(unittest.TestCase):
    def setUp(self):
        self.returns = pd.Series(
            [0.01, -0.02, 0.03, -0.01, 0.02],
            index=pd.bdate_range("2024-01-02", periods=5),
        )

    def test_known_simple_series(self):
        equity = (1 + self.returns).cumprod()
        days = max((self.returns.index[-1] - self.returns.index[0]).days, 1)
        expected_cagr = float(equity.iloc[-1] ** (365.25 / days) - 1)
        expected_dd = float((equity / equity.cummax() - 1).min())
        expected_vol = float(self.returns.std() * math.sqrt(TRADING_DAYS))
        expected_sharpe = float(
            self.returns.mean() / self.returns.std() * math.sqrt(TRADING_DAYS)
        )

        self.assertAlmostEqual(cagr(self.returns, TRADING_DAYS, days=days), expected_cagr, places=12)
        self.assertAlmostEqual(max_drawdown(self.returns), expected_dd, places=12)
        self.assertAlmostEqual(annualized_vol(self.returns, TRADING_DAYS), expected_vol, places=12)
        self.assertAlmostEqual(sharpe(self.returns, TRADING_DAYS), expected_sharpe, places=12)

    def test_periods_per_year_changes_annualization(self):
        self.assertNotEqual(
            annualized_vol(self.returns, TRADING_DAYS),
            annualized_vol(self.returns, CRYPTO_DAYS),
        )
        self.assertNotEqual(
            sharpe(self.returns, TRADING_DAYS),
            sharpe(self.returns, CRYPTO_DAYS),
        )
        self.assertNotEqual(
            cagr(self.returns, TRADING_DAYS),
            cagr(self.returns, CRYPTO_DAYS),
        )

    def test_simple_vs_log_equity(self):
        simple = equity_curve(self.returns, "simple")
        log = equity_curve(np.log1p(self.returns), "log")
        np.testing.assert_allclose(simple, log, rtol=1e-15, atol=1e-15)
        self.assertAlmostEqual(max_drawdown(self.returns, "simple"), max_drawdown(np.log1p(self.returns), "log"), places=12)

    def test_zero_volatility(self):
        flat = pd.Series([0.0] * 10, index=pd.bdate_range("2024-01-02", periods=10))
        self.assertEqual(annualized_vol(flat, TRADING_DAYS), 0.0)
        self.assertEqual(sharpe(flat, TRADING_DAYS), 0.0)

    def test_zero_drawdown_calmar(self):
        up = pd.Series([0.01] * 10, index=pd.bdate_range("2024-01-02", periods=10))
        self.assertEqual(max_drawdown(up), 0.0)
        self.assertTrue(math.isnan(calmar(cagr(up, TRADING_DAYS), 0.0)))

    def test_invalid_return_type(self):
        with self.assertRaises(ValueError):
            max_drawdown(self.returns, "other")


if __name__ == "__main__":
    unittest.main()
