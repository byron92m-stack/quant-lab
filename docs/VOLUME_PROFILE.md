# Volume Profile from OHLCV

Built from Binance OHLCV, not tick data. It is an **approximation**.

## Method

- A window (30 days by default) of 1h or 5m candles is taken.
- Each candle spreads its volume **uniformly** between its low and its high.
- It is grouped into 100 price bins.
- **POC**: bin with the most volume.
- **Value Area (70 %)**: contiguous bins around the POC until 70 % is accumulated.
- **VAH/VAL**: upper/lower edge of the value area.
- **HVN/LVN**: bins with the most/least volume.

Limitations:

- It is not real volume by price; the uniform spread smooths and exaggerates the range.
- It is **Binance spot** volume, not that of the whole market or the order book.
- The rolling window changes the profile; it is not a fixed level.
- For a strategy, the profile must be built **only from data prior** to the signal.

## Current read

Window: 30 days, up to 2026-12-06.

| Profile | POC | VAL | VAH | Last | Position |
|---|---:|---:|---:|---:|---|
| 1h | 59.427 | 47.208 | 68.812 | 46.057 | **below VAL** |
| 5m | 59.427 | 45.083 | 65.979 | 46.282 | inside the value area, near VAL |

The POC is at **~59.4k**: the highest-volume zone and the main value resistance. The price is at the lower edge of the value area; it lost 47k on 1h.

Levels:

- **59.4k**: POC / magnet and resistance.
- **65.9-68.8k**: VAH.
- **45.0-47.2k**: VAL / value support.
- If it loses **45k**, the profile offers no support until the 42k/40k zone.
- If it recovers **47.2k** and then **50k**, the first target is the POC at 59.4k.

## Possible use in a strategy

Not as a standalone signal. As an overlay:

- Long if it recovers VAL and closes above POC, with an SMA200 filter.
- Exit/target at POC or VAH.
- Stop below the VAL or the swing low.
- Avoid buying inside an LVN without confirmation.

Any serious test needs a rolling profile with prior data and a holdout; 5m only covers 2024-2026.

## Reproduce

```bash
make volume-profile       # 1h, 30d
make volume-profile-5m    # 5m, 30d
```

Outputs: `research/out/volume_profile_*.json` and `.csv`.
