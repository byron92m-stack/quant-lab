"""Provenance manifests for manual external datasets.

Each CSV gets a JSON manifest with source, URL, rows, range and SHA-256. The
verifier is intentionally generic: dataset-specific schema validation stays in
the loader that owns the data.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from quantlab.data.store import checksum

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
        "checksum_sha256": checksum(path),
        "path": Path(path).as_posix(),
    }
    if extra:
        manifest.update(extra)
    out = manifest_path(root, name)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def verify(root: str | Path, name: str, path: str | Path) -> dict:
    file = Path(path)
    if not file.is_absolute():
        file = Path(root) / file
    manifest_file = manifest_path(root, name)
    if not file.exists():
        if not manifest_file.exists():
            return {"ok": True, "skipped": True, "dataset": name, "reason": "CSV not present"}
        return {
            "ok": False,
            "dataset": name,
            "reason": "manifest exists but CSV is missing",
            "path": str(file),
        }
    if not manifest_file.exists():
        return {
            "ok": False,
            "dataset": name,
            "reason": "manifest missing; run make positioning-refresh",
            "path": str(file),
        }

    manifest = json.loads(manifest_file.read_text())
    actual = checksum(file)
    errors = []
    if actual != manifest.get("checksum_sha256"):
        errors.append("checksum mismatch")
    if Path(file).stat().st_size == 0:
        errors.append("empty file")
    return {
        "ok": not errors,
        "skipped": False,
        "dataset": name,
        "reason": "; ".join(errors) if errors else None,
        "path": str(file),
        "manifest": str(manifest_file),
        "checksum": actual,
        "rows": manifest.get("rows"),
        "start": manifest.get("start"),
        "end": manifest.get("end"),
    }


def verify_all(root: str | Path) -> list[dict]:
    results = []
    directory = Path(root) / MANIFEST_DIR
    for path in sorted(directory.glob("*.json")):
        manifest = json.loads(path.read_text())
        results.append(verify(root, manifest.get("dataset", path.stem), manifest.get("path", "")))
    return results
