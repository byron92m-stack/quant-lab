# Changelog

## v0.1.74 — Wider 4h/1d channel orders: long 42,200, short 51,800
- Recorded Amendment 10 in `risk/EXPERIMENT_2026-12.md`: cancelled the
  unfilled 1h-profile limits (long 44,500 `3979064242`, short 47,800
  `3979065767`) and replaced them with 4h/1d channel levels.
- New **long limit 0.53 BTC @ 42,200** (SL 40,300, TP 47,400, order
  `3979202955`) and **short limit 0.66 BTC @ 51,800** (SL 53,300, TP 47,400,
  order `3979204446`), both expiry 2026-12-28 09:20 chart time.
- Kept active long 0.45 BTC @ 46,186.98 (TP 49,500 / SL 44,000) running.
- 4h/1d profile: 4h30 POC 47,436, VAL 41,904, VAH 51,898; 1d90 POC 46,167,
  VAL 40,833. Total risk if all three stop ~2,981 USD (~2.98% equity).
- Local `state/manual_journal.csv`: `2026-12-014`/`015` marked cancelled
  unfilled; added `2026-12-016`/`017` (gitignored).
- Paper only; no code changes.

## v0.1.73 — Volume-profile channel orders: long 44,500, short 47,800
- Recorded Amendment 9 in `risk/EXPERIMENT_2026-12.md`: 46,200 long filled
  0.45 BTC at **46,186.98** on 2026-12-23 10:19:05 chart time (kept running
  with TP 49,500 / SL 44,000); added **long limit 0.45 @ 44,500** (SL 42,300,
  TP 48,100, order `3979064242`) and **short limit 0.51 @ 47,800** (SL 49,750,
  TP 44,600, order `3979065767`), both expiry 2026-12-28 09:20 chart time.
- Channel levels from fresh 1h volume profiles: POC 45,150; VAL 44,512-44,631;
  VAH 47,806; 30d HVN 47,080-47,437; LVN 48,900-49,200.
- Risk if all three stop: ~2,968.6 USD (~2.97% equity).
- Local `state/manual_journal.csv`: updated `2026-12-013` fill; added
  `2026-12-014` and `2026-12-015` (gitignored).
- Paper only; no code changes.

## v0.1.72 — Add long limit at 46,200 with 44,000 stop
- Recorded Amendment 8 in `risk/EXPERIMENT_2026-12.md`: buy limit
  **0.45 BTC @ 46,200**, SL **44,000**, TP **49,500** (TP2 52,100
  reference), order `3978387728`, SL `3978387729`, TP `3978387731`, parent
  expiry **2026-12-28 09:20 chart time**.
- Risk **990.00 USD** (~0.99% equity), margin **2,079.00 USD** at 10x, R:R
  **1.5** to TP1; working, no fill.
- Added local journal row `2026-12-013` (gitignored).
- Paper only; no code changes.

## v0.1.71 — Record discretionary short close; paper flat
- Recorded Amendment 7 in `risk/EXPERIMENT_2026-12.md`: remaining 0.21 BTC
  short closed at market **46,818.02** on 2026-12-23 10:01:25 chart time
  (order `3978253859`), **+460.00 USD / +1.376R**; TP/SL cancelled.
- Total on the 49k short (0.61 BTC): **+1,292.89 USD** including the earlier
  partial close.
- Paper account is flat: balance/equity **99,671.36 USD**, realized PnL
  **−328.64 USD**, no positions or working orders.
- Updated local `state/manual_journal.csv` (`2026-12-011` closed; gitignored).
- Paper only; no code changes.

## v0.1.70 — Record long profit close and partial short close
- Recorded Amendment 6 in `risk/EXPERIMENT_2026-12.md`: short 46,900 filled
  at 46,908.46 on 2026-12-22 and netted the 0.28 long (long closed **+821.43
  USD / +0.844R**); residual 0.25 short stopped at 48,730.33
  (**−455.47 USD**).
- Short 49,000 filled 0.61 at 49,008.48; user did a discretionary partial
  close of 0.40 at 46,926.25 (**+832.89 USD / +1.308R**), leaving **0.21 BTC
  short @ 49,008.48** with TP 44,500 / SL 50,600.
- Paper account at verification: balance 99,211.37, realized −788.63,
  unrealized +455.82, equity 99,667.18, margin 1,074.76.
- Updated local `state/manual_journal.csv` (`2026-12-009` closed profit;
  `2026-12-010` residual stop; `2026-12-011` open 0.21; `2026-12-012` partial
  close; gitignored).
- Paper only; no code changes.

## v0.1.69 — Fix research-check after FRED 403
- Root cause of the 2026-12-21 `research-check` failure: FRED's public
  `fredgraph.csv` endpoint now returns HTTP 403 (Akamai) to CI/local egress;
  `macro_daily.parquet` is not consumed by `check-research`.
- `quantlab.data.ingest --source` now accepts comma-separated sources
  (e.g. `binance,yahoo`) in addition to `all`, `binance`, `yahoo`, `fred`.
- `research-check` ingests `binance,yahoo` for the pinned window and also runs
  on pushes touching the workflow, data providers or expected-metrics files.
- Verified locally: 115 tests pass; clean ingest 7/7 manifests; `make
  check-research` 14/14 checks pass. Local `make ingest-data` still requires
  a working FRED endpoint for macro data.

## v0.1.68 — Weekly review 2026-12-21: reset short limits
- Recorded Amendment 5 in `risk/EXPERIMENT_2026-12.md`: the prior short
  limits 51,500 (`3936945306`) and 55,400 (`3936952498`) expired unfilled at
  2026-12-21 09:20 chart time and were replaced by closer resistance limits.
- New short limits: 0.53 BTC @ 46,900, SL 48,750, TP1 43,800 (order
  `3968936706`); 0.61 BTC @ 49,000, SL 50,600, TP1 44,500 (order
  `3968942864`); both GTD 2026-12-28 09:20 chart time. Long 0.28 BTC
  @ 43,974.78 with TP 52,100 / SL 40,500 unchanged.
- Total risk if all three stop: ~2,929 USD (~3.0% of paper equity).
- Updated local `state/manual_journal.csv`: marked `2026-12-007` and
  `2026-12-008` expired no-fill; added `2026-12-010` and `2026-12-011`
  (gitignored).
- Paper only; no code changes.

## v0.1.67 — Market-weekly skill: selective ideas from Carm1ne6
- Reviewed `Carm1ne6/quant-strategies` against the local `market-weekly`
  skill. Kept the local skill thin; only added ideas that fit BTC/GLD/SPY and
  the TradingView paper weekly review.
- Added optional macro regime checks (FRED curve, HY OAS, NFCI, Sahm, CPI YoY,
  real fed funds), VIX term-structure checks (Cboe VIX9D/VIX/VIX3M/VIX6M/VVIX)
  and CFTC TFF Leveraged Funds positioning (CME Bitcoin, S&P, 10Y/2Y, VIX).
- Added an explicit provenance rule: cite source/file and as-of date; mark
  failed sources as failed; no performance promises.
- Not adopted: equity 13F/insider/short-volume/options/earnings bots, 14
  multi-asset strategies, desk/agent orchestration and external installers —
  redundant, too wide for weekly BTC/GLD/SPY review, or outside paper scope.
- No code changes.

## v0.1.66 — Paper long re-entry near 44k
- Recorded Amendment 4 in `risk/EXPERIMENT_2026-12.md`: paper market buy
  0.28 BTC at 43,974.78 on 2026-12-16 16:36:24 chart time (21:36:24 UTC),
  SL 40,500 below the 42,507 and 40,864 lows, TP 52,100, risk ~972.94 USD
  (~0.99% of equity), margin ~1,231 USD at 10x, R:R ~2.35.
- Explicit paper discretionary deviation from the playbook (below SMA200 and
  no confirmed higher low); not a playbook rule.
- Added the open trade to the local `state/manual_journal.csv` as
  `2026-12-009` (gitignored).
- Restores three parent slots: active long + two working short limits
  (51,500 and 55,400, expiry 2026-12-21 09:20). Total concurrent risk if all
  stop ~2,962 USD (~3% paper).
- Paper only; no code changes.

## v0.1.65 — Record the stopped paper long
- Recorded the closed long in `risk/EXPERIMENT_2026-12.md`: entry 47,595.11
  (2026-12-10), SL fill 44,588.64 on 2026-12-14 23:07:48 chart time
  (2026-12-15 04:07:48 UTC), −1,001.16 USD / −1.001R; thesis failed on the
  2026-12-14 daily close below 46,800 and the unautomated thesis stop added
  ~0.38R versus exiting at the daily close.
- Updated the local `state/manual_journal.csv` with fill/close times, exit,
  PnL and R (gitignored).
- Both working short limits are unchanged until 2026-12-21 09:20; post-stop
  24h cooldown and new-trigger rule apply before any re-entry.
- No code or order changes.

## v0.1.64 — Fix research-check workflow
- Binance public klines now use Binance's official market-data mirror
  `data-api.binance.vision`, which serves the same data and avoids the HTTP 451
  geo-block on GitHub-hosted US runners; manifests record the mirror URL.
- Yahoo chart fetches now treat `end` as inclusive (+1 day for `period2`),
  matching Binance's end semantics so the pinned `2026-12-07` window matches
  `docs/data/expected.json`.
- `research-check` creates and makes writable `data/*` and `research/out` before
  running the research container (runner checkout UID differs from container
  UID 1000).
- Added provider tests; 115 tests pass. Local full workflow ingest and
  `make check-research` pass 14/14 with the exact expected metrics.

## v0.1.63 — Align pending limit expiries to Monday review
- Documented Amendment 3 in `risk/EXPERIMENT_2026-12.md`: pending limit
  entries expire Monday 09:20 chart time so the weekly review decides whether
  to renew or replace them; active-position TP/SL expiries are unchanged.
- Re-placed both working shorts with identical parameters for expiry
  2026-12-21: 51,500 now order 3936945306 and 55,400 now order 3936952498
  (old orders cancelled unfilled because TradingView's Modify Order dialog
  does not expose expiry).
- Updated the local `state/manual_journal.csv` rows with the new order ids and
  expiry (gitignored).
- Paper only; no code changes.

## v0.1.62 — Paper experiment Amendment 2 (three slots)
- Documented Amendment 2 in `risk/EXPERIMENT_2026-12.md`: keep three parent
  orders at all times (active positions + working limits), 3 × 1% paper risk.
- Added the third order: short 0.380 BTC limit 55,400, stop 58,000, TP1
  51,000, TP2 48,000 reference, expiry 2027-01-15.
- Recorded the long fill 47,595.11 and the working limits in the local
  `state/manual_journal.csv` (gitignored), including new trade `2026-12-008`.
- No code or live-trading changes; TradingView paper only.

## v0.1.61 — Add the Monday market-weekly skill
- Added `.opencode/skills/market-weekly/SKILL.md` and
  `references/data-sources.md`.
- The skill runs the Monday review: last week's price/flow/macro/bot/position
  review, current technical and fundamental dashboard, weekly scenarios and
  paper-order plan, and deviation checklist.
- Paper-only and read-only by default: it proposes changes and does not place,
  cancel or modify TradingView orders.
- No code, metric or data changes.

## v0.1.60 — Release packaging
- Added `docs/RELEASE_NOTES.md` with the public release summary.
- Added `docs/img/social_preview.png` (1280×640) for GitHub social preview.
- Refreshed the dashboard screenshot and README thumbnail.
- Linked the release notes from the documentation index and README.
- No code, metric or data changes.

## v0.1.59 — Code/security audit fixes
- Dashboard: HTML-escape untrusted text, use DOM text nodes for the chart
  tooltip, add a hash-based Content Security Policy, and label the source as
  `backfill` instead of `paper`.
- Snapshot and `paper-check` open SQLite read-only; corrupt DB/research JSON
  now fails as a check/warning instead of a traceback.
- Paper engine validates prices and target weights at its public seam; the
  store uses a 30s SQLite timeout/busy timeout and records the mode explicitly.
- CI: pin checkout by SHA, use `permissions: contents: read`, and run the
  research tests through a fixed `docker run` (read-only mount, no network)
  instead of PR-controlled Compose with Docker privileges.
- Added `ops/watchdog.env` to `.gitignore`, quoted `make position-size`/journal
  variables, and added `SOURCE_DATE_EPOCH` support for dashboard timestamps.
- Documented the local `docker` group/root-equivalent systemd trade-off.
- No metric changes. Tests: 113 OK; `check-research` 14/14; `verify-data` 17/17;
  `paper-check` 28 OK / 29 with `--fetch`.

## v0.1.58 — Record the 20/50/30 base decision
- Recorded the decision to keep 20/50/30 as the paper base because it matches
  the author's risk profile; 5/50/45 is the fallback if risk tolerance falls.
- Updated the base-robustness note and README route/CI wording.
- No metric or weight changes.

## v0.1.57 — Base robustness review
- Added `research/base_robustness.py` and `docs/research/BASE_ROBUSTNESS.md`.
- Compared 20/50/30 with 15/45/40, 10/50/40, 5/50/45 and 0/55/45 on full
  sample, holdout, rolling 3-year windows, subperiods, turnover, block bootstrap
  tails and OOS rank.
- Result: 20/50/30 remains the max in-sample CAGR under a -30% DD budget, but
  5/50/45 is the robust risk-adjusted base (full 14.5% / 1.03 / -20.6%, OOS
  14.9% / 0.89 / -20.3%, rank 17/231). 10/50/40 is the growth compromise.
- Decision recorded in `docs/DECISIONS.md`: keep 20/50/30 as the paper base
  because it matches the author's risk profile; 5/50/45 is the fallback if risk
  tolerance falls. No weights changed. A switch would be a separate
  metric-changing decision.
- Added `make base-robustness`; no changes to research outputs or dashboard.
- Tests: 106 OK; `make check-research` 14/14; `make verify-data` 17/17.

## v0.1.56 — Extract the research calendar, metrics and simulation core
- Added `src/quantlab/portfolio/calendar.py`: first common date of each
  period/month plus next/previous common helpers. `backtest.run`,
  `btc_pairs.simulate` and `validate_trio` use it; `paper.py` is untouched.
- Added `src/quantlab/portfolio/metrics.py` with explicit `periods_per_year`
  and `return_type`. `backtest.metrics` (252/simple) and
  `research/common.metrics` (365/log) are thin adapters with unchanged output
  keys and values.
- Added `src/quantlab/portfolio/simulate.py` with `simulate_fixed_weights` and
  `SimulationResult`; `research/btc_pairs.simulate` is now a wrapper returning
  `.returns`.
- No changes to research outputs, `docs/data/*.json`, dashboard, README, weights,
  paper state or the research window. Attribution and PBO JSON are byte-identical.
- Tests: 106 OK; `make check-research` 14/14; `make verify-data` 17/17.

## v0.1.55 — Split PaperPortfolio into engine and store
- Added `src/quantlab/portfolio/paper_engine.py`: pure mark-to-market,
  rebalance, cost and trade accounting.
- Added `src/quantlab/portfolio/paper_store.py`: the SQLite schema and all
  account/position/history/trade/meta reads and writes.
- `PaperPortfolio` now composes the engine and store and keeps its public API;
  `run_once` accepts an injected portfolio factory and price loader.
- Added tests for the engine, the store and `run_once` with an in-memory store.
- No changes to paper weights, SQLite schema, metrics, Parquet, dashboard or
  published JSON. The Parquet paper backfill still ends at 41,307.2300 and the
  dashboard output is identical after timestamp normalization.
- Tests: 92 OK; `make check-research` 14/14; `make verify-data` 17/17;
  `make paper-check` 28 OK.

## v0.1.54 — Keep the paper price route direct and add paper-check
- Decided #2: the paper bot keeps its direct Binance/Yahoo route. The docs now
  show it as a separate price route instead of a Parquet consumer.
- Added `make paper-check` / `paper_portfolio check`: DB and account, history,
  `last_processed`, equity/cash, target weights, trade fields, freshness and
  heartbeat. Optional `--fetch` compares the last rebalance prices with fresh
  providers.
- Corrected the explanation of the $0.53 paper-vs-research gap: it is paper cost
  timing/compounding plus rounding, not the price source. A paper backfill from
  the same Parquet ends at 41,307.2300; the source effect is $0.0029.
- No changes to paper weights, SQLite schema, research metrics, Parquet or the
  dashboard JSON.
- Tests: 82 OK; `make check-research` 14/14; `make verify-data` 17/17.

## v0.1.53 — Extract the dashboard snapshot seam
- Added `src/quantlab/portfolio/snapshot.py`: `load_snapshot` for paper,
  backfill and injected fallback sources; `snapshot_metrics`, `monthly_returns`
  and `research_cards`.
- `research/make_dashboard.py` is now a renderer: `build_html(snapshot, cards)`
  owns HTML/CSS/JS and receives a read-only snapshot.
- Added `tests/test_dashboard_snapshot.py` for the three sources, metrics,
  missing data, research cards and the renderer.
- No changes to `paper.py`, SQLite state, metrics, JSON contract or results docs.
  `make dashboard` output is identical after normalizing the generation timestamp.
- Tests: 75 OK; `make check-research` 14/14; `make verify-data` 17/17.

## v0.1.52 — Single owner for the 20/50/30 target
- Added `src/quantlab/portfolio/target.py` with `TARGET_WEIGHTS`,
  `TARGET_NAME`, `TARGET_TUPLE` and `TARGET_KEY`.
- The paper bot, attribution, DCA, trio validation, PBO, policy optimum, charts,
  allocation grid and dashboard now import the canonical target instead of
  repeating the weights.
- `config/portfolio-paper.json` remains the paper runtime input; a test pins the
  shipped config to `TARGET_WEIGHTS`.
- No metric, data or research-window changes.
- Tests: 70 OK; `make check-research` 14/14.

## v0.1.51 — Make research metric drift fail on purpose
- Tightened `research/check_expected.py`: full/holdout CAGR ±0.1 pp, Sharpe
  ±0.005, max DD ±0.05 pp, rebalancing premium ±0.1 pp, cost drag ±0.01 pp and
  OOS rank ±1.
- The pre-alignment calendar delta (17.04% → 17.22%, 8.33% → 8.14%) now fails
  every headline check, so a future refresh must update `expected.json`
  explicitly.
- No metric or data changes; `expected.json` already contains the exact
  post-alignment values.
- Tests: 69 OK; `make check-research` 14/14.

## v0.1.50 — Align the engine to the documented rebalance calendar
- `backtest.run`, `btc_pairs.simulate` and the research frequency simulator now
  rebalance at the close of the first **common price** day of the month, matching
  the documented calendar and the paper backfill. `paper.py` is unchanged.
- Published metrics move: full 2018-2026 CAGR 17.04% → 17.22% (+0.19 pp),
  Sharpe 0.933 → 0.940, max DD -29.76% → -29.70%; OOS 2025-26 CAGR
  8.33% → 8.14% (-0.18 pp), Sharpe 0.508 → 0.499, max DD -24.31% → -24.49%.
  Final equity 40,723.82 → 41,307.76; the paper backfill is 41,307.23, a $0.53
  difference from paper cost timing/compounding and rounding. The price-source
  effect is only $0.0029; see v0.1.54.
- Rebalancing premium 4.16 → 4.34 pp (rounded 4.2 → 4.3 pp); cost drag 0.087 pp.
  PBO min/max 0.50/0.60 and rank 81/231 are unchanged; CSCV S=10 moves
  0.548 → 0.528.
- Regenerated `research/out/*.json`, `docs/data/*.json`, `docs/ALLOCATION_GRID.md`,
  charts and dashboard; updated README and the results/methodology docs.
- Refreshed the pair, dollar and BTC-allocation research snapshots; the allocation
  overlay now uses the same first-common-close calendar.
- Tightened `research/check_expected.py` tolerances so future drift fails.
- Tests: 69 OK.

## v0.1.49 — Unify manifest implementation
- Added `quantlab.data.manifest` as the shared schema and SHA-256 core.
- Price, macro, positioning and ETF-flow manifests delegate to it without
  changing public APIs or JSON shapes.
- Added manifest tests; `make verify-data` 17/17.

## v0.1.48 — Freeze rebalance turnover and cost under drift
- Extended the parity tests to pin turnover and cost while weights drift between
  rebalances.

## v0.1.47 — Rebalancing parity characterization tests
- Added `tests/test_rebalance_parity.py` to compare the engine and paper on
  calendar, dates, turnover and costs.

## v0.1.46 — Recruiter-friendly README
- Added a 30-second summary, recruiter/engineer paths, skills and scope.
- Portfolio is the main result; the bot is a secondary track.
- Moved bot operations/status to `docs/bot/STATUS.md`; README is now 217 lines.
- Tests: 45 OK.

## v0.1.45 — Fix dashboard language declaration
- Dashboard and generator now declare `<html lang="en">`; visible text was
  already English.
- Added a regression test for the language attribute and Spanish accents.
- Tests: 45 OK.

## v0.1.44 — Add AGENTS.md
- Short agent contract: non-negotiables, commands, data/trading rules and
  definition of done, with links to the canonical docs.

## v0.1.43 — Experiment amendment and as-of journal lag
- Cancelled the three unfilled original orders; Amendment 1 uses a long at
  47,600 and a short at 51,500, 1% risk each (2% total).
- Journal context now lags daily ETF/OI/F&G series by one day for intraday
  entries, while funding/basis use exact 8h timestamps.
- Tests: 42 OK.

## v0.1.42 — Journal context and FRED fundamentals
- Added CPIAUCSL, CPILFESL, DFF, DGS2, DGS10 and T10YIE to the macro ETL.
- Added journal context columns and `make journal-context`: ETF flows, funding,
  basis, OI and F&G as of each entry date, without look-ahead.
- Updated `JOURNAL.md` and the playbook workflow.
- Tests: 42 OK.

## v0.1.41 — Positioning data and regime
- Added `quantlab.data.manual`: generic manifests/checks for external CSVs.
- Added `research/positioning.py`: funding, basis, open interest, F&G and optional
  liquidations; refresh, check and regime report.
- Added `make positioning`, `positioning-refresh`, `positioning-check`; the check
  is part of `make verify-data`.
- Added `docs/research/BTC_POSITIONING.md`, playbook filters and experiment
  context.
- Tests: 39 OK.

## v0.1.40 — ETF flow manifest and check
- Added `quantlab.data.etf_flows`: schema validation, SHA-256 manifest and
  verifier.
- `make etf-flows` now refreshes `data/external/etf_flows/manifest.json`.
- Added `make etf-flows-check`; `make verify-data` runs it and skips cleanly when
  the manual CSV is absent.
- Tests: 35 OK.

## v0.1.39 — Document the three data routes
- README: route table with objective, command, output and consumer.
- ARCHITECTURE: two execution tracks, three data routes, and a relationship
  diagram.
- DATA_PIPELINE: routes at a glance, how they relate, dataset catalog and a
  three-route flow diagram.
- data/README: route map and versioning rules.
- No data or code change.

## v0.1.38 — Correct 10-day ETF flow value
- Fixed the 10-day cumulative flow in `docs/research/ETF_FLOWS.md` to match the
  JSON output (-2,240.2m).

## v0.1.37 — BTC ETF flows analysis
- Added manual Farside CSV schema and `data/external/etf_flows/README.md`.
- Added `research/etf_flows.py` + `make etf-flows`: 1d/5d/20d flows, ex-GBTC,
  z-score, breadth, conditional forward returns and lead-lag.
- Added `docs/research/ETF_FLOWS.md` and the flow context in the open experiment.
- Tests: 33 OK.

## v0.1.36 — Pre-registered three-order paper experiment
- Added `risk/EXPERIMENT_2026-12.md` with exact limits, stops, targets, order
  ids, risk, leverage deviation and evaluation protocol.
- Three paper orders placed on 2026-12-09; results table left for the
  post-mortem.

## v0.1.35 — Manual trading review toolkit
- Added `risk/PLAYBOOK.md`: hard limits, pre-trade checklist, entry/exit and
  re-entry rules, account circuit breakers, journal and promotion gate.
- Added `risk/POSTMORTEM_2026-12.md`: anonymized 10x paper-trade review.
- Added `quantlab.risk.position` + CLI + `make position-size`: size from risk,
  verify the stop against the liquidation price.
- Added `research/journal_stats.py`, `risk/JOURNAL.md` and
  `risk/journal_template.csv` + `make journal-stats`.
- Added `research/btc_event_study.py` and
  `docs/research/BTC_EVENT_STUDY.md` + `make btc-event-study`.
- Tests: 29 OK.

## v0.1.34 — Align BTC_TRIO wording with full sample
- `docs/research/BTC_TRIO.md` distinguishes full-sample metrics (2018-2026) from
  the 2018-2024 selection window.
- No metric changed.

## v0.1.33 — Use "full sample" for 2018-2026 metrics
- `EXECUTIVE_SUMMARY.md` and `PORTFOLIO_RESULTS.md` label the 2018-2026 backtest as
  "full sample"; selection is stated as the 2018-2024 window.
- No metric changed.

## v0.1.32 — README: multi-asset research track
- README title and intro describe both tracks: direct ETL (Binance/Yahoo/FRED →
  Parquet + manifests) and the Freqtrade bot.
- Removed the outdated "not a multi-asset product" non-goal; architecture and
  quickstart are split by track.

## v0.1.31 — Report OOS drawdown in README
- README now states the 2025-26 out-of-sample drawdown (-24.3%) and SPY's (-18.8%),
  matching `docs/PORTFOLIO_RESULTS.md` §3.

## v0.1.30 — Security review and path sanitization
- Removed local filesystem paths and usernames from docs, systemd units, and watchdog.
- Translated the remaining data READMEs.
- Verified: no secrets, tokens, keys, `.env`, databases, or raw data in the repo or history.

## v0.1.29 — Docs structure and numeric normalization
- Docs split into core, `bot/`, `research/`, and `archive/`; `docs/INDEX.md` added.
- README documentation table curated; `docs/` vs `research/` clarified.
- Historical docs normalized to US number formatting.

## v0.1.28 — English translation
- Docs, dashboard, charts, CLI strings, comments, and docstrings translated to English.
- Employer-facing docs use US number formatting; historical research docs keep their original values.

## v0.1.27 — Re-audit closeout
- Dashboard works on a clean clone: summaries in `docs/data` + warning.
- Single OOS convention (includes 2025-01-02); BH 20/50/30 −0.5%.
- PBO shown as range 0.50–0.60; `DATA_PIPELINE` fixed.
- `make check-research` + manual/weekly workflow against `expected.json`.
- Quickstart `cp .env.example .env`.

## v0.1.26 — Dashboard without forward card
- The dashboard shows only the 2018-2026 research backfill again.
- The $10k forward keeps running, but it is not shown on the dashboard.

## v0.1.25 — Hybrid dashboard
- Main view: 2018-2026 research backfill (10 years).
- Separate card: $10,000 forward since 2026-12-07.

## v0.1.24 — Clean $10,000 forward
- Paper restarted as a forward since 2026-12-07 with $10,000.
- Dashboard `PAPER · FORWARD`, explicit empty state and preserved backfill.
- Docs updated; the 2018-2026 backfill remains as research.

## v0.1.23 — Decision: 20/50/30 paper base
- Recorded the choice and the accepted risk (-30% target, -40% stress).

## v0.1.22 — 100 USD per portfolio
- `ALLOCATION_GRID.md`: 100 USD final value columns for full and OOS.
- Summary in `PORTFOLIO_RESULTS.md`.

## v0.1.21 — 5% allocation grid
- `docs/ALLOCATION_GRID.md`: 231 BTC/GLD/SPY portfolios in 5% steps.
- Tables by DD, by BTC weight and by OOS Sharpe; DD/Sharpe/OOS heatmaps.
- `make allocation-grid`; allocation map in the dashboard.

## v0.1.20 — External audit remediation
- Manifests in `data/catalog/manifests` with verification (`make verify-data`).
- FRED: default User-Agent, 3 retries and coverage warning.
- Research window fixed in `quantlab/config.py`; CLI and scripts filter to 2018.
- Rebalancing vs buy & hold attribution and OOS reality check (`make attribution`).
- PBO CSCV and OOS rank (`make pbo-trio`); 20/50/30 is not the OOS winner.
- Dashboard: backfill/forward label and "Honest reading" section.

## v0.1.19 — GitHub publication
- Public repo `byron92m-stack/quant-lab`, GitHub Pages live and green CI.
- README with live dashboard, badges, topics and presentation links.

## v0.1.18 — Documentation for employers
- `EXECUTIVE_SUMMARY.md`: problem, result, limits and where to look.
- `METHODOLOGY.md`: universe, construction, metrics and validation protocol.
- `ARCHITECTURE.md`: two tracks (research/portfolio and crypto bot) with a diagram.
- `DATA_PIPELINE.md`: AAPL, ETL flow and data quality.

## v0.1.17 — Presentable dashboard
- Self-contained HTML dashboard (`docs/dashboard.html`) from the paper bot:
  equity, drawdown, allocation, monthly returns, trades and validation.
- Preview for README and `docs/index.html` redirect for GitHub Pages.
- `make dashboard`, badges and presentation links.

## v0.1.16 — Paper portfolio bot
- 20/50/30 portfolio engine in SQLite with monthly rebalancing, costs and drift.
- CLI `init / run / status / reset`, heartbeat and systemd timer.
- Rebalancing, cost and idempotency tests.

## v0.1.15 — Presentation
- `docs/PORTFOLIO_RESULTS.md` page with equity, frontier, DCA and validation charts.
- MIT `LICENSE` and CI that builds and runs the tests in the pinned image.

## v0.1.10–v0.1.14 — Portfolio research
- BTC vs GLD, TLT, SHY, SPY and DXY pairs; real returns and "wet paper" fragility.
- BTC + GLD + SPY trio, full frontier and walk-forward/bootstrap validation.
- 10-year DCA 20/50/30 vs BTC/gold/SPY.

## v0.1.0–v0.1.9 — Foundation
- Direct Binance/Yahoo/FRED ETL to Parquet + manifests.
- Multi-asset backtest, risk budget, vol target, macro overlay and AAPL satellite.
- 10-year BTC DCA and optimal BTC weight analysis.
