"""Canonical paper portfolio target: 20% BTC / 50% GLD / 30% SPY.

This is the single owner of the headline weights. The paper bot still receives
its runtime weights from ``config/portfolio-paper.json``; a test pins that JSON
to this constant so the code, the paper state and the generated research docs
cannot drift apart silently.
"""

TARGET_NAME = "20/50/30"
TARGET_ASSETS = ("BTCUSDT", "GLD", "SPY")
TARGET_WEIGHTS = {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30}
TARGET_TUPLE = tuple(TARGET_WEIGHTS[asset] for asset in TARGET_ASSETS)
TARGET_KEY = "/".join(f"{weight:.2f}" for weight in TARGET_TUPLE)
TARGET_ID = f"portfolio-{TARGET_NAME.replace('/', '-')}"
