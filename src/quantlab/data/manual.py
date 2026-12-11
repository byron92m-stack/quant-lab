"""Provenance manifests for manual external datasets.

Each CSV gets a JSON manifest with source, URL, rows, range and SHA-256. The
verifier is intentionally generic: dataset-specific schema validation stays in
the loader that owns the data.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from quantlab.data.manifest import verify as verify_manifest_file
from quantlab.data.manifest import verify_file, write

MANIFEST_DIR = Path("data/external/manifests")


def manifest_path(root: str | Path, name: str) -> Path:
    return Path(root) / MANIFEST_DIR / f"{name}.json"


def write_manifest(
    root: str | Path,
    name: str,
    path: str | Path,
    *,
    source: str,
    url: str,
    rows: int,
    start: str,
    end: str,
    extra: dict | None = None,
) -> dict:
    manifest = {
        "source": source,
        "dataset": name,
        "manual": True,
        "url": url,
        "fetched_at": datetime.now(UTC).isoformat(),
        "rows": int(rows),
        "start": str(start),
        "end": str(end),
        "path": Path(path).as_posix(),
    }
    if extra:
        manifest.update(extra)
    return write(manifest_path(root, name), path, manifest)


def verify(root: str | Path, name: str, path: str | Path) -> dict:
    file = Path(path)
    if not file.is_absolute():
        file = Path(root) / file
    result = verify_manifest_file(
        file,
        manifest_path(root, name),
        missing_data_ok=True,
        missing_data_reason="manifest exists but CSV is missing",
        missing_manifest_reason="manifest missing; run make positioning-refresh",
        missing_both_reason="CSV not present",
        reject_empty=True,
    )
    result["dataset"] = name
    return result


def verify_all(root: str | Path) -> list[dict]:
    directory = Path(root) / MANIFEST_DIR
    return [
        verify_file(
            path,
            root=root,
            missing_data_ok=True,
            missing_data_reason="manifest exists but CSV is missing",
            missing_manifest_reason="manifest missing; run make positioning-refresh",
            missing_both_reason="CSV not present",
            reject_empty=True,
        )
        for path in sorted(directory.glob("*.json"))
    ]
