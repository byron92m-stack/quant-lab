import unittest

import pandas as pd

from btc_event_study import _summary, add_events, study


def make_frame(closes, lows=None):
    index = pd.date_range("2020-01-01", periods=len(closes), freq="D")
    frame = pd.DataFrame(
        {
            "open": closes,
            "high": closes,
            "low": lows if lows is not None else closes,
            "close": closes,
            "volume": 1.0,
        },
        index=index,
    )
    return frame


class EventStudyTest(unittest.TestCase):
    def test_drop_and_breakdown_are_detected(self):
        closes = [100.0] * 25 + [70.0] + [72.0] * 20
        frame = add_events(make_frame(closes))
        self.assertEqual(int(frame["drop_15"].sum()), 1)
        self.assertEqual(int(frame["breakdown_20"].sum()), 1)
        self.assertEqual(int(frame["sweep_20"].sum()), 0)

    def test_sweep_reclaim_is_detected(self):
        closes = [100.0] * 25 + [101.0] + [102.0] * 20
        lows = [100.0] * 25 + [95.0] + [101.0] * 20
        frame = add_events(make_frame(closes, lows))
        self.assertEqual(int(frame["sweep_20"].sum()), 1)
        self.assertEqual(int(frame["breakdown_20"].sum()), 0)
        self.assertEqual(int(frame["drop_15"].sum()), 0)

    def test_summary_reports_baseline_and_excess(self):
        values = pd.Series([0.10, -0.05, 0.02])
        baseline = pd.Series([0.01, 0.01, 0.01, 0.01])
        result = _summary(values, baseline)
        self.assertEqual(result["n"], 3)
        self.assertAlmostEqual(result["mean"], 0.023333, places=5)
        self.assertAlmostEqual(result["hit_rate"], 2 / 3, places=5)
        self.assertAlmostEqual(result["baseline_mean"], 0.01, places=5)
        self.assertAlmostEqual(result["excess_mean"], 0.013333, places=5)

    def test_study_has_three_windows(self):
        closes = [100.0] * 25 + [70.0] + [72.0] * 20
        report = study(add_events(make_frame(closes)))
        self.assertEqual(set(report["events"]), {"drop_15", "sweep_20", "breakdown_20"})
        self.assertIn("full", report["events"]["drop_15"])
        self.assertIn("train", report["events"]["drop_15"])
        self.assertIn("holdout", report["events"]["drop_15"])


if __name__ == "__main__":
    unittest.main()
