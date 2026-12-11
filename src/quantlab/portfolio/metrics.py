"""Shared performance metrics.

The caller chooses the annualization explicitly:

- ``TRADING_DAYS`` for daily portfolio returns;
- ``CRYPTO_DAYS`` for 24/7 research series.

``return_type`` is explicit because equity, CAGR and drawdown depend on whether
the input is a simple or a log-return series. CAGR also accepts ``years`` so the
existing calendar-day annualization can be preserved without changing published
results.
"""

from __future__ import annotations

import math

import numpy as np

TRADING_DAYS = 252
CRYPTO_DAYS = 365


def _array(returns):
    return np.asarray(returns, dtype=float)


def _check_return_type(return_type: str) -> None:
    if return_type not in {"simple", "log"}:
        raise ValueError("return_type must be 'simple' or 'log'")


def equity_curve(returns, return_type: str = "simple") -> np.ndarray:
    """Equity from a simple or log-return series."""

    _check_return_type(return_type)
    values = _array(returns)
    if return_type == "simple":
        return np.cumprod(1.0 + values)
    return np.exp(np.cumsum(values))


def cagr(
    returns,
    periods_per_year: int,
    return_type: str = "simple",
    years=None,
    days=None,
) -> float:
    """Compound annual growth rate.

    ``days`` preserves the published calendar-day annualization; ``years`` or
    ``periods_per_year`` are the fallback for callers without calendar dates.
    """

    _check_return_type(return_type)
    values = _array(returns)
    if len(values) == 0:
        return 0.0
    if days is not None and days > 0:
        exponent = 365.25 / days
    else:
        if years is None:
            years = len(values) / periods_per_year
        if years <= 0:
            return 0.0
        exponent = 1.0 / years
    final = equity_curve(values, return_type)[-1]
    return float(final**exponent - 1.0)


def _mean_std(returns) -> tuple[float, float]:
    """Mean/std with the same aggregation as the caller's series type."""

    if isinstance(returns, np.ndarray) or isinstance(returns, (list, tuple)):
        values = _array(returns)
        return float(np.mean(values)), float(np.std(values, ddof=1))
    return float(returns.mean()), float(returns.std(ddof=1))


def annualized_vol(returns, periods_per_year: int, return_type: str = "simple") -> float:
    """Annualized standard deviation of the supplied return series."""

    _check_return_type(return_type)
    if len(returns) < 2:
        return 0.0
    _, sd = _mean_std(returns)
    return float(sd * math.sqrt(periods_per_year))


def sharpe(returns, periods_per_year: int, return_type: str = "simple") -> float:
    """Annualized mean/std Sharpe ratio (zero risk-free)."""

    _check_return_type(return_type)
    if len(returns) < 2:
        return 0.0
    mean, sd = _mean_std(returns)
    if sd == 0 or not math.isfinite(sd):
        return 0.0
    return float(mean / sd * math.sqrt(periods_per_year))


def max_drawdown(returns, return_type: str = "simple") -> float:
    """Worst peak-to-trough drawdown of the equity curve."""

    _check_return_type(return_type)
    values = _array(returns)
    if len(values) == 0:
        return 0.0
    equity = equity_curve(values, return_type)
    peak = np.maximum.accumulate(equity)
    return float(np.min(equity / peak - 1.0))


def calmar(cagr_value: float, max_dd_value: float) -> float:
    """CAGR divided by absolute max drawdown; NaN when there is no drawdown."""

    if max_dd_value < 0:
        return float(cagr_value / abs(max_dd_value))
    return float("nan")
