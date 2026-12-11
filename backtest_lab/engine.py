"""回測引擎：把訊號變成部位，照部位模擬每天的損益，並扣掉交易成本。"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Cost:
    fee: float  # 手續費，買賣各收一次
    tax: float  # 證交稅，只在賣出時收


TW_STOCK_COST = Cost(fee=0.001425, tax=0.003)  # 一般股票：證交稅 0.3%
TW_ETF_COST = Cost(fee=0.001425, tax=0.001)    # 股票型 ETF：證交稅 0.1%


def run_backtest(close: pd.Series, signal: pd.Series, cost: Cost = TW_STOCK_COST,
                 lag: int = 1) -> pd.DataFrame:
    """回測一個只有「全倉持有 / 空手」兩種狀態的策略。

    lag=1：今天收盤看到訊號，明天才進場（現實做得到，預設）。
    lag=0：用今天收盤算出的訊號，假設今天就用同一個收盤價成交（偷看未來）。
           只拿來做第 1 期的對照實驗，平常不要用。
    """
    df = pd.DataFrame({"close": close, "signal": signal})
    df["position"] = df["signal"].shift(lag).fillna(0) if lag else df["signal"]

    df["ret"] = df["close"].pct_change().fillna(0)
    # 第一天如果就持有，也算一次買進
    df["trade"] = df["position"].diff().fillna(df["position"])
    buy = df["trade"].clip(lower=0)
    sell = (-df["trade"]).clip(lower=0)
    df["cost"] = buy * cost.fee + sell * (cost.fee + cost.tax)

    df["strategy_ret"] = df["position"] * df["ret"] - df["cost"]
    df["equity"] = (1 + df["strategy_ret"]).cumprod()
    df["buy_hold"] = (1 + df["ret"]).cumprod()
    return df
