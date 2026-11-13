> **Nota histórica:** este prompt describe el estado previo a la corrección de los P1.
> Los resultados actuales (harness entry-sized, on-chain y kill switch) están en
> `docs/STRATEGY.md` y `research/README.md`.

# Prompt de auditoría externa

Copia y pega este prompt en otra sesión y otro modelo. La auditoría es **read-only**:
no debe modificar el repo, el bot, los datos ni systemd.

---

Actúa como auditor independiente de un laboratorio quant local. Tu trabajo es
encontrar errores, sesgos, agujeros de riesgo y afirmaciones no verificadas. No
debes arreglar nada; solo auditar y reportar.

Responde en español. Sé adversarial, concreto y basado en evidencia.

## 1. Contexto

- Proyecto: laboratorio local de trading sistemático BTC/USDT.
- Ruta: `/opt/quant`
- Estado: **paper trading**, no live.
- Objetivo del dueño: operar BTC como un desk quant sistemático, con validación
  honesta y riesgo controlado.
- Hay dos proyectos separados que NO forman parte de la ejecución:
  - `<obm>`: auditoría on-chain OBM, congelada en el commit `3efb1e0`.
  - `<bitcoin-node>`: nodo Bitcoin Core. No arrancarlo ni modificarlo.
- El laboratorio consume una copia de las 23 series on-chain de `obm` en
  `data/external/obm_capa3/`, pero **todavía no las usa** para señales.

## 2. Entorno

- Fedora, Docker + Docker Compose, systemd.
- Freqtrade 2026.9, imagen fijada por digest:
  `freqtradeorg/freqtrade@sha256:9d67afb8eb5f4e1210f4fb067efcbd5e005bd4f1c27f6f3888b8b9fc7f9b5199`
- Contenedor de paper: `quant-freqtrade`.
- DB de paper: `user_data/tradesv3.sma50vol.dryrun.sqlite`.
- systemd instalado y habilitado:
  - `quant-freqtrade.service`
  - `quant-watchdog.timer` → `quant-watchdog.service`
- El dueño no quiere live hasta completar 3-6 meses de paper.

## 3. Estado declarado (verifícalo, no lo asumas)

- Estrategia activa: `SmaVolTargetStrategy`.
- Mercado: BTC/USDT spot, 1d, long/flat, una posición, 1x.
- Entrada: cierre > SMA50.
- Salida: cierre < SMA50.
- Sizing: volatilidad objetivo 10 % anual, calculada con std 30d de log-returns × √365,
  cap 1x, implementada en `custom_stake_amount`.
- Stoploss: -50 % catastrófico. ROI mínimo desactivado.
- Órdenes: market.
- Protecciones en la estrategia:
  - `DailyLossGuard`: pérdida realizada diaria > 3 % del balance inicial → bloquea
    nuevas entradas hasta el siguiente día UTC.
  - `MaxDrawdown`: drawdown de equity > 20 % en 365 días → bloquea entradas 30 días.
  - `StoplossGuard`: 3 stoplosses en 365 días → bloquea entradas 30 días.
- Watchdog: `ops/watchdog.py`, timer cada 5 minutos; revisa contenedor, heartbeat,
  frescura de datos 1d de Binance y errores recientes; reinicia si el contenedor está
  caído o el heartbeat supera 10 minutos, máximo una vez cada 30 minutos.
- Último estado conocido del watchdog: `healthy: true`.
- Git: repo limpio, commits recientes:
  - `523dd2f` Initial quant lab
  - `2303c9f` Add SMA50 vol-target strategy and risk-budget validation
  - `22f814e` Add paper trading protections: daily loss, max drawdown, stoploss guard
  - `ca851b4` Add external watchdog and systemd units for unattended paper
  - `16d9b8f` Document watchdog maintenance stop order
  - `504dac5` Document quant terminal: strategy, research, data, decisions and roadmap
  - El HEAD puede incluir este prompt; reporta `git rev-parse HEAD`.

## 4. Archivos clave

- `README.md`
- `docs/ARCHITECTURE.md`
- `docs/STRATEGY.md`
- `docs/RUNBOOK.md`
- `docs/DECISIONS.md`
- `docs/ROADMAP.md`
- `docs/DATA.md`
- `research/README.md`
- `risk/README.md`
- `docker-compose.yml`
- `config/freqtrade-paper-sma50-vol.json`
- `config/freqtrade-paper.json`
- `config/freqtrade-research.json`
- `user_data/strategies/SmaVolTargetStrategy.py`
- `user_data/strategies/SmaTrendStrategy.py`
- `user_data/strategies/learning/`
- `user_data/protections/DailyLossGuard.py`
- `research/common.py`
- `research/baselines.py`
- `research/validate.py`
- `research/out/*.csv`
- `ops/watchdog.py`
- `ops/systemd/quant-freqtrade.service`
- `ops/systemd/quant-watchdog.service`
- `ops/systemd/quant-watchdog.timer`
- `user_data/data/binance/BTC_USDT-{1d,4h,5m}.feather`
- `data/external/obm_capa3/`
- `state/watchdog.json`
- `user_data/logs/freqtrade.log`

## 5. Datos

- Binance spot vía Freqtrade.
- 1d: 3.375 velas, 2017-08-17 → 2026-11-12.
- 4h: 20.237 velas, 2017-08-17 04:00 → 2026-11-13 12:00.
- 5m: 301.741 velas, 2024-01-01 → 2026-11-13.
- `data/external/obm_capa3/`: 23 series diarias, 2009-01-03 → 2026-10-08,
  copiadas de `obm` commit `3efb1e0`, con `SHA256SUMS`.
- Los datos locales están ignorados por git.

## 6. Resultados declarados

### Harness `research/validate.py`

22 configuraciones, 10 bps por lado, walk-forward 5 folds, PBO/CSCV 8 bloques,
DSR con N=22, t-hurdle 3.05. PBO de la familia: 0.000.

| Estrategia | Sharpe neto | Max DD | DSR | OOS último | Veredicto |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.321 | -14.6 % | 0.973 | 0.264 | ok |
| SMA50_VT15 | 1.303 | -21.1 % | 0.969 | 0.245 | ok |
| SMA50_VT20 | 1.286 | -27.3 % | 0.964 | 0.227 | ok |
| DONCH20_VT20 | 0.986 | -28.5 % | 0.797 | -0.764 | weak |

### Freqtrade backtest `SmaVolTargetStrategy` (VT10)

2017-10-16 → 2026-11-12: 89 trades, +477.68 %, Sharpe 1.24,
max underwater de wallet 18.38 %, drawdown absoluto 15.71 %, win rate 23.6 %.
Sin slippage configurado.

La variante VT20 daba +1819 % con 31.10 % underwater; se descartó.

### Estrategias oficiales

`Strategy001` a `Strategy005` en BTC/USDT 5m, 2024-01-01 → 2026-11-13:
todas negativas (-23 % a -68 %, drawdowns 34-74 %). Están aisladas en
`user_data/strategies/learning/` y no se usan en paper/live.

## 7. Qué debes verificar

### A. Look-ahead y leakage

- ¿El harness usa solo información disponible antes del retorno que mide?
- ¿`apply_costs_log` aplica el costo al turnover correcto?
- ¿Las señales están desplazadas una vela?
- ¿`custom_stake_amount` usa `target_exposure` de la vela actual o de la anterior?
  ¿Hay look-ahead en el cálculo de volatilidad?
- ¿`SmaVolTargetStrategy` entra en la apertura siguiente o al cierre de la vela de señal?
- ¿`process_only_new_candles`, `startup_candle_count` y `startup_candle_count=60`
  son suficientes para SMA50 + vol30?
- ¿`daily loss`, `MaxDrawdown` y `StoplossGuard` usan datos/trades correctos?
- ¿El backtest de Freqtrade y el harness miden lo mismo? ¿Por qué difieren Sharpe
  1.24 vs 1.321 y drawdowns 18.38 % vs 14.6 %?

### B. Estadística y validación

- ¿La fórmula de DSR es correcta? ¿La varianza de Sharpe se calcula sobre la familia
  correcta? ¿N=22 es el número honesto de trials?
- ¿PBO/CSCV está implementado correctamente? ¿El 0.000 es plausible con 22 configs?
- ¿El walk-forward es realmente out-of-sample? ¿Hay embargo/purga?
- ¿El holdout del 20 % se usó para seleccionar? ¿Hay data snooping?
- ¿El t-hurdle y el DSR son coherentes?
- ¿Los retornos son logarítmicos y las métricas anualizan con √365?
- ¿Hay sesgo de supervivencia, de selección o de mercado alcista?
- ¿La familia de 22 configuraciones se eligió antes o después de ver resultados?

### C. Datos

- ¿Hay gaps, duplicados, timezone inconsistente o velas incompletas?
- ¿El 1d/4h/5m viene de Binance spot y está bien alineado?
- ¿El 5m empieza en 2024; afecta eso a las estrategias oficiales?
- ¿Los datos externos on-chain están completos y con hashes verificables?
- ¿La API de Binance del watchdog mide frescura real del dato que consume el bot?

### D. Ejecución y costos

- ¿Freqtrade aplica fees de exchange? ¿Slippage? ¿Impacto de mercado?
- ¿Las órdenes market son realistas en 1d?
- ¿`stoploss_on_exchange=False` y el stoploss -50 % son suficientes?
- ¿El backtest asume fills imposibles?
- ¿El sizing por volatilidad respeta `min_stake`/`max_stake`?
- ¿La diferencia paper vs backtest es aceptable?

### E. Riesgo y kill switch

- ¿`DailyLossGuard` usa el día UTC correcto? ¿`starting_balance` es el adecuado?
- ¿`Trade.get_trades_proxy` devuelve solo trades cerrados del día?
- ¿Qué pasa si hay pérdidas no realizadas? ¿El guard no las ve?
- ¿`MaxDrawdown` con `calculation_mode: equity` mide lo que se cree?
- ¿`StoplossGuard` cuenta los stops correctos?
- ¿Las protecciones bloquean entradas pero no liquidan posiciones? ¿Es suficiente?
- ¿Qué pasa si el proceso se cuelga con una posición abierta?
- ¿Qué pasa si los datos están viejos pero el heartbeat sigue?
- ¿Hay un kill switch que cierre posiciones? ¿Se necesita para live?

### F. Watchdog y systemd

- ¿El parseo del heartbeat y la zona horaria son correctos?
- ¿La lectura del log es robusta (rotación, tamaño, líneas truncadas)?
- ¿El watchdog puede reiniciar en bucle? ¿El cooldown funciona?
- ¿`docker compose up -d` vs `restart` es correcto?
- ¿El servicio corre como `quant` con `SupplementaryGroups=docker`; funciona tras reboot?
- ¿El timer arranca tras reboot? ¿`OnBootSec`/`OnUnitActiveSec` son correctos?
- ¿Parar el bot con `make down` y el timer activo provoca que el watchdog lo reinicie?
- ¿El estado `state/watchdog.json` es suficiente o se necesitan alertas?
- ¿Hay riesgo de que el watchdog reinicie durante mantenimiento?

### G. Seguridad y reproducibilidad

- ¿Hay secretos en el repo? ¿`.env`, claves, tokens?
- ¿El contenedor corre como uid 1000? ¿Los permisos de DB/logs/state son correctos?
- ¿El dashboard/Hermes (no implementados) podrían exponer el bot?
- ¿La imagen está fijada por digest? ¿El repo está limpio?
- ¿Los resultados de research son reproducibles si `research/out` está ignorado?
- ¿La documentación coincide con el código? Señala discrepancias.

## 8. Reglas de la auditoría

- **No modifiques** `/opt/quant` ni `<obm>` ni `<bitcoin-node>`.
- **No** hagas commits, no instales paquetes, no cambies systemd, no cambies Docker.
- **No** ejecutes `make backtest`, `make validate`, `ops/watchdog.py`,
  `docker compose up/down/restart`, `systemctl start/stop`, `freqtrade trade`,
  `forceexit` ni nada que escriba, reinicie o pueda operar.
- **No** arranques ni pares el nodo Bitcoin.
- Comandos permitidos: `git status/log/show/diff`, `find`, `grep`, `sed -n`, `head`,
  `tail`, `cat`, `docker compose ps`, `docker compose logs --tail=200 freqtrade`,
  `docker inspect`, `systemctl status/list-timers/cat --no-pager`, `cat state/watchdog.json`,
  consultas SQLite en modo read-only, `python3` en `/tmp` para cálculos read-only,
  `sha256sum -c`.
- Si necesitas ejecutar algo dinámico, copia el repo a `/tmp/quant-audit-<nombre>`
  y usa otro nombre de proyecto Compose. Nunca toques el paper en ejecución.
- Si no puedes verificar algo, dilo explícitamente.

## 9. Formato del informe

1. **Resumen ejecutivo** (máximo 10 líneas).
2. **Tabla de severidad**:

| ID | Severidad | Título | Evidencia | Impacto | Fix recomendado |
|---|---|---|---|---|---|

Severidades:

- **P0**: invalida el backtest o hace inseguro el paper/live.
- **P1**: riesgo material o error probable.
- **P2**: mejora importante de robustez/operación.
- **P3**: higiene/documentación.

3. **Hallazgos detallados** con `archivo:línea`, comando y salida relevante.
4. **Verificación de afirmaciones**: tabla con “afirmación / verificado / evidencia”.
5. **Lo que está bien**.
6. **Veredicto final**: paper only / listo para más / bloqueadores antes de live.
7. **Preguntas abiertas** y cosas que no pudiste verificar.
8. **Metadata**: `git rev-parse HEAD`, fecha, modelo/sesión.

No des por buenas las cifras de la documentación. Recalcula o verifica lo que puedas.
