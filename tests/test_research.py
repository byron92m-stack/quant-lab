import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, "/freqtrade/research")

import common
import validate
import volume_profile


class MetricsTest(unittest.TestCase):
    def test_metrics_positive_equity(self):
        returns = pd.Series([0.001] * 100, index=pd.date_range("2020-01-01", periods=100))
        weights = pd.Series(1.0, index=returns.index)
        weights.iloc[0] = 0.0
        result = common.metrics(returns, weights, pd.Series(returns.index, index=returns.index))
        self.assertGreater(result["sharpe"], 0)
        self.assertEqual(result["trades"], 1)

    def test_max_drawdown(self):
        returns = np.array([0.01, -0.02, 0.01])
        self.assertLess(validate.max_drawdown(returns), 0)


class VolumeProfileTest(unittest.TestCase):
    def test_profile_levels(self):
        index = pd.date_range("2024-01-01", periods=100, freq="h")
        frame = pd.DataFrame(
            {
                "high": np.linspace(101, 110, 100),
                "low": np.linspace(99, 108, 100),
                "close": np.linspace(100, 109, 100),
                "volume": np.ones(100),
            },
            index=index,
        )
        result = volume_profile.build_profile(frame, bins=20, value_area=0.70)
        self.assertLess(result["val"], result["poc"])
        self.assertLess(result["poc"], result["vah"])
        self.assertGreaterEqual(result["value_area_pct"], 0.70)
        self.assertLessEqual(result["value_area_pct"], 0.75)


if __name__ == "__main__":
    unittest.main()
