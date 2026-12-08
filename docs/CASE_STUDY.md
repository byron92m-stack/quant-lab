# Case study — BTC quant research lab

> **Alcance:** este documento cubre el track de estrategia BTC/Freqtrade. Para la
> cartera multi-activo y el resultado principal, ver `docs/EXECUTIVE_SUMMARY.md` y
> `docs/PORTFOLIO_RESULTS.md`.

## Problema

¿Existe un edge robusto en BTC spot 1d con reglas simples, después de costos, para
una cuenta retail? El proyecto debía responder eso sin autoengaño y sin poner
capital real en una hipótesis no validada.

## Restricciones

- BTC/USDT spot, long/flat, una posición, sin apalancamiento.
- Datos públicos; sin claves en research.
- Costos 10 bps por lado.
- Reproducible con Docker/Freqtrade.
- Paper only hasta completar los gates.

## Método

- Baselines: SMA, momentum, Donchian, vol targeting, RSI.
- Backtest con Freqtrade y harness entry-sized alineado.
- Train ≤2024-12-31; holdout 2025-2026.
- DSR/PBO, walk-forward, costos.
- Monte Carlo, bootstrap de trades, ruina/apalancamiento y stress por regímenes.
- Research de niveles: volume profile, swings, ATR.

## Qué sobrevivió

**SMA50 + VT7.5** es el control:

- Full sample: +15,1 % CAGR, DD -15,7 %.
- Stress 2018/2020/2021/2022/2025-26: DD ≤15,7 %.
- Trade bootstrap: histórico +300,8 %/DD -8,1 %, pero DD p5 -24,8 %.
- Paper: 0 trades al inicio; no hay evidencia forward suficiente.

## Qué se descartó

- Grid 1h/4h: -27 % a -70 %.
- DCA activo: full sample -14 % y DD 52 %.
- Donchian entry-sized: holdout negativo.
- Filtros SMA200/ADX: bajan DD, empeoran holdout; PBO 1.0.
- EMA/RSI: holdout negativo.
- Softmax direccional: sin skill.
- Market making retail: spread << fees.
- DCA con F&G: cash drag; boost solo como tilt, no edge.

## Riesgo

- Ruina BTC 2x a 1 año: 20 %; 3x: 41 %; 5x: 62 %.
- VT7.5 a 10x: DD>50 % en 74 % de paths; no usable.
- Conclusión: 1x o menos; paper only.

## Conclusión

No se encontró un edge direccional robusto. El proyecto demuestra:

- ingeniería de datos y backtesting;
- validación OOS y multiple-testing;
- simulación y risk engineering;
- capacidad de documentar y matar ideas.

El siguiente paso no es otro indicador: es 3-6 meses de paper, operación probada
y, si acaso, funding carry como línea estructural separada.

## Links

- `README.md`
- `docs/STRATEGY.md`
- `docs/STRESS_TEST.md`
- `docs/TRADE_BOOTSTRAP.md`
- `docs/MONTECARLO_NESTED.md`
- `docs/RUIN_LEVERAGE.md`
- `docs/FUNDING_CARRY_SIM.md`
