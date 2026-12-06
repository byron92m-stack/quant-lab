import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv
from montecarlo import drawdowns, sample_paths, stats_from_returns
from validate_entry import build_signals, simulate


def regime_frame(frame, vol_quantile=0.60):
    close = frame["close"]
    log_ret = np.log(close).diff()
    vol30 = log_ret.rolling(30).std() * np.sqrt(365)
    sma200 = close.rolling(200).mean()
    threshold = vol30.expanding(min_periods=252).quantile(vol_quantile).shift(1)
    trend = np.where(close > sma200, "bull", "bear")
    vol = np.where(vol30 > threshold, "highvol", "lowvol")
    regime = pd.Series(
        [f"{t}_{v}" if pd.notna(sma200.iloc[i]) and pd.notna(threshold.iloc[i]) else None
         for i, (t, v) in enumerate(zip(trend, vol))],
        index=frame.index,
    )
    return log_ret, vol30, sma200, threshold, regime


def touch_probabilities(price_equity, start_price, levels):
    result = {}
    for level in levels:
        if level < start_price:
            result[str(int(level))] = float(np.mean(np.min(price_equity, axis=1) <= level))
        elif level > start_price:
            result[str(int(level))] = float(np.mean(np.max(price_equity, axis=1) >= level))
        else:
            result[str(int(level))] = 1.0
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--paths", type=int, default=5000)
    parser.add_argument("--horizon", type=int, default=90)
    parser.add_argument("--block", type=int, default=20)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--vol-quantile", type=float, default=0.60)
    parser.add_argument("--levels", default="30000,35000,40000,45000,50000,55000,60000,65000,70000,72000,80000,100000")
    parser.add_argument("--out", default="research/out/montecarlo_regime.json")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()
    close = frame["close"]
    start_price = float(close.iloc[-1])

    btc_ret, vol30, sma200, threshold, regime = regime_frame(frame, args.vol_quantile)
    current_regime = regime.iloc[-1]
    if current_regime is None:
        raise SystemExit("current regime is undefined")

    frame = frame.assign(regime=regime, btc_ret=btc_ret)
    frame["regime_prev"] = frame["regime"].shift(1)

    entry, exit_signal, vol_signal = build_signals(frame)
    strategy_returns, _ = simulate(
        close, entry, exit_signal, vol_signal, target=0.075, cost_bps=10.0
    )
    frame["strategy_ret"] = strategy_returns

    valid = frame.dropna(subset=["regime_prev", "btc_ret", "strategy_ret"])
    conditional = valid[valid["regime_prev"] == current_regime]
    if len(conditional) < 100:
        raise SystemExit(f"not enough history in regime {current_regime}: {len(conditional)} days")

    levels = [float(x) for x in args.levels.split(",")]
    rng = np.random.default_rng(args.seed)

    btc_all = sample_paths(valid["btc_ret"].to_numpy(dtype=float), args.paths, args.horizon, args.block, rng)
    btc_cond = sample_paths(conditional["btc_ret"].to_numpy(dtype=float), args.paths, args.horizon, args.block, rng)
    strat_all = sample_paths(valid["strategy_ret"].to_numpy(dtype=float), args.paths, args.horizon, args.block, rng)
    strat_cond = sample_paths(conditional["strategy_ret"].to_numpy(dtype=float), args.paths, args.horizon, args.block, rng)

    def price_summary(paths):
        equity = start_price * np.exp(np.cumsum(paths, axis=1))
        return {
            "terminal_p5": float(np.quantile(equity[:, -1], 0.05)),
            "terminal_p25": float(np.quantile(equity[:, -1], 0.25)),
            "terminal_median": float(np.quantile(equity[:, -1], 0.50)),
            "terminal_p75": float(np.quantile(equity[:, -1], 0.75)),
            "terminal_p95": float(np.quantile(equity[:, -1], 0.95)),
            "max_dd_p5": float(np.quantile(drawdowns(equity), 0.05)),
            "max_dd_median": float(np.quantile(drawdowns(equity), 0.50)),
            "touch": touch_probabilities(equity, start_price, levels),
        }

    report = {
        "pair": args.pair,
        "as_of": str(close.index[-1].date()),
        "start_price": start_price,
        "horizon_days": args.horizon,
        "paths": args.paths,
        "block": args.block,
        "current_regime": current_regime,
        "regime_history_days": int(len(conditional)),
        "regime_total_days": int(len(valid)),
        "vol_quantile": args.vol_quantile,
        "method": "moving-block bootstrap of daily returns conditioned on current trend/vol regime",
        "btc_conditional": price_summary(btc_cond),
        "btc_unconditional": price_summary(btc_all),
        "strategy_vt7_5_conditional": stats_from_returns(strat_cond),
        "strategy_vt7_5_unconditional": stats_from_returns(strat_all),
        "btc_buy_hold_conditional": stats_from_returns(btc_cond),
        "btc_buy_hold_unconditional": stats_from_returns(btc_all),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
