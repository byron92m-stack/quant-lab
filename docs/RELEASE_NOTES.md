# Release notes

## v0.1.60-portfolio — 2026-12-11

**Multi-Asset Quant Lab** — reproducible BTC/GLD/SPY research, validation and
paper trading. Demo only: no exchange keys, no live orders, no real money.

### Headline

- Paper base: **20% BTC / 50% GLD / 30% SPY**, monthly rebalance, 10 bps.
- Full sample 2018-2026: **17.2% CAGR / 0.94 Sharpe / -29.7% max DD**.
- Out-of-sample 2025-26: **8.1% / 0.50 / -24.5%** — documented honestly.
- Live dashboard: <https://byron92m-stack.github.io/quant-lab/>

### What is in this release

- Closed the architecture audit **#1-#7**:
  - rebalancing calendar extracted and pinned by tests;
  - paper price route documented, with `make paper-check`;
  - one manifest implementation;
  - `PaperPortfolio` split into `paper_engine` and `paper_store`;
  - one canonical `TARGET_WEIGHTS` owner;
  - research core (`calendar`, `metrics`, `simulate`);
  - read-only dashboard snapshot (`snapshot.py`).
- Added the base-robustness review: 20/50/30 remains the paper base for the
  author's risk profile; 5/50/45 is the documented fallback if risk tolerance
  falls.
- Closed the independent code/security audit blockers:
  - dashboard HTML escaping and hash-based CSP;
  - read-only SQLite for dashboard/check paths;
  - corrupt DB/JSON handled as checks, not tracebacks;
  - CI pinned by SHA, read-only token, fixed `docker run` instead of
    PR-controlled Compose;
  - `watchdog.env` ignored, Makefile variables quoted, `SOURCE_DATE_EPOCH`
    support.
- Packaging: 1280×640 social preview image in `docs/img/social_preview.png`.

### Reproduce

```bash
make ingest-data
make verify-data
make test
make check-research
make base-robustness
make dashboard
```

See [`docs/INDEX.md`](INDEX.md), [`README.md`](../README.md) and
[`CHANGELOG.md`](../CHANGELOG.md).

### Scope and limits

- Research and paper only; no live trading, keys or real money.
- One historical window with changing regimes; OOS is weaker than the full
  sample; no proven directional alpha.
- Simplified costs/slippage; no order book.
- Not financial advice.
