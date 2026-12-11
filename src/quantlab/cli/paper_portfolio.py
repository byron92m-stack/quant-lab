"""CLI for the 20/50/30 paper portfolio bot.

Examples (inside the research container):

    python -m quantlab.cli.paper_portfolio init
    python -m quantlab.cli.paper_portfolio run
    python -m quantlab.cli.paper_portfolio run --loop --interval 3600
    python -m quantlab.cli.paper_portfolio status
    python -m quantlab.cli.paper_portfolio status --json
    python -m quantlab.cli.paper_portfolio check
    python -m quantlab.cli.paper_portfolio reset --yes

The bot never places orders: it only simulates a virtual account.
"""

import argparse
import json
import sys
import time
from datetime import UTC, datetime

from quantlab.portfolio.paper import PaperPortfolio, load_config, run_once
from quantlab.portfolio.paper_check import check_paper

ROOT = "/freqtrade"
DEFAULT_CONFIG = f"{ROOT}/config/portfolio-paper.json"


def _config(path):
    return load_config(path)


def _pf(config):
    return PaperPortfolio.from_config(config)


def cmd_init(args):
    config = _config(args.config)
    portfolio = _pf(config)
    try:
        if portfolio.initialized() and not args.reset:
            print("paper account already exists; use `reset --yes` or `init --reset`", file=sys.stderr)
            return 1
        portfolio.init(
            start_date=args.start or config.get("start_date"),
            cash=args.cash if args.cash is not None else config.get("initial_cash"),
            reset=args.reset,
        )
        status = portfolio.status()
        print(f"initialized {config['name']} with {status['initial_cash']:.2f} USD from {status['start_date']}")
        print(f"db: {status['db_path']}")
        print("next: run `paper-run` to backfill and process the latest close")
        return 0
    finally:
        portfolio.close()


def cmd_run(args):
    config = _config(args.config)
    while True:
        try:
            processed, status = run_once(config, as_of=args.as_of)
            stamp = datetime.now(UTC).isoformat(timespec="seconds")
            if status["last_date"] is None:
                print(f"[{stamp}] no prices yet (account starts {status['start_date']})")
            else:
                print(
                    f"[{stamp}] processed {processed} day(s) | {status['last_date']} "
                    f"equity {status['equity']:.2f} USD"
                )
        except Exception as exc:  # noqa: BLE001 - keep the loop alive
            stamp = datetime.now(UTC).isoformat(timespec="seconds")
            print(f"[{stamp}] error: {exc}", file=sys.stderr)
            if not args.loop:
                return 1
        if not args.loop:
            return 0
        time.sleep(args.interval)


def cmd_status(args):
    config = _config(args.config)
    portfolio = _pf(config)
    try:
        status = portfolio.status()
    finally:
        portfolio.close()
    if args.json:
        print(json.dumps(status, indent=2, sort_keys=True))
    else:
        _print_status(status, config.get("max_stale_days", 5))
    stale = status.get("stale_days")
    if stale is not None and stale > config.get("max_stale_days", 5):
        return 1
    return 0


def _pct(value):
    return "n/a" if value is None else f"{value*100:+.2f}%"


def _print_status(status, max_stale_days):
    stale = status["stale_days"]
    stale_text = "n/a" if stale is None else f"{stale}d (max {max_stale_days}d)"
    print(f"{status['name']}  ·  paper portfolio")
    print(f"db              {status['db_path']}")
    print(f"last date       {status['last_date'] or 'n/a'}  ·  stale {stale_text}")
    print(f"equity          {status['equity']:,.2f} USD  ({_pct(status['total_return'])} since inception)")
    print(f"cash            {status['cash']:,.2f} USD")
    print(f"CAGR            {_pct(status['cagr'])}")
    print(f"max drawdown    {_pct(status['max_dd'])}")
    print(
        "weights         "
        + " | ".join(f"{a} {status['weights'][a]*100:5.1f}%" for a in status["weights"])
    )
    print(
        "target          "
        + " | ".join(f"{a} {status['target'][a]*100:5.1f}%" for a in status["target"])
    )
    print(
        "drift           "
        + " | ".join(f"{a} {status['drift'][a]*100:+5.1f}%" for a in status["drift"])
    )
    print(f"last rebalance  {status['last_rebalance'] or 'n/a'}")
    print(f"next rebalance  {status['next_rebalance']}")
    if stale is not None and stale > max_stale_days:
        print("status: STALE — data older than the configured limit", file=sys.stderr)


def cmd_check(args):
    config = _config(args.config)
    checks = check_paper(config, fetch=args.fetch)
    for check in checks:
        suffix = f": {check.detail}" if check.detail else ""
        print(f"{'OK  ' if check.ok else 'FAIL'} {check.name}{suffix}")
    failed = [check for check in checks if not check.ok]
    if failed:
        print(f"\n{len(failed)} check(s) failed", file=sys.stderr)
        return 1
    print(f"\npaper check: {len(checks)} OK")
    return 0


def cmd_reset(args):
    config = _config(args.config)
    if not args.yes:
        answer = input("reset the paper account and delete its state? [y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            print("aborted")
            return 1
    portfolio = _pf(config)
    try:
        portfolio.reset(start_date=config.get("start_date"), cash=config.get("initial_cash"))
        print(f"reset {config['name']} to {config['initial_cash']:.2f} USD from {config['start_date']}")
        return 0
    finally:
        portfolio.close()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="paper-portfolio")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    sub = parser.add_subparsers(dest="cmd", required=True)

    init = sub.add_parser("init", help="create the paper account")
    init.add_argument("--start", default=None)
    init.add_argument("--cash", type=float, default=None)
    init.add_argument("--reset", action="store_true")
    init.set_defaults(func=cmd_init)

    run = sub.add_parser("run", help="process new daily closes")
    run.add_argument("--loop", action="store_true", help="keep running forever")
    run.add_argument("--interval", type=int, default=3600, help="seconds between loops")
    run.add_argument("--as-of", default=None, help="simulate as if today were this date")
    run.set_defaults(func=cmd_run)

    status = sub.add_parser("status", help="show the account snapshot")
    status.add_argument("--json", action="store_true")
    status.set_defaults(func=cmd_status)

    check = sub.add_parser("check", help="validate the local paper state")
    check.add_argument(
        "--fetch",
        action="store_true",
        help="also compare the last rebalance prices with fresh providers",
    )
    check.set_defaults(func=cmd_check)

    reset = sub.add_parser("reset", help="wipe and recreate the account")
    reset.add_argument("--yes", action="store_true")
    reset.set_defaults(func=cmd_reset)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
