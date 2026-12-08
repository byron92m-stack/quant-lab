import io
import time
import urllib.request

import pandas as pd


def _fetch_text(url, attempts=3, timeout=60):
    last = None
    for attempt in range(attempts):
        try:
            # FRED throttles some custom User-Agent values; use urllib's default.
            request = urllib.request.Request(url)
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read().decode()
        except Exception as exc:  # noqa: BLE001 - network boundary
            last = exc
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"FRED request failed after {attempts} attempts: {url}") from last


def fetch_series(series_id):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    text = _fetch_text(url)
    if not text.strip():
        raise RuntimeError(f"FRED returned an empty response for {series_id}")
    frame = pd.read_csv(io.StringIO(text))
    if frame.shape[1] < 2:
        raise RuntimeError(f"FRED returned an unexpected schema for {series_id}: {list(frame.columns)}")
    date_col = frame.columns[0]
    value_col = frame.columns[1]
    frame["date"] = pd.to_datetime(frame[date_col], errors="coerce").dt.normalize()
    frame["value"] = pd.to_numeric(frame[value_col], errors="coerce")
    frame = frame.dropna(subset=["date", "value"])[["date", "value"]]
    if frame.empty:
        raise RuntimeError(f"FRED returned no usable rows for {series_id}")
    frame["series"] = series_id
    return frame.sort_values("date").reset_index(drop=True)
