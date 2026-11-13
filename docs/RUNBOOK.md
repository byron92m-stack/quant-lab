# Runbook

## Descargar datos

```bash
make download
```

Descarga BTC/USDT 1d y 4h desde 2017. Los archivos quedan en
`user_data/data/binance/`.

## Backtest

```bash
make backtest        # SmaVolTargetStrategy
make backtest-trend  # SmaTrendStrategy (baseline)
```

Los resultados se guardan en `user_data/backtest_results/`.

## Research

```bash
make baselines
make validate
```

Salidas en `research/out/`:

- `baselines.csv`
- `validation_summary.csv`
- `validation_walkforward.csv`

## Paper trading

```bash
make up
make logs
```

Detener:

```bash
make down
```

La DB de paper es `user_data/tradesv3.sma50vol.dryrun.sqlite`. No contiene claves.

## systemd

```bash
sudo cp ops/systemd/quant-freqtrade.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now quant-freqtrade
```

## Checklist antes de live

- [ ] Backtest con costos y slippage.
- [ ] Walk-forward y holdout documentados.
- [ ] DSR/PBO revisados.
- [ ] 3-6 meses de paper.
- [ ] Max drawdown dentro del presupuesto.
- [ ] Claves trade-only, sin retiro.
- [ ] IP allowlist y subcuenta.
- [ ] Kill switch probado.
- [ ] Reconciliación de posiciones probada.

## Problemas comunes

- Sin datos: ejecutar `make download` y revisar `user_data/data/binance/`.
- La estrategia no encuentra el par: revisar `pair_whitelist` en la config.
- Permisos: el contenedor corre como uid 1000; los directorios deben pertenecer al usuario local.
- Config inválida: ejecutar `docker compose config` y revisar el log de Freqtrade.
