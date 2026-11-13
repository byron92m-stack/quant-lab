.PHONY: download backtest official baselines validate up down logs

download:
	docker compose run --rm freqtrade download-data --exchange binance --pairs BTC/USDT --timeframes 1d 4h --timerange 20170101-

backtest:
	docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-paper.json --strategy SmaTrendStrategy --timerange 20170817-

official:
	docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-research.json --strategy-path /freqtrade/user_data/strategies/learning --strategy-list Strategy001 Strategy002 Strategy003 Strategy004 Strategy005 --timerange 20240101-

baselines:
	docker compose run --rm research /freqtrade/research/baselines.py

validate:
	docker compose run --rm research /freqtrade/research/validate.py

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f freqtrade
