import tempfile
import unittest
from pathlib import Path

import pandas as pd

from journal_context import update_journal


class JournalContextTest(unittest.TestCase):
    def test_update_journal_uses_entry_date_context(self):
        flows = pd.DataFrame(
            {"Total": list(range(10, 110, 10)), "GBTC": [0.0] * 10},
            index=pd.date_range("2026-12-01", periods=10, freq="D"),
        )
        times = pd.date_range("2026-09-01", periods=200, freq="8h", tz="UTC")
        funding = pd.DataFrame({"rate": [0.0001] * 200}, index=times)
        basis = pd.DataFrame({"basis": [0.001] * 200}, index=times)
        fng = pd.DataFrame(
            {"fng": [10.0] * 100, "classification": ["Extreme Fear"] * 100},
            index=pd.date_range("2026-09-01", periods=100, freq="D", tz="UTC"),
        )
        oi = pd.DataFrame(
            {"open_interest": [float(v) for v in range(100, 200)]},
            index=pd.date_range("2026-11-01", periods=100, freq="D", tz="UTC"),
        )

        rows = (
            "trade_id,date_open,date_close,symbol,side,entry,stop,take_profit,exit,size_units,leverage,fees,risk_amount,pnl,r_multiple,setup,rule_id,notes\n"
            "T1,2026-12-07,,BTCUSD,long,100,90,120,,1,1,0,10,0,0,pullback,R1,\n"
            "T2,2026-12-10,,BTCUSD,long,100,90,120,,1,1,0,10,0,0,pullback,R1,\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.csv"
            path.write_text(rows)
            frame = update_journal(
                path,
                flows=flows,
                funding=funding,
                basis=basis,
                fng=fng,
                oi=oi,
            )
        self.assertEqual(frame.loc[0, "flow_5d_usd_m"], 200.0)
        self.assertEqual(frame.loc[1, "flow_5d_usd_m"], 350.0)
        self.assertAlmostEqual(frame.loc[0, "funding_30d_ann_pct"], 10.95, places=2)
        self.assertAlmostEqual(frame.loc[0, "basis_bp"], 10.0)
        self.assertEqual(frame.loc[0, "fng"], 10.0)
        self.assertIn("extreme_fear", frame.loc[0, "context_flags"])


if __name__ == "__main__":
    unittest.main()
