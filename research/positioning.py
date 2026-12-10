"""BTC positioning: funding, basis, open interest, F&G and liquidations.

Route: external manual data. The fetchable series (funding, spot/perp 8h,
F&G, open interest) are refreshed from public APIs; liquidations are a manual
CSV because the public APIs need a key. Every file gets a local manifest with
source, URL, rows, range and SHA-256.

The regime flags are heuristics, not optimized signals. They are meant to stop
obvious mistakes (crowded long into resistance, crowded short into support,
shorting a deleveraging flush) and to feed the trade journal.
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from quantlab.data.manual import verify, write_manifest

ROOT = Path(".")
FUNDING = Path("data/external/funding_btcusdt.csv")
SPOT = Path("data/external/spot_8h_btcusdt.csv")
PERP = Path("data/external/perp_8h_btcusdt.csv")
FNG = Path("data/external/fear_greed.csv")
OI = Path("data/external/oi_btcusdt.csv")
LIQ = Path("data/external/liquidations_btcusdt.csv")
OUT = Path("research/out/positioning.json")

FUNDING_URL = "https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT"
SPOT_URL = "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=8h"
PERP_URL = "https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=8h"
FNG_URL = "https://api.alternative.me/fng/"
OI_URL = "https://fapi.binance.com/futures/data/openInterestHist?symbol=BTCUSDT&period=1d"

DATASETS = (
    ("funding_btcusdt", FUNDING, FUNDING_URL),
    ("spot_8h_btcusdt", SPOT, SPOT_URL),
    ("perp_8h_btcusdt", PERP, PERP_URL),
    ("fear_greed", FNG, FNG_URL),
    ("oi_btcusdt", OI, OI_URL),
    ("liquidations_btcusdt", LIQ, "manual: Coinglass/exchange export"),
)


def _ms(value: str | pd.Timestamp) -> int:
    return int(pd.Timestamp(value, tz="UTC").timestamp() * 1000)


def _get_json(url: str, params: dict | None = None, attempts: int = 3):
    query = f"?{urllib.parse.urlencode(params)}" if params else ""
    request = urllib.request.Request(
        f"{url}{query}", headers={"User-Agent": "Mozilla/5.0 quant-lab"}
    )
    last = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode())
        except Exception as exc:  # noqa: BLE001 - network boundary
            last = exc
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"request failed: {url}: {last}") from last


def fetch_funding(start_ms: int) -> pd.DataFrame:
    rows = []
    cursor = start_ms
    while True:
        batch = _get_json(
            "https://fapi.binance.com/fapi/v1/fundingRate",
            {"symbol": "BTCUSDT", "startTime": cursor, "limit": 1000},
        )
        if not batch:
            break
        rows.extend(batch)
        cursor = int(batch[-1]["fundingTime"]) + 1
        if len(batch) < 1000:
            break
        time.sleep(0.15)
    if not rows:
        return pd.DataFrame(columns=["fundingTime", "fundingRate", "markPrice", "rateType"])
    return pd.DataFrame(rows).drop_duplicates("fundingTime").sort_values("fundingTime")


def _fetch_klines(base: str, start_ms: int) -> pd.DataFrame:
    rows = []
    cursor = start_ms
    while True:
        batch = _get_json(
            base,
            {"symbol": "BTCUSDT", "interval": "8h", "startTime": cursor, "limit": 1000},
        )
        if not batch:
            break
        rows.extend(batch)
        cursor = int(batch[-1][0]) + 1
        if len(batch) < 1000:
            break
        time.sleep(0.15)
    if not rows:
        return pd.DataFrame(columns=["open_time", "open", "high", "low", "close", "volume"])
    frame = pd.DataFrame(
        [
            {
                "open_time": int(row[0]),
                "open": float(row[1]),
                "high": float(row[2]),
                "low": float(row[3]),
                "close": float(row[4]),
                "volume": float(row[5]),
            }
            for row in rows
        ]
    )
    return frame.drop_duplicates("open_time").sort_values("open_time")


def fetch_fng() -> pd.DataFrame:
    payload = _get_json(FNG_URL, {"limit": 0})
    rows = [
        {
            "date": datetime.fromtimestamp(int(item["timestamp"]), UTC).date().isoformat(),
            "fng": int(item["value"]),
            "classification": item["value_classification"],
        }
        for item in payload.get("data", [])
    ]
    if not rows:
        raise RuntimeError("F&G returned no rows")
    return pd.DataFrame(rows).drop_duplicates("date").sort_values("date")


def fetch_oi() -> pd.DataFrame:
    payload = _get_json(
        "https://fapi.binance.com/futures/data/openInterestHist",
        {"symbol": "BTCUSDT", "period": "1d", "limit": 500},
    )
    if not payload:
        raise RuntimeError("Binance returned no open interest")
    frame = pd.DataFrame(
        [
            {
                "date": datetime.fromtimestamp(int(item["timestamp"]) / 1000, UTC).date().isoformat(),
                "open_interest": float(item["sumOpenInterest"]),
                "open_interest_value": float(item["sumOpenInterestValue"]),
            }
            for item in payload
        ]
    )
    return frame.drop_duplicates("date").sort_values("date")


def _merge(path: Path, frame: pd.DataFrame, key: str) -> pd.DataFrame:
    if path.exists() and path.stat().st_size > 0:
        old = pd.read_csv(path)
        frame = pd.concat([old, frame], ignore_index=True)
    frame = frame.drop_duplicates(key, keep="last").sort_values(key).reset_index(drop=True)
    return frame


def _range(frame: pd.DataFrame, column: str | None = None, unit: str | None = None) -> tuple[str, str]:
    if column is None:
        dates = pd.to_datetime(frame.index)
    else:
        dates = pd.to_datetime(frame[column], unit=unit) if unit else pd.to_datetime(frame[column])
    return str(dates.min().date()), str(dates.max().date())


def refresh() -> None:
    if FUNDING.exists():
        start = int(pd.read_csv(FUNDING)["fundingTime"].max()) + 1
    else:
        start = _ms("2019-09-01")
    funding = _merge(FUNDING, fetch_funding(start), "fundingTime")
    funding.to_csv(FUNDING, index=False)
    start, end = _range(funding, "fundingTime", "ms")
    write_manifest(
        ROOT, "funding_btcusdt", FUNDING,
        source="Binance USD-M futures funding", url=FUNDING_URL,
        rows=len(funding), start=start, end=end,
        extra={"frequency": "8h", "units": "fraction per 8h"},
    )
    print(f"funding: {len(funding)} rows -> {end}")

    for path, name, base, default_start in (
        (SPOT, "spot_8h_btcusdt", "https://api.binance.com/api/v3/klines", "2019-01-01"),
        (PERP, "perp_8h_btcusdt", "https://fapi.binance.com/fapi/v1/klines", "2019-09-01"),
    ):
        start_ms = int(pd.read_csv(path)["open_time"].max()) + 1 if path.exists() else _ms(default_start)
        frame = _merge(path, _fetch_klines(base, start_ms), "open_time")
        frame.to_csv(path, index=False)
        start, end = _range(frame, "open_time", "ms")
        write_manifest(
            ROOT, name, path,
            source="Binance spot/futures klines", url=base,
            rows=len(frame), start=start, end=end,
            extra={"frequency": "8h", "units": "USD"},
        )
        print(f"{name}: {len(frame)} rows -> {end}")

    fng = fetch_fng()
    fng.to_csv(FNG, index=False)
    start, end = _range(fng, "date")
    write_manifest(
        ROOT, "fear_greed", FNG,
        source="Alternative.me Fear & Greed", url=FNG_URL,
        rows=len(fng), start=start, end=end,
        extra={"frequency": "daily", "units": "0-100"},
    )
    print(f"fear_greed: {len(fng)} rows -> {end}")

    oi = _merge(OI, fetch_oi(), "date")
    oi.to_csv(OI, index=False)
    start, end = _range(oi, "date")
    write_manifest(
        ROOT, "oi_btcusdt", OI,
        source="Binance open interest (USD-M)", url=OI_URL,
        rows=len(oi), start=start, end=end,
        extra={"frequency": "daily", "units": "BTC and USD"},
    )
    print(f"oi: {len(oi)} rows -> {end}")


def check() -> int:
    results = []
    for name, path, _url in DATASETS:
        results.append(verify(ROOT, name, path))
    bad = [result for result in results if not result["ok"]]
    for result in results:
        status = "SKIP" if result.get("skipped") else ("OK" if result["ok"] else "FAIL")
        print(f"{status:4} {result['dataset']}: {result.get('reason') or result.get('path')}")
    return 1 if bad else 0


def load_funding(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    frame["time"] = pd.to_datetime(frame["fundingTime"], unit="ms", utc=True)
    frame = frame.drop_duplicates("time").set_index("time").sort_index()
    frame["rate"] = pd.to_numeric(frame["fundingRate"], errors="coerce")
    return frame.dropna(subset=["rate"])


def load_basis(spot_path: Path, perp_path: Path, funding: pd.DataFrame) -> pd.DataFrame:
    spot = pd.read_csv(spot_path)
    perp = pd.read_csv(perp_path)
    spot["time"] = pd.to_datetime(spot["open_time"], unit="ms", utc=True) + pd.Timedelta(hours=8)
    perp["time"] = pd.to_datetime(perp["open_time"], unit="ms", utc=True) + pd.Timedelta(hours=8)
    spot = spot.set_index("time")["close"]
    perp = perp.set_index("time")["close"]
    frame = pd.DataFrame({"spot": spot, "perp": perp}).dropna()
    frame["basis"] = frame["perp"] / frame["spot"] - 1.0
    frame["funding"] = funding["rate"].reindex(frame.index).ffill()
    return frame[frame.index <= pd.Timestamp.now(tz="UTC")]


def load_fng(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None)
    frame = frame.drop_duplicates("date").set_index("date").sort_index()
    frame["fng"] = pd.to_numeric(frame["fng"], errors="coerce")
    return frame.dropna(subset=["fng"])


def load_oi(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None)
    frame = frame.drop_duplicates("date").set_index("date").sort_index()
    for column in ("open_interest", "open_interest_value"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    return frame.dropna(subset=["open_interest"])


def load_liquidations(path: Path) -> pd.DataFrame | None:
    if not path.exists() or path.stat().st_size == 0:
        return None
    frame = pd.read_csv(path)
    if frame.empty or "date" not in frame.columns:
        return None
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None)
    frame = frame.drop_duplicates("date").set_index("date").sort_index()
    for column in ("long_usd", "short_usd"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0.0)
    return frame


def _pct(series: pd.Series, value: float) -> float | None:
    values = series.dropna()
    if values.empty or pd.isna(value):
        return None
    return float((values <= value).mean())


def _change(series: pd.Series, periods: int) -> float | None:
    if len(series) <= periods:
        return None
    return float(series.iloc[-1] / series.iloc[-1 - periods] - 1.0)


def compute_flags(
    *,
    funding_30d: float,
    oi_pct: float | None = None,
    oi_change_7d: float | None = None,
    liq: bool = False,
    fng: float | None = None,
    basis_bp: float,
    basis_pct: float | None = None,
) -> dict:
    flags = {}
    if oi_pct is not None:
        flags["crowded_long"] = bool(funding_30d > 20 and oi_pct >= 0.80)
        flags["crowded_short"] = bool(funding_30d < -10 and oi_pct >= 0.80)
        flags["deleveraging"] = bool(
            oi_change_7d is not None and oi_change_7d < -10 and liq
        )
    if fng is not None:
        flags["extreme_fear"] = bool(fng <= 20)
        flags["extreme_greed"] = bool(fng >= 80)
    flags["negative_basis"] = bool(basis_bp < 0)
    flags["hot_basis"] = bool(basis_pct is not None and basis_pct >= 0.90)
    return flags


def context_asof(
    funding: pd.DataFrame,
    basis: pd.DataFrame,
    fng: pd.DataFrame | None,
    oi: pd.DataFrame | None,
    when,
    daily_lag_days: int = 0,
) -> dict:
    """Positioning context known at ``when`` (daily series can lag by N days)."""
    cutoff = pd.Timestamp(when)
    if cutoff.tzinfo is not None:
        cutoff = cutoff.tz_localize(None)
    daily_cutoff = cutoff.normalize() - pd.Timedelta(days=daily_lag_days)

    def naive(frame: pd.DataFrame | None) -> pd.DataFrame | None:
        if frame is None:
            return None
        out = frame.copy()
        if out.index.tz is not None:
            out.index = out.index.tz_localize(None)
        return out

    f = naive(funding)
    b = naive(basis)
    o = naive(oi)
    g = naive(fng)
    f = f[f.index <= cutoff]
    b = b[b.index <= cutoff]
    if f.empty or b.empty:
        return {
            "positioning_date": None,
            "funding_30d_ann_pct": None,
            "basis_bp": None,
            "oi_pct_30d": None,
            "fng": None,
            "context_flags": "",
        }

    funding_30d = float(f["rate"].tail(90).mean() * 3 * 365 * 100)
    basis_bp = float(b["basis"].iloc[-1] * 1e4)
    basis_pct = _pct(b["basis"].tail(3 * 365), b["basis"].iloc[-1])
    oi_pct = None
    oi_change_7d = None
    o = o[o.index <= daily_cutoff] if o is not None else None
    if o is not None and not o.empty:
        oi_pct = _pct(o["open_interest"].tail(30), o["open_interest"].iloc[-1])
        oi_change_7d = _change(o["open_interest"], 7)
        if oi_change_7d is not None:
            oi_change_7d *= 100
    g = g[g.index <= daily_cutoff] if g is not None else None
    fng_last = float(g["fng"].iloc[-1]) if g is not None and not g.empty else None

    flags = compute_flags(
        funding_30d=funding_30d,
        oi_pct=oi_pct,
        oi_change_7d=oi_change_7d,
        liq=False,
        fng=fng_last,
        basis_bp=basis_bp,
        basis_pct=basis_pct,
    )
    dates = [f.index.max(), b.index.max()]
    if o is not None and not o.empty:
        dates.append(o.index.max())
    if g is not None and not g.empty:
        dates.append(g.index.max())
    return {
        "positioning_date": str(max(dates).date()),
        "funding_30d_ann_pct": funding_30d,
        "basis_bp": basis_bp,
        "oi_pct_30d": oi_pct * 100 if oi_pct is not None else None,
        "fng": fng_last,
        "context_flags": ";".join(sorted(name for name, active in flags.items() if active)),
    }


def analyze() -> dict:
    funding = load_funding(FUNDING)
    rate = funding["rate"]
    basis = load_basis(SPOT, PERP, funding)
    fng = load_fng(FNG) if FNG.exists() else None
    oi = load_oi(OI) if OI.exists() else None
    liq = load_liquidations(LIQ)

    funding_ann = float(rate.iloc[-1] * 3 * 365 * 100)
    funding_7d = float(rate.tail(21).mean() * 3 * 365 * 100)
    funding_30d = float(rate.tail(90).mean() * 3 * 365 * 100)
    basis_bp = float(basis["basis"].iloc[-1] * 1e4)
    basis_7d = float(basis["basis"].tail(21).mean() * 1e4)
    basis_30d = float(basis["basis"].tail(90).mean() * 1e4)

    report = {
        "as_of": str(max(basis.index.max(), funding.index.max()).date()),
        "funding": {
            "last_annualized_pct": funding_ann,
            "mean_7d_annualized_pct": funding_7d,
            "mean_30d_annualized_pct": funding_30d,
            "percentile_1y": _pct(rate.tail(3 * 365), rate.iloc[-1]),
        },
        "basis": {
            "last_bp": basis_bp,
            "mean_7d_bp": basis_7d,
            "mean_30d_bp": basis_30d,
            "percentile_1y": _pct(basis["basis"].tail(3 * 365), basis["basis"].iloc[-1]),
        },
    }

    if oi is not None:
        change_7d = _change(oi["open_interest"], 7)
        change_30d = _change(oi["open_interest"], 30)
        report["open_interest"] = {
            "last": float(oi["open_interest"].iloc[-1]),
            "value_usd": float(oi["open_interest_value"].iloc[-1]),
            "change_7d_pct": change_7d * 100 if change_7d is not None else None,
            "change_30d_pct": change_30d * 100 if change_30d is not None else None,
            "percentile_30d": _pct(oi["open_interest"].tail(30), oi["open_interest"].iloc[-1]),
            "window_days": int(min(len(oi), 30)),
        }
    if fng is not None:
        report["fear_greed"] = {
            "last": int(fng["fng"].iloc[-1]),
            "classification": str(fng["classification"].iloc[-1]) if "classification" in fng else None,
            "mean_7d": float(fng["fng"].tail(7).mean()),
            "percentile_1y": _pct(fng["fng"].tail(365), fng["fng"].iloc[-1]),
        }
    if liq is not None:
        total_7d = liq[["long_usd", "short_usd"]].tail(7).sum()
        report["liquidations"] = {
            "last_date": str(liq.index.max().date()),
            "long_7d_usd_m": float(total_7d["long_usd"]),
            "short_7d_usd_m": float(total_7d["short_usd"]),
            "long_share_7d": float(total_7d["long_usd"] / total_7d.sum()) if total_7d.sum() else None,
        }

    oi_pct = report["open_interest"]["percentile_30d"] if "open_interest" in report else None
    oi_change = report["open_interest"]["change_7d_pct"] if "open_interest" in report else None
    fng_last = float(fng["fng"].iloc[-1]) if fng is not None else None
    report["flags"] = compute_flags(
        funding_30d=funding_30d,
        oi_pct=oi_pct,
        oi_change_7d=oi_change,
        liq=liq is not None,
        fng=fng_last,
        basis_bp=basis_bp,
        basis_pct=report["basis"]["percentile_1y"],
    )
    report["caveats"] = [
        "Heuristic thresholds, not optimized signals.",
        "Funding/basis/OI are exchange-specific and can be revised.",
        "Liquidations are manual and optional; absent means the flag is unavailable.",
    ]
    return report


def _pct_text(value: float | None) -> str:
    return f"{value:+.1f}%" if value is not None else "n/a"


def print_report(report: dict) -> None:
    funding = report["funding"]
    basis = report["basis"]
    print(f"BTC positioning — as of {report['as_of']}")
    print(
        f"Funding: last {funding['last_annualized_pct']:+.1f}% ann, "
        f"7d {funding['mean_7d_annualized_pct']:+.1f}%, "
        f"30d {funding['mean_30d_annualized_pct']:+.1f}%"
    )
    print(
        f"Basis: {basis['last_bp']:+.1f} bp, "
        f"7d {basis['mean_7d_bp']:+.1f} bp, "
        f"30d {basis['mean_30d_bp']:+.1f} bp"
    )
    if "open_interest" in report:
        oi = report["open_interest"]
        print(
            f"OI: {oi['last']:,.0f} BTC (${oi['value_usd'] / 1e9:,.2f}b), "
            f"7d {_pct_text(oi['change_7d_pct'])}, 30d {_pct_text(oi['change_30d_pct'])}"
        )
    if "fear_greed" in report:
        fng = report["fear_greed"]
        print(f"F&G: {fng['last']} ({fng['classification']}), 7d mean {fng['mean_7d']:.0f}")
    if "liquidations" in report:
        liq = report["liquidations"]
        print(
            f"Liquidations 7d: long ${liq['long_7d_usd_m']:,.1f}m / "
            f"short ${liq['short_7d_usd_m']:,.1f}m"
        )
    active = [name for name, value in report["flags"].items() if value]
    print("Flags: " + (", ".join(active) if active else "none"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="fetch public series and write manifests")
    parser.add_argument("--check", action="store_true", help="verify the external manifests")
    parser.add_argument("--out", default=str(OUT))
    args = parser.parse_args()

    if args.refresh:
        refresh()
        return
    if args.check:
        raise SystemExit(check())

    report = analyze()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print_report(report)
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
