import sys
import unittest

import pandas as pd

sys.path.insert(0, "/freqtrade/src")

from quantlab.portfolio.calendar import (
    month_rebalance_dates,
    next_common,
    period_rebalance_dates,
    previous_common,
)


class CalendarTest(unittest.TestCase):
    def test_first_common_date_of_each_month(self):
        index = pd.DatetimeIndex(
            [
                "2024-01-17",
                "2024-01-31",
                "2024-02-01",
                "2024-02-02",
                "2024-02-29",
                "2024-03-01",
                "2024-03-04",
            ]
        )
        dates = month_rebalance_dates(index)
        self.assertEqual(
            list(dates),
            [
                pd.Timestamp("2024-01-17"),
                pd.Timestamp("2024-02-01"),
                pd.Timestamp("2024-03-01"),
            ],
        )
        self.assertEqual(period_rebalance_dates(index, "M").equals(dates), True)

    def test_weekend_and_holiday_use_next_common_date(self):
        index = pd.DatetimeIndex(
            [
                "2024-01-17",
                "2024-01-31",
                "2024-02-02",
                "2024-02-05",
                "2024-02-29",
                "2024-03-04",
            ]
        )
        dates = month_rebalance_dates(index)
        self.assertEqual(
            list(dates),
            [
                pd.Timestamp("2024-01-17"),
                pd.Timestamp("2024-02-02"),
                pd.Timestamp("2024-03-04"),
            ],
        )

    def test_quarterly_periods(self):
        index = pd.DatetimeIndex(
            [
                "2024-01-17",
                "2024-03-28",
                "2024-04-01",
                "2024-06-28",
                "2024-07-01",
            ]
        )
        dates = period_rebalance_dates(index, "Q")
        self.assertEqual(
            list(dates),
            [pd.Timestamp("2024-01-17"), pd.Timestamp("2024-04-01"), pd.Timestamp("2024-07-01")],
        )

    def test_next_and_previous_common(self):
        index = pd.DatetimeIndex(["2024-01-17", "2024-01-31", "2024-02-01"])
        self.assertEqual(next_common(index, "2024-02-01"), pd.Timestamp("2024-02-01"))
        self.assertEqual(next_common(index, "2024-01-18"), pd.Timestamp("2024-01-31"))
        self.assertEqual(previous_common(index, "2024-02-01"), pd.Timestamp("2024-01-31"))
        self.assertIsNone(next_common(index, "2024-02-02"))
        self.assertIsNone(previous_common(index, "2024-01-01"))


if __name__ == "__main__":
    unittest.main()
