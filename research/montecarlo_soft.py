import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv
from validate_entry import build_signals, simulate as simulate_strategy


def wilson(wins, n, z=1.96):
    if n <= 0:
        return 0.0, 0.0
    p = wins / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)


def daily_features(frame):
    close = frame["close"]
    log_ret = np.log(close).diff()
    vol30 = log_ret.rolling(30).std() * np.sqrt(365)
    sma200 = close.rolling(200).mean()
    dd = close / close.cummax() - 1
    ret30 = close.pct_change(30)
    threshold = vol30.expanding(min_periods=252).quantile(0.60).shift(1)
    trend = np.where(close > sma200, "bull", "bear")
    vol = np.where(vol30 > threshold, "highvol", "lowvol")
    regime = [
        f"{t}_{v}" if pd.notna(sma200.iloc[i]) and pd.notna(threshold.iloc[i]) else None
        for i, (t, v) in enumerate(zip(trend, vol))
    ]
    return pd.DataFrame(
        {
            "ret": log_ret,
            "vol30": vol30,
            "dist": close / sma200 - 1,
            "dd": dd,
            "ret30": ret30,
            "regime": regime,
            "trend": trend,
        },
        index=frame.index,
    )


def hourly_shapes(frame_1h, daily_index):
    frame_1h = frame_1h.copy()
    frame_1h["date"] = pd.to_datetime(frame_1h["date"], utc=True).dt.tz_convert(None).dt.normalize()
    frame_1h = frame_1h.sort_values(["date", "date"])
    shapes = {}
    for day, group in frame_1h.groupby("date"):
        if day not in daily_index:
            continue
        closes = group["close"].to_numpy(dtype=float)
        if len(closes) < 2:
            continue
        rets = np.diff(np.log(closes))
        if len(rets) == 0:
            continue
        shapes[day] = rets.astype(float)
    return shapes


def weights_for(data, current, method, bandwidth):
    features = ["vol30", "dist", "dd", "ret30"]
    train = data[features].to_numpy(dtype=float)
    mean = np.nanmean(train, axis=0)
    std = np.nanstd(train, axis=0)
    std = np.where(std > 0, std, 1.0)
    z = (train - mean) / std
    current_z = (current[features].to_numpy(dtype=float) - mean) / std
    distance = np.sqrt(np.sum((z - current_z) ** 2, axis=1))
    bandwidth = float(np.nanquantile(distance, bandwidth))
    if bandwidth <= 0:
        bandwidth = 1.0
    soft = np.exp(-0.5 * (distance / bandwidth) ** 2)
    if method == "soft":
        weights = soft
    elif method == "pooled":
        mask = data["trend"].to_numpy() == current["trend"]
        weights = np.where(mask, soft, 0.0)
    elif method == "hard":
        mask = data["regime"].to_numpy() == current["regime"]
        weights = mask.astype(float)
    else:
        raise ValueError(method)
    total = weights.sum()
    if total <= 0:
        raise ValueError(f"no weights for {method}")
    weights = weights / total
    effective = 1.0 / float(np.sum(weights ** 2))
    return weights, effective


def simulate(data, weights, shapes, start_price, paths, horizon, block, seed, with_intraday, levels):
    rng = np.random.default_rng(seed)
    n = len(data)
    returns = data["ret"].to_numpy(dtype=float)
    dates = data.index.to_numpy()
    terminal = np.empty(paths)
    max_dd = np.empty(paths)
    min_price = np.empty(paths)
    max_price = np.empty(paths)
    strategy_terminal = np.empty(paths)
    strategy_dd = np.empty(paths)
    strategy_returns = data["strategy"].to_numpy(dtype=float)

    for p in range(paths):
        picked = []
        while len(picked) < horizon:
            start = int(rng.choice(n, p=weights))
            block_days = list(range(start, min(start + block, n)))
            picked.extend(block_days)
        picked = picked[:horizon]
        if with_intraday:
            path = [start_price]
            price = start_price
            for idx in picked:
                day_ret = returns[idx]
                shape = shapes.get(pd.Timestamp(dates[idx]))
                if shape is None or len(shape) == 0:
                    shape = np.zeros(24)
                shape = np.nan_to_num(np.asarray(shape, dtype=float), nan=0.0, posinf=0.0, neginf=0.0)
                shape = np.clip(shape, -0.15, 0.15)
                shape = shape - shape.mean() + day_ret / max(len(shape), 1)
                shape[-1] += day_ret - shape.sum()
                for r in shape:
                    price *= math.exp(float(r))
                    path.append(price)
            path = np.asarray(path)
            terminal[p] = path[-1] / start_price - 1
            peak = np.maximum.accumulate(path)
            max_dd[p] = float(np.min(path / peak - 1))
            min_price[p] = float(path.min())
            max_price[p] = float(path.max())
        else:
            path = np.exp(np.cumsum(returns[picked]))
            terminal[p] = path[-1] - 1
            peak = np.maximum.accumulate(path)
            max_dd[p] = float(np.min(path / peak - 1))
            min_price[p] = float(path.min() * start_price)
            max_price[p] = float(path.max() * start_price)
        strat_eq = np.exp(np.cumsum(strategy_returns[picked]))
        strategy_terminal[p] = strat_eq[-1] - 1
        strategy_dd[p] = float(np.min(strat_eq / np.maximum.accumulate(strat_eq) - 1))

    touch = {}
    touch_ci = {}
    for level in levels:
        if level < start_price:
            hits = int(np.sum(min_price <= level))
        elif level > start_price:
            hits = int(np.sum(max_price >= level))
        else:
            hits = paths
        p = hits / paths
        lo, hi = wilson(hits, paths)
        touch[str(int(level))] = p
        touch_ci[str(int(level))] = [lo, hi]

    return {
        "terminal_p2_5": float(np.quantile(terminal, 0.025)),
        "terminal_p5": float(np.quantile(terminal, 0.05)),
        "terminal_median": float(np.quantile(terminal, 0.50)),
        "terminal_p95": float(np.quantile(terminal, 0.95)),
        "terminal_p97_5": float(np.quantile(terminal, 0.975)),
        "max_dd_p2_5": float(np.quantile(max_dd, 0.025)),
        "max_dd_median": float(np.quantile(max_dd, 0.50)),
        "max_dd_p97_5": float(np.quantile(max_dd, 0.975)),
        "strategy_terminal_p2_5": float(np.quantile(strategy_terminal, 0.025)),
        "strategy_terminal_median": float(np.quantile(strategy_terminal, 0.50)),
        "strategy_terminal_p97_5": float(np.quantile(strategy_terminal, 0.975)),
        "strategy_dd_p2_5": float(np.quantile(strategy_dd, 0.025)),
        "strategy_dd_median": float(np.quantile(strategy_dd, 0.50)),
        "strategy_dd_p97_5": float(np.quantile(strategy_dd, 0.975)),
        "min_price_p2_5": float(np.quantile(min_price, 0.025)),
        "max_price_p97_5": float(np.quantile(max_price, 0.975)),
        "touch": touch,
        "touch_ci": touch_ci,
        "paths": paths,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--paths", type=int, default=3000)
    parser.add_argument("--horizon", type=int, default=90)
    parser.add_argument("--block", type=int, default=20)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--bandwidth", type=float, default=0.35)
    parser.add_argument("--levels", default="30000,35000,40000,45000,50000,55000,60000,65000,70000,72000,80000,100000")
    parser.add_argument("--out", default="research/out/montecarlo_soft.json")
    args = parser.parse_args()

    daily_path = find_ohlcv(args.data_dir, args.pair, "1d")
    hourly_path = find_ohlcv(args.data_dir, args.pair, "1h")
    daily = load_ohlcv(daily_path)
    daily["date"] = pd.to_datetime(daily["date"]).dt.tz_localize(None).dt.normalize()
    daily = daily.set_index("date").sort_index()
    hourly = load_ohlcv(hourly_path)

    features = daily_features(daily)

    entry, exit_signal, vol = build_signals(daily)
    strategy_returns, _ = simulate_strategy(
        daily["close"], entry, exit_signal, vol, target=0.075, cost_bps=10.0
    )
    features["strategy"] = strategy_returns
    data = features.dropna().copy()
    current = features.iloc[-1]
    start_price = float(daily["close"].iloc[-1])
    shapes = hourly_shapes(hourly, data.index)

    base = {
        "pair": args.pair,
        "as_of": str(daily.index[-1].date()),
        "start_price": start_price,
        "current_regime": current["regime"],
        "current_trend": current["trend"],
        "horizon": args.horizon,
        "paths": args.paths,
        "block": args.block,
        "method": "weighted regime bootstrap; daily returns, 1h intraday shape",
    }
    levels = [float(x) for x in args.levels.split(",")]
    report = {**base, "methods": {}}
    for method in ("soft", "pooled", "hard"):
        weights, effective = weights_for(data, current, method, args.bandwidth)
        result = simulate(
            data, weights, shapes, start_price, args.paths, args.horizon, args.block,
            args.seed, with_intraday=True, levels=levels
        )
        # p(touch) from path min/max quantiles is not a path probability; add for key levels
        # via a second lightweight daily-only run? Use min/max ranges as scenario bounds.
        result["effective_n"] = effective
        result["regime_days"] = int((data["regime"] == current["regime"]).sum())
        report["methods"][method] = result

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
