"""Characterize the monthly rebalancing rule across paper, engine and research.

Known divergence (2026-12): ``backtest.run`` and ``btc_pairs.simulate`` set the
target on the first *return* date of the month, which makes it effective at the
previous common close. The paper bot rebalances at the first common close of the
month. The documented rule is in ``docs/METHODOLOGY.md`` §3: first common trading
day of the month, at the close.

This file is test-only. It does not change the engine, the paper bot, the research
scripts, the docs or any published metric. The hard characterization test asserts
the current one-common-date offset; when the engine is aligned with the doc, that
test will fail and this file must be updated in the same fix PR.
"""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from btc_pairs import simulate
from quantlab.portfolio.backtest import run
from quantlab.portfolio.paper import PaperPortfolio

WEIGHTS = {"BTCUSDT": 1 / 3, "GLD": 1 / 3, "SPY": 1 / 3}
PAPER_WEIGHTS = {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30}


def business_days():
    return pd.bdate_range("2024-01-17", "2024-03-08")


def constant_prices(drop=("2024-03-01",)):
    index = business_days()
    frame = pd.DataFrame(
        {"BTCUSDT": 100.0, "GLD": 100.0, "SPY": 100.0},
        index=index,
    )
    for day in drop:
        frame = frame.drop(pd.Timestamp(day))
    return frame


def drift_prices(drop=("2024-03-01",)):
    frame = constant_prices(drop=drop)
    frame.loc["2024-01-31":, "BTCUSDT"] = 110.0
    frame.loc["2024-02-15":, "GLD"] = 95.0
    return frame


def flat_boundary_prices(drop=("2024-03-01",)):
    """Mid-month jumps, flat at both month boundaries."""
    frame = constant_prices(drop=drop)
    frame.loc["2024-01-24":, "BTCUSDT"] = 110.0
    frame.loc["2024-02-15":, "GLD"] = 95.0
    return frame


def process_paper(prices, weights=WEIGHTS):
    tmp = tempfile.TemporaryDirectory()
    portfolio = PaperPortfolio(
        Path(tmp.name) / "paper.sqlite",
        weights=weights,
        initial_cash=10_000.0,
        cost_bps=10.0,
    )
    portfolio.init(start_date=prices.index.min().date())
    portfolio.process(prices)
    history = portfolio.history()
    portfolio.close()
    tmp.cleanup()
    return history


def previous_common(index: pd.DatetimeIndex, date: pd.Timestamp) -> pd.Timestamp:
    location = index.get_loc(date)
    return index[location - 1]


def engine_effective_dates(result, prices):
    dates = result.turnover[result.turnover > 0].index
    return [previous_common(prices.index, date) for date in dates]


class RebalanceParityTest(unittest.TestCase):
    def test_paper_constant_prices(self):
        prices = constant_prices()
        history = process_paper(prices)
        rebalance = history[history["rebalance"] == 1]

        expected = [pd.Timestamp("2024-01-17"), pd.Timestamp("2024-02-01"), pd.Timestamp("2024-03-04")]
        self.assertEqual(list(rebalance.index), expected)
        self.assertEqual([float(v) for v in rebalance["turnover"]], [1.0, 0.0, 0.0])
        self.assertEqual([float(v) for v in rebalance["cost"]], [10.0, 0.0, 0.0])
        self.assertAlmostEqual(float(history["equity"].iloc[-1]), 9_990.0, places=9)

    def test_paper_drift_turnover_and_cost(self):
        prices = drift_prices()
        history = process_paper(prices)
        rebalance = history[history["rebalance"] == 1]

        feb = rebalance.loc[pd.Timestamp("2024-02-01")]
        mar = rebalance.loc[pd.Timestamp("2024-03-04")]
        self.assertAlmostEqual(float(feb["turnover"]), 0.043010752688172116, places=12)
        self.assertAlmostEqual(float(feb["cost"]), 0.4440000000000007, places=12)
        self.assertAlmostEqual(float(feb["equity"]), 10_322.556, places=9)
        self.assertAlmostEqual(float(mar["turnover"]), 0.022598870056497078, places=12)
        self.assertAlmostEqual(float(mar["cost"]), 0.22939013333333236, places=12)
        self.assertAlmostEqual(float(mar["equity"]), 10_150.284009866667, places=9)
        self.assertAlmostEqual(float(history["equity"].iloc[-1]), 10_150.284009866667, places=9)

    def test_engine_and_research_rule(self):
        prices = drift_prices()
        result = run(prices, "equal", cost_bps=10.0)
        research = simulate(prices, WEIGHTS, cost_bps=10.0)

        pd.testing.assert_series_equal(
            result.returns, research, check_exact=False, rtol=1e-12, atol=1e-12
        )
        self.assertEqual(
            list(result.turnover[result.turnover > 0].index),
            [pd.Timestamp("2024-01-18"), pd.Timestamp("2024-02-01"), pd.Timestamp("2024-03-04")],
        )

    def test_turnover_rule_matches_with_flat_boundary(self):
        prices = flat_boundary_prices()
        history = process_paper(prices)
        paper = history[history["rebalance"] == 1]
        engine = run(prices, "equal", cost_bps=10.0)

        self.assertEqual(float(paper["turnover"].iloc[0]), 1.0)
        self.assertEqual(float(engine.turnover[engine.turnover > 0].iloc[0]), 1.0)
        for date in (pd.Timestamp("2024-02-01"), pd.Timestamp("2024-03-04")):
            self.assertAlmostEqual(
                float(paper.loc[date, "turnover"]),
                float(engine.turnover.loc[date]),
                places=12,
            )

    def test_characterization_offset_is_hard_gate(self):
        prices = drift_prices()
        history = process_paper(prices)
        paper_dates = list(history.index[history["rebalance"] == 1])
        result = run(prices, "equal", cost_bps=10.0)
        engine_dates = engine_effective_dates(result, prices)

        self.assertEqual(
            paper_dates,
            [pd.Timestamp("2024-01-17"), pd.Timestamp("2024-02-01"), pd.Timestamp("2024-03-04")],
        )
        self.assertEqual(
            engine_dates,
            [pd.Timestamp("2024-01-17"), pd.Timestamp("2024-01-31"), pd.Timestamp("2024-02-29")],
        )
        self.assertEqual(engine_dates[0], paper_dates[0])
        for paper_date, engine_date in zip(paper_dates[1:], engine_dates[1:]):
            self.assertEqual(engine_date, previous_common(prices.index, paper_date))

    @unittest.expectedFailure
    def test_engine_matches_documented_calendar(self):
        prices = drift_prices()
        history = process_paper(prices)
        paper_dates = list(history.index[history["rebalance"] == 1])
        engine_dates = engine_effective_dates(run(prices, "equal", cost_bps=10.0), prices)
        self.assertEqual(engine_dates, paper_dates)

    def test_midmonth_holiday_uses_common_dates(self):
        prices = drift_prices(drop=("2024-02-19", "2024-03-01"))
        history = process_paper(prices)
        paper_dates = list(history.index[history["rebalance"] == 1])
        engine_dates = engine_effective_dates(run(prices, "equal", cost_bps=10.0), prices)

        self.assertEqual(
            paper_dates,
            [pd.Timestamp("2024-01-17"), pd.Timestamp("2024-02-01"), pd.Timestamp("2024-03-04")],
        )
        self.assertEqual(engine_dates, [pd.Timestamp("2024-01-17"), pd.Timestamp("2024-01-31"), pd.Timestamp("2024-02-29")])

    @unittest.skipUnless(
        Path("data/processed/prices_daily.parquet").exists(),
        "requires data/processed/prices_daily.parquet",
    )
    def test_real_panel_relations_only(self):
        from quantlab.portfolio.backtest import load_prices

        assets = ["BTCUSDT", "GLD", "SPY"]
        prices = load_prices("data/processed/prices_daily.parquet", assets)
        prices = prices[(prices.index >= "2018-01-02") & (prices.index <= "2024-12-31")]
        self.assertFalse(prices.empty)

        history = process_paper(prices, weights=PAPER_WEIGHTS)
        paper_dates = list(history.index[history["rebalance"] == 1])
        self.assertGreater(len(paper_dates), 1)

        result = run(prices, "equal", cost_bps=10.0)
        engine_dates = engine_effective_dates(result, prices)
        self.assertEqual(len(engine_dates), len(paper_dates))
        self.assertEqual(engine_dates[0], paper_dates[0])
        for paper_date, engine_date in zip(paper_dates[1:], engine_dates[1:]):
            self.assertEqual(engine_date, previous_common(prices.index, paper_date))

        research = simulate(prices, WEIGHTS, cost_bps=10.0)
        pd.testing.assert_series_equal(
            result.returns, research, check_exact=False, rtol=1e-12, atol=1e-12
        )
        self.assertTrue((history.loc[paper_dates, "turnover"] > 0).all())


if __name__ == "__main__":
    unittest.main()
