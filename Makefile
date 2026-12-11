.PHONY: check-research allocation-grid policy-optimum verify-data attribution pbo-trio position-size btc-event-study etf-flows etf-flows-check positioning positioning-refresh positioning-check journal-stats journal-context help dashboard paper-init paper-run paper-loop paper-status paper-reset paper-check base-robustness charts dca-trio validate-trio btc-trio btc-dxy btc-pairs btc-allocation dca-portfolios dca-monthly portfolio-backtest ingest-data timeframe-sweep test test-watchdog test-research montecarlo ruin-leverage montecarlo-nested montecarlo-soft montecarlo-regime all-levels level-probabilities support-confluence volume-profile volume-profile-5m fng-dca fng-dca-boost fng-dca-sensitivity funding market-making validate-ema-rsi downside downside-deep direction download backtest backtest-trend backtest-protections official baselines validate validate-entry validate-entry-vol validate-donchian validate-regime dca backtest-dca up down logs watchdog watchdog-check watchdog-api watchdog-test-alert test-watchdog resume install-systemd

download:
	docker compose run --rm freqtrade download-data --exchange binance --pairs BTC/USDT --timeframes 1d 4h --timerange 20170101-

backtest:
	docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-paper-sma50-vol.json --strategy SmaVolTargetStrategy --timerange 20170817-

backtest-trend:
	docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-paper.json --strategy SmaTrendStrategy --timerange 20170817-

backtest-protections:
	docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-paper-sma50-vol.json --strategy SmaVolTargetStrategy --timerange 20170817- --enable-protections

official:
	docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-research.json --strategy-path /freqtrade/user_data/strategies/learning --strategy-list Strategy001 Strategy002 Strategy003 Strategy004 Strategy005 --timerange 20240101-

baselines:
	docker compose run --rm research /freqtrade/research/baselines.py

validate:
	docker compose run --rm research /freqtrade/research/validate.py

validate-entry:
	docker compose run --rm research /freqtrade/research/validate_entry.py

validate-entry-vol:
	docker compose run --rm research /freqtrade/research/validate_entry.py --family voltarget

validate-donchian:
	docker compose run --rm research /freqtrade/research/validate_donchian.py

validate-regime:
	docker compose run --rm research /freqtrade/research/validate_regime.py

dca:
	docker compose run --rm research /freqtrade/research/dca.py

backtest-dca:
	docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-dca-paper.json --strategy-list DcaDipStrategy DcaDipTrendStrategy --timerange 20170817- --enable-protections

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f freqtrade

watchdog:
	python3 ops/watchdog.py

watchdog-check:
	python3 ops/watchdog.py --dry-run

watchdog-api:
	python3 ops/watchdog.py --check-api

watchdog-test-alert:
	python3 ops/watchdog.py --test-alert

resume:
	rm -f state/killed
	docker compose up -d freqtrade

install-systemd:
	sudo cp ops/systemd/quant-freqtrade.service ops/systemd/quant-watchdog.service ops/systemd/quant-watchdog.timer /etc/systemd/system/
	sudo systemctl daemon-reload
	sudo systemctl enable --now quant-freqtrade.service quant-watchdog.timer

downside:
	docker compose run --rm research /freqtrade/research/downside.py

downside-deep:
	docker compose run --rm research /freqtrade/research/downside.py --dd-max -0.40 --rsi-max 30 --out research/out/downside_deep.json

direction:
	docker compose run --rm research /freqtrade/research/direction.py

validate-ema-rsi:
	docker compose run --rm research /freqtrade/research/validate_ema_rsi.py

funding:
	docker compose run --rm research /freqtrade/research/funding.py

market-making:
	python3 research/market_making.py

fng-dca:
	docker compose run --rm research /freqtrade/research/fng_dca.py

fng-dca-boost:
	docker compose run --rm research /freqtrade/research/fng_dca_boost.py

fng-dca-sensitivity:
	docker compose run --rm research /freqtrade/research/fng_dca_sensitivity.py

volume-profile:
	docker compose run --rm research /freqtrade/research/volume_profile.py --timeframe 1h --window-days 30

volume-profile-5m:
	docker compose run --rm research /freqtrade/research/volume_profile.py --timeframe 5m --window-days 30

support-confluence:
	docker compose run --rm research /freqtrade/research/support_confluence.py

all-levels:
	docker compose run --rm research /freqtrade/research/all_levels.py

level-probabilities:
	docker compose run --rm research /freqtrade/research/level_probabilities.py

montecarlo:
	docker compose run --rm research /freqtrade/research/montecarlo.py

montecarlo-regime:
	docker compose run --rm research /freqtrade/research/montecarlo_regime.py

montecarlo-soft:
	docker compose run --rm research /freqtrade/research/montecarlo_soft.py

montecarlo-nested:
	docker compose run --rm research /freqtrade/research/montecarlo_nested.py

ruin-leverage:
	docker compose run --rm research /freqtrade/research/ruin_leverage.py

trade-bootstrap:
	docker compose run --rm research /freqtrade/research/trade_bootstrap.py

stress-test:
	docker compose run --rm research /freqtrade/research/stress_test.py

funding-carry-sim:
	docker compose run --rm research /freqtrade/research/funding_carry_sim.py

test: test-watchdog test-research

test-watchdog:
	python3 -m unittest ops/test_watchdog.py

test-research:
	docker compose run --rm research -m unittest discover -s /freqtrade/tests -v

timeframe-sweep:
	docker compose run --rm research /freqtrade/research/timeframe_sweep.py

ingest-data:
	docker compose run --rm research -m quantlab.data.ingest --source all --start 2018-01-01

portfolio-backtest:
	docker compose run --rm research -m quantlab.cli.portfolio

dca-monthly:
	docker compose run --rm research /freqtrade/research/dca_monthly.py

dca-portfolios:
	docker compose run --rm research /freqtrade/research/dca_portfolios.py

btc-allocation:
	docker compose run --rm research /freqtrade/research/btc_allocation.py

btc-pairs:
	docker compose run --rm research /freqtrade/research/btc_pairs_report.py

btc-dxy:
	docker compose run --rm research /freqtrade/research/btc_dxy.py

btc-trio:
	docker compose run --rm research /freqtrade/research/btc_trio.py

validate-trio:
	docker compose run --rm research /freqtrade/research/validate_trio.py

dca-trio:
	docker compose run --rm research /freqtrade/research/dca_trio.py

charts:
	docker compose run --rm --entrypoint sh research -c "pip install --quiet -r /freqtrade/research/requirements-charts.txt && python /freqtrade/research/make_charts.py"

paper-init:
	docker compose run --rm research -m quantlab.cli.paper_portfolio init

paper-run:
	docker compose run --rm research -m quantlab.cli.paper_portfolio run

paper-loop:
	docker compose run --rm research -m quantlab.cli.paper_portfolio run --loop

paper-status:
	docker compose run --rm research -m quantlab.cli.paper_portfolio status

paper-reset:
	docker compose run --rm research -m quantlab.cli.paper_portfolio reset --yes

paper-check:
	docker compose run --rm research -m quantlab.cli.paper_portfolio check

dashboard:
	docker compose run --rm research /freqtrade/research/make_dashboard.py

help:
	@echo "Multi-Asset Quant Lab - main commands"
	@echo ""
	@echo "  make ingest-data         Download public prices/macro to Parquet"
	@echo "  make verify-data         Verify manifest checksums"
	@echo "  make portfolio-backtest  Multi-asset backtest"
	@echo "  make btc-trio            BTC/GLD/SPY trio grid"
	@echo "  make validate-trio       Walk-forward + bootstrap + sensitivity"
	@echo "  make dca-trio            10-year DCA 20/50/30 vs singles"
	@echo "  make charts              Regenerate docs/img/"
	@echo "  make paper-init          Create the 20/50/30 paper account"
	@echo "  make paper-run           Process new closes"
	@echo "  make paper-status        Paper bot snapshot"
	@echo "  make dashboard           Regenerate docs/dashboard.html"
	@echo "  make attribution         Rebalance vs buy & hold + OOS"
	@echo "  make pbo-trio            PBO / selection rank"
	@echo "  make policy-optimum      Buy & hold vs rebalanced optimum"
	@echo "  make allocation-grid     5% BTC/GLD/SPY grid + heatmaps"
	@echo "  make base-robustness     Compare 20/50/30 with lower-BTC bases"
	@echo "  make check-research      Validate attribution + PBO against expected"
	@echo "  make position-size       Size a long trade and check liquidation"
	@echo "  make btc-event-study     Sell-off / low-sweep event study"
	@echo "  make etf-flows           BTC ETF flow metrics and regimes"
	@echo "  make etf-flows-check     Verify ETF flow manifest/checksum"
	@echo "  make positioning         Funding/basis/OI/F&G regime"
	@echo "  make positioning-refresh Refresh positioning data + manifests"
	@echo "  make positioning-check   Verify positioning manifests/checksums"
	@echo "  make journal-stats       Manual trading journal stats"
	@echo "  make journal-context     Fill funding/OI/F&G at entry dates"
	@echo "  make test                Tests"
	@echo "  make up / make logs      Freqtrade paper + logs"

attribution:
	docker compose run --rm research /freqtrade/research/attribution.py

pbo-trio:
	docker compose run --rm research /freqtrade/research/pbo_trio.py

verify-data:
	docker compose run --rm research -m quantlab.data.ingest --verify
	docker compose run --rm research /freqtrade/research/etf_flows.py --verify
	docker compose run --rm research /freqtrade/research/positioning.py --check

policy-optimum:
	docker compose run --rm research /freqtrade/research/policy_optimum.py

allocation-grid:
	docker compose run --rm --entrypoint sh research -c "pip install --quiet -r /freqtrade/research/requirements-charts.txt && python /freqtrade/research/allocation_grid.py --plots"

base-robustness:
	docker compose run --rm research /freqtrade/research/base_robustness.py

check-research:
	docker compose run --rm research /freqtrade/research/attribution.py
	docker compose run --rm research /freqtrade/research/pbo_trio.py
	docker compose run --rm research /freqtrade/research/check_expected.py

position-size:
	docker compose run --rm research -m quantlab.cli.position --equity "$(or $(EQUITY),100000)" --risk-pct "$(or $(RISK),1)" --entry "$(or $(ENTRY),45000)" --stop "$(or $(STOP),40000)" --leverage "$(or $(LEV),3)" $(if $(TP),--take-profit "$(TP)",)

btc-event-study:
	docker compose run --rm research /freqtrade/research/btc_event_study.py

etf-flows:
	docker compose run --rm research /freqtrade/research/etf_flows.py

etf-flows-check:
	docker compose run --rm research /freqtrade/research/etf_flows.py --verify

positioning:
	docker compose run --rm research /freqtrade/research/positioning.py

positioning-refresh:
	docker compose run --rm research /freqtrade/research/positioning.py --refresh

positioning-check:
	docker compose run --rm research /freqtrade/research/positioning.py --check

journal-stats:
	docker compose run --rm research /freqtrade/research/journal_stats.py --journal "$(or $(JOURNAL),state/manual_journal.csv)"

journal-context:
	docker compose run --rm research /freqtrade/research/journal_context.py --journal "$(or $(JOURNAL),state/manual_journal.csv)"
