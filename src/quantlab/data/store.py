import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd


def checksum(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest(root, source, asset, path, frame, url):
    manifest = {
        "source": source,
        "asset": asset,
        "url": url,
        "fetched_at": datetime.now(UTC).isoformat(),
        "rows": int(len(frame)),
        "start": str(frame["date"].min().date()) if len(frame) else None,
        "end": str(frame["date"].max().date()) if len(frame) else None,
        "checksum_sha256": checksum(path),
        "path": str(Path(path).relative_to(root)),
    }
    out = Path(root) / "catalog/manifests" / f"{source}_{asset}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest
