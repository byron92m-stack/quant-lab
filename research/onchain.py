from pathlib import Path

import pandas as pd

SERIES = {
    "cdd_z30": "obm_cdd_btcxdays_daily.csv",
    "fees_z30": "obm_fees_btc_daily.csv",
    "hashrate_z30": "obm_est7d_hashrate_ehs_daily.csv",
}
WINDOW = 30


def _load_series(path):
    frame = pd.read_csv(path, usecols=["date", "value"])
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    frame = frame.dropna(subset=["date"]).set_index("date")["value"].sort_index()
    full_range = pd.date_range(frame.index.min(), frame.index.max(), freq="D")
    return frame.reindex(full_range)


def _zscore(series):
    mean = series.rolling(WINDOW, min_periods=WINDOW).mean()
    std = series.rolling(WINDOW, min_periods=WINDOW).std()
    return (series - mean) / std.replace(0, float("nan"))


def load_onchain_features(data_dir="data/external/obm_capa3"):
    root = Path(data_dir)
    columns = {}
    for name, filename in SERIES.items():
        columns[name] = _zscore(_load_series(root / filename)).shift(1)
    features = pd.DataFrame(columns)
    features.index.name = "date"
    return features
