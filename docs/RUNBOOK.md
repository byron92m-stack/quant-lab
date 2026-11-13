# Runbook

## Descargar datos

```bash
make download
```

Descarga BTC/USDT 1d y 4h desde 2017. Los archivos quedan en
`user_data/data/binance/`.

## Backtest

```bash
make backtest              # SmaVolTargetStrategy
make backtest-protections   # SmaVolTargetStrategy + protecciones
make backtest-trend         # SmaTrendStrategy (baseline)
```

Los resultados se guardan en `user_data/backtest_results/`.

## Research

```bash
make baselines
make validate
make validate-entry
```

Salidas en `research/out/`:

- `baselines.csv`
- `validation_summary.csv`
- `validation_walkforward.csv`
- `validation_entry_summary.csv`
- `validation_entry_walkforward.csv`
- `onchain_features.csv`

## Paper trading

```bash
make up
make logs
```

Detener con el watchdog instalado:

```bash
sudo systemctl stop quant-watchdog.timer
make down
```

Reanudar:

```bash
make up
sudo systemctl start quant-watchdog.timer
```

Si el watchdog mató el bot (`state/killed`), reanudar con:

```bash
make resume
```

La DB de paper es `user_data/tradesv3.sma50vol.dryrun.sqlite`. No contiene claves.

## Protecciones

La estrategia define:

- `DailyLossGuard`: bloquea entradas hasta el siguiente día UTC si la pérdida realizada
  del día supera el 3 % del balance inicial.
- `MaxDrawdown`: bloquea entradas 30 días si el drawdown de equity supera el 20 % en
  365 días.
- `StoplossGuard`: bloquea entradas 30 días tras 3 stoplosses en 365 días.

Verificar al arrancar:

```bash
docker compose logs freqtrade | grep 'Using Protections'
```

Las protecciones bloquean nuevas entradas; no cierran posiciones abiertas. El watchdog
añade un kill switch duro que detiene el bot, pero tampoco liquida. Para live falta
un flatten probado.

## Watchdog

Revisa cada 5 minutos:

- contenedor `quant-freqtrade` en ejecución;
- último heartbeat con menos de 5 minutos y estado `RUNNING`;
- `data_through` del bot con antigüedad menor a 3 días;
- equity, drawdown y pérdida realizada diaria desde la DB;
- errores en la última hora.

Estado: `state/watchdog.json`. Ejecución manual:

```bash
make watchdog
python3 ops/watchdog.py --dry-run
```

Kill switch duro: si `data_through` supera 3 días, la pérdida realizada diaria supera
3 % o el drawdown supera 20 %, escribe `state/killed`, detiene el contenedor y **no**
lo reinicia. No liquida posiciones. Para reanudar:

```bash
make resume
```

Si el contenedor no está corriendo o el heartbeat supera 10 minutos, reinicia como
máximo una vez cada 30 minutos. Si el heartbeat no existe, también reinicia (con
gracia de 5 minutos desde el arranque).

## systemd

Instala el servicio del bot y el timer del watchdog:

```bash
make install-systemd
```

Verificar:

```bash
systemctl status quant-freqtrade.service
systemctl status quant-watchdog.timer
```

## Checklist antes de live

- [ ] Backtest con costos y slippage.
- [ ] Walk-forward y holdout documentados.
- [ ] DSR/PBO revisados.
- [ ] 3-6 meses de paper.
- [ ] Max drawdown dentro del presupuesto.
- [ ] Claves trade-only, sin retiro.
- [ ] IP allowlist y subcuenta.
- [ ] Kill switch duro probado (incluye flatten para live).
- [ ] Reconciliación de posiciones probada.

## Problemas comunes

- Sin datos: ejecutar `make download` y revisar `user_data/data/binance/`.
- La estrategia no encuentra el par: revisar `pair_whitelist` en la config.
- Permisos: el contenedor corre como uid 1000; los directorios deben pertenecer al usuario local.
- Config inválida: ejecutar `docker compose config` y revisar el log de Freqtrade.
