import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, "/freqtrade/src")

from quantlab.portfolio.paper import PaperPortfolio, run_once
from quantlab.portfolio.paper_store import PaperStore
from quantlab.portfolio.target import TARGET_WEIGHTS


class MemoryStore(PaperStore):
    """In-memory store kept open so the test can inspect it after run_once."""

    def __init__(self):
        super().__init__(":memory:", list(TARGET_WEIGHTS))
        self.closed = False

    def close(self):
        self.closed = True

    def shutdown(self):
        PaperStore.close(self)


def make_prices(periods=6):
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=periods)
    return pd.DataFrame(
        {
            "BTCUSDT": 30000 * (1.002 ** pd.RangeIndex(periods)),
            "GLD": 170 * (1.001 ** pd.RangeIndex(periods)),
            "SPY": 370 * (1.0015 ** pd.RangeIndex(periods)),
        },
        index=dates,
    )


class RunOnceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.heartbeat_db = Path(self.tmp.name) / "paper.sqlite"

    def tearDown(self):
        self.tmp.cleanup()

    def test_run_once_with_injected_store_and_prices(self):
        prices = make_prices()
        store = MemoryStore()
        self.addCleanup(store.shutdown)
        portfolio = PaperPortfolio(
            db_path=self.heartbeat_db,
            store=store,
            weights=TARGET_WEIGHTS,
            initial_cash=1000.0,
            cost_bps=0.0,
        )
        calls = []

        def price_loader(start, end):
            calls.append((start, end))
            return prices

        config = {
            "start_date": (prices.index.min() - pd.Timedelta(days=1)).date().isoformat(),
            "max_stale_days": 30,
        }
        as_of = (prices.index.max() + pd.Timedelta(days=1)).date()
        processed, status = run_once(
            config,
            as_of=as_of,
            portfolio_factory=lambda cfg: portfolio,
            price_loader=price_loader,
        )

        self.assertEqual(processed, len(prices))
        self.assertEqual(status["last_date"], prices.index.max().date().isoformat())
        self.assertEqual(len(store.history()), len(prices))
        self.assertTrue(store.closed)
        self.assertEqual(len(calls), 1)
        heartbeat = json.loads(self.heartbeat_db.with_suffix(".heartbeat.json").read_text())
        self.assertTrue(heartbeat["ok"])
        self.assertEqual(heartbeat["last_date"], prices.index.max().date().isoformat())

    def test_run_once_is_idempotent(self):
        prices = make_prices()
        store = MemoryStore()
        self.addCleanup(store.shutdown)
        portfolio = PaperPortfolio(
            db_path=self.heartbeat_db,
            store=store,
            weights=TARGET_WEIGHTS,
            initial_cash=1000.0,
            cost_bps=0.0,
        )
        config = {
            "start_date": (prices.index.min() - pd.Timedelta(days=1)).date().isoformat(),
            "max_stale_days": 30,
        }
        as_of = (prices.index.max() + pd.Timedelta(days=1)).date()

        first, _ = run_once(
            config,
            as_of=as_of,
            portfolio_factory=lambda cfg: portfolio,
            price_loader=lambda start, end: prices,
        )
        second, _ = run_once(
            config,
            as_of=as_of,
            portfolio_factory=lambda cfg: portfolio,
            price_loader=lambda start, end: prices,
        )

        self.assertEqual(first, len(prices))
        self.assertEqual(second, 0)
        self.assertEqual(len(store.history()), len(prices))


if __name__ == "__main__":
    unittest.main()
