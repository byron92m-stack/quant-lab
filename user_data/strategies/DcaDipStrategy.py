from pandas import DataFrame
from freqtrade.strategy import IStrategy


class DcaDipStrategy(IStrategy):
    INTERFACE_VERSION = 3

    timeframe = "4h"
    can_short = False
    process_only_new_candles = True
    use_exit_signal = False
    exit_profit_only = False
    ignore_roi_if_entry_signal = False
    startup_candle_count = 200

    position_adjustment_enable = True
    max_entry_position_adjustment = 3

    stoploss = -0.30
    minimal_roi = {"0": 0.04}
    dca_step = 0.05
    trend_filter = False

    order_types = {
        "entry": "market",
        "exit": "market",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }
    order_time_in_force = {"entry": "GTC", "exit": "GTC"}

    protections = [
        {"method": "CooldownPeriod", "stop_duration_candles": 6},
    ]

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["high7d"] = dataframe["high"].rolling(42).max().shift(1)
        dataframe["sma200"] = dataframe["close"].rolling(200).mean()
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        condition = (
            (dataframe["close"] < dataframe["high7d"] * 0.95)
            & (dataframe["volume"] > 0)
        )
        if self.trend_filter:
            condition = condition & (dataframe["close"] > dataframe["sma200"])
        dataframe.loc[condition, ["enter_long", "enter_tag"]] = (1, "dip")
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        return dataframe

    def adjust_trade_position(
        self,
        trade,
        current_time,
        current_rate: float,
        current_profit: float,
        min_stake,
        max_stake: float,
        current_entry_rate: float,
        current_exit_rate: float,
        current_entry_profit: float,
        current_exit_profit: float,
        **kwargs,
    ):
        if trade.nr_of_successful_entries >= 4:
            return None
        if current_rate > trade.open_rate * (1.0 - self.dca_step):
            return None
        per_entry = trade.stake_amount / max(trade.nr_of_successful_entries, 1)
        stake = min(per_entry, max_stake)
        if min_stake is not None and stake < min_stake:
            return None
        if stake <= 0:
            return None
        return stake
