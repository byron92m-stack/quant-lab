import math
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class Result:
    name: str
    returns: pd.Series
    weights: pd.DataFrame
    turnover: pd.Series


def load_prices(path, assets):
    frame = pd.read_parquet(path)
    frame = frame[frame["asset"].isin(assets)].copy()
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    pivot = frame.pivot_table(index="date", columns="asset", values="adj_close", aggfunc="last")
    pivot = pivot.sort_index().dropna()
    return pivot[assets]


def target_weights(history, method):
    if method == "btc":
        return pd.Series({"BTCUSDT": 1.0, "GLD": 0.0, "SHY": 0.0})
    if method == "equal":
        return pd.Series({"BTCUSDT": 1 / 3, "GLD": 1 / 3, "SHY": 1 / 3})
    if method == "btc_gld_cash":
        return pd.Series({"BTCUSDT": 0.50, "GLD": 0.25, "SHY": 0.25})
    if method == "inv_vol":
        if len(history) < 60:
            return pd.Series({"BTCUSDT": 1 / 3, "GLD": 1 / 3, "SHY": 1 / 3})
        vol = history.tail(60).std() * math.sqrt(252)
        vol = vol.replace(0, np.nan).dropna()
        if vol.empty:
            return pd.Series({"BTCUSDT": 1 / 3, "GLD": 1 / 3, "SHY": 1 / 3})
        weights = (1 / vol) / (1 / vol).sum()
        return weights.reindex(["BTCUSDT", "GLD", "SHY"]).fillna(0.0)
    raise ValueError(method)


def run(prices, method, cost_bps=10.0):
    returns = prices.pct_change().dropna()
    dates = returns.index
    months = dates.to_period("M")
    rebalance = set(dates[months != np.roll(months, 1)])
    rebalance.add(dates[0])
    current = pd.Series(0.0, index=prices.columns)
    out_returns = []
    out_weights = []
    out_turnover = []

    for date in dates:
        day_ret = returns.loc[date]
        if date in rebalance:
            target = target_weights(returns.loc[:date].iloc[:-1], method)
            target = target.reindex(prices.columns).fillna(0.0)
            turnover = float((target - current).abs().sum())
            current = target
        else:
            turnover = 0.0
        gross = float((current * day_ret).sum())
        net = gross - turnover * cost_bps / 1e4
        out_returns.append(net)
        out_weights.append(current.copy())
        out_turnover.append(turnover)
        if gross > -1:
            current = current * (1 + day_ret) / (1 + gross)

    return Result(
        name=method,
        returns=pd.Series(out_returns, index=dates),
        weights=pd.DataFrame(out_weights, index=dates),
        turnover=pd.Series(out_turnover, index=dates),
    )


def metrics(returns, name="", weights=None):
    equity = (1 + returns).cumprod()
    days = max((returns.index[-1] - returns.index[0]).days, 1)
    cagr = float(equity.iloc[-1] ** (365.25 / days) - 1)
    vol = float(returns.std() * math.sqrt(252))
    sharpe = float(returns.mean() / returns.std() * math.sqrt(252)) if returns.std() > 0 else 0.0
    peak = equity.cummax()
    max_dd = float((equity / peak - 1).min())
    roll_12m = equity / equity.shift(252) - 1
    worst_12m = float(roll_12m.min())
    result = {
        "name": name,
        "cagr": cagr,
        "vol": vol,
        "sharpe": sharpe,
        "max_dd": max_dd,
        "worst_12m": worst_12m,
        "calmar": cagr / abs(max_dd) if max_dd < 0 else np.nan,
        "final": float(equity.iloc[-1]),
    }
    if weights is not None:
        result["avg_weights"] = {k: float(v) for k, v in weights.mean().items()}
        result["turnover"] = float(weights.index.size and 0.0)
    return result
