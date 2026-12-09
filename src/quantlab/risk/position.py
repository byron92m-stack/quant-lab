"""Position sizing and liquidation-distance checks for long trades.

The calculator is deliberately mechanical:

1. risk is a fixed fraction of equity;
2. size comes from the stop distance, not from the available margin;
3. the stop must sit above the liquidation price, otherwise the exchange
   liquidates before the stop can execute.

Assumptions: long-only, isolated margin, one position, fees and funding ignored.
Those assumptions are explicit so the output is a pre-trade check, not a P&L
forecast.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class PositionPlan:
    """A pre-trade plan for a long position."""

    equity: float
    risk_pct: float
    risk_amount: float
    entry: float
    stop: float
    take_profit: float | None
    leverage: float
    maintenance_margin_rate: float
    stop_distance_pct: float
    size_units: float
    notional: float
    margin: float
    margin_pct_equity: float
    liquidation_price: float
    stop_executable: bool
    liquidation_buffer_pct: float
    r_multiple: float | None
    warnings: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict:
        return asdict(self)


def plan_long(
    *,
    equity: float,
    risk_pct: float,
    entry: float,
    stop: float,
    leverage: float = 1.0,
    take_profit: float | None = None,
    maintenance_margin_rate: float = 0.005,
) -> PositionPlan:
    """Build a long-position plan from equity, risk, entry, stop and leverage.

    ``risk_pct`` is the percentage of equity lost if the stop fills (before fees).
    ``maintenance_margin_rate`` is the exchange maintenance margin (0.005 = 0.5%).
    """

    if equity <= 0:
        raise ValueError("equity must be positive")
    if not 0 < risk_pct <= 100:
        raise ValueError("risk_pct must be in (0, 100]")
    if entry <= 0:
        raise ValueError("entry must be positive")
    if not 0 < stop < entry:
        raise ValueError("stop must be positive and below entry for a long")
    if leverage < 1:
        raise ValueError("leverage must be >= 1")
    if not 0 <= maintenance_margin_rate < 1:
        raise ValueError("maintenance_margin_rate must be in [0, 1)")
    if take_profit is not None and take_profit <= entry:
        raise ValueError("take_profit must be above entry for a long")

    risk_amount = equity * risk_pct / 100.0
    risk_per_unit = entry - stop
    size_units = risk_amount / risk_per_unit
    notional = size_units * entry
    margin = notional / leverage
    liquidation_price = entry * (1.0 - 1.0 / leverage + maintenance_margin_rate)
    stop_executable = stop > liquidation_price
    liquidation_buffer_pct = (stop - liquidation_price) / entry * 100.0
    stop_distance_pct = risk_per_unit / entry * 100.0
    r_multiple = (
        (take_profit - entry) / risk_per_unit if take_profit is not None else None
    )

    warnings: list[str] = []
    if margin > equity:
        warnings.append("margin exceeds equity")
    if not stop_executable:
        warnings.append(
            "stop is at or below liquidation: the exchange would liquidate first"
        )
    if stop_distance_pct < 2.0:
        warnings.append("stop closer than 2% of entry: likely inside noise")
    if leverage > 3.0:
        warnings.append("leverage above 3x: check the playbook cap")
    if risk_pct > 1.0:
        warnings.append("risk above 1% of equity: check the playbook cap")
    if r_multiple is not None and r_multiple < 1.0:
        warnings.append("reward/risk below 1.0")

    return PositionPlan(
        equity=float(equity),
        risk_pct=float(risk_pct),
        risk_amount=float(risk_amount),
        entry=float(entry),
        stop=float(stop),
        take_profit=float(take_profit) if take_profit is not None else None,
        leverage=float(leverage),
        maintenance_margin_rate=float(maintenance_margin_rate),
        stop_distance_pct=float(stop_distance_pct),
        size_units=float(size_units),
        notional=float(notional),
        margin=float(margin),
        margin_pct_equity=float(margin / equity * 100.0),
        liquidation_price=float(liquidation_price),
        stop_executable=bool(stop_executable),
        liquidation_buffer_pct=float(liquidation_buffer_pct),
        r_multiple=float(r_multiple) if r_multiple is not None else None,
        warnings=tuple(warnings),
    )
