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


def manifest_dir(root):
    return Path(root) / "data/catalog/manifests"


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
    out = manifest_dir(root) / f"{source}_{asset}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def verify_manifest(root, manifest_path):
    """Check that the file referenced by a manifest still matches its checksum."""
    root = Path(root)
    manifest_path = Path(manifest_path)
    data = json.loads(manifest_path.read_text())
    target = root / data["path"]
    if not target.exists():
        return {"ok": False, "manifest": str(manifest_path), "reason": "missing file", "path": data["path"]}
    actual = checksum(target)
    ok = actual == data["checksum_sha256"]
    return {
        "ok": ok,
        "manifest": str(manifest_path),
        "path": data["path"],
        "expected": data["checksum_sha256"],
        "actual": actual,
        "reason": None if ok else "checksum mismatch",
    }


def verify_manifests(root):
    """Verify every manifest under data/catalog/manifests."""
    results = []
    for path in sorted(manifest_dir(root).glob("*.json")):
        results.append(verify_manifest(root, path))
    return results
