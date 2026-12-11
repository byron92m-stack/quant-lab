"""Generate the presentation charts used in docs/PORTFOLIO_RESULTS.md.

Run from the repository root (needs pandas, numpy, matplotlib and network for the
DCA panel):

    python3 research/make_charts.py

The portfolio panels read data/processed/prices_daily.parquet (run `make ingest-data`
first). Output PNGs are written to docs/img/ and are committed so GitHub renders them.
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "research"))

from btc_pairs import simulate  # noqa: E402
from dca_monthly import fetch_yahoo  # noqa: E402
from quantlab.portfolio.backtest import load_prices, metrics  # noqa: E402
from quantlab.portfolio.target import TARGET_NAME, TARGET_TUPLE, TARGET_WEIGHTS  # noqa: E402

OUT = ROOT / "docs" / "img"
OUT.mkdir(parents=True, exist_ok=True)

COLORS = {
    TARGET_NAME: "#1b7f4b",
    "100% BTC": "#f7931a",
    "100% GLD": "#c9a227",
    "100% SPY": "#2b6cb0",
    "60/40 SPY-TLT": "#7a7a7a",
    "10/50/40": "#38a169",
    "50/30/20": "#2f855a",
}

plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.22,
        "grid.linewidth": 0.6,
        "legend.frameon": False,
    }
)


def equity_and_drawdown():
    assets = ["BTCUSDT", "GLD", "SPY", "TLT"]
    prices = load_prices(ROOT / "data/processed/prices_daily.parquet", assets)
    scenarios = {
        TARGET_NAME: TARGET_WEIGHTS,
        "100% BTC": {"BTCUSDT": 1.0},
        "100% GLD": {"GLD": 1.0},
        "100% SPY": {"SPY": 1.0},
        "60/40 SPY-TLT": {"SPY": 0.60, "TLT": 0.40},
    }
    rets = {name: simulate(prices, w, 10.0) for name, w in scenarios.items()}

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(10, 7.2), sharex=True, gridspec_kw={"height_ratios": [2.1, 1]}
    )
    for name, ret in rets.items():
        eq = (1 + ret).cumprod()
        m = metrics(ret)
        ax1.plot(
            eq.index,
            eq.values,
            color=COLORS[name],
            lw=2.0 if name == TARGET_NAME else 1.2,
            alpha=1.0 if name == TARGET_NAME else 0.75,
            label=f"{name}  ·  {m['cagr']*100:.1f}% CAGR · {m['max_dd']*100:.0f}% DD",
        )
    ax1.set_yscale("log")
    ax1.set_ylabel("Growth of $1 (log)")
    ax1.set_title(f"{TARGET_NAME} portfolio vs alternatives · 2018–2026 · monthly rebalance · 10 bps")
    ax1.legend(loc="upper left", fontsize=8.5)

    for name in (TARGET_NAME, "100% BTC"):
        eq = (1 + rets[name]).cumprod()
        dd = (eq / eq.cummax() - 1) * 100
        ax2.fill_between(dd.index, dd.values, 0, color=COLORS[name], alpha=0.35, label=name)
        ax2.plot(dd.index, dd.values, color=COLORS[name], lw=0.9)
    ax2.set_ylabel("Drawdown (%)")
    ax2.axhline(0, color="black", lw=0.6)
    ax2.xaxis.set_major_locator(mdates.YearLocator())
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.legend(loc="lower left", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(OUT / "equity.png", bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / "equity.png")


def frontier():
    path = ROOT / "research/out/btc_trio.json"
    if not path.exists():
        print("skip frontier: run `make btc-trio` first")
        return
    rows = json.loads(path.read_text())["rows"]
    x = np.array([-r["max_dd"] * 100 for r in rows])
    y = np.array([r["cagr"] * 100 for r in rows])
    c = np.array([r["sharpe"] for r in rows])

    fig, ax = plt.subplots(figsize=(9, 6))
    sc = ax.scatter(x, y, c=c, cmap="viridis", s=20, alpha=0.85, edgecolor="white", linewidth=0.3)
    cb = fig.colorbar(sc, ax=ax, pad=0.02)
    cb.set_label("Sharpe")

    marks = {
        TARGET_NAME: TARGET_TUPLE,
        "10/50/40": (0.10, 0.50, 0.40),
        "50/30/20": (0.50, 0.30, 0.20),
        "100% BTC": (1.00, 0.00, 0.00),
    }
    offsets = {TARGET_NAME: (6, 4), "10/50/40": (-30, -14), "50/30/20": (-105, 12), "100% BTC": (-112, 6)}
    for label, (b, g, s) in marks.items():
        row = next(
            r
            for r in rows
            if abs(r["w"]["BTCUSDT"] - b) < 1e-9
            and abs(r["w"]["GLD"] - g) < 1e-9
            and abs(r["w"]["SPY"] - s) < 1e-9
        )
        px, py = -row["max_dd"] * 100, row["cagr"] * 100
        ax.scatter([px], [py], s=90, facecolor="none", edgecolor="black", linewidth=1.4, zorder=5)
        dx, dy = offsets[label]
        ax.annotate(
            f"{label}\n{py:.1f}% CAGR · {px:.0f}% DD",
            (px, py),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8,
            fontweight="bold",
        )

    ax.set_xlabel("Max drawdown (%)  ← less risk")
    ax.set_ylabel("CAGR (%)")
    ax.set_title("Risk-return frontier · BTC / gold / SPY trio · 2018–2026")
    ax.set_xlim(15, 88)
    ax.set_ylim(11.5, 20.2)
    fig.tight_layout()
    fig.savefig(OUT / "frontier.png", bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / "frontier.png")


def validation():
    path = ROOT / "research/out/trio_validation.json"
    if not path.exists():
        print("skip validation: run `make validate-trio` first")
        return
    v = json.loads(path.read_text())
    b21, b63 = v["bootstrap_21"], v["bootstrap_63"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.6))

    labels = ["CAGR\n> 10%", "Sharpe\n> 0.75", "DD worse\nthan -30%", "DD worse\nthan -40%"]
    keys = [("cagr_gt_10", "cagr_gt_10"), ("sharpe_gt_0.75", "sharpe_gt_0.75"), ("dd_worse_30", "dd_worse_30"), ("dd_worse_40", "dd_worse_40")]
    p21 = [b21["prob"][k[0]] * 100 for k in keys]
    p63 = [b63["prob"][k[1]] * 100 for k in keys]
    x = np.arange(len(labels))
    ax1.bar(x - 0.2, p21, 0.4, color="#2b6cb0", label="21d blocks")
    ax1.bar(x + 0.2, p63, 0.4, color="#1b7f4b", label="63d blocks")
    ax1.set_xticks(x, labels)
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("Probability (%)")
    ax1.set_title(f"Bootstrap {TARGET_NAME}")
    ax1.legend(loc="upper right", fontsize=8.5)

    wf = v["walk_forward"]["selected"]
    years = [s["year"] for s in wf]
    cagr = [s["oos"]["cagr"] * 100 for s in wf]
    colors = ["#2f855a" if c >= 0 else "#c53030" for c in cagr]
    ax2.bar(years, cagr, color=colors, width=0.65)
    ax2.axhline(0, color="black", lw=0.7)
    fixed = v["walk_forward"]["comparison"]["fixed_20_50_30"]["cagr"] * 100
    ax2.axhline(
        fixed,
        color="#2b6cb0",
        ls="--",
        lw=1.2,
        label=f"{TARGET_NAME} fixed OOS: {fixed:.1f}%",
    )
    ax2.set_xlabel("Out-of-sample year")
    ax2.set_ylabel("CAGR (%)")
    ax2.set_title("Walk-forward with annual reselection")
    ax2.legend(loc="upper left", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(OUT / "validation.png", bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / "validation.png")


def dca_path(prices, weights, amount=100.0, cost_bps=10.0):
    dates = prices.index
    months = dates.to_period("M")
    first = set(dates[months != np.roll(months, 1)])
    first.add(dates[0])
    target = pd.Series(weights).reindex(prices.columns).fillna(0.0)
    units = pd.Series(0.0, index=prices.columns)
    cash = 0.0
    invested = 0.0
    values = []
    invested_series = []
    for date in dates:
        price = prices.loc[date]
        if date in first:
            cash += amount
            invested += amount
        invested_series.append(invested)
        total = float((units * price).sum() + cash)
        if date in first and total > 0:
            current = (units * price) / total
            turnover = float((target - current).abs().sum())
            total -= total * turnover * cost_bps / 1e4
            units = total * target / price
            cash = total - float((units * price).sum())
        values.append(float((units * price).sum() + cash))
    return pd.Series(values, index=dates), pd.Series(invested_series, index=dates)


def dca():
    try:
        series = {
            "BTCUSDT": fetch_yahoo("BTC-USD", "2016-12-01", "2026-12-08"),
            "GLD": fetch_yahoo("GLD", "2016-12-01", "2026-12-08"),
            "SPY": fetch_yahoo("SPY", "2016-12-01", "2026-12-08"),
        }
    except Exception as exc:  # network is optional for this panel
        print("skip dca:", exc)
        return
    prices = pd.DataFrame(series).dropna().sort_index()

    scenarios = {
        TARGET_NAME: TARGET_WEIGHTS,
        "100% BTC": {"BTCUSDT": 1.0},
        "100% GLD": {"GLD": 1.0},
        "100% SPY": {"SPY": 1.0},
    }
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for name, w in scenarios.items():
        values, invested_series = dca_path(prices, w)
        ax.plot(values.index, values.values, color=COLORS[name], lw=2.0 if name == TARGET_NAME else 1.2, label=f"{name}  ·  {values.iloc[-1]:,.0f} USD")
    ax.plot(invested_series.index, invested_series.values, color="#888888", ls="--", lw=1.0, label=f"Contributed  ·  {invested_series.iloc[-1]:,.0f} USD")
    ax.set_ylabel("Account value (USD)")
    ax.set_title("DCA $100/month · 2016–2026 · 121 months")
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.legend(loc="upper left", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(OUT / "dca.png", bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / "dca.png")


if __name__ == "__main__":
    equity_and_drawdown()
    frontier()
    validation()
    dca()
