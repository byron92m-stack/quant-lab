import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from common import (
    apply_costs_log,
    find_ohlcv,
    load_ohlcv,
    log_returns,
    metrics,
    rsi,
    stateful_exposure,
)


def build_baselines(df):
    close = df["close"]
    high = df["high"]
    low = df["low"]
    ret = log_returns(close)
    vol = ret.rolling(30).std() * np.sqrt(365)

    exposures = {}
    exposures["HODL"] = pd.Series(1.0, index=df.index)
    exposures["SMA200"] = (
        (close > close.rolling(200).mean()).astype(float).shift(1).fillna(0.0)
    )
    exposures["MOM90"] = (
        (close.pct_change(90) > 0).astype(float).shift(1).fillna(0.0)
    )

    rsi14 = rsi(close, 14)
    exposures["RSI30_55"] = (
        stateful_exposure(rsi14 < 30, rsi14 > 55).shift(1).fillna(0.0)
    )

    upper = high.rolling(20).max().shift(1)
    lower = low.rolling(20).min().shift(1)
    exposures["DONCH20"] = (
        stateful_exposure(close > upper, close < lower).shift(1).fillna(0.0)
    )

    exposures["VOLTGT20"] = (
        (0.20 / vol.replace(0, np.nan)).clip(upper=1.0).shift(1).fillna(0.0)
    )
    return ret, exposures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--out", default="research/out/baselines.csv")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    df = load_ohlcv(path)
    ret, exposures = build_baselines(df)

    rows = []
    for name, exposure in exposures.items():
        net = apply_costs_log(exposure, ret, args.cost_bps)
        row = {"strategy": name}
        row.update(metrics(net, exposure, df["date"]))
        rows.append(row)

    result = pd.DataFrame(rows).sort_values("sharpe", ascending=False)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(out, index=False)

    print(f"data: {path}")
    print(f"days: {len(df)} {df['date'].iloc[0].date()} -> {df['date'].iloc[-1].date()}")
    print(result.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
