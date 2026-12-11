"""Common-date rebalance calendar.

The research and paper portfolios work on the intersection of their price
panels. A monthly rebalance happens at the first common close of each month;
the first common date is also an initial rebalance. These helpers keep that
rule in one place while adapters keep their existing return-date interfaces.
"""

from __future__ import annotations

import pandas as pd


def period_rebalance_dates(index, freq: str = "M") -> pd.DatetimeIndex:
    """First common date of each period, including the initial date."""

    dates = pd.DatetimeIndex(index)
    if len(dates) == 0:
        return dates
    first = {}
    for day in dates:
        first.setdefault(day.to_period(freq), day)
    return pd.DatetimeIndex(sorted(first.values()))


def month_rebalance_dates(index) -> pd.DatetimeIndex:
    """Monthly wrapper around :func:`period_rebalance_dates`."""

    return period_rebalance_dates(index, "M")


def next_common(index, date):
    """First common date at or after ``date``, or ``None``."""

    dates = pd.DatetimeIndex(index)
    position = dates.searchsorted(pd.Timestamp(date), side="left")
    if position >= len(dates):
        return None
    return dates[position]


def previous_common(index, date):
    """Last common date strictly before ``date``, or ``None``."""

    dates = pd.DatetimeIndex(index)
    position = dates.searchsorted(pd.Timestamp(date), side="left") - 1
    if position < 0:
        return None
    return dates[position]
