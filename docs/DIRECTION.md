# Direction with softmax (failed)

Date: 2026-11-18. Price: 63.068. Data: Binance 1d + Fear & Greed.

Two ways of obtaining softmax probabilities were tested:

1. **Analog softmax**: historical neighbors by distance in features; weights
   `exp(-distance/T)`; probability by class.
2. **Logistic softmax**: multinomial logistic regression with the same features.

Classes: `down`, `flat`, `up`, with bands by horizon:
7d ±2 %, 30d ±5 %, 90d ±10 %, 180d ±15 %.

## Current probabilities (analog softmax)

| Horizon | Down | Flat | Up |
|---|---:|---:|---:|
| 7d | 30,8 % | 23,3 % | 45,9 % |
| 30d | 31,4 % | 42,9 % | 25,7 % |
| 90d | 31,9 % | 28,4 % | 39,6 % |
| 180d | 61,0 % | 11,7 % | 27,3 % |

Logistic softmax: 7d 38/30/32; 30d 37/39/24; 90d 52/25/24;
180d 55/12/33. The two versions disagree, especially at 90d.

## Walk-forward 2020–2026 (logistic, 3 classes)

| Metric | Model | Base rate |
|---|---:|---:|
| Accuracy | 34,2 % | 34,9 % |
| Log loss | 1,191 | 1,097 |
| Brier | 0,706 | 0,666 |

**It does not beat the base rate.** The model is overfit and poorly calibrated.

## Binary walk-forward (up/down, no flat)

| Horizon | Accuracy | Majority | Log loss | Base log loss |
|---|---:|---:|---:|---:|
| 7d | 48,6 % | 52,8 % | 0,758 | 0,695 |
| 30d | 47,9 % | 53,9 % | 0,868 | 0,700 |
| 90d | 44,7 % | 55,8 % | 1,196 | 0,744 |
| 180d | 48,0 % | 56,2 % | 0,874 | 0,740 |

There is no directional skill either. Softmax only turns scores into probabilities;
it does not create information.

## Read

- The 7d analogue leans toward a bounce (up 45,9 %), but the historical base rate is already
  up 39,2 %; it is not a strong edge.
- The 180d analogue says down 61 %, but the sample is small, overlapping and not
  validated out-of-sample.
- Direction remains close to 50/50; with costs, worse.
- **Do not use these probabilities to trade or to change the paper.**
- The current system remains flat until it recovers SMA50; that filter is more honest
  than an overfit directional probability.

## Reproduce

```bash
make direction
```

Output: `research/out/direction.json`.
