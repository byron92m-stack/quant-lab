# Roadmap

## Status

- Paper running with `SmaVolTargetStrategy`, target 7.5%.
- Protections active.
- Watchdog + systemd active, with hard kill switch (stale data, daily loss, drawdown).
- Flatten via local API + watchdog alerts implemented (2026-11-18).
- No live.

## P0 — Alerts

- [x] Watchdog alerts (kill, failed flatten, restart, unhealthy/recovered, errors)
  to `state/alerts.jsonl`, Telegram and optional webhook.
- [ ] Telegram for protection triggers.
- [ ] Daily summary of PnL, drawdown and position.
- Requires bot token and chat id; does not consume LLM tokens.

## P1 — Read-only dashboard

- Streamlit at `127.0.0.1:8501`.
- Equity, drawdown, open position, latest trades.
- Protections/locks, watchdog and data freshness.
- Baselines, validation and walk-forward.
- No trading buttons.
- Minimal alternative: FreqUI to view trades, but it does not cover research/risk.

## P2 — Operations

- Backups of DB, logs and `state/`.
- Log rotation.
- Position/order reconciliation.
- Gap and duplicate check in local data.
- Manual resume after a kill (`make resume`).
- [x] Watchdog flatten via local API + stop (tested with a mock).

## P3 — Research

- On-chain features: tested CDD/fees/hashrate z30; no material improvement; PBO 0.900. Not promoting.
- Grid/dip-buy: tested 1h and 4h; both variants lose (-69.6% and -30.3%) with DD 45-76%. Not promoting. A real grid requires Hummingbot, a range filter and an inventory limit.
- Passive DCA: lump sum wins in 2017-2026 (ROI 1,566% vs 370%), DCA reduces DD (-68% vs -83%). It is accumulation, not alpha.
- Active DCA (4 entries): 2024-2026 +15.8%/DD 12.7%, but 2017-2026 -14.4%/DD 52.4%. Not promoting.
- Donchian entry-sized (2017-10-16 → 2026): negative holdout; SMA50_VT7.5 remains the control. Not promoting.
- SMA200/ADX regime filters on VT7.5: lower DD but worsen holdout; PBO 1.000. Not promoting.

- Vol target: paper on VT7.5 since 2026-11-13 (train DD -15.7%, holdout 0.513).
- Next: features that require realized value (NUPL/MVRV) or regime; only if the aligned harness justifies them.
- Second asset (ETH) only if the base system holds.
- ML only as regime/sizing, with walk-forward and purge, after exhausting the simple approaches.
- Directional softmax (3 classes and binary): walk-forward without skill; not promoting (`docs/archive/DIRECTION.md`).
- EMA direction + RSI momentum: negative holdout, PBO 0.786; not promoting (`docs/archive/EMA_RSI_TEST.md`).
- Funding/basis carry: 11.4% historical gross, 6-7% current; plausible but requires a spot+perp executor, margin and low leverage (`docs/archive/FUNDING_CARRY.md`).
- BTCUSDT market making: spread 0.0016-0.016 bp vs fees 2-10 bp; not viable retail (`docs/archive/MARKET_MAKING.md`).
- Volume Profile from OHLCV 1h/5m: POC ~59.4k, VAL 45-47k; a levels tool, not a standalone signal (`docs/archive/VOLUME_PROFILE.md`).
- Level confluence 40-100k: 40-42k support, 45-47k resistance, 59-68k supply, 68-72k major resistance; 36-39k thin volume (`docs/archive/SUPPORT_CONFLUENCE.md`).
- Levels from 0 to the max: full table with volume, swings and ATR (`docs/archive/ALL_LEVELS.md`).
- 4h/1h timeframes: do not improve holdout; 1h Sharpe 0.07; not promoting (`docs/archive/TIMEFRAME_TEST.md`).
- BTC+GLD+SHY+SPY+TLT portfolio (+AAPL satellite): risk budget + AAPL 10% Sharpe 0.81/DD -20.8%; 60/40 holdout 0.68; macro overlay does not clearly improve (`docs/research/PORTFOLIO_TEST.md`).
- Monthly BTC DCA 10 years: 12,100 USD → 65,585 USD, XIRR 31.8%, DD BTC -83.4% (`docs/research/DCA_10Y.md`).
- DCA 10y: risk budget + AAPL 10% XIRR 8.2%/DD -15.2%, better than 60/40 5.0%/-18.9%; BTC 32.1%/-79.4% (`docs/research/DCA_PORTFOLIOS_10Y.md`).
- BTC weight: maximum full Sharpe with 5% BTC + ex-BTC risk budget; holdout favors 0%; >20% worsens DD/Sharpe (`docs/research/BTC_ALLOCATION.md`).
- Pairs: BTC+GLD/SPY 10–20% lower DD to ~-34%; BTC+TLT fails; BTC+SHY protects but yields 1.9% (`docs/research/BTC_PAIRS.md`).
- Trio BTC+GLD+SPY: 10% BTC / 50 GLD / 40 SPY → 15.4% CAGR, DD -23.5%, Sharpe 1.02, holdout 0.76 (`docs/research/BTC_TRIO.md`).
- 20/50/30 validation: 17.0%/-29.8% full but 8.3% holdout; bootstrap ~50% of breaking -30% and ~20% of -40%; annual reselection does not improve (`docs/TRIO_VALIDATION.md`).
- DCA 10y 20/50/30: 12,100 → 34,003, XIRR 19.7%, account DD -24.4%; BTC 66,523/32.1%/-79.4%; the trio beats gold and SPY in return and DD (`docs/research/DCA_TRIO.md`).
- Paper portfolio bot 20/50/30: daily engine in SQLite, monthly rebalancing, heartbeat and systemd timer; reproduces the backtest (17.2% CAGR, -29.7% DD) (`docs/PAPER_PORTFOLIO.md`).
- Self-contained HTML dashboard over the paper bot (equity, drawdown, heatmap, trades, validation); ready for GitHub Pages from `/docs` (`docs/dashboard.html`).
- External audit (2026-12): fixed manifests/FRED/window; added attribution rebalancing vs buy & hold, PBO/rank and backfill/forward label. 20/50/30 is not an OOS winner; robust base 5/50/45 or 10/50/40 (`docs/SELECTION_BIAS.md`).
- Probabilities per level: 2R before stop; samples 2-7, no robust edge (`docs/archive/LEVEL_PROBABILITIES.md`).
- Monte Carlo 90d: BTC p5 26k/p95 82k; VT7.5 DD p5 -11.5% vs BTC -49.9% (`docs/archive/MONTECARLO.md`).
- Monte Carlo conditioned on bear_highvol: BTC p5 32.8k/median 48.9k; VT7.5 flat, DD ~-0.7% (`docs/archive/MONTECARLO_REGIME.md`).
- Soft regime + pooling + 1h: soft median BTC +0.7%, hard +11.1% (n=308); no robust confirmation (`docs/archive/MONTECARLO_SOFT.md`).
- Nested bootstrap: hard median +9.3% (CI 4.1-16.8), soft +1.7% (CI -5.3 to 6.1); no robust confirmation (`docs/archive/MONTECARLO_NESTED.md`).
- Ruin/leverage: BTC 2x 20% ruin at 1 year, 3x 41%, 5x 62%; VT7.5 10x DD>50% in 74% (`docs/archive/RUIN_LEVERAGE.md`).
- DCA with extreme F&G (buy in fear, sell in greed): 12.3% vs 284.8% for weekly DCA; cash drag; not promoting (`docs/archive/FNG_DCA_TEST.md`).
- Base DCA + boost in fear: 2x 45.1k / 3x 52.0k vs 38.5k base; with 20% reserve: 38.1k vs 32.8k base. Improves accumulation but is more beta; selling in greed destroys return. Sensitivity 2018-2024: +5.3k to +2; it is not an edge (`docs/archive/FNG_DCA_BOOST_TEST.md`).

## Live

Only after:

- 3-6 months of stable paper;
- drawdown within budget;
- reconciliation and kill switch tested;
- trade-only keys, IP allowlist, subaccount and 2FA;
- tested incident runbook.
