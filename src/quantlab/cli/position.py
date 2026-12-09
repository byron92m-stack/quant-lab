"""CLI: size a long trade and verify the stop against liquidation."""

from __future__ import annotations

import argparse
import json
import sys

from quantlab.risk.position import plan_long


def _fmt(value: float, digits: int = 2) -> str:
    return f"{value:,.{digits}f}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--equity", type=float, required=True, help="account equity in USD")
    parser.add_argument("--risk-pct", type=float, default=1.0, help="percent of equity risked to the stop")
    parser.add_argument("--entry", type=float, required=True, help="planned entry price")
    parser.add_argument("--stop", type=float, required=True, help="stop price (below entry)")
    parser.add_argument("--take-profit", type=float, default=None, help="optional take-profit price")
    parser.add_argument("--leverage", type=float, default=1.0, help="isolated leverage, 1 = spot")
    parser.add_argument("--mmr", type=float, default=0.005, help="maintenance margin rate (default 0.5%%)")
    parser.add_argument("--json", action="store_true", help="print the plan as JSON")
    args = parser.parse_args()

    try:
        plan = plan_long(
            equity=args.equity,
            risk_pct=args.risk_pct,
            entry=args.entry,
            stop=args.stop,
            leverage=args.leverage,
            take_profit=args.take_profit,
            maintenance_margin_rate=args.mmr,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(plan.as_dict(), indent=2))
        return 0 if plan.stop_executable and plan.margin <= plan.equity else 1

    print("Long position plan")
    print(f"  Equity             {_fmt(plan.equity)}")
    print(f"  Risk               {plan.risk_pct:.2f}% = {_fmt(plan.risk_amount)}")
    print(f"  Entry              {_fmt(plan.entry)}")
    print(f"  Stop               {_fmt(plan.stop)} (-{plan.stop_distance_pct:.2f}%)")
    if plan.take_profit is not None:
        reward_pct = (plan.take_profit - plan.entry) / plan.entry * 100.0
        print(f"  Take profit        {_fmt(plan.take_profit)} (+{reward_pct:.2f}%)")
    print(f"  Size               {plan.size_units:,.4f} units")
    print(f"  Notional           {_fmt(plan.notional)}")
    print(f"  Leverage           {plan.leverage:.2f}x")
    print(f"  Margin             {_fmt(plan.margin)} ({plan.margin_pct_equity:.2f}% of equity)")
    print(f"  Liquidation        {_fmt(plan.liquidation_price)}")
    verdict = "YES" if plan.stop_executable else "NO"
    print(
        f"  Stop executable    {verdict} "
        f"(buffer {plan.liquidation_buffer_pct:+.2f}% of entry)"
    )
    if plan.r_multiple is not None:
        print(f"  R multiple         {plan.r_multiple:.2f}")

    if plan.warnings:
        print("  Warnings:")
        for warning in plan.warnings:
            print(f"   - {warning}")
    else:
        print("  Warnings: none")

    return 0 if plan.stop_executable and plan.margin <= plan.equity else 1


if __name__ == "__main__":
    raise SystemExit(main())
