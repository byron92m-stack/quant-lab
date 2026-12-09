import tempfile
import unittest
from pathlib import Path

from quantlab.data.manual import verify, write_manifest


class ManualManifestTest(unittest.TestCase):
    def test_manifest_round_trip_and_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            csv = root / "data/external/test.csv"
            csv.parent.mkdir(parents=True)
            csv.write_text("date,value\n2026-12-08,1\n")
            write_manifest(
                root,
                "test",
                csv,
                source="test",
                url="https://example.com",
                rows=1,
                start="2026-12-08",
                end="2026-12-08",
            )
            result = verify(root, "test", csv)
            self.assertTrue(result["ok"])
            self.assertFalse(result["skipped"])

            csv.write_text("date,value\n2026-12-08,2\n")
            result = verify(root, "test", csv)
            self.assertFalse(result["ok"])
            self.assertIn("checksum", result["reason"])

    def test_missing_manifest_and_missing_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            csv = root / "data/external/test.csv"
            csv.parent.mkdir(parents=True)
            csv.write_text("date,value\n2026-12-08,1\n")
            result = verify(root, "test", csv)
            self.assertFalse(result["ok"])
            self.assertIn("manifest missing", result["reason"])

            write_manifest(
                root,
                "test",
                csv,
                source="test",
                url="",
                rows=1,
                start="2026-12-08",
                end="2026-12-08",
            )
            csv.unlink()
            result = verify(root, "test", csv)
            self.assertFalse(result["ok"])
            self.assertIn("CSV is missing", result["reason"])


if __name__ == "__main__":
    unittest.main()
