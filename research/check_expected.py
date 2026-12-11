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
            try:
                return json.loads(path.read_text())
            except (OSError, json.JSONDecodeError) as exc:
                raise SystemExit(f"invalid {path}: {exc}") from exc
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
    # Tolerances are tighter than one documented calendar step: the 2026-12-11
    # alignment moved full CAGR by 0.19 pp, so a future drift must explicitly
    # re-baseline expected.json instead of passing silently.
    checks = [
        ("window.start", pbo.get("start"), expected["window"]["start"], None),
        ("window.end", pbo.get("end"), expected["window"]["end"], None),
        ("selected.cagr", selected["cagr"], expected["selected"]["cagr"], 0.001),
        ("selected.sharpe", selected["sharpe"], expected["selected"]["sharpe"], 0.005),
        ("selected.max_dd", selected["max_dd"], expected["selected"]["max_dd"], 0.0005),
        ("holdout.cagr", holdout["cagr"], expected["holdout"]["cagr"], 0.001),
        ("holdout.sharpe", holdout["sharpe"], expected["holdout"]["sharpe"], 0.005),
        (
            "attribution.buy_hold_cagr",
            attribution["full"]["buy_hold"]["cagr"],
            expected["attribution"]["buy_hold_cagr"],
            0.001,
        ),
        (
            "attribution.premium_cagr",
            attribution["rebalancing_premium"]["cagr"],
            expected["attribution"]["premium_cagr"],
            0.001,
        ),
        (
            "attribution.cost_drag_cagr",
            attribution["rebalancing_premium"]["cost_drag_cagr"],
            expected["attribution"]["cost_drag_cagr"],
            0.0001,
        ),
        ("pbo.min", min(pbo_values), expected["pbo"]["min"], 0.01),
        ("pbo.max", max(pbo_values), expected["pbo"]["max"], 0.01),
        ("pbo.rank", pbo.get("selected_holdout_rank"), expected["pbo"]["rank"], 1),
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
