from pathlib import Path
import math

import numpy as np
import pandas as pd


def find_ohlcv(data_dir="user_data/data/binance", pair="BTC_USDT", timeframe="1d"):
    root = Path(data_dir)
    for ext in ("feather", "json", "json.gz"):
        path = root / f"{pair}-{timeframe}.{ext}"
        if path.exists():
            return path
    matches = sorted(root.glob(f"{pair}-{timeframe}.*"))
    if not matches:
        raise FileNotFoundError(
            f"no OHLCV for {pair} {timeframe} under {root}; run make download"
        )
    return matches[0]


def load_ohlcv(path):
    path = Path(path)
    if path.suffix == ".feather":
        df = pd.read_feather(path)
    else:
        df = pd.read_json(path)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    df = df.dropna(subset=["close"]).reset_index(drop=True)
    return df


def log_returns(close):
    return np.log(close / close.shift(1)).fillna(0.0)


def rsi(close, period=14):
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / period, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(50.0)


def stateful_exposure(entry, exit_signal):
    values = []
    holding = False
    for enter, leave in zip(entry.fillna(False), exit_signal.fillna(False)):
        if not holding and bool(enter):
            holding = True
        elif holding and bool(leave):
            holding = False
        values.append(1.0 if holding else 0.0)
    return pd.Series(values, index=entry.index)


def apply_costs_log(exposure, ret_log, cost_bps):
    weights = exposure.astype(float).fillna(0.0).to_numpy()
    returns = ret_log.astype(float).fillna(0.0).to_numpy()
    cost = math.log(1.0 - cost_bps / 1e4)
    gross = np.log1p(weights * np.expm1(returns))
    turnover = np.abs(np.diff(weights, prepend=0.0))
    return pd.Series(gross + turnover * cost, index=exposure.index)


def metrics(net, exposure, dates):
    returns = net.to_numpy(dtype=float)
    weights = exposure.to_numpy(dtype=float)
    n = len(returns)
    mean = float(np.mean(returns))
    sd = float(np.std(returns, ddof=1))
    sharpe = mean / sd * math.sqrt(365) if sd > 0 else 0.0
    equity = np.exp(np.cumsum(returns))
    peak = np.maximum.accumulate(equity)
    max_dd = float(np.min(equity / peak - 1.0)) if n else 0.0
    days = max((dates.iloc[-1] - dates.iloc[0]).days, 1)
    cagr = float(equity[-1] ** (365.25 / days) - 1.0) if n else 0.0
    ann_vol = sd * math.sqrt(365)
    gains = returns[returns > 0].sum()
    losses = abs(returns[returns < 0].sum())
    profit_factor = float(gains / losses) if losses > 0 else float("inf")
    trades = int(np.sum((weights[1:] > 0) & (weights[:-1] <= 0)))
    return {
        "days": n,
        "cagr": cagr,
        "ann_vol": ann_vol,
        "sharpe": sharpe,
        "max_dd": max_dd,
        "profit_factor": profit_factor,
        "trades": trades,
        "exposure_avg": float(np.mean(weights)),
    }
