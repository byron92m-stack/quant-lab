import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from etf_flows import _stats, add_metrics, add_returns, load_flows


class EtfFlowsTest(unittest.TestCase):
    def test_load_flows_handles_columns_and_blanks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "flows.csv"
            path.write_text(
                "Date,IBIT,FBTC,GBTC,Total\n"
                "2026-12-07,214.0,10.0,-5.0,219.0\n"
                "2026-12-08,135.9,,-11.0,124.9\n"
            )
            frame = load_flows(str(path))
        self.assertEqual(frame.index.name, "date")
        self.assertAlmostEqual(frame.loc["2026-12-08", "IBIT"], 135.9)
        self.assertTrue(np.isnan(frame.loc["2026-12-08", "FBTC"]))

    def test_metrics_use_total_and_exclude_gbtc(self):
        dates = pd.date_range("2026-01-01", periods=10, freq="B")
        frame = pd.DataFrame(
            {
                "IBIT": 10.0,
                "FBTC": 5.0,
                "GBTC": -2.0,
                "Total": 13.0,
            },
            index=dates,
        )
        out = add_metrics(frame)
        self.assertAlmostEqual(out["ex_gbtc"].iloc[-1], 15.0)
        self.assertAlmostEqual(out["cum5"].iloc[-1], 65.0)
        self.assertAlmostEqual(out["breadth"].iloc[-1], 2 / 3)

    def test_forward_returns_enter_at_next_close(self):
        index = pd.date_range("2026-01-01", periods=5, freq="B")
        frame = pd.DataFrame({"close": [100.0, 110.0, 121.0, 133.1, 146.41]}, index=index)
        out = add_returns(frame, horizons=(1, 2))
        self.assertAlmostEqual(out["fwd1"].iloc[0], 0.10, places=6)
        self.assertAlmostEqual(out["fwd2"].iloc[0], 0.21, places=6)
        self.assertTrue(np.isnan(out["fwd1"].iloc[-1]))

    def test_stats_report_baseline(self):
        values = pd.Series([0.10, -0.05, 0.02])
        baseline = pd.Series([0.01, 0.01, 0.01, 0.01])
        result = _stats(values, baseline)
        self.assertEqual(result["n"], 3)
        self.assertAlmostEqual(result["mean"], 0.023333, places=5)
        self.assertAlmostEqual(result["hit_rate"], 2 / 3, places=5)
        self.assertAlmostEqual(result["baseline_mean"], 0.01, places=5)


if __name__ == "__main__":
    unittest.main()
