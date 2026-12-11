import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from quantlab.data import etf_flows, manual, store
from quantlab.data import manifest
from quantlab.data.manifest import ManifestError, verify, verify_file, write


class ManifestCoreTest(unittest.TestCase):
    def test_checksum_known_vector(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.bin"
            path.write_bytes(b"hello")
            self.assertEqual(
                manifest.checksum(path),
                "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
            )

    def test_write_adds_checksum_and_fetched_at(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.bin"
            data.write_bytes(b"hello")
            out = root / "manifest.json"
            result = write(
                out,
                data,
                {"path": "data.bin", "rows": 1, "start": None, "end": None},
            )
            self.assertEqual(result["checksum_sha256"], hashlib.sha256(b"hello").hexdigest())
            self.assertIn("fetched_at", result)
            self.assertEqual(json.loads(out.read_text()), result)
            self.assertEqual(list(root.glob("*.tmp")), [])

    def test_write_preserves_adapter_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.bin"
            data.write_bytes(b"x")
            result = write(
                root / "manifest.json",
                data,
                {
                    "path": "data.bin",
                    "rows": 2,
                    "start": "2024-01-01",
                    "end": "2024-01-02",
                    "asset": "BTCUSDT",
                    "dataset": "test",
                    "manual": True,
                    "units": "USD",
                    "funds": ["A"],
                },
            )
            for key in ("asset", "dataset", "manual", "units", "funds"):
                self.assertIn(key, result)

    def test_empty_frame_manifest_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "empty.bin"
            data.write_bytes(b"")
            out = root / "manifest.json"
            write(out, data, {"path": "empty.bin", "rows": 0, "start": None, "end": None})
            result = verify(data, out)
            self.assertTrue(result["ok"])
            self.assertEqual(result["rows"], 0)
            self.assertIsNone(result["start"])
            self.assertIsNone(result["end"])

    def test_verify_ok_and_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.bin"
            data.write_bytes(b"hello")
            out = root / "manifest.json"
            write(out, data, {"path": "data.bin", "rows": 1, "start": "a", "end": "b"})
            result = verify(data, out)
            self.assertTrue(result["ok"])
            self.assertEqual(result["rows"], 1)
            data.write_bytes(b"tampered")
            result = verify(data, out)
            self.assertFalse(result["ok"])
            self.assertIn("checksum mismatch", result["reason"])

    def test_missing_data_and_missing_manifest_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.bin"
            out = root / "manifest.json"
            data.write_bytes(b"hello")
            write(out, data, {"path": "data.bin", "rows": 1, "start": "a", "end": "b"})
            data.unlink()
            result = verify(data, out)
            self.assertFalse(result["ok"])
            self.assertEqual(result["reason"], "missing data")

            out.unlink()
            result = verify(data, out, missing_data_ok=True)
            self.assertTrue(result["ok"])
            self.assertTrue(result["skipped"])

    def test_missing_manifest_hint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.bin"
            data.write_bytes(b"hello")
            result = verify(data, root / "missing.json", missing_manifest_reason="run refresh")
            self.assertFalse(result["ok"])
            self.assertIn("run refresh", result["reason"])

    def test_loader_rows_start_end_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.bin"
            data.write_bytes(b"hello")
            out = root / "manifest.json"
            write(out, data, {"path": "data.bin", "rows": 2, "start": "2024-01-01", "end": "2024-01-02"})
            frame = pd.DataFrame(index=pd.to_datetime(["2024-02-01"]))
            result = verify(data, out, loader=lambda _: frame)
            self.assertFalse(result["ok"])
            self.assertIn("rows:", result["reason"])
            self.assertIn("start:", result["reason"])
            self.assertIn("end:", result["reason"])

    def test_loader_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.bin"
            data.write_bytes(b"hello")
            out = root / "manifest.json"
            write(out, data, {"path": "data.bin", "rows": 1, "start": "a", "end": "b"})

            def broken(_):
                raise ValueError("bad csv")

            result = verify(data, out, loader=broken)
            self.assertFalse(result["ok"])
            self.assertIn("loader failed", result["reason"])

    def test_malformed_json_and_missing_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data.bin"
            data.write_bytes(b"hello")
            out = root / "manifest.json"
            out.write_text("{")
            result = verify(data, out)
            self.assertFalse(result["ok"])
            self.assertIn("invalid manifest", result["reason"])

            out.write_text(json.dumps({"path": "data.bin", "rows": 1}))
            result = verify(data, out)
            self.assertFalse(result["ok"])
            self.assertIn("missing checksum", result["reason"])

    def test_verify_file_never_raises_on_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "manifest.json"
            out.write_text("{")
            result = verify_file(out)
            self.assertFalse(result["ok"])
            self.assertIsNone(result["path"])
            self.assertIn("invalid manifest", result["reason"])

    def test_read_requires_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "manifest.json"
            out.write_text(json.dumps({}))
            with self.assertRaises(ManifestError):
                manifest.read(out)


class StoreAdapterTest(unittest.TestCase):
    def test_store_verify_manifests_reports_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "data/catalog/manifests"
            directory.mkdir(parents=True)
            (directory / "bad.json").write_text("{")
            results = store.verify_manifests(root)
            self.assertEqual(len(results), 1)
            self.assertFalse(results[0]["ok"])
            self.assertIn("invalid manifest", results[0]["reason"])


class ManualAdapterTest(unittest.TestCase):
    def test_manual_verify_all_reports_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "data/external/manifests"
            directory.mkdir(parents=True)
            (directory / "bad.json").write_text("{")
            results = manual.verify_all(root)
            self.assertEqual(len(results), 1)
            self.assertFalse(results[0]["ok"])
            self.assertIn("invalid manifest", results[0]["reason"])

    def test_manual_verify_all_keeps_manifest_dataset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            csv = root / "data/external/test.csv"
            csv.parent.mkdir(parents=True)
            csv.write_text("date,value\n2026-12-08,1\n")
            manual.write_manifest(
                root,
                "test",
                csv,
                source="test",
                url="",
                rows=1,
                start="2026-12-08",
                end="2026-12-08",
            )
            results = manual.verify_all(root)
            self.assertEqual(len(results), 1)
            self.assertTrue(results[0]["ok"])
            self.assertEqual(results[0]["dataset"], "test")


class EtfAdapterTest(unittest.TestCase):
    def test_adapters_share_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.bin"
            path.write_bytes(b"hello")
            self.assertEqual(store.checksum(path), etf_flows.checksum(path))
            self.assertEqual(store.checksum(path), manifest.checksum(path))


if __name__ == "__main__":
    unittest.main()
