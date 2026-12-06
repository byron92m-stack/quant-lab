# Funding carry — simulación continua

Fecha: 2026-12-06. Binance BTCUSDT spot/perp, funding 8h.
Long spot 1,00 + short perp 1,00; capital 1,333 (margen a 3x).
Fees: 10 bps spot + 5 bps perp por lado (total 30 bps).
El equity incluye funding, cambio de basis y fees.

| Métrica | Valor |
|---|---:|
| Periodo | 2019-09-10 → 2026-11-20 |
| Funding acumulado | **82,2 %** (sobre notional) |
| Basis inicial / final | +1,3 bp / -8,2 bp |
| Efecto basis | +0,09 % |
| Fees | 0,30 % |
| Equity inicial / final | 1,3304 / 2,1537 |
| Retorno sobre capital | **+61,9 %** |
| Anualizado | **6,93 %** |
| Max DD | **-1,55 %** |
| Sharpe 8h anualizado | 5,49 |
| Funding positivo | 85,8 % |
| Funding 30d actual | 6,97 % anualizado |
| Funding 90d actual | 5,99 % anualizado |

## Lectura

- El carry neto es **~6,9 % anualizado** sobre capital a 3x, no el 11,4 %
  bruto del funding. El capital extra y los fees reducen el retorno.
- El max DD es bajo (-1,55 %), pero **no incluye** liquidación, gaps,
  margin calls, riesgo de exchange ni funding negativo extremo.
- El Sharpe 5,49 está inflado: el funding es casi determinista; no mide el
  riesgo de basis/margen/counterparty.
- El funding actual está comprimido (~6-7 % anualizado). En 2021 llegó a 30 %.
- Es un edge estructural, pero es un negocio de operaciones: spot + perp,
  margen, fees, basis y riesgo de exchange. No es Freqtrade.
- No usar leverage alto: a 3x el retorno es modesto; a 10x el riesgo de
  margin call/basis se dispara.

Reproducir: `make funding-carry-sim`.
Salida: `research/out/funding_carry_sim.json`.
