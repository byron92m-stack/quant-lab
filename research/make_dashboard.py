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

import base64
import hashlib
import html
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "research"))

from btc_pairs import simulate  # noqa: E402
from quantlab.portfolio.backtest import load_prices  # noqa: E402
from quantlab.portfolio.snapshot import (  # noqa: E402
    DashboardSnapshot,
    load_snapshot,
    monthly_returns,
    research_cards,
    snapshot_metrics,
)
from quantlab.portfolio.target import TARGET_ID, TARGET_NAME, TARGET_WEIGHTS  # noqa: E402

OUT_HTML = ROOT / "docs/dashboard.html"
OUT_INDEX = ROOT / "docs/index.html"
OUT_DATA = ROOT / "docs/dashboard_data.json"
MAX_POINTS = 640


# --------------------------------------------------------------------------- fallback
def _fallback_snapshot(config, root):
    prices = load_prices(
        str(root / "data/processed/prices_daily.parquet"),
        ["BTCUSDT", "GLD", "SPY", "TLT"],
    )
    returns = simulate(prices, TARGET_WEIGHTS, 10.0)
    initial = float(config.get("initial_cash", 10000.0))
    equity = (1 + returns).cumprod() * initial
    weights = {k: float(v) for k, v in config["weights"].items()}
    status = {
        "name": config.get("name", TARGET_ID),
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
    }
    return DashboardSnapshot(
        source="backtest",
        config=config,
        status=status,
        equity=equity,
        trades=pd.DataFrame(),
        initial=initial,
    )


# --------------------------------------------------------------------------- format
def _esc(value):
    return html.escape(str(value), quote=True)


def _now():
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        return datetime.fromtimestamp(int(epoch), UTC)
    return datetime.now(UTC)


def _script_json(value):
    # Prevent a literal </script> inside embedded JSON from closing the tag.
    return json.dumps(value).replace("</", "<\\/")


def _script_hashes(*scripts):
    return [base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() for s in scripts]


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
  <div class="alloc-name">{_esc(asset.replace('USDT',''))}</div>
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
        return "<p class='muted'>No monthly history.</p>"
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
        note = "Backtest preview: no bot trades." if source == "backtest" else "No trades yet."
        return f"<p class='muted'>{note}</p>"
    recent = trades.tail(10).iloc[::-1]
    rows = []
    for _, row in recent.iterrows():
        side = str(row["side"])
        cls = "buy" if side == "buy" else "sell"
        rows.append(
            f"""<tr>
  <td>{_esc(row['date'])}</td>
  <td>{_esc(str(row['asset']).replace('USDT',''))}</td>
  <td><span class="badge {cls}">{_esc(side)}</span></td>
  <td class="num">{money(float(row['notional']), compact=True)}</td>
  <td class="num">{money(float(row['price']), compact=True)}</td>
</tr>"""
        )
    return f"""
<table class="trades">
  <thead><tr><th>Date</th><th>Asset</th><th>Side</th><th>Notional</th><th>Price</th></tr></thead>
  <tbody>{''.join(rows)}</tbody>
</table>"""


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
      tip.replaceChildren();
      const label = document.createElement('b');
      label.textContent = String(s.labels[i]);
      const date = document.createElement('span');
      date.textContent = String(s.dates[i]);
      tip.append(label, date);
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


def build_html(snapshot, cards, *, generated_at=None):
    status = snapshot.status
    equity = snapshot.equity
    initial = snapshot.initial
    if equity.empty:
        equity = pd.Series([initial], index=[pd.Timestamp.today().normalize()])
    metrics = snapshot_metrics(snapshot)
    drawdown = metrics["drawdown"]
    returns = monthly_returns(equity)
    validation = cards.get("validation")
    attribution = cards.get("attribution")
    pbo = cards.get("pbo")
    policy = cards.get("policy")
    generated = (generated_at or _now()).strftime("%Y-%m-%d %H:%M UTC")

    idx = _indices(len(equity))
    eq_values = [float(equity.iloc[i]) for i in idx]
    eq_dates = [equity.index[i].strftime("%Y-%m-%d") for i in idx]
    dd_values = [float(drawdown.iloc[i]) for i in idx]

    equity_note = (
        "Forward track just started · updates with each close"
        if len(equity) < 5
        else "hover for details"
    )
    if len(equity) >= 5:
        equity_svg = _line(eq_values, eq_dates, gid="eq", color="#76b900")
        drawdown_svg = _line(dd_values, eq_dates, gid="dd", color="#ff5a5a", zero=True, kind="pct")
    else:
        equity_svg = (
            f'<div class="chart-empty">Forward track started on '
            f'{_esc(status.get("start_date"))} with {money(initial)}. '
            f'The curve fills as daily closes arrive.</div>'
        )
        drawdown_svg = '<div class="chart-empty">No drawdown history yet.</div>'
    eq_labels = [money(v, compact=False) for v in eq_values]
    dd_labels = [pct(v, 2) for v in dd_values]
    series_js = {
        "equity": {"dates": eq_dates, "values": eq_values, "labels": eq_labels},
        "drawdown": {"dates": eq_dates, "values": dd_values, "labels": dd_labels},
    }
    series_script = f"window.__SERIES__ = {_script_json(series_js)};"
    script_hashes = " ".join(
        f"'sha256-{value}'" for value in _script_hashes(series_script, JS)
    )
    csp = (
        "default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'; "
        f"script-src {script_hashes}; "
        "base-uri 'none'; form-action 'none'; connect-src 'none'"
    )

    if snapshot.source in {"paper", "backfill"}:
        mode = status.get("mode", "forward")
        created = (status.get("created_at") or "")[:10]
        start_year = (status.get("start_date") or "")[:4]
        last_year = (status.get("last_date") or "")[:4]
        if mode == "backfill" or snapshot.source == "backfill":
            source_label = f"Research backfill {start_year}–{last_year}"
            track_note = f"Research backfill {start_year}–{last_year}."
            pill_label = "RESEARCH · BACKFILL"
        else:
            forward_since = status.get("start_date") or created
            source_label = f"Paper forward · since {forward_since}"
            track_note = f"Forward track since {forward_since}."
            pill_label = "PAPER · FORWARD"
    else:
        source_label = "Backtest preview"
        track_note = "Backtest preview; not the paper bot."
        pill_label = "BACKTEST"
    stale = status.get("stale_days")
    is_backfill = status.get("mode") == "backfill" or snapshot.source == "backfill"
    if is_backfill:
        stale_label = "As of"
        stale_text = status.get("last_date") or "n/a"
    else:
        stale_label = "Stale"
        stale_text = "n/a" if stale is None else f"{stale}d"
    trades = snapshot.trades
    trades_count = 0 if trades is None or trades.empty else len(trades)

    kpis = "".join(
        [
            kpi_card("CAGR", pct(metrics["cagr"]), "since inception", css_class(metrics["cagr"])),
            kpi_card(
                "Sharpe",
                f"{metrics['sharpe']:.2f}" if metrics["sharpe"] is not None else "n/a",
                "annualized daily",
            ),
            kpi_card("Max drawdown", pct(metrics["max_dd"]), "worst drawdown", "neg"),
            kpi_card("Volatility", pct(metrics["vol"], 1, False), "annualized"),
            kpi_card("Calmar", f"{metrics['calmar']:.2f}" if metrics["calmar"] is not None else "n/a", "CAGR / |DD|"),
            kpi_card("Trades", str(trades_count), "rebalances executed"),
        ]
    )

    stat_cards = ""
    if validation:
        stat_cards = f"""
<div class="stat-row">
  <div class="stat"><div class="l">Bootstrap · CAGR &gt; 10%</div><div class="v pos">{pct(validation['p_cagr_10'],0,False)}</div></div>
  <div class="stat"><div class="l">Bootstrap · DD worse than -30%</div><div class="v neg">{pct(validation['p_dd_30'],0,False)}</div></div>
  <div class="stat"><div class="l">Bootstrap · DD worse than -40%</div><div class="v neg">{pct(validation['p_dd_40'],0,False)}</div></div>
  <div class="stat"><div class="l">OOS fixed vs reselection</div><div class="v">{pct(validation['fixed_oos'],1)} <span class="muted">/ {pct(validation['wf_oos'],1)}</span></div></div>
</div>"""

    policy_note = ""
    if policy:
        bf, bh = policy["best_full"], policy["best_holdout"]
        policy_note = (
            f'<p class="sub" style="margin:8px 0 0">Max Sharpe rebalanced: '
            f'<b>{_esc(policy["best_name"])}</b> · {pct(bf["cagr"],1)} / {bf["sharpe"]:.2f}, '
            f'holdout {pct(bh["cagr"],1)} / {bh["sharpe"]:.2f}. '
            f'0/55/45 without BTC: holdout {pct(policy["no_btc_holdout"]["cagr"],1)} / '
            f'{policy["no_btc_holdout"]["sharpe"]:.2f}. {TARGET_NAME} is not the OOS optimum.</p>'
        )

    allocation_map = """
<section class="section card">
  <div class="card-head"><h2>Allocation map</h2><span>BTC × GLD · SPY = rest · 5% steps</span></div>
  <div class="research-grid">
    <figure><img src="img/grid_dd.png" alt="Max drawdown map"><figcaption>Max DD · green = lower drawdown</figcaption></figure>
    <figure><img src="img/grid_sharpe.png" alt="Sharpe map"><figcaption>Sharpe full</figcaption></figure>
    <figure><img src="img/grid_holdout.png" alt="OOS Sharpe map"><figcaption>Sharpe OOS 2025-26</figcaption></figure>
  </div>
</section>"""

    truth = ""
    if attribution and pbo:
        oos = attribution["oos"]
        trio = oos[f"{TARGET_NAME} rebalanced"]
        spy = oos["100% SPY"]
        gld = oos["100% GLD"]
        pbo_range = (
            f"{pbo['pbo_min']:.2f}–{pbo['pbo_max']:.2f}"
            if pbo.get("pbo_min") is not None
            else f"{pbo['pbo8']:.2f}"
        )
        truth = f"""
<section class="section card">
  <div class="card-head"><h2>Honest reading</h2><span>what the full sample does not say</span></div>
  <div class="stat-row">
    <div class="stat"><div class="l">Rebalance vs buy &amp; hold</div><div class="v pos">{pct(attribution['premium_cagr'],1)}</div></div>
    <div class="stat"><div class="l">OOS 2025-26 · trio</div><div class="v">{pct(trio['cagr'],1)} <span class="muted">/ {trio['sharpe']:.2f}</span></div></div>
    <div class="stat"><div class="l">OOS 2025-26 · SPY</div><div class="v pos">{pct(spy['cagr'],1)} <span class="muted">/ {spy['sharpe']:.2f}</span></div></div>
    <div class="stat"><div class="l">PBO · rank OOS</div><div class="v neg">{pbo_range} · {pbo['rank']}/{pbo['n']}</div></div>
  </div>
  <p class="sub" style="margin:12px 0 0">The 17% is <b>in-sample</b>, and a meaningful part is rebalancing premium. In 2025-26 the trio did {pct(trio['cagr'],1)} / Sharpe {trio['sharpe']:.2f}; SPY did {pct(spy['cagr'],1)} / {spy['sharpe']:.2f} and gold {pct(gld['cagr'],1)} / {gld['sharpe']:.2f}. The weight selection has PBO ≈ {pbo_range}. It is not demonstrated alpha.</p>
  {policy_note}
</section>"""

    research = ""
    if validation:
        research = f"""
<section class="section card">
  <div class="card-head"><h2>Research validation</h2><span>walk-forward · bootstrap · sensitivity</span></div>
  <div class="research-grid">
    <figure><img src="img/frontier.png" alt="Risk-return frontier"><figcaption>Trio risk-return frontier</figcaption></figure>
    <figure><img src="img/validation.png" alt="Bootstrap and walk-forward"><figcaption>Bootstrap and walk-forward</figcaption></figure>
    <figure><img src="img/dca.png" alt="DCA 10 years"><figcaption>DCA $100/month · 10 years</figcaption></figure>
  </div>
  {stat_cards}
</section>"""

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<meta http-equiv="Content-Security-Policy" content="{csp}"/>
<title>Quant Lab · {TARGET_NAME}</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="eyebrow"><span class="dot"></span> Quant Lab · {_esc(source_label)}</div>
      <h1>{TARGET_NAME.replace("/", " / ")} <span>BTC · GLD · SPY · monthly rebalance</span></h1>
      <p class="sub">Paper portfolio with public daily closes, 10 bps costs, and no real execution. {_esc(track_note)} Research demo, not financial advice.</p>
    </div>
    <div class="meta">
      <span class="pill">{_esc(pill_label)}</span>
      <span>generated {generated}</span>
      <a class="btn" href="dashboard_data.json">JSON</a>
    </div>
  </header>

  <section class="hero card">
    <div>
      <div class="hero-label">Equity</div>
      <div class="hero-value">{money(status['equity'])}</div>
      <div class="hero-sub"><span class="{css_class(metrics['total_return'])}">{pct(metrics['total_return'])}</span> since {money(initial)} · {metrics['days']:,} days</div>
    </div>
    <div class="hero-side">
      <div><span>Last close</span><b>{_esc(status.get('last_date') or 'n/a')}</b></div>
      <div><span>{_esc(stale_label)}</span><b>{_esc(stale_text)}</b></div>
      <div><span>Next rebalance</span><b>{_esc(status.get('next_rebalance') or 'n/a')}</b></div>
    </div>
  </section>

  <div class="grid kpis">{kpis}</div>

  <section class="section card">
    <div class="card-head"><h2>Equity curve</h2><span>{equity_note}</span></div>
    <div class="chart" data-chart="equity">{equity_svg}<div class="tip" id="tip"></div></div>
  </section>

  <div class="two">
    <section class="card">
      <div class="card-head"><h2>Drawdown</h2><span>from the previous peak</span></div>
      <div class="chart" data-chart="drawdown">{drawdown_svg}<div class="tip"></div></div>
    </section>
    <section class="card">
      <div class="card-head"><h2>Allocation</h2><span>current vs target</span></div>
      <div class="alloc">{allocation_rows(status)}</div>
      <div class="legend"><span><i style="background:linear-gradient(90deg,#4d7d00,#b6f24a)"></i>current</span><span><i style="background:#e9f2ea"></i>target</span></div>
    </section>
  </div>

  <div class="two wide">
    <section class="card">
      <div class="card-head"><h2>Monthly returns</h2><span>green positive · red negative</span></div>
      {heatmap(returns)}
    </section>
    <section class="card">
      <div class="card-head"><h2>Latest trades</h2><span>rebalances</span></div>
      {trades_table(trades, snapshot.source)}
    </section>
  </div>

  {truth}

  {allocation_map}

  {research}

  <footer>
    <p><b>Demo only.</b> This dashboard is generated from <code>state/portfolio-paper.sqlite</code> and public data. There are no orders, keys, or real money. Backtests and paper trading do not guarantee future returns.</p>
    <p><a href="PORTFOLIO_RESULTS.md">Results</a> · <a href="PAPER_PORTFOLIO.md">Paper bot</a> · <a href="TRIO_VALIDATION.md">Validation</a> · <a href="../README.md">README</a> · <a href="dashboard_data.json">Data</a></p>
  </footer>
</div>
<script>{series_script}</script>
<script>{JS}</script>
</body>
</html>
"""

    data = {
        "generated_at": generated,
        "source": snapshot.source,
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
    }
    return html, data, metrics


def main():
    snapshot = load_snapshot("auto", root=ROOT, fallback_loader=_fallback_snapshot)
    if snapshot is None:
        raise SystemExit("dashboard: no paper/backfill data and no fallback prices")
    cards = research_cards(ROOT)
    if cards["missing"]:
        print("WARN dashboard: missing research summaries:", ", ".join(cards["missing"]))
    html, data, metrics = build_html(snapshot, cards)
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
    print(f"source: {snapshot.source}")
    sharpe_text = f"{metrics['sharpe']:.2f}" if metrics["sharpe"] is not None else "n/a"
    print(
        f"equity {money(snapshot.status['equity'])} | "
        f"CAGR {pct(metrics['cagr'])} | Sharpe {sharpe_text} | "
        f"DD {pct(metrics['max_dd'])}"
    )
    print(f"-> {OUT_HTML}")
    print(f"-> {OUT_INDEX}")
    print(f"-> {OUT_DATA}")


if __name__ == "__main__":
    main()
