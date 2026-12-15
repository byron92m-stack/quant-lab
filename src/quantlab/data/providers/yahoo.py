import json
import urllib.parse
import urllib.request

import pandas as pd


def fetch_chart(symbol, start="2018-01-01", end=None):
    start_ts = int(pd.Timestamp(start, tz="UTC").timestamp())
    # Yahoo's period2 is an exclusive cutoff; add one day so an end date like
    # 2026-12-07 includes the 2026-12-07 bar (matching Binance's inclusive end).
    end_ts = (
        int((pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)).timestamp())
        if end
        else 2147483647
    )
    query = urllib.parse.urlencode(
        {"period1": start_ts, "period2": end_ts, "interval": "1d", "events": "div,splits"}
    )
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?{query}"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode())
    result = payload["chart"]["result"][0]
    timestamps = result.get("timestamp", [])
    quote = result["indicators"]["quote"][0]
    adj = result["indicators"].get("adjclose", [{}])[0].get("adjclose")
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(timestamps, unit="s", utc=True).tz_convert(None).normalize(),
            "open": quote.get("open"),
            "high": quote.get("high"),
            "low": quote.get("low"),
            "close": quote.get("close"),
            "adj_close": adj if adj is not None else quote.get("close"),
            "volume": quote.get("volume"),
        }
    )
    frame = frame.dropna(subset=["close"]).drop_duplicates("date").sort_values("date")
    return frame.reset_index(drop=True)
