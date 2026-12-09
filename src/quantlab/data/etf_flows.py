"""Manual ETF flow CSV: schema validation and a local provenance manifest.

The raw CSV is maintained by hand from Farside Investors. This module keeps the
same contract as the automated price/macro data: a manifest with source, URL,
rows, range and SHA-256, plus a verifier that can fail on corruption.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

FUNDS = ("IBIT", "FBTC", "BITB", "ARKB", "BTCO", "EZBC", "BRRR", "HODL", "BTCW", "MSBT", "GBTC", "BTC")
SOURCE_URL = "https://farside.co.uk/bitcoin-etf-flow-all-data/"
UNITS = "USD millions"


def checksum(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _number(value) -> float:
    if value is None:
        return np.nan
    if isinstance(value, float) and np.isnan(value):
        return np.nan
    text = str(value).strip().replace(",", "")
    if text in ("", "-", "nan", "None"):
        return np.nan
    negative = text.startswith("(") and text.endswith(")")
    text = text.strip("()")
    try:
        result = float(text)
    except ValueError:
        return np.nan
    return -result if negative else result


def _to_number(series: pd.Series, column: str) -> pd.Series:
    converted = series.map(_number)
    text = series.astype(str).str.strip().str.lower()
    allowed = text.isna() | text.isin(("", "-", "nan", "none", "<na>"))
    bad = (~allowed) & converted.isna()
    if bad.any():
        examples = series[bad].head(3).tolist()
        raise ValueError(f"non-numeric values in {column}: {examples}")
    return converted


def load_csv(path: str | Path) -> pd.DataFrame:
    """Load and validate the manual flow CSV, indexed by date."""
    file = Path(path)
    if not file.exists():
        raise FileNotFoundError(
            f"{file} not found; download the Farside table and copy it there "
            "(see data/external/etf_flows/README.md)"
        )

    frame = pd.read_csv(file)
    frame.columns = [str(c).strip() for c in frame.columns]
    frame = frame.rename(columns={c: "date" for c in frame.columns if c.lower() == "date"})
    if "date" not in frame.columns:
        raise ValueError("flow CSV needs a 'date' column")

    date_text = frame["date"].astype(str).str.strip()
    frame = frame[date_text.str.lower() != "total"].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    if frame["date"].isna().any():
        bad = frame.loc[frame["date"].isna(), "date"].head(3).tolist()
        raise ValueError(f"invalid dates: {bad}")
    if frame["date"].duplicated().any():
        duplicates = frame.loc[frame["date"].duplicated(), "date"].head(3).tolist()
        raise ValueError(f"duplicate dates: {duplicates}")

    for column in frame.columns:
        if column != "date":
            frame[column] = _to_number(frame[column], column)

    present = [c for c in FUNDS if c in frame.columns]
    if not present:
        raise ValueError("flow CSV needs at least one fund column")
    if "Total" not in frame.columns:
        frame["Total"] = frame[present].sum(axis=1, min_count=1)

    frame = frame[frame["Total"].notna()].copy()
    all_funds_missing = frame[present].isna().all(axis=1)
    frame = frame[~(all_funds_missing & frame["Total"].eq(0))]
    if frame.empty:
        raise ValueError("flow CSV has no complete rows")

    return frame.sort_values("date").set_index("date")


def build_manifest(
    path: str | Path,
    frame: pd.DataFrame,
    url: str = SOURCE_URL,
    fetched_at: str | None = None,
) -> dict:
    """Build the provenance manifest for a validated flow frame."""
    if frame.empty:
        raise ValueError("cannot build a manifest for an empty frame")
    present = [c for c in FUNDS if c in frame.columns]
    return {
        "source": "Farside Investors",
        "dataset": "btc_etf_flows",
        "manual": True,
        "url": url,
        "fetched_at": fetched_at or datetime.now(UTC).isoformat(),
        "rows": int(len(frame)),
        "start": str(frame.index.min().date()),
        "end": str(frame.index.max().date()),
        "checksum_sha256": checksum(path),
        "path": Path(path).as_posix(),
        "units": UNITS,
        "funds": present,
    }


def write_manifest(
    path: str | Path,
    manifest_path: str | Path,
    frame: pd.DataFrame | None = None,
    url: str = SOURCE_URL,
) -> dict:
    """Write the manifest next to the manual CSV."""
    if frame is None:
        frame = load_csv(path)
    manifest = build_manifest(path, frame, url=url)
    out = Path(manifest_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def verify(
    path: str | Path,
    manifest_path: str | Path,
    max_age_days: int | None = None,
) -> dict:
    """Verify checksum, rows, range and schema against the manifest."""
    file = Path(path)
    manifest_file = Path(manifest_path)
    if not file.exists():
        if not manifest_file.exists():
            return {"ok": True, "skipped": True, "reason": "ETF flow CSV not present"}
        return {
            "ok": False,
            "reason": "manifest exists but CSV is missing",
            "path": str(file),
            "manifest": str(manifest_file),
        }
    if not manifest_file.exists():
        return {
            "ok": False,
            "reason": "manifest missing; run make etf-flows",
            "path": str(file),
            "manifest": str(manifest_file),
        }

    try:
        manifest = json.loads(manifest_file.read_text())
        frame = load_csv(file)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        return {"ok": False, "reason": str(exc), "path": str(file), "manifest": str(manifest_file)}

    actual = checksum(file)
    errors = []
    if actual != manifest.get("checksum_sha256"):
        errors.append("checksum mismatch")
    if int(manifest.get("rows", -1)) != len(frame):
        errors.append(f"rows: manifest {manifest.get('rows')} vs file {len(frame)}")
    if manifest.get("start") != str(frame.index.min().date()):
        errors.append(f"start: manifest {manifest.get('start')} vs file {frame.index.min().date()}")
    if manifest.get("end") != str(frame.index.max().date()):
        errors.append(f"end: manifest {manifest.get('end')} vs file {frame.index.max().date()}")

    warnings = []
    if max_age_days is not None:
        age = (datetime.now(UTC).date() - frame.index.max().date()).days
        if age > max_age_days:
            warnings.append(f"latest flow is {age} days old (max {max_age_days})")

    return {
        "ok": not errors,
        "skipped": False,
        "reason": "; ".join(errors) if errors else None,
        "path": str(file),
        "manifest": str(manifest_file),
        "rows": int(len(frame)),
        "start": str(frame.index.min().date()),
        "end": str(frame.index.max().date()),
        "checksum": actual,
        "warnings": warnings,
    }
