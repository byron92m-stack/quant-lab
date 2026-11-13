import logging

import numpy as np
from pandas import DataFrame
from freqtrade.strategy import IStrategy

logger = logging.getLogger(__name__)


class SmaVolTargetStrategy(IStrategy):
    INTERFACE_VERSION = 3

    timeframe = "1d"
    can_short = False
    process_only_new_candles = True
    use_exit_signal = True
    exit_profit_only = False
    ignore_roi_if_entry_signal = False
    startup_candle_count = 60

    stoploss = -0.50
    minimal_roi = {"0": 10.0}
    vol_target = 0.075

    order_types = {
        "entry": "market",
        "exit": "market",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }
    order_time_in_force = {"entry": "GTC", "exit": "GTC"}

    protections = [
        {
            "method": "DailyLossGuard",
            "max_daily_loss": 0.03,
            "stop_duration": 1440,
            "trade_limit": 1,
        },
        {
            "method": "MaxDrawdown",
            "lookback_period_candles": 365,
            "trade_limit": 1,
            "stop_duration_candles": 30,
            "max_allowed_drawdown": 0.20,
            "calculation_mode": "equity",
        },
        {
            "method": "StoplossGuard",
            "lookback_period_candles": 365,
            "trade_limit": 3,
            "stop_duration_candles": 30,
            "only_per_pair": False,
        },
    ]

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        if (
            not dataframe.empty
            and self.dp is not None
            and self.dp.runmode.value in ("dry_run", "live")
        ):
            logger.info("data_through=%s", dataframe["date"].iloc[-1].date())
        dataframe["sma50"] = dataframe["close"].rolling(50).mean()
        dataframe["log_return"] = np.log(
            dataframe["close"] / dataframe["close"].shift(1)
        )
        dataframe["vol30"] = (
            dataframe["log_return"].rolling(30).std() * np.sqrt(365)
        )
        dataframe["target_exposure"] = (
            self.vol_target / dataframe["vol30"].replace(0, np.nan)
        ).clip(upper=1.0)
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                (dataframe["close"] > dataframe["sma50"])
                & (dataframe["volume"] > 0)
            ),
            ["enter_long", "enter_tag"],
        ] = (1, "sma50")
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (
                (dataframe["close"] < dataframe["sma50"])
                & (dataframe["volume"] > 0)
            ),
            ["exit_long", "exit_tag"],
        ] = (1, "sma50_break")
        return dataframe

    def custom_stake_amount(
        self,
        pair: str,
        current_time,
        current_rate: float,
        proposed_stake: float,
        min_stake,
        max_stake,
        leverage: float,
        entry_tag,
        side: str,
        **kwargs,
    ):
        dataframe, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        if dataframe.empty:
            return proposed_stake
        exposure = dataframe["target_exposure"].iloc[-1]
        if not np.isfinite(exposure):
            return proposed_stake
        exposure = float(np.clip(exposure, 0.0, 1.0))
        stake = proposed_stake * exposure
        if min_stake is not None and stake < min_stake:
            return min_stake
        if max_stake is not None and stake > max_stake:
            return max_stake
        return stake
