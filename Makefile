.PHONY: download backtest backtest-trend backtest-protections official baselines validate validate-entry validate-entry-vol validate-donchian validate-regime dca backtest-dca up down logs watchdog resume install-systemd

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

resume:
	rm -f state/killed
	docker compose up -d freqtrade

install-systemd:
	sudo cp ops/systemd/quant-freqtrade.service ops/systemd/quant-watchdog.service ops/systemd/quant-watchdog.timer /etc/systemd/system/
	sudo systemctl daemon-reload
	sudo systemctl enable --now quant-freqtrade.service quant-watchdog.timer
