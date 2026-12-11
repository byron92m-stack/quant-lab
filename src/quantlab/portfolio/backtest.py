import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from quantlab.portfolio.calendar import period_rebalance_dates
from quantlab.portfolio.metrics import (
    TRADING_DAYS,
    annualized_vol,
    cagr,
    calmar,
    max_drawdown,
    sharpe,
)

CAPS = {
    "BTCUSDT": 0.20,
    "GLD": 0.20,
    "SPY": 0.30,
    "TLT": 0.30,
    "AAPL": 0.10,
}
CORE = ["BTCUSDT", "GLD", "SHY", "SPY", "TLT"]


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


def load_macro(path):
    frame = pd.read_parquet(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    return frame.pivot_table(index="date", columns="series", values="value", aggfunc="last").sort_index()


def macro_risk_off(macro):
    hy = macro.get("BAMLH0A0HYM2")
    real = macro.get("DFII10")
    dxy = macro.get("DTWEXBGS")
    flag = pd.Series(False, index=macro.index)
    if hy is not None:
        flag |= hy.diff(20) > 0.50
    if real is not None:
        flag |= real.diff(20) > 0.25
    if dxy is not None:
        flag |= dxy.pct_change(20) > 0.02
    return flag


def _inverse_vol(history, assets):
    if len(history) < 60:
        return pd.Series(1.0 / len(assets), index=assets)
    vol = history[assets].tail(60).std() * math.sqrt(252)
    vol = vol.replace(0, np.nan).dropna()
    if vol.empty:
        return pd.Series(1.0 / len(assets), index=assets)
    return (1 / vol) / (1 / vol).sum()


def _apply_caps(weights, caps):
    result = weights.copy()
    for _ in range(20):
        capped = result.clip(upper=pd.Series(caps)).fillna(0.0)
        total = capped.sum()
        if total <= 0:
            return capped
        if total <= 1.0:
            return capped
        result = capped / total
    return result


def target_weights(history, columns, method, risk_off=False, satellite="AAPL", sat_weight=0.0):
    zero = pd.Series(0.0, index=columns)
    if method == "btc":
        zero["BTCUSDT"] = 1.0
        return zero
    if method == "60_40":
        zero["SPY"] = 0.60
        zero["TLT"] = 0.40
        return zero
    if method == "equal":
        present = [asset for asset in CORE if asset in columns]
        for asset in present:
            zero[asset] = 1.0 / len(present)
        return zero

    if method == "risk_budget_nobtc":
        risky = ["GLD", "SPY", "TLT", "AAPL"]
    else:
        risky = ["BTCUSDT", "GLD", "SPY", "TLT"]
        if sat_weight > 0:
            risky.append(satellite)
    raw = _inverse_vol(history, risky)
    if sat_weight > 0 and method != "risk_budget_nobtc":
        others = [asset for asset in risky if asset != satellite]
        other = raw[others] / raw[others].sum() * (1 - sat_weight)
        raw = pd.concat([other, pd.Series({satellite: sat_weight})])
    raw = _apply_caps(raw, CAPS)
    total = raw.sum()
    if total > 1:
        raw = raw / total
    if len(history) >= 60:
        cov = history[risky].tail(60).cov() * 252
        port_vol = float(np.sqrt(raw.reindex(risky).fillna(0) @ cov @ raw.reindex(risky).fillna(0)))
        if port_vol > 0:
            raw = raw * min(1.0, 0.10 / port_vol)
    if risk_off:
        raw = raw * 0.50
    zero.update(raw)
    zero["SHY"] = max(0.0, 1.0 - float(zero.sum()))
    return zero


def run(prices, method, macro_risk=None, cost_bps=10.0, satellite="AAPL", sat_weight=0.0):
    returns = prices.pct_change().dropna()
    dates = returns.index
    price_dates = prices.index
    positions = price_dates.get_indexer(dates)
    if (positions <= 0).any():
        raise ValueError("returns must align to prices after the first close")
    start_dates = price_dates[positions - 1]
    rebalance_dates = set(period_rebalance_dates(price_dates))
    risk_flags = pd.Series(False, index=prices.index)
    if macro_risk is not None:
        risk_flags = macro_risk.reindex(prices.index).ffill().fillna(False).shift(1).fillna(False)
    current = pd.Series(0.0, index=prices.columns)
    out_returns = []
    out_weights = []
    out_turnover = []

    for date, start_date in zip(dates, start_dates):
        day_ret = returns.loc[date]
        if start_date in rebalance_dates:
            target = target_weights(
                returns.loc[:date].iloc[:-1],
                prices.columns,
                method,
                risk_off=bool(risk_flags.loc[date]),
                satellite=satellite,
                sat_weight=sat_weight,
            )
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
    cagr_value = cagr(returns, TRADING_DAYS, "simple", days=days)
    max_dd_value = max_drawdown(returns, "simple")
    roll_12m = equity / equity.shift(252) - 1
    result = {
        "name": name,
        "cagr": cagr_value,
        "vol": annualized_vol(returns, TRADING_DAYS, "simple"),
        "sharpe": sharpe(returns, TRADING_DAYS, "simple"),
        "max_dd": max_dd_value,
        "worst_12m": float(roll_12m.min()),
        "calmar": calmar(cagr_value, max_dd_value),
        "final": float(equity.iloc[-1]),
    }
    if weights is not None:
        result["avg_weights"] = {k: float(v) for k, v in weights.mean().items()}
    return result
