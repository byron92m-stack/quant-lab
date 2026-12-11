import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, "/freqtrade/src")

from quantlab.portfolio.paper import PaperPortfolio
from quantlab.portfolio.paper_check import check_paper
from quantlab.portfolio.target import TARGET_WEIGHTS


def make_prices(periods=20):
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=periods)
    return pd.DataFrame(
        {
            "BTCUSDT": 30000 * (1.002 ** pd.RangeIndex(periods)),
            "GLD": 170 * (1.001 ** pd.RangeIndex(periods)),
            "SPY": 370 * (1.0015 ** pd.RangeIndex(periods)),
        },
        index=dates,
    )


class PaperCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = self.root / "paper.sqlite"
        self.config = {
            "name": "portfolio-20-50-30",
            "weights": TARGET_WEIGHTS,
            "initial_cash": 1000.0,
            "cost_bps": 0.0,
            "max_stale_days": 30,
            "db_path": str(self.db),
        }

    def tearDown(self):
        self.tmp.cleanup()

    def build(self):
        prices = make_prices()
        portfolio = PaperPortfolio(
            self.db,
            TARGET_WEIGHTS,
            initial_cash=1000.0,
            cost_bps=0.0,
        )
        portfolio.init(start_date=(prices.index.min() - pd.Timedelta(days=1)).date())
        portfolio.process(prices)
        status = portfolio.status()
        portfolio.write_heartbeat(status, max_stale_days=30)
        portfolio.close()
        return prices, status

    def test_valid_state_passes(self):
        _, status = self.build()
        checks = check_paper(self.config)
        failed = [check for check in checks if not check.ok]
        self.assertFalse(failed, failed)
        names = {check.name for check in checks}
        self.assertIn("history.last_processed", names)
        self.assertIn("heartbeat.ok", names)
        self.assertEqual(status["target"], TARGET_WEIGHTS)

    def test_missing_database_fails_cleanly(self):
        checks = check_paper(self.config)
        self.assertEqual([check.name for check in checks], ["db.exists"])
        self.assertFalse(checks[0].ok)

    def test_corrupt_database_fails_cleanly(self):
        self.db.write_text("not a sqlite database")
        checks = check_paper(self.config)
        self.assertTrue(any(not check.ok for check in checks))
        self.assertTrue(
            any(check.name in {"db.open", "state.read"} for check in checks)
        )

    def test_missing_heartbeat_fails(self):
        self.build()
        self.db.with_suffix(".heartbeat.json").unlink()
        checks = check_paper(self.config)
        heartbeat = {check.name: check for check in checks}["heartbeat.exists"]
        self.assertFalse(heartbeat.ok)

    def test_bad_heartbeat_fails(self):
        self.build()
        path = self.db.with_suffix(".heartbeat.json")
        heartbeat = json.loads(path.read_text())
        heartbeat["ok"] = False
        path.write_text(json.dumps(heartbeat))
        checks = check_paper(self.config)
        self.assertFalse({check.name: check for check in checks}["heartbeat.ok"].ok)

    def test_stale_last_processed_fails(self):
        self.build()
        with sqlite3.connect(self.db) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meta (key, value) VALUES ('last_processed', '2099-01-01')"
            )
        checks = check_paper(self.config)
        self.assertFalse({check.name: check for check in checks}["history.last_processed"].ok)

    def test_stale_status_fails(self):
        self.build()
        config = dict(self.config, max_stale_days=-1)
        checks = check_paper(config)
        self.assertFalse({check.name: check for check in checks}["status.stale"].ok)

    def test_optional_fetch_matches_last_rebalance(self):
        prices, status = self.build()
        checks = check_paper(
            self.config,
            fetch=True,
            fetch_fn=lambda start, end: prices,
        )
        failed = [check for check in checks if not check.ok]
        self.assertFalse(failed, failed)
        self.assertTrue({check.name: check for check in checks}["fetch.prices"].ok)
        self.assertIsNotNone(status["last_rebalance"])

    def test_optional_fetch_detects_price_drift(self):
        prices, status = self.build()
        bad = prices.copy()
        bad.loc[pd.Timestamp(status["last_rebalance"]), "BTCUSDT"] *= 1.01
        checks = check_paper(
            self.config,
            fetch=True,
            fetch_fn=lambda start, end: bad,
        )
        self.assertFalse({check.name: check for check in checks}["fetch.prices"].ok)


if __name__ == "__main__":
    unittest.main()
