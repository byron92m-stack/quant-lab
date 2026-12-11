import json
import sys
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, "/freqtrade/src")
sys.path.insert(0, "/freqtrade/research")

from make_dashboard import build_html
from quantlab.portfolio.paper import PaperPortfolio
from quantlab.portfolio.snapshot import (
    DashboardSnapshot,
    load_snapshot,
    monthly_returns,
    research_cards,
    snapshot_metrics,
)
from quantlab.portfolio.target import TARGET_WEIGHTS


def make_prices(periods=8):
    dates = pd.bdate_range("2021-01-04", periods=periods)
    return pd.DataFrame(
        {
            "BTCUSDT": 30000 * (1.002 ** pd.RangeIndex(periods)),
            "GLD": 170 * (1.001 ** pd.RangeIndex(periods)),
            "SPY": 370 * (1.0015 ** pd.RangeIndex(periods)),
        },
        index=dates,
    )


def build_db(path, periods=8):
    portfolio = PaperPortfolio(path, TARGET_WEIGHTS, initial_cash=1000.0, cost_bps=0.0)
    portfolio.init(start_date="2021-01-01")
    portfolio.process(make_prices(periods))
    portfolio.close()


def write_config(root, paper_db, backfill_db):
    config_dir = root / "config"
    config_dir.mkdir(parents=True)
    (config_dir / "portfolio-paper.json").write_text(
        json.dumps(
            {
                "name": "portfolio-20-50-30",
                "weights": TARGET_WEIGHTS,
                "initial_cash": 1000.0,
                "cost_bps": 0.0,
                "start_date": "2021-01-01",
                "db_path": str(paper_db),
                "backfill_db_path": str(backfill_db),
                "max_stale_days": 5,
            }
        )
    )


class DashboardSnapshotTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_metrics_and_monthly_returns(self):
        equity = pd.Series(
            [1000.0, 1100.0, 990.0, 1200.0],
            index=pd.bdate_range("2024-01-01", periods=4),
        )
        snapshot = DashboardSnapshot("paper", {}, {}, equity, pd.DataFrame(), 1000.0)
        metrics = snapshot_metrics(snapshot)

        self.assertAlmostEqual(metrics["total_return"], 0.2, places=9)
        self.assertAlmostEqual(metrics["max_dd"], 990.0 / 1100.0 - 1, places=9)
        self.assertEqual(len(metrics["drawdown"]), len(equity))
        self.assertGreater(metrics["cagr"], 0.0)

        monthly = monthly_returns(equity)
        self.assertEqual(len(monthly), 1)
        self.assertAlmostEqual(float(monthly.iloc[0]), 0.2, places=9)

    def test_loads_backfill_and_prefers_it_in_auto(self):
        paper_db = self.root / "paper.sqlite"
        backfill_db = self.root / "backfill.sqlite"
        build_db(paper_db, periods=5)
        build_db(backfill_db, periods=8)
        write_config(self.root, paper_db, backfill_db)

        backfill = load_snapshot("backfill", root=self.root)
        self.assertIsNotNone(backfill)
        self.assertEqual(backfill.source, "paper")
        self.assertEqual(backfill.status["mode"], "backfill")
        self.assertEqual(len(backfill.equity), 8)

        auto = load_snapshot("auto", root=self.root)
        self.assertIsNotNone(auto)
        self.assertEqual(len(auto.equity), 8)

    def test_missing_sources_and_fallback(self):
        write_config(self.root, self.root / "missing-paper.sqlite", self.root / "missing-backfill.sqlite")
        self.assertIsNone(load_snapshot("paper", root=self.root))
        self.assertIsNone(load_snapshot("backfill", root=self.root))

        fake = DashboardSnapshot(
            "backtest",
            {},
            {"equity": 1.0, "weights": {}, "target": {}, "cash": 0.0},
            pd.Series([1.0], index=pd.bdate_range("2024-01-01", periods=1)),
            pd.DataFrame(),
            1.0,
        )
        loaded = load_snapshot(
            "fallback",
            root=self.root,
            fallback_loader=lambda config, root: fake,
        )
        self.assertIs(loaded, fake)
        self.assertIsNone(load_snapshot("fallback", root=self.root))

    def test_research_cards(self):
        data_dir = self.root / "docs" / "data"
        data_dir.mkdir(parents=True)
        (data_dir / "attribution.json").write_text(
            json.dumps(
                {
                    "rebalancing_premium": {"cagr": 0.04},
                    "oos_2025_2026": {
                        "20/50/30 rebalanced": {"cagr": 0.08, "sharpe": 0.5},
                        "100% SPY": {"cagr": 0.12, "sharpe": 0.7},
                        "100% GLD": {"cagr": 0.20, "sharpe": 0.8},
                    },
                }
            )
        )
        (data_dir / "policy_optimum.json").write_text(
            json.dumps(
                {
                    "rebalanced": {
                        "max_sharpe": {
                            "name": "0.05/0.50/0.45",
                            "full": {"cagr": 0.14},
                            "holdout": {"cagr": 0.15},
                        }
                    },
                    "finalists": {
                        "0.00/0.55/0.45": {
                            "rebalanced": {"holdout": {"cagr": 0.17, "sharpe": 1.0}}
                        }
                    },
                }
            )
        )
        (data_dir / "pbo_trio.json").write_text(
            json.dumps(
                {
                    "pbo": {"6": {"pbo": 0.6}, "8": {"pbo": 0.5}},
                    "selected_holdout_rank": 81,
                    "n": 231,
                }
            )
        )
        (data_dir / "trio_validation.json").write_text(
            json.dumps(
                {
                    "full": {"cagr": 0.17, "sharpe": 0.94, "max_dd": -0.30},
                    "bootstrap_21": {
                        "prob": {
                            "cagr_gt_10": 0.86,
                            "dd_worse_30": 0.50,
                            "dd_worse_40": 0.15,
                        }
                    },
                    "walk_forward": {
                        "comparison": {
                            "fixed_20_50_30": {"cagr": 0.15},
                            "wf_selected": {"cagr": 0.14},
                        }
                    },
                }
            )
        )

        cards = research_cards(self.root)
        self.assertEqual(cards["missing"], [])
        self.assertAlmostEqual(cards["attribution"]["premium_cagr"], 0.04)
        self.assertEqual(cards["pbo"]["rank"], 81)
        self.assertEqual(cards["policy"]["best_name"], "0.05/0.50/0.45")
        self.assertAlmostEqual(cards["validation"]["p_cagr_10"], 0.86)

    def test_renderer_from_snapshot(self):
        status = {
            "name": "portfolio-20-50-30",
            "mode": "backfill",
            "created_at": "2021-01-01T00:00:00+00:00",
            "start_date": "2021-01-01",
            "last_date": "2021-01-15",
            "stale_days": 1,
            "equity": 1100.0,
            "cash": 0.0,
            "initial_cash": 1000.0,
            "weights": {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30},
            "target": {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30},
            "drift": {"BTCUSDT": 0.0, "GLD": 0.0, "SPY": 0.0},
            "last_rebalance": "2021-01-04",
            "next_rebalance": "2021-02-01",
        }
        equity = pd.Series(
            [1000.0, 1020.0, 1010.0, 1090.0, 1080.0, 1100.0],
            index=pd.bdate_range("2021-01-04", periods=6),
        )
        snapshot = DashboardSnapshot("paper", {}, status, equity, pd.DataFrame(), 1000.0)
        cards = {"validation": None, "attribution": None, "pbo": None, "policy": None}

        html, data, metrics = build_html(
            snapshot,
            cards,
            generated_at=datetime(2026, 12, 11, 12, 0, tzinfo=UTC),
        )

        self.assertIn('<html lang="en">', html)
        self.assertIn("generated 2026-12-11 12:00 UTC", html)
        self.assertEqual(data["source"], "paper")
        self.assertEqual(data["mode"], "backfill")
        self.assertEqual(data["generated_at"], "2026-12-11 12:00 UTC")
        self.assertEqual(data["metrics"]["max_dd"], metrics["max_dd"])
        self.assertEqual(data["last_date"], "2021-01-15")


if __name__ == "__main__":
    unittest.main()
