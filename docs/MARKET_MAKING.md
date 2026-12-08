# Market making — research

Date: 2026-11-19. BTCUSDT book snapshot.

## Snapshot

| Market | Spread | Top bid | Top ask | 5 bp bid depth |
|---|---:|---:|---:|---:|
| Spot | 0,0016 bp | 5,13 BTC | 0,23 BTC | 0,82 M USD |
| Perp | 0,016 bp | 6,32 BTC | 2,15 BTC | 0,56 M USD |

Binance VIP0 reference fees: spot maker 10 bp; futures maker 2 bp,
taker 5 bp. Confirm with the account; rebates require volume.

## Economics

Market making earns `captured spread - fees - adverse selection - inventory`.
With a 0,0016 bp spread on spot and a 10 bp maker fee, the spread is ~6.000 times
smaller than the fee. In perp, the spread is ~125 times smaller than the maker fee.

There is no retail edge in BTCUSDT even before adverse selection,
inventory, latency and cancellations. Those who run this business have
rebates, colocation, low latency, microstructure models and capital.

## What it would take to research it seriously

- Historical L2 data (data.binance.vision) and a queue simulator.
- Fee tier with rebates, not VIP0.
- Low latency and inventory management.
- Adverse selection and flow toxicity model.
- 24/7 infrastructure and reconciliation.

It is not a Freqtrade strategy. In this lab it is not viable.

## Conclusion

**Do not pursue market making in BTCUSDT with retail fees.** If in the future
you want to explore it, it would be in another market/venue with wider spreads and
proprietary data, assuming it is an infrastructure business, not an indicator bot.

Output: `research/out/market_making.json` (`make market-making`).
