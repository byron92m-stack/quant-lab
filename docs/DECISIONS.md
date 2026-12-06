# Decisiones

| Decisión | Razón |
|---|---|
| `obm` queda como auditoría en `3efb1e0` | Separar datos/auditoría de ejecución; el laboratorio vive en `quant` |
| Freqtrade como motor | Backtest, dry-run, ejecución y DB en un solo lugar |
| BTC/USDT spot, 1d, long/flat, 1x | Menos ruido, menos costos, validación más simple |
| Estrategias simples antes de ML | 3.375 velas diarias no son muestras independientes; ML sería sobreajuste |
| Sin DeepAlpha/FreqAI por ahora | Complejidad y riesgo antes de tener una base validada |
| SMA50 + vol target 10 % al entrar | VT10 histórico: train Sharpe 1.207, max DD -20.1 % (borde), holdout 0.507 |
| VT7.5 entry-sized | Train DD -15.7 %, holdout 0.513/-7.4 %; paper en VT7.5 desde 2026-11-13 |
| VT5 entry-sized | Train DD -11.2 %, pero t 3.135 < 3.144; demasiado conservador por ahora |
| Harness entry-sized | El harness diario-rebalanceado no medía la estrategia real; se añadió validate_entry.py |
| On-chain CDD/fees/hashrate z30 | Probados como filtro/sizing; sin mejora material y PBO 0.900; no se promueven |
| Descartar VT20 | +1819 % pero 31.10 % underwater; no respeta el riesgo |
| Protecciones antes de dejar paper desatendido | Bloquean entradas tras pérdida diaria, drawdown o cascada de stops |
| Watchdog externo | Las protecciones no detectan proceso colgado ni datos viejos |
| Flatten + alertas antes de live | Un stop sin cerrar posición no protege en live; API local con auth y alertas externas |
| No usar softmax direccional en paper | Walk-forward 2020-2026 no supera base rate; no hay skill |
| Funding carry solo en research/paper | Carry estructural plausible, pero neto 5-8 % y con riesgos de margen/basis |
| No hacer market making BTCUSDT | Spread muy inferior a fees retail; es negocio HFT |
| DCA base + boost solo como acumulación | Mejora vs DCA base, pero es beta/timing; no es edge ni se pasa a paper |
| Sin live hasta 3-6 meses de paper | El backtest no es suficiente evidencia |

## Estrategias oficiales

`Strategy001` a `Strategy005` se probaron en 5m 2024-2026 y todas perdieron
(-23 % a -68 %, drawdowns 34-74 %). Se conservan en
`user_data/strategies/learning/` solo como material de estudio.
