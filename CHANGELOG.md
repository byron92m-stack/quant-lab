# Changelog

## v0.1.27 — Cierre de re-auditoría
- Dashboard funciona en clon limpio: resúmenes en `docs/data` + warning.
- Convención OOS única (incluye 2025-01-02); BH 20/50/30 −0,5 %.
- PBO mostrado como rango 0,50–0,60; `DATA_PIPELINE` corregido.
- `make check-research` + workflow manual/semanal contra `expected.json`.
- Quickstart `cp .env.example .env`.

## v0.1.26 — Dashboard sin tarjeta forward
- El dashboard vuelve a mostrar solo el backfill research 2018-2026.
- El forward $10k sigue corriendo, pero no se muestra en el dashboard.

## v0.1.25 — Dashboard híbrido
- Vista principal: backfill research 2018-2026 (10 años).
- Tarjeta separada: forward $10.000 desde 2026-12-07.

## v0.1.24 — Forward limpio $10.000
- Paper reiniciado como forward desde 2026-12-07 con $10.000.
- Dashboard `PAPER · FORWARD`, estado vacío explícito y backfill preservado.
- Docs actualizados; el backfill 2018-2026 queda como research.

## v0.1.23 — Decisión: 20/50/30 base paper
- Registrada la elección y el riesgo aceptado (-30 % objetivo, -40 % stress).

## v0.1.22 — 100 USD por cartera
- `ALLOCATION_GRID.md`: columnas de valor final de 100 USD full y OOS.
- Resumen en `PORTFOLIO_RESULTS.md`.

## v0.1.21 — Malla de asignación 5 %
- `docs/ALLOCATION_GRID.md`: 231 carteras BTC/GLD/SPY en pasos de 5 %.
- Tablas por DD, por peso de BTC y por Sharpe OOS; heatmaps de DD/Sharpe/OOS.
- `make allocation-grid`; mapa de asignación en el dashboard.

## v0.1.20 — Remediación de auditoría externa
- Manifests en `data/catalog/manifests` con verificación (`make verify-data`).
- FRED: User-Agent por defecto, 3 reintentos y warning de cobertura.
- Ventana de research fijada en `quantlab/config.py`; CLI y scripts filtran a 2018.
- Atribución rebalanceo vs buy & hold y reality check OOS (`make attribution`).
- PBO CSCV y rank OOS (`make pbo-trio`); 20/50/30 no es el ganador OOS.
- Dashboard: etiqueta backfill/forward y sección "Lectura honesta".

## v0.1.19 — Publicación en GitHub
- Repo público `byron92m-stack/quant-lab`, GitHub Pages live y CI verde.
- README con dashboard live, badges, topics y enlaces de presentación.

## v0.1.18 — Documentación para empleadores
- `EXECUTIVE_SUMMARY.md`: problema, resultado, límites y dónde mirar.
- `METHODOLOGY.md`: universo, construcción, métricas y protocolo de validación.
- `ARCHITECTURE.md`: dos tracks (research/portfolio y bot cripto) con diagrama.
- `DATA_PIPELINE.md`: AAPL, flujo ETL y calidad de datos.

## v0.1.17 — Dashboard presentable
- Dashboard HTML autocontenido (`docs/dashboard.html`) desde el paper bot:
  equity, drawdown, asignación, retornos mensuales, trades y validación.
- Preview para README y redirect `docs/index.html` para GitHub Pages.
- `make dashboard`, badges y enlaces de presentación.

## v0.1.16 — Paper portfolio bot
- Motor de cartera 20/50/30 en SQLite con rebalanceo mensual, costos y deriva.
- CLI `init / run / status / reset`, heartbeat y timer systemd.
- Tests de rebalanceo, costos e idempotencia.

## v0.1.15 — Presentación
- Página `docs/PORTFOLIO_RESULTS.md` con gráficos de equity, frontera, DCA y validación.
- `LICENSE` MIT y CI que compila y corre los tests en la imagen fijada.

## v0.1.10–v0.1.14 — Research de cartera
- Pares BTC vs GLD, TLT, SHY, SPY y DXY; retornos reales y "papel mojado".
- Trío BTC + GLD + SPY, frontera completa y validación walk-forward/bootstrap.
- DCA 10 años 20/50/30 vs BTC/oro/SPY.

## v0.1.0–v0.1.9 — Base
- ETL directo Binance/Yahoo/FRED a Parquet + manifests.
- Backtest multi-activo, risk budget, vol target, macro overlay y satélite AAPL.
- DCA BTC 10 años y análisis del peso óptimo de BTC.
