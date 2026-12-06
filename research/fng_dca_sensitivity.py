import argparse
from pathlib import Path

import pandas as pd

from fng_dca import load_data, lump
from fng_dca_boost import simulate_boost


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--fng-file", default="/freqtrade/data/external/fear_greed.csv")
    parser.add_argument("--budget", type=float, default=10000.0)
    parser.add_argument("--fee", type=float, default=0.001)
    parser.add_argument("--out", default="research/out/fng_dca_sensitivity.csv")
    args = parser.parse_args()

    full, path = load_data(args.data_dir, args.pair, args.timeframe, args.fng_file)
    rows = []
    for year in range(2018, 2025):
        start = "2018-02-01" if year == 2018 else f"{year}-01-01"
        frame = full[full.index >= pd.Timestamp(start)].dropna(subset=["fng"])
        if len(frame) < 60:
            continue
        boost = simulate_boost(
            frame,
            20,
            1.0,
            0.0,
            100,
            budget=args.budget,
            fee=args.fee,
            reserve_pct=0.20,
        )
        base = simulate_boost(
            frame,
            None,
            0.0,
            0.0,
            100,
            budget=args.budget,
            fee=args.fee,
            reserve_pct=0.20,
        )
        hold = lump(frame, budget=args.budget, fee=args.fee)
        rows.append(
            {
                "start": start,
                "end": str(frame.index[-1].date()),
                "boost_final": boost["final_value"],
                "boost_cagr": boost["cagr"],
                "boost_dd": boost["max_dd"],
                "base_final": base["final_value"],
                "base_cagr": base["cagr"],
                "base_dd": base["max_dd"],
                "buy_hold_final": hold["final_value"],
                "buy_hold_cagr": hold["cagr"],
                "buy_hold_dd": hold["max_dd"],
                "boost_vs_base": boost["final_value"] - base["final_value"],
            }
        )

    summary = pd.DataFrame(rows)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out, index=False)
    print(f"data: {path}")
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
