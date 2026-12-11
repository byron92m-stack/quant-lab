"""Pure accounting for the paper portfolio.

The engine knows nothing about SQLite, providers or dates. It takes cash,
units and a price row and returns the next cash/units/trades. This is the seam
that ``PaperPortfolio`` uses on every processed close.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Trade:
    asset: str
    side: str
    units: float
    price: float
    notional: float
    cost: float


@dataclass(frozen=True)
class DayResult:
    cash: float
    units: dict
    equity: float
    weights: dict
    turnover: float
    cost: float
    trades: list[Trade]
    rebalance: bool


def _validate_inputs(cash, units, prices, target, assets):
    if not math.isfinite(float(cash)):
        raise ValueError("cash must be finite")
    for asset in assets:
        price = prices.get(asset)
        if price is None or not math.isfinite(float(price)) or float(price) <= 0:
            raise ValueError(f"price must be positive and finite: {asset}")
        units_value = units.get(asset, 0.0)
        if not math.isfinite(float(units_value)) or float(units_value) < 0:
            raise ValueError(f"units must be finite and non-negative: {asset}")
    if target is None:
        return
    weights = {asset: target.get(asset, 0.0) for asset in assets}
    if any(
        not math.isfinite(float(value)) or float(value) < 0
        for value in weights.values()
    ):
        raise ValueError("target weights must be finite and non-negative")
    if abs(sum(float(value) for value in weights.values()) - 1.0) > 1e-6:
        raise ValueError("target weights must sum to 1")


def mark_to_market(cash, units, prices, assets):
    """Return equity and current weights for a cash/units/price state."""

    equity = cash + sum(units[asset] * prices[asset] for asset in assets)
    weights = {
        asset: (units[asset] * prices[asset] / equity if equity > 0 else 0.0)
        for asset in assets
    }
    return equity, weights


def rebalance(cash, units, prices, target, cost_bps, assets, date_label=None):
    """Rebalance to ``target`` at the given prices.

    Preserves the paper accounting order: cost is deducted from equity before
    the new units are bought, then cash is the residual.
    """

    _validate_inputs(cash, units, prices, target, assets)
    equity, current = mark_to_market(cash, units, prices, assets)
    if equity <= 0:
        raise RuntimeError(f"non-positive equity on {date_label}")

    weights = {asset: target.get(asset, 0.0) for asset in assets}
    turnover = sum(abs(weights[asset] - current[asset]) for asset in assets)
    cost = equity * turnover * cost_bps / 1e4
    investable = equity - cost
    new_units = {
        asset: investable * weights[asset] / prices[asset] for asset in assets
    }

    notional_total = sum(
        abs(new_units[asset] - units[asset]) * prices[asset] for asset in assets
    )
    trades = []
    for asset in assets:
        delta = new_units[asset] - units[asset]
        notional = abs(delta) * prices[asset]
        if notional < 1e-9:
            continue
        trade_cost = cost * notional / notional_total if notional_total > 0 else 0.0
        trades.append(
            Trade(
                asset=asset,
                side="buy" if delta > 0 else "sell",
                units=abs(delta),
                price=prices[asset],
                notional=notional,
                cost=trade_cost,
            )
        )

    cash_after = investable - sum(new_units[asset] * prices[asset] for asset in assets)
    return cash_after, new_units, turnover, cost, trades


def process_day(cash, units, prices, target, cost_bps, assets, rebalance_day, date_label=None):
    """Apply one close and return the new state."""

    _validate_inputs(cash, units, prices, target if rebalance_day else None, assets)
    equity, _ = mark_to_market(cash, units, prices, assets)
    if equity <= 0:
        raise RuntimeError(f"non-positive equity on {date_label}")

    if rebalance_day:
        cash, units, turnover, cost, trades = rebalance(
            cash, units, prices, target, cost_bps, assets, date_label
        )
    else:
        turnover = 0.0
        cost = 0.0
        trades = []

    equity_after, weights_after = mark_to_market(cash, units, prices, assets)
    return DayResult(
        cash=cash,
        units=units,
        equity=equity_after,
        weights=weights_after,
        turnover=turnover,
        cost=cost,
        trades=trades,
        rebalance=rebalance_day,
    )
