import sys
import unittest
from pathlib import Path

sys.path.insert(0, "/freqtrade/src")

from quantlab.data.store import checksum


class DataPipelineTest(unittest.TestCase):
    def test_checksum(self):
        path = Path("/freqtrade/tests/__init__.py")
        value = checksum(path)
        self.assertEqual(len(value), 64)
        self.assertEqual(value, checksum(path))


if __name__ == "__main__":
    unittest.main()
