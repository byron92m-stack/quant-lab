import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/freqtrade/src")
sys.path.insert(0, "/freqtrade/research")

from quantlab.portfolio.simulate import simulate_fixed_weights
from quantlab.portfolio.target import TARGET_WEIGHTS


def reference_simulate(prices, weights, cost_bps=10.0):
    """Pre-refactor algorithm, kept here as a characterization reference."""

    returns = prices.pct_change().dropna()
    dates = returns.index
    price_dates = prices.index
    positions = price_dates.get_indexer(dates)
    if (positions <= 0).any():
        raise ValueError("returns must align to prices after the first close")
    start_dates = price_dates[positions - 1]
    first_of_month = {}
    for day in price_dates:
        first_of_month.setdefault(day.to_period("M"), day)
    target = pd.Series(weights, index=prices.columns).fillna(0.0)
    current = pd.Series(0.0, index=prices.columns)
    out = []
    turnovers = []
    weight_rows = []
    for date, start_date in zip(dates, start_dates):
        if first_of_month[start_date.to_period("M")] == start_date:
            turnover = float((target - current).abs().sum())
            current = target.copy()
        else:
            turnover = 0.0
        weight_rows.append(current.copy())
        gross = float((current * returns.loc[date]).sum())
        net = gross - turnover * cost_bps / 1e4
        out.append(net)
        turnovers.append(turnover)
        if gross > -1:
            current = current * (1 + returns.loc[date]) / (1 + gross)
    return (
        pd.Series(out, index=dates),
        pd.Series(turnovers, index=dates),
        pd.DataFrame(weight_rows, index=dates),
    )


def synthetic_prices():
    dates = pd.bdate_range("2024-01-17", "2024-04-10")
    frame = pd.DataFrame(
        {
            "BTCUSDT": 100 * (1.001 ** np.arange(len(dates))),
            "GLD": 100 * (1.0005 ** np.arange(len(dates))),
            "SPY": 100 * (1.0002 ** np.arange(len(dates))),
        },
        index=dates,
    )
    frame.loc["2024-01-31":, "BTCUSDT"] *= 1.05
    frame.loc["2024-02-15":, "GLD"] *= 0.97
    return frame


class SimulateTest(unittest.TestCase):
    def test_matches_reference_on_synthetic(self):
        prices = synthetic_prices()
        result = simulate_fixed_weights(prices, TARGET_WEIGHTS, 10.0)
        ref_returns, ref_turnover, ref_weights = reference_simulate(prices, TARGET_WEIGHTS, 10.0)

        pd.testing.assert_series_equal(result.returns, ref_returns)
        pd.testing.assert_series_equal(result.turnover, ref_turnover)
        pd.testing.assert_frame_equal(result.weights, ref_weights)
        pd.testing.assert_series_equal(result.equity, (1 + result.returns).cumprod())

    def test_turnover_schedule(self):
        prices = synthetic_prices()
        result = simulate_fixed_weights(prices, TARGET_WEIGHTS, 10.0)
        self.assertEqual(float(result.turnover.iloc[0]), 1.0)
        self.assertTrue((result.turnover.loc["2024-01-19":"2024-02-01"] == 0).all())
        rebalance_dates = result.turnover[result.turnover > 0].index
        self.assertEqual(
            list(rebalance_dates),
            [
                pd.Timestamp("2024-01-18"),
                pd.Timestamp("2024-02-02"),
                pd.Timestamp("2024-03-04"),
                pd.Timestamp("2024-04-02"),
            ],
        )

    def test_wrapper_contract(self):
        from btc_pairs import simulate

        prices = synthetic_prices()
        wrapped = simulate(prices, TARGET_WEIGHTS, 10.0)
        core = simulate_fixed_weights(prices, TARGET_WEIGHTS, 10.0).returns
        pd.testing.assert_series_equal(wrapped, core)

    @unittest.skipUnless(
        Path("data/processed/prices_daily.parquet").exists(),
        "requires data/processed/prices_daily.parquet",
    )
    def test_matches_reference_on_real_panel(self):
        from quantlab.portfolio.backtest import load_prices

        prices = load_prices("data/processed/prices_daily.parquet", ["BTCUSDT", "GLD", "SPY"])
        prices = prices[(prices.index >= "2018-01-02") & (prices.index <= "2024-12-31")]
        self.assertFalse(prices.empty)
        result = simulate_fixed_weights(prices, TARGET_WEIGHTS, 10.0)
        ref_returns, ref_turnover, ref_weights = reference_simulate(prices, TARGET_WEIGHTS, 10.0)
        pd.testing.assert_series_equal(result.returns, ref_returns)
        pd.testing.assert_series_equal(result.turnover, ref_turnover)
        pd.testing.assert_frame_equal(result.weights, ref_weights)


if __name__ == "__main__":
    unittest.main()
