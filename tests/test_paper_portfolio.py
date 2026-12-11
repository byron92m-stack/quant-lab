import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/freqtrade/src")

from quantlab.portfolio.paper import DEFAULT_WEIGHTS, PaperPortfolio, load_config
from quantlab.portfolio.target import TARGET_ASSETS, TARGET_WEIGHTS


def make_prices(start="2021-01-04", periods=45, btc_drift=0.002, gld_drift=0.001, spy_drift=0.0015):
    dates = pd.bdate_range(start, periods=periods)
    return pd.DataFrame(
        {
            "BTCUSDT": 30000 * (1 + btc_drift) ** np.arange(periods),
            "GLD": 170 * (1 + gld_drift) ** np.arange(periods),
            "SPY": 370 * (1 + spy_drift) ** np.arange(periods),
        },
        index=dates,
    )


class PaperPortfolioTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "paper.sqlite"

    def tearDown(self):
        self.tmp.cleanup()

    def new(self, cost_bps=0.0, name="paper.sqlite"):
        portfolio = PaperPortfolio(
            self.db.with_name(name), DEFAULT_WEIGHTS, initial_cash=1000.0, cost_bps=cost_bps
        )
        portfolio.init(start_date="2021-01-01")
        return portfolio

    def test_first_day_rebalances_to_target(self):
        portfolio = self.new(cost_bps=0.0)
        try:
            processed = portfolio.process(make_prices(periods=5))
            self.assertEqual(processed, 5)
            first = portfolio.history().iloc[0]
            self.assertEqual(int(first["rebalance"]), 1)
            weights = json.loads(first["weights_json"])
            for asset, weight in DEFAULT_WEIGHTS.items():
                self.assertAlmostEqual(weights[asset], weight, places=4)
            self.assertAlmostEqual(float(first["cash"]), 0.0, places=6)
            self.assertAlmostEqual(float(first["equity"]), 1000.0, places=6)
            self.assertAlmostEqual(portfolio.status()["cash"], 0.0, places=6)
        finally:
            portfolio.close()

    def test_monthly_rebalance_resets_drift(self):
        portfolio = self.new(cost_bps=0.0)
        try:
            portfolio.process(make_prices(periods=45, btc_drift=0.01))
            history = portfolio.history()
            january = history[history.index.month == 1]
            last_january = json.loads(january.iloc[-1]["weights_json"])
            self.assertGreater(abs(last_january["BTCUSDT"] - 0.20), 0.005)

            february = history[history.index.month == 2]
            first_february = february.iloc[0]
            self.assertEqual(int(first_february["rebalance"]), 1)
            weights = json.loads(first_february["weights_json"])
            for asset, target in DEFAULT_WEIGHTS.items():
                self.assertAlmostEqual(weights[asset], target, places=4)
        finally:
            portfolio.close()

    def test_idempotent(self):
        portfolio = self.new(cost_bps=0.0)
        try:
            prices = make_prices(periods=10)
            self.assertEqual(portfolio.process(prices), 10)
            trades_before = len(portfolio.trades())
            self.assertEqual(portfolio.process(prices), 0)
            self.assertEqual(len(portfolio.history()), 10)
            self.assertEqual(len(portfolio.trades()), trades_before)
        finally:
            portfolio.close()

    def test_costs_reduce_equity(self):
        free = self.new(cost_bps=0.0)
        paid = self.new(cost_bps=100.0, name="cost.sqlite")
        try:
            free.process(make_prices(periods=1))
            paid.process(make_prices(periods=1))
            self.assertLess(paid.status()["equity"], free.status()["equity"])
        finally:
            free.close()
            paid.close()

    def test_status_fields(self):
        portfolio = self.new()
        try:
            portfolio.process(make_prices(periods=5))
            status = portfolio.status()
            self.assertIsNotNone(status["last_date"])
            self.assertIn("next_rebalance", status)
            self.assertAlmostEqual(sum(status["weights"].values()), 1.0, places=6)
            self.assertEqual(status["target"], DEFAULT_WEIGHTS)
            self.assertEqual(status["mode"], "backfill")
        finally:
            portfolio.close()

    def test_recent_start_is_forward(self):
        portfolio = PaperPortfolio(
            self.db.with_name("forward.sqlite"), DEFAULT_WEIGHTS, initial_cash=1000.0, cost_bps=0.0
        )
        portfolio.init(start_date=date.today().isoformat())
        try:
            status = portfolio.status()
            self.assertEqual(status["mode"], "forward")
            self.assertEqual(status["forward_days"], 0)
        finally:
            portfolio.close()

    def test_shipped_config_uses_canonical_target(self):
        root = Path(__file__).resolve().parents[1]
        config = load_config(root / "config/portfolio-paper.json")
        self.assertEqual(tuple(TARGET_WEIGHTS), TARGET_ASSETS)
        self.assertEqual(sum(TARGET_WEIGHTS.values()), 1.0)
        self.assertEqual(DEFAULT_WEIGHTS, TARGET_WEIGHTS)
        self.assertEqual(config["weights"], TARGET_WEIGHTS)

    def test_config_validation(self):
        path = Path(self.tmp.name) / "config.json"
        path.write_text(
            json.dumps(
                {
                    "weights": {"BTCUSDT": 0.5, "GLD": 0.4, "SPY": 0.1},
                    "initial_cash": 1000,
                    "start_date": "2021-01-01",
                    "db_path": str(self.db),
                }
            )
        )
        config = load_config(path)
        self.assertEqual(config["weights"]["SPY"], 0.1)
        self.assertEqual(config["cost_bps"], 10.0)


if __name__ == "__main__":
    unittest.main()
