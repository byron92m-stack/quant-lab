# Arquitectura

El repo tiene **dos tracks** que comparten datos públicos, Docker y tests:

1. **Research / portfolio:** ETL directo → Parquet → backtest y validación →
   paper portfolio bot → dashboard.
2. **Bot cripto (Freqtrade):** OHLCV → estrategia VT7.5 → dry-run → watchdog.

Separarlos evita mezclar un motor de cartera multi-activo con un bot por par.

## Vista general

```mermaid
flowchart LR
    subgraph S["Datos públicos"]
        B[Binance]
        Y[Yahoo Finance]
        F[FRED]
    end

    subgraph R["Research / portfolio"]
        ETL["ETL directo<br/>quantlab.data.ingest"] --> P[("Parquet<br/>+ manifests")]
        P --> BT["Portfolio backtest<br/>quantlab.portfolio.backtest"]
        P --> RES["Research<br/>pares · trío · DCA · validación"]
        RES --> PB["Paper portfolio bot<br/>SQLite + heartbeat"]
        PB --> DASH["Dashboard HTML"]
        BT --> DOCS["docs/*.md + charts"]
        RES --> DOCS
    end

    subgraph Q["Bot cripto (Freqtrade)"]
        FD["download-data"] --> OH[("OHLCV<br/>feather")]
        OH --> ST["Estrategia VT7.5"]
        ST --> DRY["dry-run / paper"]
        DRY --> WD["Watchdog + alertas"]
    end

    B --> ETL
    Y --> ETL
    F --> ETL
    B --> FD
```

Texto equivalente del track de research:

```text
Binance / Yahoo / FRED
        │
        ▼
ETL directo (src/quantlab/data)
        │
        ▼
data/processed/*.parquet + data/catalog/manifests
        │
        ├── backtest de cartera (src/quantlab/portfolio/backtest.py)
        ├── research (pares, trío, DCA, walk-forward, bootstrap)
        ├── paper portfolio bot (src/quantlab/portfolio/paper.py → SQLite)
        └── dashboard (research/make_dashboard.py → docs/dashboard.html)
```

## Componentes

| Componente | Responsabilidad | Ruta |
|---|---|---|
| ETL | Descarga Binance/Yahoo/FRED y escribe Parquet + manifests | `src/quantlab/data/` |
| Config | Ventana de research (`RESEARCH_START`, `TRAIN_END`) | `src/quantlab/config.py` |
| Portfolio engine | Pesos, rebalanceo, costos, métricas | `src/quantlab/portfolio/backtest.py` |
| Research | Pares, trío, frontera, DCA, validación, atribución, PBO | `research/` |
| Paper bot | Cuenta 20/50/30, estado SQLite, heartbeat | `src/quantlab/portfolio/paper.py` |
| CLI paper | `init / run / status / reset` | `src/quantlab/cli/paper_portfolio.py` |
| Dashboard | HTML autocontenido desde SQLite | `research/make_dashboard.py` |
| Freqtrade | Descarga OHLCV, backtest y dry-run | `user_data/`, `config/` |
| Operación | Watchdog, systemd, alertas | `ops/` |
| Tests/CI | Rebalanceo, costos, idempotencia, watchdog | `tests/`, `.github/` |

## Contratos de datos

`data/processed/prices_daily.parquet`:

```text
date, open, high, low, close, adj_close, volume, asset, source
```

`data/processed/macro_daily.parquet`:

```text
date, value, series
```

Reglas:

- Fechas en UTC normalizadas a día.
- ETFs usan `adj_close`; BTC usa `close` (Binance no paga dividendos).
- El portfolio alinea por **fechas comunes**; no se hace forward-fill para trading.
- Los manifests guardan fuente, filas, rango y checksum.
- `data/`, `state/` y `research/out/` están fuera de Git.

## Runtime

| Servicio | Comando | Notas |
|---|---|---|
| Freqtrade paper | `make up` / `make logs` | `dry_run`, sin claves |
| Research | `docker compose run --rm research …` | Imagen fijada por digest |
| Paper portfolio | `make paper-run` o timer systemd | Escribe `state/` |
| Atribución | `make attribution` | Rebalanceo vs buy & hold + OOS |
| Selección | `make pbo-trio` | PBO CSCV y rank OOS |
| Política | `make policy-optimum` | Óptimo buy & hold vs rebalanceado |
| Datos | `make verify-data` | Checksums de manifests |
| Dashboard | `make dashboard` | HTML estático en `docs/` |
| Tests | `make test` | Watchdog + research unittest |
| Cierre research | `make check-research` | Attribution + PBO contra `docs/data/expected.json` |

Systemd:

- `quant-freqtrade.service`: levanta el bot.
- `quant-watchdog.timer`: revisa salud cada 5 min.
- `quant-portfolio-paper.timer`: ejecuta el paper portfolio cada hora.

## Seguridad y alcance

- **Demo only:** no hay órdenes reales ni claves de exchange en research.
- `.env` está gitignored; `.env.example` no contiene secretos.
- Claves de live, si algún día se usan: trade-only, sin retiro, IP allowlist,
  subcuenta y 2FA.
- El paper portfolio es una **simulación**; el dashboard es una foto de ese estado.

## Gates

Nada pasa a más riesgo si no cumple:

- backtest con costos y sin look-ahead;
- walk-forward con ventana OOS;
- comparación contra 60/40, 100 % BTC y equal weight;
- max drawdown dentro del presupuesto;
- paper estable y operación probada.

## Frontera con `obm`

`obm` es una auditoría on-chain separada. El laboratorio no la modifica; solo lee
una copia versionada en `data/external/obm_capa3/` con hashes. Esas series no se
usan en la cartera ni en paper.
