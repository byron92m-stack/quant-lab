import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, "/freqtrade/src")

from quantlab.portfolio.paper_engine import Trade
from quantlab.portfolio.paper_store import PaperStore


class PaperStoreTest(unittest.TestCase):
    def setUp(self):
        self.assets = ["BTCUSDT", "GLD", "SPY"]
        self.store = PaperStore(":memory:", self.assets)
        self.store.initialize(
            "2024-01-01",
            1000.0,
            "2024-01-01T00:00:00+00:00",
            "2023-12-31",
        )

    def tearDown(self):
        self.store.close()

    def test_initialize_and_meta(self):
        self.assertTrue(self.store.initialized())
        self.assertEqual(self.store.cash(), 1000.0)
        self.assertEqual(self.store.units(), {a: 0.0 for a in self.assets})
        self.assertEqual(self.store.last_processed(), date(2023, 12, 31))
        self.assertEqual(self.store.get_meta("last_month"), "")

        self.store.set_meta("last_month", "2024-01")
        self.assertEqual(self.store.get_meta("last_month"), "2024-01")

    def test_history_trades_and_last_rebalance(self):
        self.store.insert_history(
            "2024-01-02",
            1000.0,
            0.0,
            {"BTCUSDT": 2.0, "GLD": 4.0, "SPY": 3.0},
            {"BTCUSDT": 0.2, "GLD": 0.5, "SPY": 0.3},
            1.0,
            1.0,
            True,
        )
        self.store.insert_history(
            "2024-01-03",
            1010.0,
            0.0,
            {"BTCUSDT": 2.0, "GLD": 4.0, "SPY": 3.0},
            {"BTCUSDT": 0.2, "GLD": 0.5, "SPY": 0.3},
            0.0,
            0.0,
            False,
        )
        self.store.insert_trade(
            "2024-01-02",
            Trade("BTCUSDT", "buy", 2.0, 100.0, 200.0, 0.2),
        )
        self.store.commit()

        history = self.store.history()
        self.assertEqual(len(history), 2)
        self.assertTrue(history.index.is_monotonic_increasing)
        self.assertEqual(self.store.last_rebalance(), "2024-01-02")
        trades = self.store.trades()
        self.assertEqual(trades.iloc[0]["asset"], "BTCUSDT")
        self.assertEqual(trades.iloc[0]["side"], "buy")

    def test_delete_all(self):
        self.store.delete_all()
        self.assertFalse(self.store.initialized())
        self.assertTrue(self.store.history().empty)
        self.assertTrue(self.store.trades().empty)

    def test_read_only_store_rejects_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "paper.sqlite"
            writer = PaperStore(path, self.assets)
            writer.initialize(
                "2024-01-01",
                1000.0,
                "2024-01-01T00:00:00+00:00",
                "2023-12-31",
            )
            writer.close()

            reader = PaperStore(path, self.assets, read_only=True)
            try:
                self.assertTrue(reader.initialized())
                self.assertEqual(reader.cash(), 1000.0)
                with self.assertRaises(RuntimeError):
                    reader.set_meta("last_month", "2024-01")
                with self.assertRaises(RuntimeError):
                    reader.commit()
            finally:
                reader.close()


if __name__ == "__main__":
    unittest.main()
