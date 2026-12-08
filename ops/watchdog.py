#!/usr/bin/env python3
import argparse
import base64
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

ROOT = Path(os.environ.get("QUANT_ROOT", Path(__file__).resolve().parents[1]))
LOG = ROOT / "user_data/logs/freqtrade.log"
STATE = ROOT / "state/watchdog.json"
KILLED = ROOT / "state/killed"
DB = ROOT / "user_data/tradesv3.sma50vol.dryrun.sqlite"
CONFIG = ROOT / "config/freqtrade-paper-sma50-vol.json"
ENV_FILES = (ROOT / ".env", ROOT / "ops/watchdog.env")
ALERTS = ROOT / "state/alerts.jsonl"
CONTAINER = "quant-freqtrade"
DEFAULT_API_URL = "http://127.0.0.1:8082/api/v1"
API_TIMEOUT = 10
FLATTEN_TIMEOUT = 45
HEARTBEAT_LIMIT = 300
RESTART_AFTER = 600
RESTART_COOLDOWN = 1800
DATA_LIMIT_HOURS = 36
DATA_STALE_DAYS = 3
DAILY_LOSS_LIMIT = 0.03
DRAWDOWN_LIMIT = 0.20
BINANCE_URL = (
    "https://api.binance.com/api/v3/klines"
    "?symbol=BTCUSDT&interval=1d&limit=1"
)


def now_utc():
    return datetime.now(UTC)


def load_env_files():
    for path in ENV_FILES:
        if not path.exists():
            continue
        for raw in path.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export ") :].strip()
            key, separator, value = line.partition("=")
            if not separator:
                continue
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key:
                os.environ.setdefault(key, value)


def api_url():
    return os.environ.get("WATCHDOG_API_URL", DEFAULT_API_URL).rstrip("/")


def api_auth_header():
    password = os.environ.get("FREQTRADE_API_PASSWORD", "")
    if not password:
        raise RuntimeError("FREQTRADE_API_PASSWORD is not configured")
    username = os.environ.get("FREQTRADE_API_USERNAME", "quant")
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


def api_request(method, path, payload=None, timeout=API_TIMEOUT):
    data = None
    headers = {"Accept": "application/json", **api_auth_header()}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        api_url() + path, data=data, headers=headers, method=method
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read().decode("utf-8")
    return json.loads(body) if body else None


def api_status():
    result = api_request("GET", "/status")
    return result if isinstance(result, list) else []


def flatten_open_trades(db_open_trades, dry_run=False):
    if dry_run:
        return {"attempted": False, "ok": True, "reason": "dry-run"}
    try:
        open_trades = api_status()
    except Exception as exc:
        if db_open_trades == 0:
            return {
                "attempted": False,
                "ok": True,
                "reason": "api unavailable; db reports no open trades",
                "error": type(exc).__name__,
            }
        return {
            "attempted": False,
            "ok": False,
            "error": f"api status: {type(exc).__name__}",
            "db_open_trades": db_open_trades,
        }
    if not open_trades:
        return {"attempted": False, "ok": True, "reason": "no open trades"}
    started = now_utc()
    try:
        api_request("POST", "/forceexit", {"tradeid": "all"})
    except Exception as exc:
        return {
            "attempted": True,
            "ok": False,
            "error": f"forceexit: {type(exc).__name__}",
            "open_before": len(open_trades),
        }
    deadline = time.monotonic() + FLATTEN_TIMEOUT
    remaining = open_trades
    while time.monotonic() < deadline:
        time.sleep(3)
        try:
            remaining = api_status()
        except Exception:
            continue
        if not remaining:
            return {
                "attempted": True,
                "ok": True,
                "open_before": len(open_trades),
                "open_after": 0,
                "waited_seconds": round((now_utc() - started).total_seconds(), 1),
            }
    return {
        "attempted": True,
        "ok": False,
        "error": "flatten timeout",
        "open_before": len(open_trades),
        "open_after": len(remaining),
        "waited_seconds": round((now_utc() - started).total_seconds(), 1),
    }


def alert_state(state):
    keys = (
        "healthy",
        "action",
        "kill_reason",
        "open_trades",
        "equity",
        "drawdown",
        "daily_loss",
        "data_through",
        "flatten",
    )
    return {key: state.get(key) for key in keys}


def send_alert(event, severity, message, state, dry_run=False):
    payload = {
        "ts": now_utc().isoformat(),
        "event": event,
        "severity": severity,
        "message": message,
        "state": alert_state(state),
    }
    text = f"[{severity.upper()}] {event}: {message}"
    if dry_run:
        print(f"ALERT {text}")
        return []
    ALERTS.parent.mkdir(parents=True, exist_ok=True)
    with ALERTS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
    channels = ["log"]
    token = os.environ.get("WATCHDOG_TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("WATCHDOG_TELEGRAM_CHAT_ID", "").strip()
    if token and chat_id:
        data = urllib.parse.urlencode(
            {"chat_id": chat_id, "text": text[:4000]}
        ).encode("utf-8")
        request = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=data,
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                response.read()
            channels.append("telegram")
        except Exception as exc:
            channels.append(f"telegram_error:{type(exc).__name__}")
    webhook = os.environ.get("WATCHDOG_ALERT_WEBHOOK", "").strip()
    if webhook:
        request = urllib.request.Request(
            webhook,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                response.read()
            channels.append("webhook")
        except Exception as exc:
            channels.append(f"webhook_error:{type(exc).__name__}")
    print(f"ALERT {text} channels={','.join(channels)}")
    return channels


def tail_lines(path, max_bytes=200_000):
    if not path.exists():
        return []
    with path.open("rb") as handle:
        handle.seek(0, 2)
        size = handle.tell()
        handle.seek(max(0, size - max_bytes))
        data = handle.read().decode("utf-8", errors="replace")
    return data.splitlines()


def parse_timestamp(line):
    match = re.match(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})", line)
    if not match:
        return None
    return datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S,%f").replace(
        tzinfo=UTC
    )


def parse_db_datetime(value):
    if not value:
        return None
    text = str(value)
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
            try:
                parsed = datetime.strptime(text, fmt)
                break
            except ValueError:
                continue
        else:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed


def docker_running():
    try:
        result = subprocess.run(
            ["docker", "inspect", "-f", "{{.State.Running}}", CONTAINER],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.returncode == 0 and result.stdout.strip() == "true"
    except Exception:
        return False


def docker_started_at():
    try:
        result = subprocess.run(
            ["docker", "inspect", "-f", "{{.State.StartedAt}}", CONTAINER],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode != 0:
            return None
        raw = result.stdout.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        parsed = datetime.fromisoformat(raw)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=UTC)
        return parsed
    except Exception:
        return None


def heartbeat():
    for line in reversed(tail_lines(LOG)):
        if "Bot heartbeat" not in line:
            continue
        timestamp = parse_timestamp(line)
        if timestamp is None:
            continue
        match = re.search(r"state='([^']+)'", line)
        return timestamp, match.group(1) if match else None
    return None, None


def data_through():
    for line in reversed(tail_lines(LOG)):
        match = re.search(r"data_through=(\d{4}-\d{2}-\d{2})", line)
        if match:
            return date.fromisoformat(match.group(1))
    return None


def exchange_data():
    try:
        with urllib.request.urlopen(BINANCE_URL, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
        open_time = datetime.fromtimestamp(int(payload[0][0]) / 1000, tz=UTC)
        close = float(payload[0][4])
        age_hours = (now_utc() - open_time).total_seconds() / 3600
        return age_hours, close
    except Exception:
        return None, None


def recent_errors():
    cutoff = now_utc() - timedelta(hours=1)
    count = 0
    last = None
    for line in tail_lines(LOG, max_bytes=500_000):
        if "ERROR" not in line and "Exception" not in line:
            continue
        timestamp = parse_timestamp(line)
        if timestamp is not None and timestamp >= cutoff:
            count += 1
            last = line
    return count, last


def load_state():
    try:
        return json.loads(STATE.read_text())
    except Exception:
        return {}


def save_state(data):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(data, indent=2))


def can_restart(state, now):
    last = state.get("last_restart")
    if not last:
        return True
    try:
        last_dt = datetime.fromisoformat(last)
    except ValueError:
        return True
    return now - last_dt >= timedelta(seconds=RESTART_COOLDOWN)


def restart_container(running):
    if running:
        command = ["docker", "compose", "restart", "freqtrade"]
    else:
        command = ["docker", "compose", "up", "-d", "freqtrade"]
    try:
        result = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )
        return result.returncode == 0
    except Exception:
        return False


def stop_container():
    try:
        subprocess.run(
            ["docker", "compose", "stop", "freqtrade"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except Exception:
        pass


def load_starting_balance():
    try:
        config = json.loads(CONFIG.read_text())
        return float(config.get("dry_run_wallet", 10000))
    except Exception:
        return 10000.0


def load_trades():
    if not DB.exists():
        return []
    try:
        connection = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=5)
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "select pair,is_open,amount,open_rate,stake_amount,"
            "close_profit_abs,close_date from trades"
        ).fetchall()
        connection.close()
        return [dict(row) for row in rows]
    except Exception:
        return []


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def risk_snapshot(now, price, trades, state, starting_balance):
    realized = sum(
        number(trade["close_profit_abs"]) for trade in trades if not bool(trade["is_open"])
    )
    open_trades = [trade for trade in trades if bool(trade["is_open"])]
    if not open_trades:
        open_pnl = 0.0
    elif price is not None:
        open_pnl = sum(
            number(trade["amount"]) * price - number(trade["stake_amount"])
            for trade in open_trades
        )
    else:
        open_pnl = None

    equity = starting_balance + realized + open_pnl if open_pnl is not None else None
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    daily_realized = 0.0
    for trade in trades:
        if bool(trade["is_open"]):
            continue
        close_time = parse_db_datetime(trade.get("close_date"))
        if close_time is not None and close_time >= start_of_day:
            daily_realized += number(trade.get("close_profit_abs"))
    daily_loss = -daily_realized / starting_balance if starting_balance > 0 else 0.0

    peak = number(state.get("peak_equity", starting_balance))
    if equity is not None:
        peak = max(peak, equity)
    drawdown = 1.0 - equity / peak if equity is not None and peak > 0 else None

    return {
        "equity": equity,
        "peak_equity": peak,
        "drawdown": drawdown,
        "daily_loss": daily_loss,
        "open_trades": len(open_trades),
        "realized": realized,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--test-alert", action="store_true")
    parser.add_argument("--check-api", action="store_true")
    args = parser.parse_args()

    load_env_files()
    now = now_utc()

    if args.test_alert:
        channels = send_alert(
            "test", "info", "Watchdog alert test", {"checked_at": now.isoformat()}
        )
        print(json.dumps({"channels": channels}, indent=2))
        return 0

    if args.check_api:
        try:
            ping = api_request("GET", "/ping")
            open_trades = api_status()
            print(json.dumps({"ping": ping, "open_trades": len(open_trades)}, indent=2))
            return 0
        except Exception as exc:
            print(json.dumps({"error": str(exc)}, indent=2))
            return 1

    state = load_state()
    previous_healthy = state.get("healthy")
    previous_errors = state.get("recent_errors_1h")
    killed = KILLED.exists()
    flatten = {"attempted": False, "ok": True, "reason": "not a kill"}

    if killed and not args.dry_run:
        state.update(
            {
                "checked_at": now.isoformat(),
                "healthy": False,
                "killed": True,
                "kill_reason": state.get("kill_reason", "killed flag present"),
                "action": "killed",
            }
        )
        save_state(state)
        print(json.dumps(state, indent=2))
        return 0

    running = docker_running()
    started = docker_started_at()
    hb_time, bot_state = heartbeat()
    hb_age = (now - hb_time).total_seconds() if hb_time else None
    last_data = data_through()
    data_age_days = (now.date() - last_data).days if last_data else None
    data_age_hours, price = exchange_data()
    errors, last_error = recent_errors()
    starting_balance = load_starting_balance()
    trades = load_trades()
    risk = risk_snapshot(now, price, trades, state, starting_balance)
    risk_ok = not (risk["open_trades"] > 0 and price is None)

    api_ok = True
    api_error = None
    api_open_trades = None
    try:
        api_open_trades = len(api_status())
    except Exception as exc:
        api_ok = False
        api_error = type(exc).__name__

    process_ok = (
        running
        and bot_state == "RUNNING"
        and hb_age is not None
        and hb_age <= HEARTBEAT_LIMIT
    )
    if data_age_days is not None:
        data_ok = data_age_days <= DATA_STALE_DAYS
    else:
        data_ok = data_age_hours is not None and data_age_hours <= DATA_LIMIT_HOURS

    kill_reasons = []
    if killed:
        kill_reasons.append("killed flag present")
    if data_age_days is not None and data_age_days > DATA_STALE_DAYS:
        kill_reasons.append(f"data stale {data_age_days}d")
    if risk["daily_loss"] > DAILY_LOSS_LIMIT:
        kill_reasons.append(f"daily loss {risk['daily_loss']:.2%}")
    if risk["drawdown"] is not None and risk["drawdown"] > DRAWDOWN_LIMIT:
        kill_reasons.append(f"drawdown {risk['drawdown']:.2%}")

    action = "none"
    if kill_reasons:
        action = "would_kill" if args.dry_run else "kill"
        if args.dry_run:
            flatten = {"attempted": False, "ok": True, "reason": "dry-run"}
        else:
            KILLED.parent.mkdir(parents=True, exist_ok=True)
            KILLED.write_text("; ".join(kill_reasons))
            try:
                flatten = flatten_open_trades(risk["open_trades"])
            except Exception as exc:
                flatten = {
                    "attempted": False,
                    "ok": False,
                    "error": type(exc).__name__,
                }
            finally:
                stop_container()
            running = docker_running()
    else:
        grace = started is None or (now - started).total_seconds() > 300
        stale = (
            not running
            or (hb_age is not None and hb_age > RESTART_AFTER)
            or (hb_age is None and grace)
        )
        if stale and can_restart(state, now):
            if args.dry_run:
                action = "would_restart"
            elif restart_container(running):
                state["last_restart"] = now.isoformat()
                action = "restart"
                running = docker_running()

    issues = []
    if not process_ok:
        issues.append("process/heartbeat")
    if not data_ok:
        issues.append("data stale")
    if not risk_ok:
        issues.append("risk check")
    if not api_ok:
        issues.append("api")

    healthy = process_ok and data_ok and risk_ok and api_ok and not kill_reasons
    state.update(
        {
            "checked_at": now.isoformat(),
            "healthy": healthy,
            "process_ok": process_ok,
            "data_ok": data_ok,
            "risk_ok": risk_ok,
            "killed": KILLED.exists(),
            "container_running": running,
            "bot_state": bot_state,
            "heartbeat_age_seconds": round(hb_age, 1) if hb_age is not None else None,
            "data_through": str(last_data) if last_data else None,
            "data_age_days": data_age_days,
            "exchange_data_age_hours": (
                round(data_age_hours, 2) if data_age_hours is not None else None
            ),
            "price": price,
            "equity": risk["equity"],
            "peak_equity": risk["peak_equity"],
            "drawdown": risk["drawdown"],
            "daily_loss": risk["daily_loss"],
            "open_trades": risk["open_trades"],
            "recent_errors_1h": errors,
            "last_error": last_error,
            "kill_reason": "; ".join(kill_reasons) if kill_reasons else None,
            "action": action,
            "api_ok": api_ok,
            "api_error": api_error,
            "api_open_trades": api_open_trades,
            "flatten_attempted": flatten.get("attempted"),
            "flatten_ok": flatten.get("ok"),
            "flatten": flatten,
        }
    )
    if not args.dry_run:
        save_state(state)
        if kill_reasons:
            send_alert(
                "kill",
                "critical",
                f"{'; '.join(kill_reasons)} | flatten={json.dumps(flatten, sort_keys=True)}",
                state,
            )
            if not flatten.get("ok", True):
                send_alert(
                    "flatten_failed",
                    "critical",
                    f"Flatten failed: {flatten.get('error', 'unknown')}",
                    state,
                )
        elif action == "restart":
            send_alert(
                "restart",
                "warning",
                "Container restarted after missed heartbeat",
                state,
            )
        elif previous_healthy is True and not healthy:
            send_alert(
                "unhealthy",
                "warning",
                f"Watchdog unhealthy: {', '.join(issues) or 'process/data/risk check failed'}",
                state,
            )
        elif previous_healthy is False and healthy:
            send_alert("recovered", "info", "Watchdog healthy again", state)
        if errors > 0 and not previous_errors and not kill_reasons:
            send_alert(
                "errors",
                "warning",
                f"{errors} error(s) in the last hour",
                state,
            )
    else:
        print("DRY RUN: no state write, no alert")
    print(json.dumps(state, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
