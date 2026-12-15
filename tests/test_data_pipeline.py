import json
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

import pandas as pd

sys.path.insert(0, "/freqtrade/src")

from quantlab.data.providers import binance, fred, yahoo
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

    def test_binance_klines_uses_public_data_mirror(self):
        payload = json.dumps(
            [[1577836800000, "7200.0", "7300.0", "7100.0", "7250.0", "10.0"]]
        ).encode()

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return payload

        seen = {}

        def fake_urlopen(url, timeout=30):
            seen["url"] = url
            return FakeResponse()

        with mock.patch.object(binance.urllib.request, "urlopen", side_effect=fake_urlopen):
            frame = binance.fetch_klines("BTCUSDT", "1d", start="2020-01-01", end="2020-01-02")

        self.assertTrue(
            seen["url"].startswith("https://data-api.binance.vision/api/v3/klines?")
        )
        self.assertEqual(len(frame), 1)
        self.assertEqual(frame["close"].iloc[0], 7250.0)

    def test_yahoo_end_date_is_inclusive(self):
        payload = json.dumps(
            {
                "chart": {
                    "result": [
                        {
                            "timestamp": [1577836800],
                            "indicators": {
                                "quote": [
                                    {
                                        "open": [1.0],
                                        "high": [2.0],
                                        "low": [0.5],
                                        "close": [1.5],
                                        "volume": [10],
                                    }
                                ],
                                "adjclose": [{"adjclose": [1.5]}],
                            },
                        }
                    ],
                    "error": None,
                }
            }
        ).encode()

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return payload

        seen = {}

        def fake_urlopen(request, timeout=30):
            seen["url"] = request.full_url
            return FakeResponse()

        with mock.patch.object(yahoo.urllib.request, "urlopen", side_effect=fake_urlopen):
            frame = yahoo.fetch_chart("GLD", start="2020-01-01", end="2020-01-02")

        query = urllib.parse.parse_qs(urllib.parse.urlparse(seen["url"]).query)
        self.assertEqual(int(query["period1"][0]), 1577836800)
        self.assertEqual(int(query["period2"][0]), 1578009600)
        self.assertEqual(len(frame), 1)

    def test_fred_fails_with_clear_error(self):
        with mock.patch.object(
            fred.urllib.request, "urlopen", side_effect=TimeoutError("down")
        ), mock.patch.object(fred.time, "sleep", lambda _: None):
            with self.assertRaises(RuntimeError):
                fred.fetch_series("DFII10")


if __name__ == "__main__":
    unittest.main()
