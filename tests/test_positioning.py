import tempfile
import unittest
from pathlib import Path

import pandas as pd

from positioning import _change, _pct, context_asof, load_basis


class PositioningTest(unittest.TestCase):
    def test_percentile_and_change(self):
        series = pd.Series([1.0, 2.0, 3.0, 4.0])
        self.assertAlmostEqual(_pct(series, 3.0), 0.75)
        self.assertAlmostEqual(_change(pd.Series([100.0, 110.0, 121.0]), 2), 0.21)
        self.assertIsNone(_change(pd.Series([100.0]), 2))

    def test_context_asof_uses_only_past_data(self):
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
        context = context_asof(funding, basis, fng, oi, "2026-12-09")
        self.assertAlmostEqual(context["funding_30d_ann_pct"], 0.0001 * 3 * 365 * 100, places=4)
        self.assertAlmostEqual(context["basis_bp"], 10.0)
        self.assertEqual(context["fng"], 10.0)
        self.assertIn("extreme_fear", context["context_flags"])

    def test_basis_from_spot_and_perp(self):
        times = pd.date_range("2026-01-01", periods=3, freq="8h", tz="UTC")
        spot = pd.DataFrame(
            {"open_time": [int(t.timestamp() * 1000) for t in times], "close": [100.0, 101.0, 102.0]}
        )
        perp = pd.DataFrame(
            {"open_time": [int(t.timestamp() * 1000) for t in times], "close": [101.0, 102.01, 102.0]}
        )
        funding = pd.DataFrame({"rate": [0.0001, 0.0001, 0.0001]}, index=times + pd.Timedelta(hours=8))
        with tempfile.TemporaryDirectory() as tmp:
            spot_path = Path(tmp) / "spot.csv"
            perp_path = Path(tmp) / "perp.csv"
            spot.to_csv(spot_path, index=False)
            perp.to_csv(perp_path, index=False)
            frame = load_basis(spot_path, perp_path, funding)
        self.assertEqual(len(frame), 3)
        self.assertAlmostEqual(frame["basis"].iloc[0], 0.01, places=6)
        self.assertAlmostEqual(frame["basis"].iloc[1], 0.01, places=6)


if __name__ == "__main__":
    unittest.main()
