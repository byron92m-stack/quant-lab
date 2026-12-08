# Paper portfolio bot — 20/50/30

Bot de **simulación** de la cartera 20 % BTC / 50 % GLD / 30 % SPY. No coloca
órdenes, no usa claves de exchange y no toca dinero real. Mantiene una cuenta
virtual en SQLite, la marca a mercado con cierres diarios públicos y rebalancea
el primer día hábil de cada mes.

## Por qué no Freqtrade

Freqtrade opera por par y asigna stake por trade; no es un motor de cartera con
pesos objetivo. Este bot es un pequeño motor de cartera aparte:

- Binance (BTC) + Yahoo (GLD, SPY) para precios diarios.
- Pesos objetivo, rebalanceo mensual, costos y deriva entre rebalanceos.
- Estado auditable: historial diario, trades y heartbeat.
- Sin claves: solo APIs públicas.

## Cómo funciona

1. **Datos T+1.** Solo procesa velas diarias cerradas. Si hoy es 2026-12-08,
   procesa hasta el cierre del 2026-12-07. Es el comportamiento honesto para una
   estrategia diaria.
2. **Rebalanceo mensual.** El primer día común con precios de los tres activos de
   cada mes vuelve a 20/50/30.
3. **Costos.** `turnover × equity × cost_bps / 1e4`, igual que el backtest.
   Por defecto 10 bps.
4. **Deriva.** Entre rebalanceos los pesos flotan con los precios; el `status`
   muestra la deriva frente al objetivo.
5. **Persistencia.** Todo va a `state/portfolio-paper.sqlite` (ignorado por Git).

La primera ejecución hace *backfill* desde `start_date` (2018-01-01 por defecto),
así que el bot arranca con un track record completo y luego sigue día a día.

**Base elegida (2026-12-08): 20/50/30**, por máximo CAGR in-sample con DD ≤ -30 %.
Se acepta OOS 8,3 % / 0,51, PBO ~0,5-0,6 y stress -40 %. Pesos fijos, paper only.

### Backfill vs forward

- Si `created_at` es muy posterior a `start_date`, el estado es **backfill**: la
  historia se simuló al crear la cuenta, no se vivió día a día.
- Si `start_date` es la fecha de creación (o un día antes), el estado es
  **forward**: track real desde ese cierre.
- `status.mode` expone `"backfill"` o `"forward"`; `forward_days` cuenta los días
  desde `created_at`.
- El dashboard muestra el **backfill research 2018-2026** (`RESEARCH · BACKFILL`);
  el forward $10k corre aparte y **no se muestra** en el dashboard.
- **Estado actual:** forward limpio de **$10.000 desde 2026-12-07**. El backfill
  2018-2026 se conserva localmente en
  `state/portfolio-paper-backfill-2018-2026.sqlite` (ignorado por Git) y en los
  docs/gráficos de research. Para reproducir el backfill, usa otro `db_path` y
  `start_date = 2018-01-01`; no resetees el forward.

## Arranque rápido

```bash
make paper-init      # crea la cuenta (10.000 USD por defecto)
make paper-run       # procesa el último cierre disponible
make paper-status    # equity, DD, pesos, deriva, próximo rebalanceo
```

Salida típica:

```text
portfolio-20-50-30  ·  paper portfolio
last date       2026-12-07  ·  stale 1d (max 5d)
equity          9,990.00 USD  (-0.10% since inception)
cash            0.00 USD
CAGR            n/a
max drawdown    +0.00%
weights         BTCUSDT 20.0% | GLD 50.0% | SPY 30.0%
target          BTCUSDT 20.0% | GLD 50.0% | SPY 30.0%
drift           BTCUSDT -0.0% | GLD +0.0% | SPY +0.0%
last rebalance  2026-12-07
next rebalance  2027-01-01
```

## Comandos

| Comando | Qué hace |
|---|---|
| `make paper-init` | Crea la cuenta con `start_date` y `initial_cash` del config |
| `make paper-run` | Procesa los cierres nuevos (idempotente) |
| `make paper-loop` | Igual, pero en bucle cada hora (foreground) |
| `make paper-status` | Snapshot legible; sale con código 1 si está stale |
| `make paper-reset` | Borra el estado y recrea la cuenta |

Directo en el contenedor:

```bash
docker compose run --rm research -m quantlab.cli.paper_portfolio status --json
docker compose run --rm research -m quantlab.cli.paper_portfolio run --as-of 2026-12-08
```

`--as-of` permite simular "como si hoy fuera" una fecha, útil para pruebas.

## Configuración

`config/portfolio-paper.json`:

```json
{
  "name": "portfolio-20-50-30",
  "weights": {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30},
  "initial_cash": 10000.0,
  "cost_bps": 10.0,
  "start_date": "2018-01-01",
  "db_path": "state/portfolio-paper.sqlite",
  "max_stale_days": 5
}
```

Para empezar de cero **hoy** en vez de hacer backfill:

```bash
make paper-reset                      # vuelve a 2018
# o edita start_date y ejecuta:
make paper-reset
make paper-run
```

Cambiar pesos: edita `weights`, `make paper-reset`, `make paper-run`.

## Dejarlo corriendo solo

Con `systemd` (recomendado), usando los archivos de `ops/systemd/`:

```bash
sudo cp ops/systemd/quant-portfolio-paper.* /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now quant-portfolio-paper.timer
systemctl list-timers | grep quant-portfolio
journalctl -u quant-portfolio-paper -f
```

El timer ejecuta `make paper-run` cada hora; como es idempotente, solo procesa
días nuevos. También puedes usar `nohup make paper-loop &` si no usas systemd.

## Salud y estado

- `state/portfolio-paper.heartbeat.json` se escribe en cada ejecución:

```json
{
  "name": "portfolio-20-50-30",
  "updated_at": "2026-12-08T21:46:54+00:00",
  "last_date": "2026-12-07",
  "stale_days": 1,
  "equity": 9990.0,
  "ok": true
}
```

- `make paper-status` devuelve **código 1** si `stale_days > max_stale_days`.
  Eso permite usarlo en un cron/watchdog sin parsear texto.
- La base SQLite contiene `account`, `positions`, `history`, `trades` y `meta`.

## Dashboard

```bash
make dashboard
```

Genera `docs/dashboard.html` (autocontenido, sin CDN) con equity, drawdown,
asignación actual vs objetivo, retornos mensuales, últimos trades y la validación
research. El dashboard muestra el **backfill research 2018-2026**; el forward
$10k corre aparte y no se muestra. También deja `docs/index.html` como redirect
para GitHub Pages y `docs/dashboard_data.json` con los mismos números.
Los resúmenes de research (`docs/data/*.json`) están versionados para que el
dashboard funcione también en un clon limpio.

## Limitaciones

- **Es una simulación**, no un broker. No hay órdenes, fills ni slippage real.
- **Datos T+1** y sin intradía: una cartera diaria no necesita ticks.
- **Sin calendario de festivos**: el "primer día hábil" es una aproximación de
  lunes a viernes; si el mercado está cerrado, el rebalanceo ocurre al siguiente
  día con datos.
- **Sin impuestos** ni retenciones.
- **Sin leverage** y sin short.
- El track record del backfill puede diferir ligeramente del backtest por el
  lag T+1 y por el momento exacto del rebalanceo.
- No es asesoría financiera.

## Relación con los resultados

El bot reproduce el backtest de `docs/PORTFOLIO_RESULTS.md`:

| Métrica | Backtest | Backfill research | Forward $10k |
|---|---:|---:|---:|
| CAGR | 17,0 % | 17,2 % | n/a (1 cierre) |
| Max DD | -29,8 % | -29,7 % | 0,0 % |
| Sharpe | 0,93 | ≈0,93 | n/a |
| Equity | — | 41.307 | 9.990 |

El backfill valida la implementación (T+1, precios de Yahoo, rebalanceo). El
forward no se compara todavía: lleva un cierre. No mezcles ambos.

## Siguiente paso

- Comparar el paper bot contra el backtest mes a mes.
- Alertas si el heartbeat queda stale o si la deriva supera un umbral.
- Opcional: vista Streamlit sobre `history` si se necesita filtrado interactivo.
