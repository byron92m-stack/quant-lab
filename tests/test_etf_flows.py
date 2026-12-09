import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from etf_flows import _stats, add_metrics, add_returns, context_asof
from quantlab.data.etf_flows import load_csv, verify, write_manifest


class EtfFlowsTest(unittest.TestCase):
    def test_load_flows_handles_columns_and_blanks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "flows.csv"
            path.write_text(
                "Date,IBIT,FBTC,GBTC,Total\n"
                "2026-12-07,214.0,10.0,-5.0,219.0\n"
                "2026-12-08,135.9,,-11.0,124.9\n"
            )
            frame = load_csv(str(path))
        self.assertEqual(frame.index.name, "date")
        self.assertAlmostEqual(frame.loc["2026-12-08", "IBIT"], 135.9)
        self.assertTrue(np.isnan(frame.loc["2026-12-08", "FBTC"]))

    def test_load_csv_handles_parentheses_and_summary_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "flows.csv"
            path.write_text(
                "Date,IBIT,FBTC,GBTC,Total\n"
                "2026-12-07,(5.0),10.0,-5.0,0.0\n"
                "Total,10.0,10.0,-10.0,10.0\n"
            )
            frame = load_csv(str(path))
        self.assertEqual(len(frame), 1)
        self.assertAlmostEqual(frame.iloc[0]["IBIT"], -5.0)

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

    def test_context_asof_uses_only_past_data(self):
        index = pd.date_range("2026-12-01", periods=10, freq="D")
        flows = pd.DataFrame(
            {"Total": list(range(10, 110, 10)), "GBTC": [0.0] * 10},
            index=index,
        )
        context = context_asof(flows, "2026-12-07")
        self.assertEqual(context["flow_date"], "2026-12-07")
        self.assertAlmostEqual(context["flow_5d_usd_m"], 250.0)
        self.assertAlmostEqual(context["flow_20d_usd_m"], 280.0)

    def test_manifest_round_trip_and_corruption(self):
        rows = (
            "Date,IBIT,FBTC,GBTC,Total\n"
            "2026-12-07,214.0,10.0,-5.0,219.0\n"
            "2026-12-08,135.9,5.0,-11.0,129.9\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            csv = tmp / "flows.csv"
            manifest = tmp / "manifest.json"
            csv.write_text(rows)

            frame = load_csv(csv)
            written = write_manifest(csv, manifest, frame=frame)
            self.assertEqual(written["rows"], 2)
            self.assertTrue(verify(csv, manifest)["ok"])

            csv.write_text(rows + "2026-12-09,10.0,0.0,0.0,10.0\n")
            result = verify(csv, manifest)
            self.assertFalse(result["ok"])
            self.assertIn("checksum", result["reason"])

            manifest.unlink()
            result = verify(csv, manifest)
            self.assertFalse(result["ok"])
            self.assertIn("manifest missing", result["reason"])

            write_manifest(csv, manifest)
            csv.unlink()
            result = verify(csv, manifest)
            self.assertFalse(result["ok"])
            self.assertIn("CSV is missing", result["reason"])

            manifest.unlink()
            result = verify(csv, manifest)
            self.assertTrue(result["ok"])
            self.assertTrue(result["skipped"])


if __name__ == "__main__":
    unittest.main()
