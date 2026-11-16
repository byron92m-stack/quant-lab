from pandas import DataFrame
from freqtrade.strategy import IStrategy


class GridDipStrategy(IStrategy):
    INTERFACE_VERSION = 3

    timeframe = "4h"
    can_short = False
    process_only_new_candles = True
    use_exit_signal = False
    exit_profit_only = False
    ignore_roi_if_entry_signal = False
    startup_candle_count = 200

    stoploss = -0.08
    minimal_roi = {"0": 0.04}
    trend_filter = False

    order_types = {
        "entry": "market",
        "exit": "market",
        "stoploss": "market",
        "stoploss_on_exchange": False,
    }
    order_time_in_force = {"entry": "GTC", "exit": "GTC"}

    protections = [
        {"method": "CooldownPeriod", "stop_duration_candles": 12},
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
