import logging
from datetime import datetime, timedelta
from typing import Any

from freqtrade.constants import Config, LongShort
from freqtrade.persistence import Trade
from freqtrade.plugins.protections import IProtection, ProtectionReturn

logger = logging.getLogger(__name__)


class DailyLossGuard(IProtection):
    has_global_stop = True
    has_local_stop = False

    def __init__(self, config: Config, protection_config: dict[str, Any]) -> None:
        super().__init__(config, protection_config)
        self._max_daily_loss = float(protection_config.get("max_daily_loss", 0.03))
        self._trade_limit = int(protection_config.get("trade_limit", 1))

    def short_desc(self) -> str:
        return (
            f"{self.name} - stop entries after realized daily loss "
            f"> {self._max_daily_loss:.2%}."
        )

    def _daily_loss(self, date_now: datetime, starting_balance: float):
        start_of_day = date_now.replace(hour=0, minute=0, second=0, microsecond=0)
        trades = Trade.get_trades_proxy(is_open=False, close_date=start_of_day)
        if len(trades) < self._trade_limit or starting_balance <= 0:
            return None, start_of_day
        realized = sum(trade.close_profit_abs or 0.0 for trade in trades)
        loss = -realized / starting_balance
        return loss, start_of_day

    def global_stop(
        self, date_now: datetime, side: LongShort, starting_balance: float
    ) -> ProtectionReturn | None:
        loss, start_of_day = self._daily_loss(date_now, starting_balance)
        if loss is None or loss <= self._max_daily_loss:
            return None
        until = start_of_day + timedelta(days=1)
        if until <= date_now:
            until = date_now + timedelta(minutes=1)
        self.log_once(
            f"Trading stopped due to daily loss {loss:.2%} > "
            f"{self._max_daily_loss:.2%}.",
            logger.info,
        )
        return ProtectionReturn(
            lock=True,
            until=until,
            reason=(
                f"Daily loss {loss:.2%} exceeded "
                f"{self._max_daily_loss:.2%}; unlock at next UTC day."
            ),
        )

    def stop_per_pair(
        self, pair: str, date_now: datetime, side: LongShort, starting_balance: float
    ) -> ProtectionReturn | None:
        return None
