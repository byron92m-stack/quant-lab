"""Fixed-weight portfolio simulation.

A single implementation of the research monthly rebalance: target weights are
applied at the first common close of each month, costs are charged on turnover,
and weights drift with returns between rebalances.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from quantlab.portfolio.calendar import period_rebalance_dates


@dataclass(frozen=True)
class SimulationResult:
    returns: pd.Series
    turnover: pd.Series
    weights: pd.DataFrame
    equity: pd.Series


def simulate_fixed_weights(prices, weights, cost_bps=10.0) -> SimulationResult:
    """Simulate fixed target weights on a common-date price panel."""

    returns = prices.pct_change().dropna()
    dates = returns.index
    price_dates = prices.index
    positions = price_dates.get_indexer(dates)
    if (positions <= 0).any():
        raise ValueError("returns must align to prices after the first close")
    start_dates = price_dates[positions - 1]
    rebalance_dates = set(period_rebalance_dates(price_dates))
    target = pd.Series(weights, index=prices.columns).fillna(0.0)
    current = pd.Series(0.0, index=prices.columns)

    out = []
    turnover_out = []
    weight_rows = []
    for date, start_date in zip(dates, start_dates):
        if start_date in rebalance_dates:
            turnover = float((target - current).abs().sum())
            current = target.copy()
        else:
            turnover = 0.0
        weight_rows.append(current.copy())
        gross = float((current * returns.loc[date]).sum())
        net = gross - turnover * cost_bps / 1e4
        out.append(net)
        turnover_out.append(turnover)
        if gross > -1:
            current = current * (1 + returns.loc[date]) / (1 + gross)

    returns_out = pd.Series(out, index=dates)
    return SimulationResult(
        returns=returns_out,
        turnover=pd.Series(turnover_out, index=dates),
        weights=pd.DataFrame(weight_rows, index=dates),
        equity=(1 + returns_out).cumprod(),
    )
