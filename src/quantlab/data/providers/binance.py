import json
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime

import pandas as pd


def _ms(date):
    return int(pd.Timestamp(date, tz="UTC").timestamp() * 1000)


def fetch_klines(symbol="BTCUSDT", interval="1d", start="2017-01-01", end=None):
    end_ms = _ms(end) if end else int(datetime.now(UTC).timestamp() * 1000)
    start_ms = _ms(start)
    rows = []
    while start_ms < end_ms:
        query = urllib.parse.urlencode(
            {
                "symbol": symbol,
                "interval": interval,
                "startTime": start_ms,
                "endTime": end_ms,
                "limit": 1000,
            }
        )
        url = f"https://api.binance.com/api/v3/klines?{query}"
        with urllib.request.urlopen(url, timeout=30) as response:
            batch = json.loads(response.read().decode())
        if not batch:
            break
        rows.extend(batch)
        start_ms = int(batch[-1][0]) + 1
        if len(batch) < 1000:
            break
        time.sleep(0.15)
    if not rows:
        return pd.DataFrame(columns=["date", "open", "high", "low", "close", "volume"])
    frame = pd.DataFrame(
        [
            {
                "date": pd.to_datetime(row[0], unit="ms", utc=True).tz_convert(None).normalize(),
                "open": float(row[1]),
                "high": float(row[2]),
                "low": float(row[3]),
                "close": float(row[4]),
                "volume": float(row[5]),
            }
            for row in rows
        ]
    )
    return frame.drop_duplicates("date").sort_values("date").reset_index(drop=True)
