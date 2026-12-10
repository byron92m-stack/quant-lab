"""BTC spot ETF flows: manual CSV, metrics and a first trading analysis.

The CSV is copied from Farside Investors (US spot BTC ETFs) and stored locally;
it is not committed. Values are in **USD millions**; negative means net outflow.

Timing rule: the flow for day T is published after the US close, so it cannot be
traded at the close of T. Forward returns here enter at the **close of T+1** and
exit h days later. That is conservative and avoids look-ahead.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from quantlab.data.etf_flows import FUNDS, load_csv, verify, write_manifest

HORIZONS = (1, 3, 5, 10, 20)


def add_metrics(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["total"] = out["Total"]
    gbtc = out["GBTC"].fillna(0.0) if "GBTC" in out.columns else 0.0
    out["ex_gbtc"] = out["total"] - gbtc
    out["cum1"] = out["total"]
    for window in (5, 10, 20):
        out[f"cum{window}"] = out["total"].rolling(window, min_periods=max(3, window // 2)).sum()
    rolling = out["cum5"].rolling(60, min_periods=30)
    out["z5"] = (out["cum5"] - rolling.mean()) / rolling.std()

    present = out[[c for c in FUNDS if c in out.columns]]
    out["breadth"] = (present > 0).sum(axis=1) / present.notna().sum(axis=1).replace(0, np.nan)
    return out


def load_btc(path: str) -> pd.DataFrame:
    frame = pd.read_parquet(path)
    btc = frame[frame["asset"].astype(str).str.upper() == "BTCUSDT"].copy()
    if btc.empty:
        raise ValueError("BTCUSDT not found in the price file")
    btc["date"] = pd.to_datetime(btc["date"]).dt.tz_localize(None).dt.normalize()
    btc = btc.drop_duplicates("date").sort_values("date").set_index("date")
    return btc[["open", "close"]]


def add_returns(frame: pd.DataFrame, horizons=HORIZONS) -> pd.DataFrame:
    out = frame.copy()
    out["ret1"] = out["close"].pct_change()
    out["ret5"] = out["close"].pct_change(5)
    for horizon in horizons:
        entry = out["close"].shift(-1)
        exit_ = out["close"].shift(-(horizon + 1))
        out[f"fwd{horizon}"] = exit_ / entry - 1.0
    return out


def _stats(values: pd.Series, baseline: pd.Series) -> dict:
    values = values.dropna()
    baseline = baseline.dropna()
    if values.empty:
        return {"n": 0}
    return {
        "n": int(values.size),
        "mean": float(values.mean()),
        "median": float(values.median()),
        "hit_rate": float((values > 0).mean()),
        "p10": float(values.quantile(0.10)),
        "p90": float(values.quantile(0.90)),
        "baseline_n": int(baseline.size),
        "baseline_mean": float(baseline.mean()) if not baseline.empty else None,
        "baseline_hit_rate": float((baseline > 0).mean()) if not baseline.empty else None,
        "excess_mean": float(values.mean() - baseline.mean()) if not baseline.empty else None,
    }


def _regime(frame: pd.DataFrame, mask: pd.Series, horizons=HORIZONS) -> dict:
    return {
        "n": int(mask.sum()),
        "horizons": {
            str(h): _stats(frame.loc[mask, f"fwd{h}"], frame[f"fwd{h}"]) for h in horizons
        },
    }


def summarize(frame: pd.DataFrame, horizons=HORIZONS) -> dict:
    latest = frame.dropna(subset=["total"]).iloc[-1]
    regimes = {
        "flow5_positive": frame["cum5"] > 0,
        "flow5_negative": frame["cum5"] < 0,
        "z5_high": frame["z5"] >= 1.0,
        "z5_low": frame["z5"] <= -1.0,
        "weak_rally": (frame["ret5"] > 0) & (frame["cum5"] < 0),
        "accumulation": (frame["ret5"] < 0) & (frame["cum5"] > 0),
    }
    report = {
        "source": "Farside Investors, US spot BTC ETFs (manual CSV)",
        "source_url": "https://farside.co.uk/bitcoin-etf-flow-all-data/",
        "start": str(frame.index.min().date()),
        "end": str(frame.index.max().date()),
        "latest": {
            "date": str(latest.name.date()),
            "total": float(latest["total"]),
            "ex_gbtc": float(latest["ex_gbtc"]),
            "cum5": float(latest["cum5"]),
            "cum10": float(latest["cum10"]),
            "cum20": float(latest["cum20"]),
            "z5": float(latest["z5"]) if pd.notna(latest["z5"]) else None,
            "breadth": float(latest["breadth"]) if pd.notna(latest["breadth"]) else None,
        },
        "regimes": {name: _regime(frame, mask, horizons) for name, mask in regimes.items()},
        "lead_lag": {
            "corr_same_day": float(frame["total"].corr(frame["ret1"])),
            "corr_next_day": float(frame["total"].corr(frame["fwd1"])),
            "corr_cum5_next5": float(frame["cum5"].corr(frame["fwd5"])),
        },
        "timing": "Flow T is known after the close of T; forward returns enter at the close of T+1.",
        "units": "USD millions; negative = net outflow",
    }
    return report


def context_asof(flows: pd.DataFrame, when, lag_days: int = 0) -> dict:
    """Flow context known at ``when`` (last observation <= date - lag)."""
    cutoff = pd.Timestamp(when)
    if cutoff.tzinfo is not None:
        cutoff = cutoff.tz_localize(None)
    cutoff = cutoff.normalize() - pd.Timedelta(days=lag_days)
    frame = flows[flows.index <= cutoff]
    if frame.empty:
        return {
            "flow_date": None,
            "flow_5d_usd_m": None,
            "flow_20d_usd_m": None,
            "flow_5d_ex_gbtc_usd_m": None,
        }
    total = frame["Total"]
    gbtc = frame["GBTC"].fillna(0.0) if "GBTC" in frame.columns else 0.0
    ex_gbtc = total - gbtc
    return {
        "flow_date": str(frame.index.max().date()),
        "flow_5d_usd_m": float(total.tail(5).sum()),
        "flow_20d_usd_m": float(total.tail(20).sum()),
        "flow_5d_ex_gbtc_usd_m": float(ex_gbtc.tail(5).sum()),
    }


def print_summary(report: dict) -> None:
    latest = report["latest"]
    z5 = f"{latest['z5']:+.2f}" if latest["z5"] is not None else "n/a"
    breadth = f"{latest['breadth']:.0%}" if latest["breadth"] is not None else "n/a"
    print(f"BTC ETF flows: {report['start']} -> {report['end']}")
    print(
        f"Latest {latest['date']}: total {latest['total']:+.1f}m, "
        f"ex-GBTC {latest['ex_gbtc']:+.1f}m, "
        f"5d {latest['cum5']:+.1f}m, 20d {latest['cum20']:+.1f}m, "
        f"z5 {z5}, breadth {breadth}"
    )
    print("\n5-day forward BTC return (entry at next close):")
    print("| Regime | n | mean | median | hit | baseline mean | excess |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, block in report["regimes"].items():
        stats = block["horizons"]["5"]
        if not stats.get("n"):
            print(f"| {name} | 0 | - | - | - | - | - |")
            continue
        print(
            f"| {name} | {stats['n']} | {stats['mean']:+.4f} | {stats['median']:+.4f} | "
            f"{stats['hit_rate']:.1%} | {stats['baseline_mean']:+.4f} | {stats['excess_mean']:+.4f} |"
        )
    lead = report["lead_lag"]
    print(
        f"\nLead-lag: same-day {lead['corr_same_day']:+.3f}, "
        f"next-day {lead['corr_next_day']:+.3f}, "
        f"cum5 vs next 5d {lead['corr_cum5_next5']:+.3f}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--flows", default="data/external/etf_flows/btc_etf_flows.csv")
    parser.add_argument("--manifest", default="data/external/etf_flows/manifest.json")
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/etf_flows.json")
    parser.add_argument("--start", default="2024-01-11")
    parser.add_argument("--verify", action="store_true", help="verify the manifest and exit")
    parser.add_argument("--max-age-days", type=int, default=10)
    args = parser.parse_args()

    if args.verify:
        result = verify(args.flows, args.manifest, max_age_days=args.max_age_days)
        print(json.dumps(result, indent=2))
        if result.get("skipped"):
            print("ETF flows: skipped (CSV not present)")
        elif result["ok"]:
            print("ETF flows: OK")
            for warning in result.get("warnings", []):
                print(f"  WARN {warning}")
        else:
            print(f"ETF flows: FAIL {result['reason']}")
        raise SystemExit(0 if result["ok"] else 1)

    flows_frame = load_csv(args.flows)
    manifest = write_manifest(args.flows, args.manifest, frame=flows_frame)
    flows = add_metrics(flows_frame)
    btc = load_btc(args.prices)
    frame = flows.join(btc, how="inner")
    frame = frame[frame.index >= pd.Timestamp(args.start)]
    frame = add_returns(frame)

    report = summarize(frame)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    print_summary(report)
    print(f"\nWrote {out}")
    print(f"Manifest: {args.manifest} ({manifest['rows']} rows, {manifest['start']} -> {manifest['end']})")


if __name__ == "__main__":
    main()
