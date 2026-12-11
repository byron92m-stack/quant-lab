from datetime import UTC, datetime
from pathlib import Path

from quantlab.data.manifest import checksum, verify_file, write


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
        "path": str(Path(path).relative_to(root)),
    }
    out = manifest_dir(root) / f"{source}_{asset}.json"
    return write(out, path, manifest)


def verify_manifest(root, manifest_path):
    """Check that the file referenced by a manifest still matches its checksum."""
    result = verify_file(
        manifest_path,
        root=root,
        missing_data_ok=False,
        missing_data_reason="missing file",
        missing_manifest_reason="manifest missing",
    )
    return {
        "ok": result["ok"],
        "manifest": result["manifest"],
        "path": result["path"],
        "expected": result["expected"],
        "actual": result["actual"],
        "reason": result["reason"],
    }


def verify_manifests(root):
    """Verify every manifest under data/catalog/manifests."""
    return [
        verify_file(
            path,
            root=root,
            missing_data_ok=False,
            missing_data_reason="missing file",
            missing_manifest_reason="manifest missing",
        )
        for path in sorted(manifest_dir(root).glob("*.json"))
    ]
