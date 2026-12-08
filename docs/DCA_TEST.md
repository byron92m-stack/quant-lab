# DCA benchmark

Date: 2026-11-16.
Data: BTC/USDT 1d, 2017-08-17 → 2026-11-12.
Budget: 10.000 USDT. Fee: 0.1 % per buy.
No sells: this is accumulation, not a trading strategy.

## Results

| Strategy | Final value | Profit | ROI | Simple CAGR | Max DD | Buys | Uninvested cash |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lump sum | 166.597,92 | 156.597,92 | 1.566 % | 35.6 % | -83.2 % | 1 | 0 |
| Weekly DCA | 46.972,34 | 36.972,34 | 370 % | 18.2 % | -67.8 % | 483 | 0 |
| Monthly DCA | 46.972,98 | 36.972,98 | 370 % | 18.2 % | -67.7 % | 114 | 0 |
| Monthly DCA below SMA200 | 29.598,64 | 19.598,64 | 196 % | 12.5 % | -54.1 % | 51 | 5.526 |
| Monthly DCA above SMA200 | 21.334,20 | 11.334,20 | 113 % | 8.5 % | -46.2 % | 56 | 5.088 |

## Active DCA with a cap of 4 entries (Freqtrade)

Rules: 4h, entry if price falls 5 % below the 7-day high, up to 4 entries of
1.000 USDT, take profit 4 % above the average price, stoploss -30 %, cooldown 6 candles.
The `Trend` variant requires close > SMA200 for the initial entry.

### 2024-2026

| Strategy | Trades | Win % | Return | Max DD | Wallet underwater | Wallet Sharpe |
|---|---:|---:|---:|---:|---:|---:|
| DcaDipStrategy | 39 | 94.9 | +15.76 % | 8.22 % | 12.66 % | 0.47 |
| DcaDipTrendStrategy | 35 | 94.3 | +12.71 % | 8.28 % | 12.66 % | 0.47 |

The cap worked: 17/15 trades reached 2-4 entries; the maximum was 4.

### Full history 2017-2026

| Strategy | Trades | Win % | Return | Max DD | Wallet underwater | Wallet Sharpe |
|---|---:|---:|---:|---:|---:|---:|
| DcaDipStrategy | 273 | 93.0 | **-14.41 %** | 59.21 % | 52.39 % | -0.01 |
| DcaDipTrendStrategy | 179 | 92.7 | **-12.93 %** | 52.23 % | 52.39 % | -0.01 |

### Conclusion

- The recent result (+15.8 %, DD 12.7 %) **is not robust**: over the full
  history it loses -14 % with a drawdown of ~52 % in 2018-2020.
- It is the classic DCA/martingale pattern: it wins 4 % many times and loses
  -25/-30 % a few times; the high win rate does not compensate.
- It does not move to paper or live.

## Reading

- In this period, **lump sum wins** over DCA: BTC rose a lot and DCA held cash while the price rose.
- DCA reduces the drawdown (-68 % vs -83 %) but also the return.
- The “below SMA200 only” and “above SMA200 only” variants leave cash uninvested and return less; they are not pure DCA.
- Passive DCA is an accumulation plan, **not alpha**. It is not compared with VT7.5 as a trading strategy.
- Active DCA (averaging down and selling bounces) is something else: it is a cousin of the grid and carries inventory risk. It is not tested here; it would need an entry cap, a regime filter, a catastrophic stop, and a separate account.

## Reproduce

```bash
make dca          # passive DCA
make backtest-dca # active DCA, full history
```

Output: `research/out/dca_summary.csv`.
