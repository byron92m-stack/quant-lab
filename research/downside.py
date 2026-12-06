import argparse
import json
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import talib.abstract as ta

from common import find_ohlcv, load_ohlcv

ND = NormalDist()


def pct(value):
    return round(float(value) * 100, 2)


def quantile(values, q):
    return float(np.percentile(values, q)) if values else None


def cluster_dates(dates, min_days):
    selected = []
    for current in dates:
        if not selected or (current - selected[-1]).days >= min_days:
            selected.append(current)
    return selected


def forward_stats(frame, dates, horizon, as_of):
    returns = []
    drawdowns = []
    runups = []
    for start in dates:
        end = start + pd.Timedelta(days=horizon)
        if end > as_of:
            continue
        window = frame.loc[start + pd.Timedelta(days=1) : end]
        if len(window) < max(2, horizon // 2):
            continue
        base = frame.loc[start, "close"]
        returns.append(float(frame.loc[end, "close"] / base - 1))
        drawdowns.append(float(window["low"].min() / base - 1))
        runups.append(float(window["high"].max() / base - 1))
    if not returns:
        return None
    return {
        "horizon_days": horizon,
        "n": len(returns),
        "return_median": quantile(returns, 50),
        "return_p10": quantile(returns, 10),
        "return_p25": quantile(returns, 25),
        "return_p75": quantile(returns, 75),
        "return_p90": quantile(returns, 90),
        "return_worst": min(returns),
        "return_best": max(returns),
        "mdd_median": quantile(drawdowns, 50),
        "mdd_p10": quantile(drawdowns, 10),
        "mdd_p25": quantile(drawdowns, 25),
        "mdd_p75": quantile(drawdowns, 75),
        "mdd_p90": quantile(drawdowns, 90),
        "mdd_worst": min(drawdowns),
        "prob_mdd_10": float(np.mean(np.array(drawdowns) <= -0.10)),
        "prob_mdd_20": float(np.mean(np.array(drawdowns) <= -0.20)),
        "prob_mdd_30": float(np.mean(np.array(drawdowns) <= -0.30)),
        "prob_mdd_40": float(np.mean(np.array(drawdowns) <= -0.40)),
        "prob_return_positive": float(np.mean(np.array(returns) > 0)),
        "mfe_median": quantile(runups, 50),
        "mfe_p25": quantile(runups, 25),
        "mfe_p75": quantile(runups, 75),
        "mfe_p90": quantile(runups, 90),
        "mfe_best": max(runups),
        "prob_mfe_10": float(np.mean(np.array(runups) >= 0.10)),
        "prob_mfe_20": float(np.mean(np.array(runups) >= 0.20)),
        "prob_mfe_30": float(np.mean(np.array(runups) >= 0.30)),
        "prob_mfe_50": float(np.mean(np.array(runups) >= 0.50)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--fng-file", default="/freqtrade/data/external/fear_greed.csv")
    parser.add_argument("--fng-max", type=float, default=20)
    parser.add_argument("--rsi-max", type=float, default=35)
    parser.add_argument("--dd-max", type=float, default=-0.30)
    parser.add_argument("--cluster-days", type=int, default=30)
    parser.add_argument("--horizons", default="7,30,90,180")
    parser.add_argument("--out", default="research/out/downside.json")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()

    fng = pd.read_csv(args.fng_file)
    fng["date"] = pd.to_datetime(fng["date"])
    fng = fng.set_index("date")["fng"]
    frame["fng"] = fng.reindex(frame.index).ffill()

    frame["sma50"] = frame["close"].rolling(50).mean()
    frame["sma200"] = frame["close"].rolling(200).mean()
    frame["rsi"] = ta.RSI(frame, timeperiod=14)
    frame["atr"] = ta.ATR(frame, timeperiod=14)
    frame["log_ret"] = np.log(frame["close"]).diff()
    frame["vol30"] = frame["log_ret"].rolling(30).std() * math.sqrt(365)
    frame["dd"] = frame["close"] / frame["close"].cummax() - 1
    frame["low20"] = frame["low"].rolling(20).min()
    frame["low60"] = frame["low"].rolling(60).min()
    frame["low200"] = frame["low"].rolling(200).min()
    frame["high200"] = frame["high"].rolling(200).max()

    horizons = [int(value) for value in args.horizons.split(",")]
    as_of = frame.index[-1]
    current = frame.iloc[-1]
    price = float(current["close"])
    vol = float(current["vol30"]) if pd.notna(current["vol30"]) else None

    condition = (
        (frame["fng"] <= args.fng_max)
        & (frame["close"] < frame["sma200"])
        & (frame["dd"] <= args.dd_max)
        & (frame["rsi"] <= args.rsi_max)
    )
    analog_dates = list(frame.index[condition])
    clustered = cluster_dates(analog_dates, args.cluster_days)

    horizons_out = []
    for horizon in horizons:
        stats = forward_stats(frame, clustered, horizon, as_of)
        if stats is None:
            continue
        stats["price_p10"] = price * (1 + stats["mdd_p10"])
        stats["price_p25"] = price * (1 + stats["mdd_p25"])
        stats["price_median"] = price * (1 + stats["mdd_median"])
        stats["price_p75"] = price * (1 + stats["mdd_p75"])
        stats["price_p90"] = price * (1 + stats["mdd_p90"])
        stats["price_worst"] = price * (1 + stats["mdd_worst"])
        stats["price_up_p25"] = price * (1 + stats["mfe_p25"])
        stats["price_up_median"] = price * (1 + stats["mfe_median"])
        stats["price_up_p75"] = price * (1 + stats["mfe_p75"])
        stats["price_up_p90"] = price * (1 + stats["mfe_p90"])
        stats["price_up_best"] = price * (1 + stats["mfe_best"])
        horizons_out.append(stats)

    vol_bands = []
    if vol is not None:
        for horizon in horizons:
            sigma_h = vol * math.sqrt(horizon / 365)
            vol_bands.append(
                {
                    "horizon_days": horizon,
                    "one_sigma": price * math.exp(-sigma_h),
                    "two_sigma": price * math.exp(-2 * sigma_h),
                    "three_sigma": price * math.exp(-3 * sigma_h),
                    "p5": price * math.exp(ND.inv_cdf(0.05) * sigma_h),
                    "p1": price * math.exp(ND.inv_cdf(0.01) * sigma_h),
                }
            )

    supports = {
        key: float(current[key])
        for key in ("low20", "low60", "low200", "sma50", "sma200", "high200", "atr")
        if pd.notna(current[key])
    }

    report = {
        "as_of": str(as_of.date()),
        "price": price,
        "current": {
            "fng": float(current["fng"]) if pd.notna(current["fng"]) else None,
            "rsi": float(current["rsi"]),
            "vol30": vol,
            "drawdown_from_ath": float(current["dd"]),
            "ath": float(frame["close"].max()),
            "ath_date": str(frame["close"].idxmax().date()),
        },
        "analog_filter": {
            "fng_max": args.fng_max,
            "rsi_max": args.rsi_max,
            "dd_max": args.dd_max,
            "below_sma200": True,
            "cluster_days": args.cluster_days,
            "raw_days": len(analog_dates),
            "clusters": len(clustered),
            "first": str(clustered[0].date()) if clustered else None,
            "last": str(clustered[-1].date()) if clustered else None,
        },
        "horizons": horizons_out,
        "vol_bands": vol_bands,
        "supports": supports,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, default=float) + "\n")

    print(json.dumps(report, indent=2, default=float))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
