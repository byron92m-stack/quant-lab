#!/usr/bin/env python3
import json
import re
import subprocess
import sys
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path("/opt/quant")
LOG = ROOT / "user_data/logs/freqtrade.log"
STATE = ROOT / "state/watchdog.json"
CONTAINER = "quant-freqtrade"
HEARTBEAT_LIMIT = 300
RESTART_AFTER = 600
RESTART_COOLDOWN = 1800
DATA_LIMIT_HOURS = 36
BINANCE_URL = (
    "https://api.binance.com/api/v3/klines"
    "?symbol=BTCUSDT&interval=1d&limit=1"
)


def now_utc():
    return datetime.now(UTC)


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


def exchange_freshness():
    try:
        with urllib.request.urlopen(BINANCE_URL, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
        open_time = datetime.fromtimestamp(int(payload[0][0]) / 1000, tz=UTC)
        return (now_utc() - open_time).total_seconds() / 3600
    except Exception:
        return None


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


def main():
    now = now_utc()
    state = load_state()
    running = docker_running()
    hb_time, bot_state = heartbeat()
    hb_age = (now - hb_time).total_seconds() if hb_time else None
    data_age = exchange_freshness()
    errors, last_error = recent_errors()

    process_ok = (
        running
        and bot_state == "RUNNING"
        and hb_age is not None
        and hb_age <= HEARTBEAT_LIMIT
    )
    data_ok = data_age is not None and data_age <= DATA_LIMIT_HOURS
    healthy = process_ok and data_ok

    action = "none"
    stale = not running or (hb_age is not None and hb_age > RESTART_AFTER)
    if stale and can_restart(state, now):
        if restart_container(running):
            state["last_restart"] = now.isoformat()
            action = "restart"
            running = docker_running()

    state.update(
        {
            "checked_at": now.isoformat(),
            "healthy": healthy,
            "process_ok": process_ok,
            "data_ok": data_ok,
            "container_running": running,
            "bot_state": bot_state,
            "heartbeat_age_seconds": round(hb_age, 1) if hb_age is not None else None,
            "exchange_data_age_hours": (
                round(data_age, 2) if data_age is not None else None
            ),
            "recent_errors_1h": errors,
            "last_error": last_error,
            "action": action,
        }
    )
    save_state(state)
    print(json.dumps(state, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
