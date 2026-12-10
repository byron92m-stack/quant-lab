"""Fill the manual journal with context known at each entry date.

For every row with ``date_open``, the script looks up the last ETF flow,
funding, basis, OI and F&G observation **on or before** that date. That avoids
look-ahead: a trade opened on T cannot use data published after T.

Existing context is preserved unless ``--force`` is passed.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from etf_flows import context_asof as flow_context
from etf_flows import load_csv as load_flows
from positioning import (
    FNG,
    FUNDING,
    OI,
    PERP,
    SPOT,
    context_asof as positioning_context,
    load_basis,
    load_fng,
    load_funding,
    load_oi,
)

CONTEXT_COLUMNS = (
    "flow_5d_usd_m",
    "flow_20d_usd_m",
    "funding_30d_ann_pct",
    "basis_bp",
    "oi_pct_30d",
    "fng",
    "context_flags",
)


def _empty_flow() -> dict:
    return {
        "flow_5d_usd_m": None,
        "flow_20d_usd_m": None,
    }


def _empty_positioning() -> dict:
    return {
        "funding_30d_ann_pct": None,
        "basis_bp": None,
        "oi_pct_30d": None,
        "fng": None,
        "context_flags": "",
    }


def _round(value, digits: int):
    if value is None or pd.isna(value):
        return None
    return round(float(value), digits)


def update_journal(
    path: str | Path,
    *,
    flows: pd.DataFrame | None,
    funding: pd.DataFrame | None,
    basis: pd.DataFrame | None,
    fng: pd.DataFrame | None,
    oi: pd.DataFrame | None,
    force: bool = False,
    daily_lag_days: int = 1,
) -> pd.DataFrame:
    journal = pd.read_csv(path)
    journal.columns = [str(c).strip() for c in journal.columns]
    for column in CONTEXT_COLUMNS:
        if column not in journal.columns:
            journal[column] = None

    for index, row in journal.iterrows():
        when = pd.to_datetime(row.get("date_open"), errors="coerce")
        if pd.isna(when):
            continue
        if not force and all(pd.notna(row.get(column)) and str(row.get(column)).strip() for column in CONTEXT_COLUMNS):
            continue

        flow = (
            flow_context(flows, when, lag_days=daily_lag_days)
            if flows is not None and not flows.empty
            else _empty_flow()
        )
        pos = (
            positioning_context(
                funding, basis, fng, oi, when, daily_lag_days=daily_lag_days
            )
            if funding is not None and basis is not None and not funding.empty and not basis.empty
            else _empty_positioning()
        )

        journal.at[index, "flow_5d_usd_m"] = _round(flow.get("flow_5d_usd_m"), 1)
        journal.at[index, "flow_20d_usd_m"] = _round(flow.get("flow_20d_usd_m"), 1)
        journal.at[index, "funding_30d_ann_pct"] = _round(pos.get("funding_30d_ann_pct"), 2)
        journal.at[index, "basis_bp"] = _round(pos.get("basis_bp"), 1)
        journal.at[index, "oi_pct_30d"] = _round(pos.get("oi_pct_30d"), 1)
        journal.at[index, "fng"] = _round(pos.get("fng"), 0)
        journal.at[index, "context_flags"] = pos.get("context_flags") or ""

    return journal


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--journal", default="state/manual_journal.csv")
    parser.add_argument("--flows", default="data/external/etf_flows/btc_etf_flows.csv")
    parser.add_argument("--force", action="store_true", help="overwrite existing context")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    flows = load_flows(args.flows) if Path(args.flows).exists() else None
    funding = load_funding(FUNDING) if FUNDING.exists() else None
    basis = load_basis(SPOT, PERP, funding) if funding is not None and SPOT.exists() and PERP.exists() else None
    fng = load_fng(FNG) if FNG.exists() else None
    oi = load_oi(OI) if OI.exists() else None

    journal = update_journal(
        args.journal,
        flows=flows,
        funding=funding,
        basis=basis,
        fng=fng,
        oi=oi,
        force=args.force,
    )
    columns = ["trade_id", "date_open", *CONTEXT_COLUMNS]
    print(journal[columns].to_string(index=False))
    if not args.dry_run:
        journal.to_csv(args.journal, index=False)
        print(f"\nUpdated {args.journal}")


if __name__ == "__main__":
    main()
