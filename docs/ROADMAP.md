# Roadmap

## Estado

- Paper corriendo con `SmaVolTargetStrategy`, target 7.5 %.
- Protecciones activas.
- Watchdog + systemd activos, con kill switch duro (data stale, daily loss, drawdown).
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
- Resume manual tras un kill (`make resume`).

## P3 — Research

- Features on-chain: probadas CDD/fees/hashrate z30; sin mejora material; PBO 0.900. No promover.
- Grid/dip-buy: probado 1h y 4h; ambas variantes pierden (-69.6 % y -30.3 %) con DD 45-76 %. No promover. Un grid real requiere Hummingbot, filtro de rango y límite de inventario.
- DCA pasivo: lump sum gana en 2017-2026 (ROI 1.566 % vs 370 %), DCA reduce DD (-68 % vs -83 %). Es acumulación, no alpha.
- DCA activo (4 entradas): 2024-2026 +15.8 %/DD 12.7 %, pero 2017-2026 -14.4 %/DD 52.4 %. No promover.
- Donchian entry-sized (2017-10-16 → 2026): holdout negativo; SMA50_VT7.5 sigue siendo el control. No promover.
- Filtros de régimen SMA200/ADX sobre VT7.5: bajan DD pero empeoran holdout; PBO 1.000. No promover.

- Vol target: paper en VT7.5 desde 2026-11-13 (train DD -15.7 %, holdout 0.513).
- Próximo: features que requieran realized value (NUPL/MVRV) o régimen; solo si el harness alineado las justifica.
- Segundo activo (ETH) solo si el sistema base se mantiene.
- ML únicamente como régimen/sizing, con walk-forward y purga, después de agotar lo simple.

## Live

Solo después de:

- 3-6 meses de paper estable;
- drawdown dentro del presupuesto;
- reconciliación y kill switch probados;
- claves trade-only, IP allowlist, subcuenta y 2FA;
- runbook de incidentes probado.
