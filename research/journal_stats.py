"""Summarize a manual-trading journal.

The journal is a CSV copied from ``risk/journal_template.csv``. Closed trades are
rows with an exit price; open trades are reported separately and excluded from
the statistics. Everything is descriptive: one trade is one observation, and the
sample is small until many trades are journaled.

PnL is taken from the ``pnl`` column when present; otherwise it is computed as
``(exit - entry) * size - fees`` for longs and ``(entry - exit) * size - fees``
for shorts. R multiple is taken from the CSV when present, otherwise it is
``pnl / risk_amount`` (or price-based when risk_amount is missing).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

NUMERIC = (
    "entry",
    "stop",
    "take_profit",
    "exit",
    "size_units",
    "leverage",
    "fees",
    "risk_amount",
    "pnl",
    "r_multiple",
)


def load_journal(path: str) -> pd.DataFrame:
    file = Path(path)
    if not file.exists():
        raise FileNotFoundError(
            f"{file} not found; copy risk/journal_template.csv to {file} and fill it"
        )
    frame = pd.read_csv(file)
    frame.columns = [str(c).strip() for c in frame.columns]
    return frame


def enrich(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    for column in NUMERIC:
        if column in out.columns:
            out[column] = pd.to_numeric(out[column], errors="coerce")
        else:
            out[column] = float("nan")

    side = out["side"].fillna("long").astype(str).str.lower() if "side" in out else "long"
    direction = 1.0 if isinstance(side, str) else side.map({"short": -1.0}).fillna(1.0)

    price_pnl = (out["exit"] - out["entry"]) * out["size_units"] * direction
    computed_pnl = price_pnl - out["fees"].fillna(0.0)
    out["pnl"] = out["pnl"].where(out["pnl"].notna(), computed_pnl)

    risk_per_unit = (out["entry"] - out["stop"]).abs()
    computed_risk = risk_per_unit * out["size_units"]
    out["risk_amount"] = out["risk_amount"].where(
        out["risk_amount"].notna(), computed_risk
    )
    out["r_multiple"] = out["r_multiple"].where(
        out["r_multiple"].notna(), out["pnl"] / out["risk_amount"]
    )

    if "date_open" in out and "date_close" in out:
        open_dates = pd.to_datetime(out["date_open"], errors="coerce")
        close_dates = pd.to_datetime(out["date_close"], errors="coerce")
        out["hold_days"] = (close_dates - open_dates).dt.total_seconds() / 86_400.0
    else:
        out["hold_days"] = float("nan")
    return out


def _core(trades: pd.DataFrame) -> dict:
    pnl = trades["pnl"].dropna()
    if pnl.empty:
        return {"n": 0}
    r = trades["r_multiple"].reindex(pnl.index).dropna()
    wins = pnl[pnl > 0]
    losses = pnl[pnl < 0]
    equity_curve = pd.concat([pd.Series([0.0]), pnl.cumsum()], ignore_index=True)
    drawdown = equity_curve - equity_curve.cummax()
    gross_loss = float(losses.sum())
    return {
        "n": int(pnl.size),
        "wins": int(wins.size),
        "losses": int(losses.size),
        "breakeven": int((pnl == 0).sum()),
        "win_rate": float(wins.size / pnl.size),
        "avg_win": float(wins.mean()) if not wins.empty else None,
        "avg_loss": float(losses.mean()) if not losses.empty else None,
        "avg_win_r": float(r[r > 0].mean()) if (r > 0).any() else None,
        "avg_loss_r": float(r[r < 0].mean()) if (r < 0).any() else None,
        "expectancy_r": float(r.mean()) if not r.empty else None,
        "profit_factor": float(wins.sum() / abs(gross_loss)) if gross_loss else None,
        "total_pnl": float(pnl.sum()),
        "max_drawdown": float(drawdown.min()),
        "avg_hold_days": float(trades["hold_days"].dropna().mean()),
    }


def summarize(frame: pd.DataFrame) -> dict:
    enriched = enrich(frame)
    closed = enriched[enriched["exit"].notna()].copy()
    open_trades = enriched[enriched["exit"].isna()].copy()
    report = {
        "closed": _core(closed),
        "open": int(open_trades.shape[0]),
        "by_setup": {},
        "by_rule": {},
    }
    for column, target in (("setup", "by_setup"), ("rule_id", "by_rule")):
        if column not in closed.columns:
            continue
        for value, group in closed.groupby(column, dropna=True):
            if str(value).strip():
                report[target][str(value)] = _core(group)
    return report


def print_report(report: dict) -> None:
    core = report["closed"]
    print("Manual trading journal")
    if not core.get("n"):
        print("  No closed trades yet.")
        print(f"  Open trades: {report['open']}")
        return
    print(f"  Closed trades      {core['n']}  (open: {report['open']})")
    print(f"  Win rate           {core['win_rate']:.2%}")
    expectancy = core["expectancy_r"]
    print(f"  Expectancy         {expectancy:.2f} R" if expectancy is not None else "  Expectancy         n/a")
    avg_win = core["avg_win_r"]
    avg_loss = core["avg_loss_r"]
    avg_win_text = f"{avg_win:.2f} R" if avg_win is not None else "n/a"
    avg_loss_text = f"{avg_loss:.2f} R" if avg_loss is not None else "n/a"
    print(f"  Avg win / loss     {avg_win_text} / {avg_loss_text}")
    profit_factor = core["profit_factor"]
    print(f"  Profit factor      {profit_factor:.2f}" if profit_factor is not None else "  Profit factor      n/a")
    print(f"  Total PnL          {core['total_pnl']:,.2f}")
    print(f"  Max drawdown       {core['max_drawdown']:,.2f}")
    print(f"  Avg hold           {core['avg_hold_days']:.1f} days")
    for label, key in (("By setup", "by_setup"), ("By rule", "by_rule")):
        if not report[key]:
            continue
        print(f"\n  {label}:")
        for name, stats in report[key].items():
            print(
                f"    {name:<20} n={stats['n']:<3} win={stats['win_rate']:.0%} "
                f"exp={stats['expectancy_r']:.2f}R pnl={stats['total_pnl']:,.2f}"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--journal", default="state/manual_journal.csv")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        frame = load_journal(args.journal)
    except FileNotFoundError as exc:
        raise SystemExit(str(exc)) from exc

    report = summarize(frame)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)


if __name__ == "__main__":
    main()
