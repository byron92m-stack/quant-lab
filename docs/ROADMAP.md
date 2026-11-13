# Roadmap

## Estado

- Paper corriendo con `SmaVolTargetStrategy`, target 10 %.
- Protecciones activas.
- Watchdog + systemd activos.
- Sin live.

## P0 — Alertas

- Telegram para watchdog unhealthy/restart.
- Telegram para activación de protecciones.
- Resumen diario de PnL, drawdown y posición.
- Requiere bot token y chat id; no consume tokens de LLM.

## P1 — Dashboard read-only

- Streamlit en `127.0.0.1:8501`.
- Equity, drawdown, posición abierta, últimas operaciones.
- Protecciones/locks, watchdog y frescura de datos.
- Baselines, validación y walk-forward.
- Sin botones de trading.
- Alternativa mínima: FreqUI para ver trades, pero no cubre research/risk.

## P2 — Hermes MCP read-only

Herramientas propuestas:

- `quant_status`: contenedor, heartbeat, watchdog, protecciones.
- `quant_pnl`: equity, drawdown, posición.
- `quant_trades`: últimas operaciones.
- `quant_research`: baselines y validación.
- `quant_logs`: últimas líneas.
- `quant_backtest`: correr un backtest y devolver el resumen.

Sin herramientas de ejecución, cambio de sizing, desactivación de protecciones ni
acceso a claves.

## P2 — Operación

- Backups de DB, logs y `state/`.
- Rotación de logs.
- Reconciliación de posiciones/órdenes.
- Chequeo de gaps y duplicados en datos locales.

## P3 — Research

- Features on-chain desde `data/external/obm_capa3`.
- Segundo activo (ETH) solo si el sistema base se mantiene.
- ML únicamente como régimen/sizing, con walk-forward y purga, después de agotar lo simple.

## Live

Solo después de:

- 3-6 meses de paper estable;
- drawdown dentro del presupuesto;
- reconciliación y kill switch probados;
- claves trade-only, IP allowlist, subcuenta y 2FA;
- runbook de incidentes probado.
