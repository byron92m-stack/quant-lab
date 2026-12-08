# Roadmap

## Estado

- Paper corriendo con `SmaVolTargetStrategy`, target 7.5 %.
- Protecciones activas.
- Watchdog + systemd activos, con kill switch duro (data stale, daily loss, drawdown).
- Flatten vía API local + alertas de watchdog implementados (2026-11-18).
- Sin live.

## P0 — Alertas

- [x] Alertas de watchdog (kill, flatten fallido, restart, unhealthy/recovered, errores)
  a `state/alerts.jsonl`, Telegram y webhook opcional.
- [ ] Telegram para activación de protecciones.
- [ ] Resumen diario de PnL, drawdown y posición.
- Requiere bot token y chat id; no consume tokens de LLM.

## P1 — Dashboard read-only

- Streamlit en `127.0.0.1:8501`.
- Equity, drawdown, posición abierta, últimas operaciones.
- Protecciones/locks, watchdog y frescura de datos.
- Baselines, validación y walk-forward.
- Sin botones de trading.
- Alternativa mínima: FreqUI para ver trades, pero no cubre research/risk.

## P2 — Operación

- Backups de DB, logs y `state/`.
- Rotación de logs.
- Reconciliación de posiciones/órdenes.
- Chequeo de gaps y duplicados en datos locales.
- Resume manual tras un kill (`make resume`).
- [x] Flatten del watchdog vía API local + stop (probado con mock).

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
- Softmax direccional (3 clases y binario): walk-forward sin skill; no promover (`docs/DIRECTION.md`).
- EMA dirección + RSI momento: holdout negativo, PBO 0.786; no promover (`docs/EMA_RSI_TEST.md`).
- Funding/basis carry: 11,4 % bruto histórico, 6-7 % actual; plausible pero requiere executor spot+perp, margen y bajo apalancamiento (`docs/FUNDING_CARRY.md`).
- Market making BTCUSDT: spread 0,0016-0,016 bp vs fees 2-10 bp; no viable retail (`docs/MARKET_MAKING.md`).
- Volume Profile desde OHLCV 1h/5m: POC ~59,4k, VAL 45-47k; herramienta de niveles, no señal standalone (`docs/VOLUME_PROFILE.md`).
- Confluencia de niveles 40-100k: 40-42k soporte, 45-47k resistencia, 59-68k oferta, 68-72k resistencia mayor; 36-39k volumen fino (`docs/SUPPORT_CONFLUENCE.md`).
- Niveles de 0 al máximo: tabla completa con volumen, swings y ATR (`docs/ALL_LEVELS.md`).
- Temporalidades 4h/1h: no mejoran holdout; 1h Sharpe 0,07; no promover (`docs/TIMEFRAME_TEST.md`).
- Cartera BTC+GLD+SHY+SPY+TLT (+AAPL satélite): risk budget + AAPL 10 % Sharpe 0,81/DD -20,8 %; 60/40 holdout 0,68; macro overlay no mejora claro (`docs/PORTFOLIO_TEST.md`).
- DCA mensual BTC 10 años: 12.100 USD → 65.585 USD, XIRR 31,8 %, DD BTC -83,4 % (`docs/DCA_10Y.md`).
- DCA 10y: risk budget + AAPL 10 % XIRR 8,2 %/DD -15,2 %, mejor que 60/40 5,0 %/-18,9 %; BTC 32,1 %/-79,4 % (`docs/DCA_PORTFOLIOS_10Y.md`).
- Peso BTC: máximo Sharpe full con 5 % BTC + risk budget ex-BTC; holdout favorece 0 %; >20 % empeora DD/Sharpe (`docs/BTC_ALLOCATION.md`).
- Pares: BTC+GLD/SPY 10–20 % bajan DD a ~-34 %; BTC+TLT falla; BTC+SHY protege pero rinde 1,9 % (`docs/BTC_PAIRS.md`).
- Trío BTC+GLD+SPY: 10 % BTC / 50 GLD / 40 SPY → 15,4 % CAGR, DD -23,5 %, Sharpe 1,02, holdout 0,76 (`docs/BTC_TRIO.md`).
- Validación 20/50/30: 17,0 %/-29,8 % full pero 8,3 % holdout; bootstrap ~50 % de romper -30 % y ~20 % de -40 %; reselección anual no mejora (`docs/TRIO_VALIDATION.md`).
- DCA 10y 20/50/30: 12.100 → 34.003, XIRR 19,7 %, DD cuenta -24,4 %; BTC 66.523/32,1 %/-79,4 %; trío gana a oro y SPY en retorno y DD (`docs/DCA_TRIO.md`).
- Paper portfolio bot 20/50/30: motor diario en SQLite, rebalanceo mensual, heartbeat y timer systemd; reproduce el backtest (17,2 % CAGR, -29,7 % DD) (`docs/PAPER_PORTFOLIO.md`).
- Dashboard HTML autocontenido sobre el paper bot (equity, drawdown, heatmap, trades, validación); listo para GitHub Pages desde `/docs` (`docs/dashboard.html`).
- Auditoría externa (2026-12): corregidos manifests/FRED/ventana; añadidos atribución rebalanceo vs buy & hold, PBO/rank y etiqueta backfill/forward. 20/50/30 no es ganador OOS; base robusta 5/50/45 o 10/50/40 (`docs/SELECTION_BIAS.md`).
- Probabilidades por nivel: 2R antes de stop; muestras 2-7, sin edge robusto (`docs/LEVEL_PROBABILITIES.md`).
- Monte Carlo 90d: BTC p5 26k/p95 82k; VT7.5 DD p5 -11,5 % vs BTC -49,9 % (`docs/MONTECARLO.md`).
- Monte Carlo condicionado bear_highvol: BTC p5 32,8k/mediana 48,9k; VT7.5 flat, DD ~-0,7 % (`docs/MONTECARLO_REGIME.md`).
- Soft regime + pooling + 1h: soft mediana BTC +0,7 %, hard +11,1 % (n=308); sin confirmación robusta (`docs/MONTECARLO_SOFT.md`).
- Bootstrap anidado: hard mediana +9,3 % (IC 4,1-16,8), soft +1,7 % (IC -5,3 a 6,1); no hay confirmación robusta (`docs/MONTECARLO_NESTED.md`).
- Ruina/apalancamiento: BTC 2x 20 % ruina a 1 año, 3x 41 %, 5x 62 %; VT7.5 10x DD>50 % en 74 % (`docs/RUIN_LEVERAGE.md`).
- DCA con F&G extremo (compra en miedo, vende en avaricia): 12,3 % vs 284,8 % de DCA semanal; cash drag; no promover (`docs/FNG_DCA_TEST.md`).
- DCA base + boost en miedo: 2x 45,1k / 3x 52,0k vs 38,5k base; con reserva 20 %: 38,1k vs 32,8k base. Mejora acumulación pero es más beta; vender en avaricia destruye retorno. Sensibilidad 2018-2024: +5,3k a +2; no es edge (`docs/FNG_DCA_BOOST_TEST.md`).

## Live

Solo después de:

- 3-6 meses de paper estable;
- drawdown dentro del presupuesto;
- reconciliación y kill switch probados;
- claves trade-only, IP allowlist, subcuenta y 2FA;
- runbook de incidentes probado.
