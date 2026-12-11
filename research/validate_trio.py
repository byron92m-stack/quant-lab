import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from quantlab.config import RESEARCH_START, TRAIN_END, research_window
from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.portfolio.target import TARGET_NAME, TARGET_WEIGHTS
from btc_pairs import simulate

CANDIDATE = TARGET_WEIGHTS
TRIO = ["BTCUSDT", "GLD", "SPY"]
ALL = ["BTCUSDT", "GLD", "SPY", "TLT"]


def simulate_freq(prices, weights, cost_bps=10.0, freq="M"):
    returns = prices.pct_change().dropna()
    dates = returns.index
    price_dates = prices.index
    positions = price_dates.get_indexer(dates)
    if (positions <= 0).any():
        raise ValueError("returns must align to prices after the first close")
    start_dates = price_dates[positions - 1]
    first_of_period = {}
    for day in price_dates:
        first_of_period.setdefault(day.to_period(freq), day)
    target = pd.Series(weights, index=prices.columns).fillna(0.0)
    current = pd.Series(0.0, index=prices.columns)
    out = []
    for date, start_date in zip(dates, start_dates):
        if first_of_period[start_date.to_period(freq)] == start_date:
            turnover = float((target - current).abs().sum())
            current = target.copy()
        else:
            turnover = 0.0
        gross = float((current * returns.loc[date]).sum())
        net = gross - turnover * cost_bps / 1e4
        out.append(net)
        if gross > -1:
            current = current * (1 + returns.loc[date]) / (1 + gross)
    return pd.Series(out, index=dates)


def grid(step=0.10):
    n = int(round(1 / step))
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            yield {"BTCUSDT": i / n, "GLD": j / n, "SPY": k / n}


def pct(a, q):
    return float(np.percentile(a, q))


def block_bootstrap(rets, block=21, n=1500, seed=42):
    r = rets.values
    T = len(r)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(T / block))
    cagr, sharpe, dd = [], [], []
    for _ in range(n):
        starts = rng.integers(0, T, nb)
        idx = np.concatenate([(np.arange(s, s + block) % T) for s in starts])[:T]
        idx_dt = pd.date_range("2000-01-03", periods=T, freq="B")
        m = metrics(pd.Series(r[idx], index=idx_dt))
        cagr.append(m["cagr"])
        sharpe.append(m["sharpe"])
        dd.append(m["max_dd"])
    return {
        "block": block,
        "n": n,
        "cagr": {"p5": pct(cagr, 5), "p50": pct(cagr, 50), "p95": pct(cagr, 95)},
        "sharpe": {"p5": pct(sharpe, 5), "p50": pct(sharpe, 50), "p95": pct(sharpe, 95)},
        "dd": {"p5": pct(dd, 5), "p50": pct(dd, 50), "p95": pct(dd, 95)},
        "prob": {
            "cagr_gt_0": float(np.mean(np.array(cagr) > 0)),
            "cagr_gt_10": float(np.mean(np.array(cagr) > 0.10)),
            "sharpe_gt_0.5": float(np.mean(np.array(sharpe) > 0.5)),
            "sharpe_gt_0.75": float(np.mean(np.array(sharpe) > 0.75)),
            "dd_worse_30": float(np.mean(np.array(dd) < -0.30)),
            "dd_worse_40": float(np.mean(np.array(dd) < -0.40)),
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/trio_validation.json")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--step", type=float, default=0.10)
    parser.add_argument("--start", default=RESEARCH_START)
    args = parser.parse_args()

    trio_prices = research_window(load_prices(args.prices, TRIO), args.start)
    all_prices = research_window(load_prices(args.prices, ALL), args.start)

    ret = simulate(trio_prices, CANDIDATE, args.cost_bps)
    full = metrics(ret)
    hold = metrics(ret[ret.index > pd.Timestamp(TRAIN_END)])

    # Rolling 3-year windows (6-month step)
    dates = ret.index
    roll = []
    start = dates[0]
    while start + pd.Timedelta(days=365 * 3) <= dates[-1]:
        end = start + pd.Timedelta(days=365 * 3)
        piece = ret.loc[start:end]
        m = metrics(piece)
        roll.append({"start": str(start.date()), "end": str(end.date()), **m})
        start = start + pd.Timedelta(days=182)

    # Walk-forward with annual re-selection (constrained DD >= -30%)
    years = range(2021, 2027)
    oos_parts, selected = [], []
    for year in years:
        train_end = pd.Timestamp(f"{year-1}-12-31")
        test_end = pd.Timestamp(f"{year}-12-31")
        train_prices = trio_prices.loc[:train_end]
        if len(train_prices) < 300:
            continue
        best = None
        for combo in grid(args.step):
            m = metrics(simulate(train_prices, combo, args.cost_bps))
            if m["max_dd"] >= -0.30:
                key = (m["cagr"], m["sharpe"])
                if best is None or key > best[0]:
                    best = (key, combo, m)
        if best is None:
            for combo in grid(args.step):
                m = metrics(simulate(train_prices, combo, args.cost_bps))
                key = m["sharpe"]
                if best is None or key > best[0]:
                    best = (key, combo, m)
        combo = best[1]
        oos = simulate(trio_prices.loc[:test_end], combo, args.cost_bps)
        oos = oos[oos.index > train_end]
        oos_parts.append(oos)
        selected.append(
            {"year": year, "weights": combo, "train": best[2], "oos": metrics(oos)}
        )
    oos_ret = pd.concat(oos_parts).sort_index()
    oos_metrics = metrics(oos_ret)

    # Fixed candidate and references over the same OOS period
    fixed_oos = ret.loc[oos_ret.index[0]:oos_ret.index[-1]]
    refs = {
        "fixed_20_50_30": metrics(fixed_oos),
        "wf_selected": oos_metrics,
        "btc_100": metrics(simulate(all_prices[["BTCUSDT"]], {"BTCUSDT": 1.0}, args.cost_bps).loc[oos_ret.index[0]:oos_ret.index[-1]]),
        "60_40": metrics(simulate(all_prices[["SPY", "TLT"]], {"SPY": 0.6, "TLT": 0.4}, args.cost_bps).loc[oos_ret.index[0]:oos_ret.index[-1]]),
    }

    # Bootstrap
    boot21 = block_bootstrap(ret, block=21)
    boot63 = block_bootstrap(ret, block=63)

    # Sensitivity: weights
    weight_rows = []
    for btc in [0.10, 0.15, 0.20, 0.25, 0.30]:
        for gld in [0.40, 0.45, 0.50, 0.55, 0.60]:
            spy = round(1 - btc - gld, 2)
            if spy < 0.05:
                continue
            w = {"BTCUSDT": btc, "GLD": gld, "SPY": spy}
            m = metrics(simulate(trio_prices, w, args.cost_bps))
            h = metrics(simulate(trio_prices, w, args.cost_bps)[ret.index > pd.Timestamp(TRAIN_END)])
            weight_rows.append({"w": w, "full": m, "holdout": h})

    # Sensitivity: rebalance and costs
    freq_rows = []
    for freq, name in [("M", "monthly"), ("Q", "quarterly")]:
        m = metrics(simulate_freq(trio_prices, CANDIDATE, args.cost_bps, freq))
        freq_rows.append({"freq": name, **m})
    cost_rows = []
    for c in [5.0, 10.0, 20.0, 30.0]:
        m = metrics(simulate(trio_prices, CANDIDATE, c))
        cost_rows.append({"cost_bps": c, **m})

    # Sensitivity: start year
    start_rows = []
    for year in [2018, 2019, 2020, 2021]:
        piece = trio_prices.loc[str(year):]
        if len(piece) < 500:
            continue
        m = metrics(simulate(piece, CANDIDATE, args.cost_bps))
        start_rows.append({"start": year, **m})

    report = {
        "start": str(trio_prices.index.min().date()),
        "end": str(trio_prices.index.max().date()),
        "candidate": CANDIDATE,
        "full": full,
        "holdout": hold,
        "rolling_3y": roll,
        "walk_forward": {"selected": selected, "oos": oos_metrics, "comparison": refs},
        "bootstrap_21": boot21,
        "bootstrap_63": boot63,
        "sensitivity_weights": weight_rows,
        "sensitivity_freq": freq_rows,
        "sensitivity_cost": cost_rows,
        "sensitivity_start": start_rows,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    def line(m):
        return (
            f"CAGR {m['cagr']*100:5.1f}% vol {m['vol']*100:4.1f}% "
            f"Sharpe {m['sharpe']:5.2f} DD {m['max_dd']*100:6.1f}% Calmar {m['calmar']:5.2f}"
        )

    print(f"\n== Candidate {TARGET_NAME} ==")
    print("full   ", line(full))
    print("holdout", line(hold))

    print("\n== Rolling 3y ==")
    for r in roll:
        print(f"{r['start']} -> {r['end']}: {line(r)}")
    cagrs = [r["cagr"] for r in roll]
    dds = [r["max_dd"] for r in roll]
    print(f"windows {len(roll)}, CAGR>0 {np.mean(np.array(cagrs)>0)*100:.0f}%, "
          f"DD<-30% {np.mean(np.array(dds)<-0.30)*100:.0f}%, "
          f"median CAGR {np.median(cagrs)*100:.1f}%, worst DD {min(dds)*100:.1f}%")

    print("\n== Walk-forward (annual reselection, DD<=30%) ==")
    for s in selected:
        w = s["weights"]
        print(f"{s['year']}: BTC {w['BTCUSDT']*100:.0f}% GLD {w['GLD']*100:.0f}% SPY {w['SPY']*100:.0f}% | OOS {line(s['oos'])}")
    print(f"OOS aggregate: {line(oos_metrics)}")
    for name, m in refs.items():
        print(f"{name:<18} {line(m)}")

    print("\n== Bootstrap ==")
    for b in (boot21, boot63):
        print(f"block {b['block']}: CAGR p5/p50/p95 {b['cagr']['p5']*100:.1f}/{b['cagr']['p50']*100:.1f}/{b['cagr']['p95']*100:.1f}% | "
              f"Sharpe {b['sharpe']['p5']:.2f}/{b['sharpe']['p50']:.2f}/{b['sharpe']['p95']:.2f} | "
              f"DD {b['dd']['p5']*100:.1f}/{b['dd']['p50']*100:.1f}/{b['dd']['p95']*100:.1f}%")
        p = b["prob"]
        print(f"  P(CAGR>0) {p['cagr_gt_0']*100:.0f}% P(CAGR>10%) {p['cagr_gt_10']*100:.0f}% "
              f"P(Sharpe>0.75) {p['sharpe_gt_0.75']*100:.0f}% P(DD<-30%) {p['dd_worse_30']*100:.0f}% P(DD<-40%) {p['dd_worse_40']*100:.0f}%")

    print("\n== Weight sensitivity ==")
    for r in weight_rows:
        w = r["w"]
        print(f"BTC {w['BTCUSDT']*100:2.0f}% GLD {w['GLD']*100:2.0f}% SPY {w['SPY']*100:2.0f}% | "
              f"CAGR {r['full']['cagr']*100:5.1f}% Sharpe {r['full']['sharpe']:5.2f} "
              f"DD {r['full']['max_dd']*100:6.1f}% | hold Sharpe {r['holdout']['sharpe']:5.2f}")

    print("\n== Rebalance / costs / start ==")
    for r in freq_rows:
        print(f"{r['freq']:<10} {line(r)}")
    for r in cost_rows:
        print(f"cost {r['cost_bps']:4.0f}bps {line(r)}")
    for r in start_rows:
        print(f"start {r['start']}    {line(r)}")

    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
