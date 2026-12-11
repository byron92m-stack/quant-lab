"""Check the research outputs against docs/data/expected.json.

Used by `make check-research` and the manual/weekly research-check workflow.
It expects the pinned window 2018-01-02 → 2026-12-07; if the data ends later,
either ingest with --end 2026-12-07 or update expected.json.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    for base in (ROOT / "research/out", ROOT / "docs/data"):
        path = base / name
        if path.exists():
            return json.loads(path.read_text())
    raise SystemExit(f"missing {name}; run the research pipeline first")


def main():
    expected = load("expected.json")
    pbo = load("pbo_trio.json")
    attribution = load("attribution.json")

    selected = pbo["selected_full"]
    holdout = pbo["selected_holdout"]
    pbo_values = [
        item["pbo"] for item in pbo.get("pbo", {}).values() if isinstance(item, dict) and "pbo" in item
    ]
    checks = [
        ("window.start", pbo.get("start"), expected["window"]["start"], None),
        ("window.end", pbo.get("end"), expected["window"]["end"], None),
        ("selected.cagr", selected["cagr"], expected["selected"]["cagr"], 0.002),
        ("selected.sharpe", selected["sharpe"], expected["selected"]["sharpe"], 0.01),
        ("selected.max_dd", selected["max_dd"], expected["selected"]["max_dd"], 0.002),
        ("holdout.cagr", holdout["cagr"], expected["holdout"]["cagr"], 0.002),
        ("holdout.sharpe", holdout["sharpe"], expected["holdout"]["sharpe"], 0.01),
        (
            "attribution.buy_hold_cagr",
            attribution["full"]["buy_hold"]["cagr"],
            expected["attribution"]["buy_hold_cagr"],
            0.002,
        ),
        (
            "attribution.premium_cagr",
            attribution["rebalancing_premium"]["cagr"],
            expected["attribution"]["premium_cagr"],
            0.002,
        ),
        (
            "attribution.cost_drag_cagr",
            attribution["rebalancing_premium"]["cost_drag_cagr"],
            expected["attribution"]["cost_drag_cagr"],
            0.0003,
        ),
        ("pbo.min", min(pbo_values), expected["pbo"]["min"], 0.01),
        ("pbo.max", max(pbo_values), expected["pbo"]["max"], 0.01),
        ("pbo.rank", pbo.get("selected_holdout_rank"), expected["pbo"]["rank"], 2),
        ("pbo.n", pbo.get("n"), expected["pbo"]["n"], 0),
    ]

    failed = []
    for name, actual, wanted, tolerance in checks:
        if tolerance is None:
            ok = str(actual) == str(wanted)
        else:
            ok = abs(float(actual) - float(wanted)) <= tolerance
        suffix = "" if tolerance is None else f" ± {tolerance}"
        print(f"{'OK  ' if ok else 'FAIL'} {name}: {actual} (expected {wanted}{suffix})")
        if not ok:
            failed.append(name)

    if failed:
        print(f"\n{len(failed)} check(s) failed: {', '.join(failed)}")
        raise SystemExit(1)
    print(f"\nall {len(checks)} checks passed")


if __name__ == "__main__":
    main()
