import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

sys.path.insert(0, "/freqtrade/src")

from quantlab.data.providers import fred
from quantlab.data.store import checksum, manifest_dir, verify_manifest, write_manifest


class DataPipelineTest(unittest.TestCase):
    def test_checksum(self):
        path = Path("/freqtrade/tests/__init__.py")
        value = checksum(path)
        self.assertEqual(len(value), 64)
        self.assertEqual(value, checksum(path))

    def test_manifest_path_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "data/raw/test" / "sample.bin"
            raw.parent.mkdir(parents=True)
            raw.write_bytes(b"hello manifest")
            frame = pd.DataFrame({"date": pd.to_datetime(["2020-01-01", "2020-01-02"])})

            manifest = write_manifest(root, "test", "SAMPLE", raw, frame, "https://example.test")
            path = manifest_dir(root) / "test_SAMPLE.json"
            self.assertTrue(path.exists())
            self.assertEqual(manifest["path"], "data/raw/test/sample.bin")
            self.assertFalse((root / "catalog/manifests/test_SAMPLE.json").exists())

            result = verify_manifest(root, path)
            self.assertTrue(result["ok"], result)

            raw.write_bytes(b"tampered")
            result = verify_manifest(root, path)
            self.assertFalse(result["ok"])
            self.assertEqual(result["reason"], "checksum mismatch")

    def test_fred_retries_and_parses(self):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return b"observation_date,DFII10\n2020-01-01,1.0\n2020-01-02,1.1\n"

        with mock.patch.object(
            fred.urllib.request,
            "urlopen",
            side_effect=[TimeoutError("slow"), TimeoutError("slow"), FakeResponse()],
        ), mock.patch.object(fred.time, "sleep", lambda _: None):
            frame = fred.fetch_series("DFII10")

        self.assertEqual(len(frame), 2)
        self.assertEqual(list(frame.columns), ["date", "value", "series"])
        self.assertEqual(frame["series"].iloc[0], "DFII10")

    def test_fred_fails_with_clear_error(self):
        with mock.patch.object(
            fred.urllib.request, "urlopen", side_effect=TimeoutError("down")
        ), mock.patch.object(fred.time, "sleep", lambda _: None):
            with self.assertRaises(RuntimeError):
                fred.fetch_series("DFII10")


if __name__ == "__main__":
    unittest.main()
