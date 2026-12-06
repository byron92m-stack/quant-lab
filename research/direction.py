import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import talib.abstract as ta
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.preprocessing import StandardScaler

from common import find_ohlcv, load_ohlcv

FEATURES = ["fng", "rsi", "dd", "vol30", "ret30", "ret7", "dist_sma200"]
CLASSES = ["down", "flat", "up"]
THRESHOLDS = {
    7: 0.02,
    30: 0.05,
    90: 0.10,
    180: 0.15,
}


def load_frame(data_dir, pair, timeframe, fng_file):
    path = find_ohlcv(data_dir, pair, timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()

    fng = pd.read_csv(fng_file)
    fng["date"] = pd.to_datetime(fng["date"])
    frame["fng"] = fng.set_index("date")["fng"].reindex(frame.index).ffill()

    frame["rsi"] = ta.RSI(frame, timeperiod=14)
    frame["sma200"] = frame["close"].rolling(200).mean()
    frame["dd"] = frame["close"] / frame["close"].cummax() - 1
    frame["ret30"] = frame["close"].pct_change(30)
    frame["ret7"] = frame["close"].pct_change(7)
    frame["vol30"] = np.log(frame["close"]).diff().rolling(30).std() * math.sqrt(365)
    frame["dist_sma200"] = frame["close"] / frame["sma200"] - 1
    return frame


def labels_for(frame, horizon):
    band = THRESHOLDS.get(horizon, 0.05)
    forward = frame["close"].shift(-horizon) / frame["close"] - 1
    labels = pd.Series(np.nan, index=frame.index)
    labels[forward > band] = 2
    labels[forward < -band] = 0
    labels[(forward >= -band) & (forward <= band)] = 1
    return labels, forward, band


def dataset(frame, horizon):
    labels, forward, band = labels_for(frame, horizon)
    data = frame[FEATURES].copy()
    data["label"] = labels
    data["forward"] = forward
    data = data.dropna()
    return data, band


def softmax(values):
    shifted = values - np.max(values)
    exp = np.exp(shifted)
    return exp / exp.sum()


def analog_softmax(train_x, train_y, current_x, k=100):
    distances = np.linalg.norm(train_x - current_x, axis=1)
    k = min(k, len(distances))
    idx = np.argsort(distances)[:k]
    nearest = distances[idx]
    temperature = float(np.median(nearest))
    if temperature <= 0:
        temperature = 1.0
    weights = softmax(-nearest / temperature)
    probs = np.array(
        [weights[train_y[idx] == cls].sum() for cls in range(3)], dtype=float
    )
    return probs, int(k), float(temperature)


def walk_forward(data, horizon, c_value):
    rows = []
    years = sorted({year for year in data.index.year if year >= 2020})
    for year in years:
        train = data[data.index < pd.Timestamp(f"{year}-01-01") - pd.Timedelta(days=horizon)]
        test = data[data.index.year == year]
        if len(train) < 100 or len(test) < 20:
            continue
        if len(set(train["label"])) < 2 or len(set(test["label"])) < 2:
            continue
        scaler = StandardScaler().fit(train[FEATURES])
        model = LogisticRegression(
            solver="lbfgs",
            max_iter=3000,
            C=c_value,
        ).fit(scaler.transform(train[FEATURES]), train["label"])
        proba = model.predict_proba(scaler.transform(test[FEATURES]))
        pred = model.predict(scaler.transform(test[FEATURES]))
        y = test["label"].to_numpy(dtype=int)
        base = train["label"].value_counts(normalize=True).reindex([0, 1, 2]).fillna(0)
        base = np.clip(base.to_numpy(dtype=float), 1e-9, None)
        base = base / base.sum()
        base_proba = np.tile(base, (len(test), 1))
        onehot = np.eye(3)[y]
        rows.append(
            {
                "year": year,
                "n": len(test),
                "accuracy": float((pred == y).mean()),
                "majority_accuracy": float((base.argmax() == y).mean()),
                "log_loss": float(log_loss(y, proba, labels=[0, 1, 2])),
                "base_log_loss": float(log_loss(y, base_proba, labels=[0, 1, 2])),
                "brier": float(np.mean(np.sum((proba - onehot) ** 2, axis=1))),
                "base_brier": float(
                    np.mean(np.sum((base_proba - onehot) ** 2, axis=1))
                ),
            }
        )
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--fng-file", default="/freqtrade/data/external/fear_greed.csv")
    parser.add_argument("--horizons", default="7,30,90,180")
    parser.add_argument("--k", type=int, default=100)
    parser.add_argument("--c", type=float, default=0.3)
    parser.add_argument("--out", default="research/out/direction.json")
    args = parser.parse_args()

    frame = load_frame(args.data_dir, args.pair, args.timeframe, args.fng_file)
    current = frame.iloc[-1]
    horizons = [int(value) for value in args.horizons.split(",")]
    results = []

    for horizon in horizons:
        data, band = dataset(frame, horizon)
        if len(data) < 200:
            continue
        train_x = data[FEATURES].to_numpy(dtype=float)
        train_y = data["label"].to_numpy(dtype=int)
        current_x = current[FEATURES].to_numpy(dtype=float)

        scaler = StandardScaler().fit(train_x)
        train_z = scaler.transform(train_x)
        current_z = scaler.transform(current_x.reshape(1, -1))[0]

        analog_probs, neighbors, temperature = analog_softmax(
            train_z, train_y, current_z, k=args.k
        )

        model = LogisticRegression(
            solver="lbfgs",
            max_iter=3000,
            C=args.c,
        ).fit(train_z, train_y)
        logistic_probs = model.predict_proba(current_z.reshape(1, -1))[0]

        base = np.array([np.mean(train_y == cls) for cls in range(3)])
        wf = walk_forward(data, horizon, args.c)
        wf_summary = {}
        if wf:
            wf_summary = {
                key: float(np.average([row[key] for row in wf], weights=[row["n"] for row in wf]))
                for key in (
                    "accuracy",
                    "majority_accuracy",
                    "log_loss",
                    "base_log_loss",
                    "brier",
                    "base_brier",
                )
            }

        results.append(
            {
                "horizon_days": horizon,
                "band": band,
                "n_labels": int(len(data)),
                "thresholds": {
                    "down_below": -band,
                    "up_above": band,
                },
                "analog": {
                    "probabilities": {CLASSES[i]: float(analog_probs[i]) for i in range(3)},
                    "neighbors": neighbors,
                    "temperature": temperature,
                },
                "logistic": {
                    "probabilities": {
                        CLASSES[i]: float(logistic_probs[i]) for i in range(3)
                    },
                    "C": args.c,
                },
                "base_rate": {
                    CLASSES[i]: float(base[i]) for i in range(3)
                },
                "walk_forward": wf_summary,
                "walk_forward_years": wf,
            }
        )

    report = {
        "as_of": str(frame.index[-1].date()),
        "price": float(current["close"]),
        "features": {name: float(current[name]) for name in FEATURES},
        "results": results,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, default=float) + "\n")
    print(json.dumps(report, indent=2, default=float))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
