"""Build a self-contained HTML dashboard from the paper portfolio state.

Run from the repository root:

    python3 research/make_dashboard.py

It reads state/portfolio-paper.sqlite (run `make paper-run` first) and writes:

    docs/dashboard.html
    docs/index.html          (redirect, for GitHub Pages from /docs)
    docs/dashboard_data.json (the same numbers, for transparency)

If the paper database does not exist yet, it falls back to a backtest preview
built from data/processed/prices_daily.parquet (run `make ingest-data` first),
so `make dashboard` always produces something.
"""

import json
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "research"))

from btc_pairs import simulate  # noqa: E402
from quantlab.portfolio.backtest import load_prices  # noqa: E402
from quantlab.portfolio.paper import PaperPortfolio, load_config  # noqa: E402

CONFIG_PATH = ROOT / "config/portfolio-paper.json"
OUT_HTML = ROOT / "docs/dashboard.html"
OUT_INDEX = ROOT / "docs/index.html"
OUT_DATA = ROOT / "docs/dashboard_data.json"
MAX_POINTS = 640


# --------------------------------------------------------------------------- data
def _config():
    config = load_config(CONFIG_PATH)
    for key, default in (
        ("db_path", "state/portfolio-paper.sqlite"),
        ("backfill_db_path", "state/portfolio-paper-backfill-2018-2026.sqlite"),
    ):
        path = Path(config.get(key, default))
        config[key] = str(path if path.is_absolute() else ROOT / path)
    return config


def _load_portfolio(config, db_path):
    db = Path(db_path)
    if not db.exists():
        return None
    local = dict(config)
    local["db_path"] = str(db)
    portfolio = PaperPortfolio.from_config(local)
    try:
        if not portfolio.initialized():
            return None
        history = portfolio.history()
        if history.empty:
            return None
        status = portfolio.status()
        return {
            "source": "paper",
            "config": local,
            "status": status,
            "equity": history["equity"].astype(float),
            "trades": portfolio.trades(),
            "initial": float(status["initial_cash"]),
        }
    finally:
        portfolio.close()


def load_source():
    config = _config()
    backfill = _load_portfolio(config, config["backfill_db_path"])
    forward = _load_portfolio(config, config["db_path"])
    display = backfill or forward
    if display is not None:
        display["forward_status"] = forward["status"] if (forward and backfill) else None
        display["display_kind"] = "backfill" if backfill else "forward"
        return display

    # Fallback: backtest preview from the processed panel.
    prices = load_prices(str(ROOT / "data/processed/prices_daily.parquet"), ["BTCUSDT", "GLD", "SPY", "TLT"])
    returns = simulate(prices, {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30}, 10.0)
    initial = float(config.get("initial_cash", 10000.0))
    equity = (1 + returns).cumprod() * initial
    weights = {k: float(v) for k, v in config["weights"].items()}
    return {
        "source": "backtest",
        "config": config,
        "status": {
            "name": config.get("name", "portfolio-20-50-30"),
            "last_date": equity.index[-1].date().isoformat(),
            "next_rebalance": "n/a",
            "stale_days": None,
            "equity": float(equity.iloc[-1]),
            "cash": 0.0,
            "initial_cash": initial,
            "weights": weights,
            "target": weights,
            "drift": {k: 0.0 for k in weights},
            "last_rebalance": "n/a",
        },
        "equity": equity,
        "trades": pd.DataFrame(),
        "initial": initial,
        "forward_status": None,
        "display_kind": "backtest",
    }


def metrics_from_equity(equity, initial):
    if len(equity) < 2:
        return {
            "cagr": None,
            "vol": None,
            "sharpe": None,
            "max_dd": 0.0,
            "calmar": None,
            "total_return": float(equity.iloc[-1] / initial - 1) if len(equity) else 0.0,
            "days": 0,
            "drawdown": pd.Series([0.0], index=equity.index if len(equity) else [pd.Timestamp.today().normalize()]),
        }
    returns = equity.pct_change().dropna()
    days = max((equity.index[-1] - equity.index[0]).days, 1)
    cagr = (equity.iloc[-1] / equity.iloc[0]) ** (365.25 / days) - 1
    vol = float(returns.std() * np.sqrt(252))
    sharpe = float(returns.mean() / returns.std() * np.sqrt(252)) if returns.std() > 0 else 0.0
    drawdown = equity / equity.cummax() - 1
    max_dd = float(drawdown.min())
    return {
        "cagr": float(cagr),
        "vol": vol,
        "sharpe": sharpe,
        "max_dd": max_dd,
        "calmar": float(cagr / abs(max_dd)) if max_dd else None,
        "total_return": float(equity.iloc[-1] / initial - 1),
        "days": days,
        "drawdown": drawdown,
    }


def monthly_returns(equity):
    if len(equity) < 2:
        return pd.Series(dtype=float)
    month_end = equity.groupby([equity.index.year, equity.index.month]).last()
    previous = month_end.shift(1)
    returns = month_end / previous - 1
    returns.iloc[0] = month_end.iloc[0] / equity.iloc[0] - 1
    return returns


# --------------------------------------------------------------------------- format
def money(value, compact=False):
    if value is None:
        return "n/a"
    sign = "-" if value < 0 else ""
    value = abs(value)
    if compact:
        if value >= 1_000_000:
            return f"{sign}${value/1_000_000:.1f}M"
        if value >= 1_000:
            return f"{sign}${value/1_000:.0f}k"
        return f"{sign}${value:,.0f}"
    return f"{sign}${value:,.2f}"


def pct(value, digits=2, signed=True):
    if value is None:
        return "n/a"
    pattern = f"{{:+.{digits}f}}%" if signed else f"{{:.{digits}f}}%"
    return pattern.format(value * 100)


def css_class(value):
    if value is None:
        return "muted"
    return "pos" if value >= 0 else "neg"


# --------------------------------------------------------------------------- svg
def _indices(n, limit=MAX_POINTS):
    if n <= limit:
        return list(range(n))
    step = max(1, n // limit)
    idx = list(range(0, n, step))
    if idx[-1] != n - 1:
        idx.append(n - 1)
    return idx


def _line(values, dates, *, width=980, height=320, color="#76b900", gid="g", zero=False, kind="money"):
    if not values:
        return ""
    vmin, vmax = min(values), max(values)
    if zero:
        vmin, vmax = min(vmin, 0.0), max(vmax, 0.0)
    if vmax == vmin:
        vmax = vmin + 1.0
    pad_l, pad_r, pad_t, pad_b = 58, 18, 18, 30

    def x(i):
        return pad_l + i * (width - pad_l - pad_r) / max(len(values) - 1, 1)

    def y(v):
        return pad_t + (vmax - v) / (vmax - vmin) * (height - pad_t - pad_b)

    points = [(x(i), y(v)) for i, v in enumerate(values)]
    line_path = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in points)
    base = y(0.0 if zero else vmin)
    area_path = (
        f"M{points[0][0]:.1f},{base:.1f} L"
        + " L".join(f"{px:.1f},{py:.1f}" for px, py in points)
        + f" L{points[-1][0]:.1f},{base:.1f} Z"
    )

    grid = []
    for frac in (0.0, 0.5, 1.0):
        value = vmin + (vmax - vmin) * frac
        gy = y(value)
        label = pct(value, 1) if kind == "pct" else money(value, compact=True)
        label_html = (
            ""
            if frac == 0.0
            else f'<text x="{pad_l-10}" y="{gy+4:.1f}" text-anchor="end" class="axis">{label}</text>'
        )
        grid.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{width-pad_r}" y2="{gy:.1f}" class="gridline"/>'
            f"{label_html}"
        )

    xlabels = []
    for i in (0, len(dates) // 2, len(dates) - 1):
        label = pd.Timestamp(dates[i]).strftime("%b %Y")
        anchor = "start" if i == 0 else ("end" if i == len(dates) - 1 else "middle")
        xlabels.append(
            f'<text x="{x(i):.1f}" y="{height-8}" text-anchor="{anchor}" class="axis">{label}</text>'
        )

    return f"""
<svg viewBox="0 0 {width} {height}" class="chart-svg" preserveAspectRatio="none">
  <defs>
    <linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{color}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{color}" stop-opacity="0.02"/>
    </linearGradient>
  </defs>
  {''.join(grid)}
  <path d="{area_path}" fill="url(#{gid})"/>
  <path d="{line_path}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linejoin="round"/>
  {''.join(xlabels)}
</svg>"""


# --------------------------------------------------------------------------- sections
def kpi_card(label, value, sub="", tone=""):
    return f"""
<div class="card kpi">
  <div class="kpi-label">{label}</div>
  <div class="kpi-value {tone}">{value}</div>
  <div class="kpi-sub">{sub}</div>
</div>"""


def allocation_rows(status):
    rows = []
    for asset in ("BTCUSDT", "GLD", "SPY"):
        current = status["weights"].get(asset, 0.0)
        target = status["target"].get(asset, 0.0)
        rows.append(
            f"""
<div class="alloc-row">
  <div class="alloc-name">{asset.replace('USDT','')}</div>
  <div class="alloc-track">
    <div class="alloc-fill" style="width:{max(0,min(100,current*100)):.1f}%"></div>
    <div class="alloc-marker" style="left:{max(0,min(100,target*100)):.1f}%"></div>
  </div>
  <div class="alloc-num">{pct(current,1,False)}<span> / {pct(target,1,False)}</span></div>
</div>"""
        )
    cash = status.get("cash", 0.0)
    equity = status.get("equity", 1.0) or 1.0
    rows.append(
        f"""
<div class="alloc-row">
  <div class="alloc-name">CASH</div>
  <div class="alloc-track"><div class="alloc-cash" style="width:{max(0,min(100,cash/equity*100)):.1f}%"></div></div>
  <div class="alloc-num">{pct(cash/equity,1,False)}</div>
</div>"""
    )
    return "".join(rows)


def heatmap(returns):
    if returns.empty:
        return "<p class='muted'>Sin historial mensual.</p>"
    years = sorted({int(y) for y, _ in returns.index})
    head = "".join(f"<th>{m}</th>" for m in ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "YTD"])
    body = []
    for year in years:
        cells = []
        ytd = 1.0
        for month in range(1, 13):
            key = (year, month)
            if key in returns.index:
                value = float(returns.loc[key])
                ytd *= 1 + value
                intensity = min(abs(value) / 0.15, 1.0) * 0.55 + 0.08
                color = f"rgba(118,185,0,{intensity:.2f})" if value >= 0 else f"rgba(255,90,90,{intensity:.2f})"
                cells.append(f'<td class="hm" style="background:{color}">{pct(value,1)}</td>')
            else:
                cells.append('<td class="hm empty"></td>')
        ytd_value = ytd - 1
        ytd_cls = "pos" if ytd_value >= 0 else "neg"
        cells.append(f'<td class="hm ytd {ytd_cls}">{pct(ytd_value,1)}</td>')
        body.append(f"<tr><th>{year}</th>{''.join(cells)}</tr>")
    return f"<table class='heatmap'><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def trades_table(trades, source):
    if trades is None or trades.empty:
        note = "Backtest preview: no hay trades del bot." if source == "backtest" else "Sin trades todavía."
        return f"<p class='muted'>{note}</p>"
    recent = trades.tail(10).iloc[::-1]
    rows = []
    for _, row in recent.iterrows():
        side = str(row["side"])
        cls = "buy" if side == "buy" else "sell"
        rows.append(
            f"""<tr>
  <td>{row['date']}</td>
  <td>{str(row['asset']).replace('USDT','')}</td>
  <td><span class="badge {cls}">{side}</span></td>
  <td class="num">{money(float(row['notional']), compact=True)}</td>
  <td class="num">{money(float(row['price']), compact=True)}</td>
</tr>"""
        )
    return f"""
<table class="trades">
  <thead><tr><th>Fecha</th><th>Activo</th><th>Lado</th><th>Notional</th><th>Precio</th></tr></thead>
  <tbody>{''.join(rows)}</tbody>
</table>"""


def attribution_stats():
    path = ROOT / "research/out/attribution.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    return {
        "premium_cagr": data["rebalancing_premium"]["cagr"],
        "oos": data["oos_2025_2026"],
    }


def policy_stats():
    path = ROOT / "research/out/policy_optimum.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    best = data["rebalanced"]["max_sharpe"]
    no_btc = data["finalists"]["0.00/0.55/0.45"]["rebalanced"]
    return {
        "best_name": best["name"],
        "best_full": best["full"],
        "best_holdout": best["holdout"],
        "no_btc_holdout": no_btc["holdout"],
    }


def pbo_stats():
    path = ROOT / "research/out/pbo_trio.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    return {
        "pbo8": data.get("pbo", {}).get("8", {}).get("pbo"),
        "rank": data.get("selected_holdout_rank"),
        "n": data.get("n"),
    }


def validation_stats():
    path = ROOT / "research/out/trio_validation.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    full = data.get("full", {})
    bootstrap = data.get("bootstrap_21", {})
    walk = data.get("walk_forward", {})
    return {
        "cagr": full.get("cagr"),
        "sharpe": full.get("sharpe"),
        "max_dd": full.get("max_dd"),
        "p_cagr_10": bootstrap.get("prob", {}).get("cagr_gt_10"),
        "p_dd_30": bootstrap.get("prob", {}).get("dd_worse_30"),
        "p_dd_40": bootstrap.get("prob", {}).get("dd_worse_40"),
        "fixed_oos": walk.get("comparison", {}).get("fixed_20_50_30", {}).get("cagr"),
        "wf_oos": walk.get("comparison", {}).get("wf_selected", {}).get("cagr"),
    }


# --------------------------------------------------------------------------- html
CSS = """
:root{
  --bg:#060907;--bg2:#0a0f0b;--card:#0d130e;--card2:#101810;--line:#1e2a20;
  --text:#e9f2ea;--muted:#8fa397;--green:#76b900;--green2:#b6f24a;
  --red:#ff5a5a;--amber:#f0b429;--blue:#5aa9ff;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0;color:var(--text);
  font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Inter,Arial,sans-serif;
  background:
    radial-gradient(900px 500px at 85% -10%,rgba(118,185,0,.16),transparent 60%),
    radial-gradient(700px 400px at -10% 10%,rgba(90,169,255,.08),transparent 55%),
    linear-gradient(180deg,var(--bg),var(--bg2) 55%,var(--bg));
  min-height:100vh;
}
a{color:var(--green2);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1220px;margin:0 auto;padding:34px 22px 70px}
header{display:flex;justify-content:space-between;align-items:flex-start;gap:24px;flex-wrap:wrap;margin-bottom:10px}
.eyebrow{display:flex;align-items:center;gap:8px;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--green);font-weight:700}
.dot{width:7px;height:7px;border-radius:50%;background:var(--green);box-shadow:0 0 0 0 rgba(118,185,0,.6);animation:pulse 2.4s infinite}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(118,185,0,.55)}70%{box-shadow:0 0 0 9px rgba(118,185,0,0)}100%{box-shadow:0 0 0 0 rgba(118,185,0,0)}}
h1{font-size:clamp(30px,4.4vw,52px);line-height:1.02;margin:10px 0 8px;letter-spacing:-.03em;font-weight:800}
h1 span{color:var(--muted);font-weight:600;font-size:.52em;letter-spacing:.02em;display:block;margin-top:6px}
.sub{color:var(--muted);margin:0;font-size:14px;max-width:720px}
.meta{display:flex;flex-direction:column;align-items:flex-end;gap:8px;font-size:12px;color:var(--muted)}
.pill{display:inline-flex;align-items:center;gap:7px;border:1px solid rgba(118,185,0,.35);background:rgba(118,185,0,.08);color:var(--green2);padding:6px 11px;border-radius:999px;font-weight:700;letter-spacing:.08em;font-size:11px}
.btn{border:1px solid var(--line);background:var(--card);color:var(--text);padding:7px 12px;border-radius:9px;font-size:12px;font-weight:600}
.btn:hover{border-color:var(--green);text-decoration:none}
.grid{display:grid;gap:14px}
.kpis{grid-template-columns:repeat(6,minmax(0,1fr));margin-top:18px}
.card{background:linear-gradient(180deg,rgba(118,185,0,.045),rgba(255,255,255,.012)),var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;box-shadow:0 22px 60px rgba(0,0,0,.28)}
.kpi-label{font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);font-weight:700}
.kpi-value{font-size:26px;font-weight:800;letter-spacing:-.02em;margin-top:8px;font-variant-numeric:tabular-nums}
.kpi-sub{font-size:11px;color:var(--muted);margin-top:5px}
.pos{color:var(--green2)} .neg{color:var(--red)} .muted{color:var(--muted)}
.hero{display:flex;justify-content:space-between;gap:24px;align-items:flex-end;margin-top:14px;overflow:hidden;position:relative}
.hero:after{content:"";position:absolute;right:-60px;top:-90px;width:280px;height:280px;background:radial-gradient(circle,rgba(118,185,0,.18),transparent 65%);pointer-events:none}
.hero-label{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);font-weight:700}
.hero-value{font-size:clamp(42px,6.6vw,76px);font-weight:850;letter-spacing:-.045em;line-height:1;margin-top:8px;font-variant-numeric:tabular-nums}
.hero-sub{margin-top:10px;font-size:14px;color:var(--muted)}
.hero-side{display:flex;flex-direction:column;gap:11px;min-width:230px;position:relative;z-index:1}
.hero-side div{display:flex;justify-content:space-between;gap:18px;border-bottom:1px dashed var(--line);padding-bottom:8px;font-size:12px}
.hero-side span{color:var(--muted)} .hero-side b{font-variant-numeric:tabular-nums}
.section{margin-top:14px}
.card-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-bottom:12px}
h2{font-size:15px;margin:0;letter-spacing:.01em}
.card-head span{font-size:11px;color:var(--muted)}
.chart{position:relative}
.chart-empty{min-height:260px;display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:13px;text-align:center;border:1px dashed var(--line);border-radius:12px;padding:24px;line-height:1.6}
.chart-svg{width:100%;height:auto;display:block;overflow:visible}
.gridline{stroke:#243229;stroke-width:1;stroke-dasharray:3 5}
.axis{fill:#7f9487;font-size:10px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.tip{position:absolute;display:none;background:#0a120c;border:1px solid #2b3a2f;border-radius:9px;padding:8px 10px;font-size:11px;pointer-events:none;z-index:5;white-space:nowrap;box-shadow:0 10px 30px rgba(0,0,0,.5)}
.tip b{display:block;font-size:13px;color:var(--green2)}
.tip span{color:var(--muted)}
.two{display:grid;grid-template-columns:1.55fr 1fr;gap:14px;margin-top:14px}
.two.wide{grid-template-columns:1.5fr 1fr}
.alloc{display:flex;flex-direction:column;gap:16px;margin-top:6px}
.alloc-row{display:grid;grid-template-columns:46px 1fr 92px;align-items:center;gap:12px}
.alloc-name{font-size:11px;letter-spacing:.08em;color:var(--muted);font-weight:700}
.alloc-track{height:10px;border-radius:999px;background:#151f18;position:relative;overflow:visible}
.alloc-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#4d7d00,var(--green2))}
.alloc-cash{height:100%;border-radius:999px;background:#3a4a3f}
.alloc-marker{position:absolute;top:-4px;bottom:-4px;width:2px;background:#e9f2ea;opacity:.85;border-radius:2px}
.alloc-num{text-align:right;font-size:12px;font-variant-numeric:tabular-nums}
.alloc-num span{color:var(--muted)}
.legend{display:flex;gap:16px;font-size:11px;color:var(--muted);margin-top:14px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.heatmap{width:100%;border-collapse:separate;border-spacing:3px;font-size:10.5px;font-variant-numeric:tabular-nums}
.heatmap th{color:var(--muted);font-weight:600;font-size:9.5px;text-align:center;padding:2px}
.heatmap tbody th{text-align:left;color:var(--text);font-size:11px;padding-left:2px}
.heatmap td{text-align:center;padding:5px 3px;border-radius:5px;color:#eaf3ec;min-width:32px}
.heatmap td.empty{background:#111812}
.heatmap td.ytd{background:#18231b;font-weight:700}
.trades{width:100%;border-collapse:collapse;font-size:12px}
.trades th{text-align:left;color:var(--muted);font-weight:600;font-size:10px;letter-spacing:.08em;text-transform:uppercase;padding:0 8px 9px;border-bottom:1px solid var(--line)}
.trades td{padding:8px;border-bottom:1px solid rgba(30,42,32,.6);font-variant-numeric:tabular-nums}
.trades td.num{text-align:right}
.badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:10px;font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.badge.buy{background:rgba(118,185,0,.14);color:var(--green2)}
.badge.sell{background:rgba(255,90,90,.12);color:#ff8a8a}
.research-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px}
.research-grid figure:nth-child(3){grid-column:1 / -1}
figure{margin:0;background:#0a100b;border:1px solid var(--line);border-radius:12px;overflow:hidden}
figure img{width:100%;display:block;background:#fff}
figcaption{padding:9px 11px;font-size:11px;color:var(--muted)}
.stat-row{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:14px}
.stat{border:1px solid var(--line);border-radius:12px;padding:12px;background:#0a100b}
.stat .l{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);font-weight:700}
.stat .v{font-size:19px;font-weight:800;margin-top:6px;font-variant-numeric:tabular-nums}
footer{margin-top:26px;border-top:1px solid var(--line);padding-top:18px;color:var(--muted);font-size:11.5px;line-height:1.7}
footer b{color:var(--text)}
@media(max-width:1050px){.kpis{grid-template-columns:repeat(3,1fr)}}
@media(max-width:820px){.two,.two.wide{grid-template-columns:1fr}.stat-row{grid-template-columns:1fr 1fr}.hero{flex-direction:column;align-items:flex-start}.hero-side{width:100%}.research-grid{grid-template-columns:1fr}.research-grid figure:nth-child(3){grid-column:auto}}
@media(max-width:560px){.kpis{grid-template-columns:1fr 1fr}.wrap{padding:22px 14px 50px}.alloc-row{grid-template-columns:38px 1fr 80px}}
"""

JS = """
(function(){
  const series = window.__SERIES__ || {};
  document.querySelectorAll('[data-chart]').forEach(function(box){
    const key = box.dataset.chart;
    const s = series[key];
    const tip = box.querySelector('.tip');
    if(!s || !s.values || !s.values.length || !tip) return;
    box.addEventListener('mousemove', function(ev){
      const svg = box.querySelector('svg');
      if(!svg) return;
      const rect = svg.getBoundingClientRect();
      const padL = 58, padR = 18, W = svg.viewBox.baseVal.width;
      const x = (ev.clientX - rect.left) / rect.width * W;
      let i = Math.round((x - padL) / (W - padL - padR) * (s.values.length - 1));
      i = Math.max(0, Math.min(s.values.length - 1, i));
      tip.style.display = 'block';
      tip.innerHTML = '<b>' + s.labels[i] + '</b><span>' + s.dates[i] + '</span>';
      const bx = box.getBoundingClientRect();
      let left = ev.clientX - bx.left + 14;
      if(left > bx.width - 150) left = ev.clientX - bx.left - 150;
      tip.style.left = left + 'px';
      tip.style.top = (ev.clientY - bx.top - 12) + 'px';
    });
    box.addEventListener('mouseleave', function(){ tip.style.display = 'none'; });
  });
})();
"""


def build_html(source):
    status = source["status"]
    equity = source["equity"]
    initial = source["initial"]
    if equity.empty:
        equity = pd.Series([initial], index=[pd.Timestamp.today().normalize()])
    metrics = metrics_from_equity(equity, initial)
    drawdown = metrics["drawdown"]
    returns = monthly_returns(equity)
    validation = validation_stats()
    attribution = attribution_stats()
    pbo = pbo_stats()
    policy = policy_stats()

    idx = _indices(len(equity))
    eq_values = [float(equity.iloc[i]) for i in idx]
    eq_dates = [equity.index[i].strftime("%Y-%m-%d") for i in idx]
    dd_values = [float(drawdown.iloc[i]) for i in idx]

    equity_note = (
        "Forward track recién iniciado · se actualiza con cada cierre"
        if len(equity) < 5
        else "pasá el cursor para ver el detalle"
    )
    if len(equity) >= 5:
        equity_svg = _line(eq_values, eq_dates, gid="eq", color="#76b900")
        drawdown_svg = _line(dd_values, eq_dates, gid="dd", color="#ff5a5a", zero=True, kind="pct")
    else:
        equity_svg = (
            f'<div class="chart-empty">Forward track iniciado el {status.get("start_date")} '
            f'con {money(initial)}. La curva se llena con los próximos cierres diarios.</div>'
        )
        drawdown_svg = '<div class="chart-empty">Sin historial de drawdown todavía.</div>'
    eq_labels = [money(v, compact=False) for v in eq_values]
    dd_labels = [pct(v, 2) for v in dd_values]
    series_js = {
        "equity": {"dates": eq_dates, "values": eq_values, "labels": eq_labels},
        "drawdown": {"dates": eq_dates, "values": dd_values, "labels": dd_labels},
    }

    if source["source"] == "paper":
        mode = status.get("mode", "forward")
        created = (status.get("created_at") or "")[:10]
        start_year = (status.get("start_date") or "")[:4]
        last_year = (status.get("last_date") or "")[:4]
        forward_status = source.get("forward_status") or {}
        forward_since = forward_status.get("start_date") or status.get("start_date") or created
        if mode == "backfill":
            source_label = f"Research backfill {start_year}–{last_year}"
            track_note = (
                f"Research backfill {start_year}–{last_year}. El forward $10k "
                f"corre aparte desde {forward_since}."
            )
            pill_label = "RESEARCH · BACKFILL"
        else:
            source_label = f"Paper forward · desde {forward_since}"
            track_note = f"Forward track desde {forward_since}."
            pill_label = "PAPER · FORWARD"
    else:
        source_label = "Backtest preview"
        track_note = "Preview de backtest; no es el paper bot."
        pill_label = "BACKTEST"
    stale = status.get("stale_days")
    stale_text = "n/a" if stale is None else f"{stale}d"
    generated = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    trades = source["trades"]
    trades_count = 0 if trades is None or trades.empty else len(trades)

    kpis = "".join(
        [
            kpi_card("CAGR", pct(metrics["cagr"]), "desde el inicio", css_class(metrics["cagr"])),
            kpi_card(
                "Sharpe",
                f"{metrics['sharpe']:.2f}" if metrics["sharpe"] is not None else "n/a",
                "diario anualizado",
            ),
            kpi_card("Max drawdown", pct(metrics["max_dd"]), "peor caída", "neg"),
            kpi_card("Volatilidad", pct(metrics["vol"], 1, False), "anualizada"),
            kpi_card("Calmar", f"{metrics['calmar']:.2f}" if metrics["calmar"] is not None else "n/a", "CAGR / |DD|"),
            kpi_card("Trades", str(trades_count), "rebalanceos ejecutados"),
        ]
    )

    stat_cards = ""
    if validation:
        stat_cards = f"""
<div class="stat-row">
  <div class="stat"><div class="l">Bootstrap · CAGR &gt; 10%</div><div class="v pos">{pct(validation['p_cagr_10'],0,False)}</div></div>
  <div class="stat"><div class="l">Bootstrap · DD peor que -30%</div><div class="v neg">{pct(validation['p_dd_30'],0,False)}</div></div>
  <div class="stat"><div class="l">Bootstrap · DD peor que -40%</div><div class="v neg">{pct(validation['p_dd_40'],0,False)}</div></div>
  <div class="stat"><div class="l">OOS fijo vs reselección</div><div class="v">{pct(validation['fixed_oos'],1)} <span class="muted">/ {pct(validation['wf_oos'],1)}</span></div></div>
</div>"""

    policy_note = ""
    if policy:
        bf, bh = policy["best_full"], policy["best_holdout"]
        policy_note = (
            f'<p class="sub" style="margin:8px 0 0">Máximo Sharpe rebalanceado: '
            f'<b>{policy["best_name"]}</b> · {pct(bf["cagr"],1)} / {bf["sharpe"]:.2f}, '
            f'holdout {pct(bh["cagr"],1)} / {bh["sharpe"]:.2f}. '
            f'0/55/45 sin BTC: holdout {pct(policy["no_btc_holdout"]["cagr"],1)} / '
            f'{policy["no_btc_holdout"]["sharpe"]:.2f}. 20/50/30 no es el óptimo OOS.</p>'
        )

    forward = source.get("forward_status")
    forward_card = ""
    if forward:
        forward_days = forward.get("forward_days") or 0
        forward_card = f"""
<section class="section card">
  <div class="card-head"><h2>Forward $10.000</h2><span>desde {forward.get('start_date')} · último cierre {forward.get('last_date')}</span></div>
  <div class="stat-row">
    <div class="stat"><div class="l">Equity</div><div class="v">{money(forward.get('equity'))}</div></div>
    <div class="stat"><div class="l">Retorno</div><div class="v">{pct(forward.get('total_return'))}</div></div>
    <div class="stat"><div class="l">Días forward</div><div class="v">{forward_days}</div></div>
    <div class="stat"><div class="l">Cierres</div><div class="v">{forward_days + 1}</div></div>
  </div>
  <p class="sub" style="margin:12px 0 0">Track nuevo: CAGR/Sharpe aún no significativos. Los gráficos de arriba son el backfill research 2018-2026.</p>
</section>"""

    allocation_map = """
<section class="section card">
  <div class="card-head"><h2>Mapa de asignación</h2><span>BTC × GLD · SPY = resto · pasos de 5 %</span></div>
  <div class="research-grid">
    <figure><img src="img/grid_dd.png" alt="Mapa de max drawdown"><figcaption>Max DD · verde = menos drawdown</figcaption></figure>
    <figure><img src="img/grid_sharpe.png" alt="Mapa de Sharpe"><figcaption>Sharpe full</figcaption></figure>
    <figure><img src="img/grid_holdout.png" alt="Mapa de Sharpe OOS"><figcaption>Sharpe OOS 2025-26</figcaption></figure>
  </div>
</section>"""

    truth = ""
    if attribution and pbo:
        oos = attribution["oos"]
        trio = oos["20/50/30 rebalanced"]
        spy = oos["100% SPY"]
        gld = oos["100% GLD"]
        truth = f"""
<section class="section card">
  <div class="card-head"><h2>Lectura honesta</h2><span>lo que la muestra completa no dice</span></div>
  <div class="stat-row">
    <div class="stat"><div class="l">Rebalanceo vs buy &amp; hold</div><div class="v pos">{pct(attribution['premium_cagr'],1)}</div></div>
    <div class="stat"><div class="l">OOS 2025-26 · trío</div><div class="v">{pct(trio['cagr'],1)} <span class="muted">/ {trio['sharpe']:.2f}</span></div></div>
    <div class="stat"><div class="l">OOS 2025-26 · SPY</div><div class="v pos">{pct(spy['cagr'],1)} <span class="muted">/ {spy['sharpe']:.2f}</span></div></div>
    <div class="stat"><div class="l">PBO · rank OOS</div><div class="v neg">{pbo['pbo8']:.2f} · {pbo['rank']}/{pbo['n']}</div></div>
  </div>
  <p class="sub" style="margin:12px 0 0">El 17 % es <b>in-sample</b> y una parte importante es prima de rebalanceo. En 2025-26 el trío hizo {pct(trio['cagr'],1)} / Sharpe {trio['sharpe']:.2f}; SPY hizo {pct(spy['cagr'],1)} / {spy['sharpe']:.2f} y oro {pct(gld['cagr'],1)} / {gld['sharpe']:.2f}. La selección de pesos tiene PBO ≈ {pbo['pbo8']:.2f}. No es alpha demostrado.</p>
  {policy_note}
</section>"""

    research = ""
    if validation:
        research = f"""
<section class="section card">
  <div class="card-head"><h2>Validación research</h2><span>walk-forward · bootstrap · sensibilidad</span></div>
  <div class="research-grid">
    <figure><img src="img/frontier.png" alt="Frontera riesgo-retorno"><figcaption>Frontera riesgo-retorno del trío</figcaption></figure>
    <figure><img src="img/validation.png" alt="Bootstrap y walk-forward"><figcaption>Bootstrap y walk-forward</figcaption></figure>
    <figure><img src="img/dca.png" alt="DCA 10 años"><figcaption>DCA 100 USD/mes · 10 años</figcaption></figure>
  </div>
  {stat_cards}
</section>"""

    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Quant Lab · 20/50/30</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="eyebrow"><span class="dot"></span> Quant Lab · {source_label}</div>
      <h1>20 / 50 / 30 <span>BTC · GLD · SPY · rebalanceo mensual</span></h1>
      <p class="sub">Cartera paper con cierres diarios públicos, costos de 10 bps y sin ejecución real. {track_note} Demo de investigación, no asesoría financiera.</p>
    </div>
    <div class="meta">
      <span class="pill">{pill_label}</span>
      <span>generado {generated}</span>
      <a class="btn" href="dashboard_data.json">JSON</a>
    </div>
  </header>

  <section class="hero card">
    <div>
      <div class="hero-label">Equity</div>
      <div class="hero-value">{money(status['equity'])}</div>
      <div class="hero-sub"><span class="{css_class(metrics['total_return'])}">{pct(metrics['total_return'])}</span> desde {money(initial)} · {metrics['days']:,} días</div>
    </div>
    <div class="hero-side">
      <div><span>Último cierre</span><b>{status.get('last_date') or 'n/a'}</b></div>
      <div><span>Stale</span><b>{stale_text}</b></div>
      <div><span>Próximo rebalanceo</span><b>{status.get('next_rebalance') or 'n/a'}</b></div>
    </div>
  </section>

  <div class="grid kpis">{kpis}</div>

  <section class="section card">
    <div class="card-head"><h2>Curva de equity</h2><span>{equity_note}</span></div>
    <div class="chart" data-chart="equity">{equity_svg}<div class="tip" id="tip"></div></div>
  </section>

  <div class="two">
    <section class="card">
      <div class="card-head"><h2>Drawdown</h2><span>desde el máximo previo</span></div>
      <div class="chart" data-chart="drawdown">{drawdown_svg}<div class="tip"></div></div>
    </section>
    <section class="card">
      <div class="card-head"><h2>Asignación</h2><span>actual vs objetivo</span></div>
      <div class="alloc">{allocation_rows(status)}</div>
      <div class="legend"><span><i style="background:linear-gradient(90deg,#4d7d00,#b6f24a)"></i>actual</span><span><i style="background:#e9f2ea"></i>objetivo</span></div>
    </section>
  </div>

  <div class="two wide">
    <section class="card">
      <div class="card-head"><h2>Retornos mensuales</h2><span>verde positivo · rojo negativo</span></div>
      {heatmap(returns)}
    </section>
    <section class="card">
      <div class="card-head"><h2>Últimos trades</h2><span>rebalanceos</span></div>
      {trades_table(trades, source['source'])}
    </section>
  </div>

  {truth}

  {forward_card}

  {allocation_map}

  {research}

  <footer>
    <p><b>Demo only.</b> Este dashboard se genera desde <code>state/portfolio-paper.sqlite</code> y datos públicos. No hay órdenes, claves ni dinero real. El backtest y el paper trading no garantizan retornos futuros.</p>
    <p><a href="PORTFOLIO_RESULTS.md">Resultados</a> · <a href="PAPER_PORTFOLIO.md">Paper bot</a> · <a href="TRIO_VALIDATION.md">Validación</a> · <a href="../README.md">README</a> · <a href="dashboard_data.json">Datos</a></p>
  </footer>
</div>
<script>window.__SERIES__ = {json.dumps(series_js).replace('</', '<\\/')};</script>
<script>{JS}</script>
</body>
</html>
"""

    data = {
        "generated_at": generated,
        "source": source["source"],
        "mode": status.get("mode"),
        "created_at": status.get("created_at"),
        "forward_days": status.get("forward_days"),
        "name": status.get("name"),
        "last_date": status.get("last_date"),
        "next_rebalance": status.get("next_rebalance"),
        "equity": status.get("equity"),
        "initial_cash": initial,
        "metrics": {k: v for k, v in metrics.items() if k != "drawdown"},
        "weights": status.get("weights"),
        "target": status.get("target"),
        "cash": status.get("cash"),
        "trades": [] if trades is None or trades.empty else trades.tail(50).to_dict("records"),
        "validation": validation,
        "policy": policy,
        "forward": source.get("forward_status"),
    }
    return html, data, metrics


def main():
    source = load_source()
    html, data, metrics = build_html(source)
    html = "\n".join(line.rstrip() for line in html.splitlines()).rstrip() + "\n"
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html)
    OUT_INDEX.write_text(
        '<!doctype html><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="0;url=dashboard.html">'
        '<title>Quant Lab · dashboard</title>'
        '<p>Redirecting to <a href="dashboard.html">dashboard.html</a>…</p>'
    )
    OUT_DATA.write_text(json.dumps(data, indent=2, default=str) + "\n")
    print(f"source: {source['source']}")
    sharpe_text = f"{metrics['sharpe']:.2f}" if metrics["sharpe"] is not None else "n/a"
    print(
        f"equity {money(metrics['equity'] if 'equity' in metrics else source['status']['equity'])} | "
        f"CAGR {pct(metrics['cagr'])} | Sharpe {sharpe_text} | "
        f"DD {pct(metrics['max_dd'])}"
    )
    print(f"-> {OUT_HTML}")
    print(f"-> {OUT_INDEX}")
    print(f"-> {OUT_DATA}")


if __name__ == "__main__":
    main()
