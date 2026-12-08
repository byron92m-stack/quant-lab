import io
import urllib.request

import pandas as pd


def fetch_series(series_id):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        text = response.read().decode()
    frame = pd.read_csv(io.StringIO(text))
    date_col = frame.columns[0]
    value_col = frame.columns[1]
    frame["date"] = pd.to_datetime(frame[date_col], errors="coerce").dt.normalize()
    frame["value"] = pd.to_numeric(frame[value_col], errors="coerce")
    frame = frame.dropna(subset=["date", "value"])[["date", "value"]]
    frame["series"] = series_id
    return frame.sort_values("date").reset_index(drop=True)
