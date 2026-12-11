"""Full 5% grid for BTC/GLD/SPY with full-sample and 2025-26 OOS metrics.

Outputs:
- research/out/allocation_grid.csv
- docs/ALLOCATION_GRID.md (curated tables + full 231-row appendix)
- docs/img/grid_dd.png, grid_sharpe.png, grid_holdout.png (if matplotlib is available)
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from btc_pairs import simulate
from quantlab.config import TRAIN_END, research_window
from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.portfolio.target import TARGET_NAME, TARGET_TUPLE

ASSETS = ["BTCUSDT", "GLD", "SPY"]
ROOT = Path(__file__).resolve().parents[1]
STEP = 0.05
DD_LIMITS = [-0.15, -0.20, -0.25, -0.30, -0.35, -0.40, -0.45, -0.50]
MARKS = {
    TARGET_NAME: TARGET_TUPLE,
    "10/50/40": (0.10, 0.50, 0.40),
    "5/50/45": (0.05, 0.50, 0.45),
    "0/55/45": (0.00, 0.55, 0.45),
}


def grid():
    n = int(round(1 / STEP))
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            yield {"BTCUSDT": i / n, "GLD": j / n, "SPY": k / n}


def pct(value, digits=1):
    return f"{value*100:.{digits}f}%"


def num(value, digits=2):
    return f"{value:.{digits}f}"


def money(value):
    return f"${value:,.0f}"


def build_rows(prices, cost_bps):
    cut = pd.Timestamp(TRAIN_END)
    rows = []
    for combo in grid():
        ret = simulate(prices, combo, cost_bps)
        full = metrics(ret)
        hold = metrics(ret[ret.index > cut])
        rows.append(
            {
                "btc": combo["BTCUSDT"],
                "gld": combo["GLD"],
                "spy": combo["SPY"],
                "cagr": full["cagr"],
                "vol": full["vol"],
                "sharpe": full["sharpe"],
                "max_dd": full["max_dd"],
                "calmar": full["calmar"],
                "worst_12m": full["worst_12m"],
                "hold_cagr": hold["cagr"],
                "hold_sharpe": hold["sharpe"],
                "hold_dd": hold["max_dd"],
                "final_100": 100.0 * full["final"],
                "hold_final_100": 100.0 * hold["final"],
            }
        )
    return pd.DataFrame(rows)


def table(rows):
    head = (
        "| BTC | GLD | SPY | CAGR | Vol | Sharpe | Max DD | Calmar | Hold CAGR | Hold Sharpe | Hold DD | 100 → | 100 OOS → |\n"
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n"
    )
    body = []
    for _, r in rows.iterrows():
        body.append(
            f"| {r.btc*100:.0f}% | {r.gld*100:.0f}% | {r.spy*100:.0f}% | "
            f"{pct(r.cagr)} | {pct(r.vol)} | {num(r.sharpe)} | {pct(r.max_dd)} | "
            f"{num(r.calmar)} | {pct(r.hold_cagr)} | {num(r.hold_sharpe)} | {pct(r.hold_dd)} | "
            f"{money(r.final_100)} | {money(r.hold_final_100)} |"
        )
    return head + "\n".join(body)


def heatmaps(df):
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as exc:  # noqa: BLE001 - optional dependency
        print(f"skip heatmaps: {exc}")
        return

    btc_vals = sorted(df.btc.round(2).unique())
    gld_vals = sorted(df.gld.round(2).unique())
    btc_index = {v: i for i, v in enumerate(btc_vals)}
    gld_index = {v: i for i, v in enumerate(gld_vals)}

    def matrix(column):
        data = np.full((len(btc_vals), len(gld_vals)), np.nan)
        for _, row in df.iterrows():
            data[btc_index[round(row.btc, 2)], gld_index[round(row.gld, 2)]] = row[column]
        return np.ma.masked_invalid(data)

    specs = [
        ("max_dd", "Max drawdown (full)", "RdYlGn", -0.60, -0.10, "grid_dd.png", "DD"),
        ("sharpe", "Sharpe (full)", "RdYlGn", -0.10, 1.10, "grid_sharpe.png", "Sharpe"),
        ("hold_sharpe", "Sharpe OOS 2025-26", "RdYlGn", -0.60, 1.10, "grid_holdout.png", "Sharpe OOS"),
    ]
    out = ROOT / "docs/img"
    out.mkdir(parents=True, exist_ok=True)
    for column, title, cmap_name, vmin, vmax, filename, label in specs:
        fig, ax = plt.subplots(figsize=(12, 9))
        cmap = plt.get_cmap(cmap_name).copy()
        cmap.set_bad("#121813")
        data = matrix(column)
        im = ax.imshow(data, cmap=cmap, vmin=vmin, vmax=vmax, origin="lower", aspect="auto")
        ax.set_xticks(range(len(gld_vals)))
        ax.set_xticklabels([f"{v*100:.0f}" for v in gld_vals], fontsize=7)
        ax.set_yticks(range(len(btc_vals)))
        ax.set_yticklabels([f"{v*100:.0f}" for v in btc_vals], fontsize=7)
        ax.set_xlabel("GLD %")
        ax.set_ylabel("BTC %")
        ax.set_title(f"{title} · SPY = 100 − BTC − GLD")
        for name, (b, g, _) in MARKS.items():
            if b in btc_index and g in gld_index:
                ax.scatter(gld_index[g], btc_index[b], marker="*", s=170, facecolor="white", edgecolor="black", linewidth=0.8)
                ax.annotate(name, (gld_index[g] + 0.4, btc_index[b] + 0.4), fontsize=8, color="white", weight="bold")
        fig.colorbar(im, ax=ax, label=label, shrink=0.85)
        fig.tight_layout()
        fig.savefig(out / filename, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print("wrote", out / filename)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--out", default="docs/ALLOCATION_GRID.md")
    parser.add_argument("--plots", action="store_true")
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS))
    df = build_rows(prices, args.cost_bps)
    out_csv = ROOT / "research/out/allocation_grid.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_csv, index=False)

    best_by_btc = df.loc[df.groupby("btc")["sharpe"].idxmax()].sort_values("btc")
    best_by_holdout = df.loc[df.groupby("btc")["hold_sharpe"].idxmax()].sort_values("btc")
    best_by_dd = []
    for limit in DD_LIMITS:
        pool = df[df.max_dd >= limit]
        if pool.empty:
            continue
        row = pool.loc[pool.cagr.idxmax()]
        best_by_dd.append((limit, row))
    best_by_dd_df = pd.DataFrame(
        [
            {
                "dd_limit": limit,
                "btc": row.btc,
                "gld": row.gld,
                "spy": row.spy,
                "cagr": row.cagr,
                "sharpe": row.sharpe,
                "max_dd": row.max_dd,
                "hold_sharpe": row.hold_sharpe,
                "final_100": row.final_100,
                "hold_final_100": row.hold_final_100,
            }
            for limit, row in best_by_dd
        ]
    )

    min_dd_row = df.loc[df.max_dd.idxmax()]
    lines = [
        "# Allocation grid — BTC / GLD / SPY (5 % steps)",
        "",
        f"Period: {prices.index.min().date()} → {prices.index.max().date()} · monthly rebalance · {args.cost_bps:.0f} bps.",
        "SPY = 100 − BTC − GLD. Holdout = 2025-2026.",
        "",
        "## 100 USD invested",
        "",
        "- **Full:** 100 USD on 2018-01-02 → final value on 2026-12-07.",
        "- **OOS:** 100 USD on 2025-01-02 → final value on 2026-12-07.",
        "- Not DCA: for 100 USD/month see `docs/DCA_TRIO.md`.",
        "",
        "## Minimum achievable DD",
        "",
        "| BTC | GLD | SPY | CAGR | Sharpe | Max DD | Holdout Sharpe | 100 → | 100 OOS → |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| {min_dd_row.btc*100:.0f}% | {min_dd_row.gld*100:.0f}% | {min_dd_row.spy*100:.0f}% | "
        f"{pct(min_dd_row.cagr)} | {num(min_dd_row.sharpe)} | {pct(min_dd_row.max_dd)} | "
        f"{num(min_dd_row.hold_sharpe)} | {money(min_dd_row.final_100)} | {money(min_dd_row.hold_final_100)} |",
        "",
        "## By DD budget (max CAGR)",
        "",
        "| DD limit | BTC | GLD | SPY | CAGR | Sharpe | Max DD | Holdout Sharpe | 100 → | 100 OOS → |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in best_by_dd_df.iterrows():
        lines.append(
            f"| {pct(r.dd_limit,0)} | {r.btc*100:.0f}% | {r.gld*100:.0f}% | {r.spy*100:.0f}% | "
            f"{pct(r.cagr)} | {num(r.sharpe)} | {pct(r.max_dd)} | {num(r.hold_sharpe)} | "
            f"{money(r.final_100)} | {money(r.hold_final_100)} |"
        )

    lines += [
        "",
        "## Best Sharpe for each BTC weight",
        "",
        "| BTC | GLD | SPY | CAGR | Sharpe | Max DD | Holdout Sharpe | 100 → | 100 OOS → |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in best_by_btc.iterrows():
        lines.append(
            f"| {r.btc*100:.0f}% | {r.gld*100:.0f}% | {r.spy*100:.0f}% | "
            f"{pct(r.cagr)} | {num(r.sharpe)} | {pct(r.max_dd)} | {num(r.hold_sharpe)} | "
            f"{money(r.final_100)} | {money(r.hold_final_100)} |"
        )

    lines += [
        "",
        "## Best OOS Sharpe for each BTC weight",
        "",
        "| BTC | GLD | SPY | CAGR | Sharpe | Max DD | Holdout Sharpe | 100 → | 100 OOS → |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in best_by_holdout.iterrows():
        lines.append(
            f"| {r.btc*100:.0f}% | {r.gld*100:.0f}% | {r.spy*100:.0f}% | "
            f"{pct(r.cagr)} | {num(r.sharpe)} | {pct(r.max_dd)} | {num(r.hold_sharpe)} | "
            f"{money(r.final_100)} | {money(r.hold_final_100)} |"
        )

    lines += [
        "",
        "## Heatmap",
        "",
        "![Max drawdown](img/grid_dd.png)",
        "",
        "![Sharpe](img/grid_sharpe.png)",
        "",
        "![Sharpe OOS](img/grid_holdout.png)",
        "",
        "## Full table (231 portfolios)",
        "",
        table(df.sort_values(["btc", "gld"])),
        "",
    ]

    Path(args.out).write_text("\n".join(lines) + "\n")
    if args.plots:
        heatmaps(df)

    print("minimum DD")
    print(
        f"  {min_dd_row.btc*100:.0f}/{min_dd_row.gld*100:.0f}/{min_dd_row.spy*100:.0f} "
        f"| {pct(min_dd_row.cagr)} {num(min_dd_row.sharpe)} {pct(min_dd_row.max_dd)} "
        f"| hold {num(min_dd_row.hold_sharpe)}"
    )
    print("best by DD")
    for _, r in best_by_dd_df.iterrows():
        print(
            f"  DD<={abs(r.dd_limit)*100:.0f}%: {r.btc*100:.0f}/{r.gld*100:.0f}/{r.spy*100:.0f} "
            f"| {pct(r.cagr)} {num(r.sharpe)} {pct(r.max_dd)} | hold {num(r.hold_sharpe)}"
        )
    print("best Sharpe by BTC")
    for _, r in best_by_btc.iterrows():
        print(
            f"  BTC {r.btc*100:.0f}%: {r.btc*100:.0f}/{r.gld*100:.0f}/{r.spy*100:.0f} "
            f"| {pct(r.cagr)} {num(r.sharpe)} {pct(r.max_dd)} | hold {num(r.hold_sharpe)}"
        )
    print(f"-> {out_csv}")
    print(f"-> {args.out}")


if __name__ == "__main__":
    main()
