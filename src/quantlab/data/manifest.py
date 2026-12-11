"""Single manifest implementation: checksum, atomic write, verify.

Adapters keep their own JSON shapes and public APIs; this module owns the
mechanics so price/macro, manual external data and ETF flows share one contract.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Callable, Mapping

import pandas as pd


class ManifestError(Exception):
    """Manifest unreadable or structurally invalid."""


def checksum(path: str | Path) -> str:
    """SHA-256 hex digest, chunked at 1 MiB."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read(manifest_path: str | Path) -> dict:
    """Parse a manifest. The only JSON load for manifest files."""
    try:
        text = Path(manifest_path).read_text()
    except OSError as exc:
        raise ManifestError(f"invalid manifest: {exc}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ManifestError(f"invalid manifest: {exc.msg}") from exc
    if not isinstance(data, dict):
        raise ManifestError("invalid manifest: expected a JSON object")
    if "path" not in data:
        raise ManifestError("invalid manifest: missing path")
    return data


def _result(
    *,
    ok: bool,
    skipped: bool = False,
    reason: str | None = None,
    manifest: str,
    path: str | None,
    checksum_value: str | None = None,
    expected: str | None = None,
    actual: str | None = None,
    rows: int | None = None,
    start: str | None = None,
    end: str | None = None,
    warnings: list[str] | None = None,
) -> dict:
    return {
        "ok": ok,
        "skipped": skipped,
        "reason": reason,
        "manifest": manifest,
        "path": path,
        "checksum": checksum_value,
        "expected": expected,
        "actual": actual,
        "rows": rows,
        "start": start,
        "end": end,
        "warnings": warnings or [],
    }


def write(
    manifest_path: str | Path,
    data_path: str | Path,
    manifest: Mapping[str, Any],
    *,
    fetched_at: str | None = None,
) -> dict:
    """Write a manifest atomically, overwriting the checksum from the data file."""
    data = dict(manifest)
    if not data.get("path"):
        raise ValueError("manifest needs path")
    if "rows" not in data or data["rows"] is None:
        raise ValueError("manifest needs rows")
    if not data.get("fetched_at"):
        data["fetched_at"] = fetched_at or datetime.now(UTC).isoformat()
    # The file is the source of truth, not a stale checksum in the adapter.
    data["checksum_sha256"] = checksum(data_path)

    out = Path(manifest_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, indent=2) + "\n"
    handle, temp_name = tempfile.mkstemp(
        dir=out.parent, prefix=f"{out.name}.", suffix=".tmp", text=True
    )
    try:
        with os.fdopen(handle, "w") as stream:
            stream.write(payload)
        os.replace(temp_name, out)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise
    return data


def verify(
    data_path: str | Path,
    manifest_path: str | Path,
    *,
    loader: Callable[[Path], Any] | None = None,
    missing_data_ok: bool = False,
    missing_data_reason: str = "missing data",
    missing_manifest_reason: str = "manifest missing",
    missing_both_reason: str = "data not present",
    reject_empty: bool = False,
    max_age_days: int | None = None,
) -> dict:
    """Verify checksum, size, optional rows/range and age. Never raises on bad JSON."""
    file = Path(data_path)
    manifest_file = Path(manifest_path)

    if not file.exists():
        if not manifest_file.exists():
            return _result(
                ok=bool(missing_data_ok),
                skipped=bool(missing_data_ok),
                reason=missing_both_reason,
                manifest=str(manifest_file),
                path=str(file),
            )
        return _result(
            ok=False,
            reason=missing_data_reason,
            manifest=str(manifest_file),
            path=str(file),
        )

    if not manifest_file.exists():
        return _result(
            ok=False,
            reason=missing_manifest_reason,
            manifest=str(manifest_file),
            path=str(file),
        )

    try:
        data = read(manifest_file)
    except ManifestError as exc:
        return _result(
            ok=False,
            reason=str(exc),
            manifest=str(manifest_file),
            path=str(file),
        )

    actual = checksum(file)
    expected = data.get("checksum_sha256")
    errors: list[str] = []
    if not expected:
        errors.append("missing checksum_sha256")
    elif actual != expected:
        errors.append("checksum mismatch")
    if reject_empty and file.stat().st_size == 0:
        errors.append("empty file")

    rows = data.get("rows")
    start = data.get("start")
    end = data.get("end")
    if loader is not None:
        try:
            frame = loader(file)
        except Exception as exc:  # noqa: BLE001 - loader boundary
            errors.append(f"loader failed: {exc}")
        else:
            rows = len(frame)
            if rows:
                index = frame.index
                start = str(pd.Timestamp(index.min()).date())
                end = str(pd.Timestamp(index.max()).date())
            else:
                start = end = None
            if data.get("rows") != rows:
                errors.append(f"rows: manifest {data.get('rows')} vs file {rows}")
            if data.get("start") != start:
                errors.append(f"start: manifest {data.get('start')} vs file {start}")
            if data.get("end") != end:
                errors.append(f"end: manifest {data.get('end')} vs file {end}")

    warnings: list[str] = []
    if max_age_days is not None and end is not None:
        age = (datetime.now(UTC).date() - pd.Timestamp(end).date()).days
        if age > max_age_days:
            warnings.append(f"latest data is {age} days old (max {max_age_days})")

    return _result(
        ok=not errors,
        reason="; ".join(errors) if errors else None,
        manifest=str(manifest_file),
        path=str(file),
        checksum_value=actual,
        expected=expected,
        actual=actual,
        rows=rows,
        start=start,
        end=end,
        warnings=warnings,
    )


def verify_file(
    manifest_path: str | Path,
    *,
    root: str | Path | None = None,
    data_path: str | Path | None = None,
    **verify_kwargs,
) -> dict:
    """Read a manifest, resolve its data path, then verify. Never raises on bad JSON."""
    manifest_file = Path(manifest_path)
    try:
        data = read(manifest_file)
    except ManifestError as exc:
        return _result(
            ok=False,
            reason=str(exc),
            manifest=str(manifest_file),
            path=None,
        )

    if data_path is None:
        data_path = Path(root) / data["path"] if root is not None else Path(data["path"])
    result = verify(data_path, manifest_file, **verify_kwargs)
    if "dataset" in data:
        result["dataset"] = data["dataset"]
    if "asset" in data:
        result["asset"] = data["asset"]
    return result
