import importlib.util
import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class Handler(BaseHTTPRequestHandler):
    open_trades = 1
    calls = []

    def _json(self, payload, status=200):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self):
        return self.headers.get("Authorization", "").startswith("Basic ")

    def do_GET(self):
        if not self._authorized():
            self.send_error(401)
            return
        if self.path.endswith("/status"):
            self._json([{"trade_id": 1}] if Handler.open_trades else [])
        elif self.path.endswith("/ping"):
            self._json({"status": "pong"})
        else:
            self.send_error(404)

    def do_POST(self):
        if not self._authorized():
            self.send_error(401)
            return
        if self.path.endswith("/forceexit"):
            Handler.calls.append(self.path)
            Handler.open_trades = 0
            self._json({"result": "force_exit"})
        else:
            self.send_error(404)

    def log_message(self, *args):
        pass


class WatchdogFlattenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        os.environ["WATCHDOG_API_URL"] = f"http://127.0.0.1:{cls.port}/api/v1"
        os.environ["FREQTRADE_API_USERNAME"] = "quant"
        os.environ["FREQTRADE_API_PASSWORD"] = "test"
        spec = importlib.util.spec_from_file_location(
            "watchdog", Path(__file__).with_name("watchdog.py")
        )
        cls.wd = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.wd)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        Handler.open_trades = 1
        Handler.calls = []

    def test_flatten_closes_open_trade(self):
        result = self.wd.flatten_open_trades(1)
        self.assertTrue(result["attempted"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["open_before"], 1)
        self.assertEqual(result["open_after"], 0)
        self.assertEqual(len(Handler.calls), 1)

    def test_no_open_trades(self):
        Handler.open_trades = 0
        result = self.wd.flatten_open_trades(0)
        self.assertFalse(result["attempted"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["reason"], "no open trades")
        self.assertEqual(Handler.calls, [])


if __name__ == "__main__":
    unittest.main()
