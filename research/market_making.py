import json
import urllib.request


def fetch(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        return json.loads(response.read().decode())


def depth(book, bps):
    bid = float(book["bids"][0][0])
    ask = float(book["asks"][0][0])
    mid = (bid + ask) / 2
    threshold = mid * (1 - bps / 1e4)
    notional = sum(float(price) * float(qty) for price, qty in book["bids"] if float(price) >= threshold)
    return notional


def main():
    spot = fetch("https://api.binance.com/api/v3/depth?symbol=BTCUSDT&limit=50")
    perp = fetch("https://fapi.binance.com/fapi/v1/depth?symbol=BTCUSDT&limit=50")
    result = {}
    for name, book in (("spot", spot), ("perp", perp)):
        bid = float(book["bids"][0][0])
        ask = float(book["asks"][0][0])
        mid = (bid + ask) / 2
        result[name] = {
            "bid": bid,
            "ask": ask,
            "spread_bp": (ask - bid) / mid * 1e4,
            "top_bid_btc": float(book["bids"][0][1]),
            "top_ask_btc": float(book["asks"][0][1]),
            "bid_depth_usd_5bp": depth(book, 5),
            "bid_depth_usd_10bp": depth(book, 10),
        }
    result["fees"] = {
        "spot_maker_bp": 10.0,
        "futures_maker_bp": 2.0,
        "futures_taker_bp": 5.0,
        "note": "Binance VIP0 reference; confirm with the account. Maker rebates require volume tiers.",
    }
    result["verdict"] = (
        "spread is far below maker fees; retail market making on BTCUSDT is negative "
        "before adverse selection and inventory costs"
    )
    print(json.dumps(result, indent=2))
    with open("research/out/market_making.json", "w") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
