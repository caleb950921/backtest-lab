"""績效報告：把每日報酬變成幾個好比較的數字。"""

from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252  # 一年大約 252 個交易日


def cagr(daily_ret: pd.Series) -> float:
    """年化報酬：平均每年賺幾 %。"""
    growth = float((1 + daily_ret).prod())
    years = len(daily_ret) / TRADING_DAYS
    return growth ** (1 / years) - 1


def max_drawdown(daily_ret: pd.Series) -> float:
    """最大回撤：資金從最高點往下跌、最慘跌掉多少（負數）。"""
    equity = (1 + daily_ret).cumprod()
    return float((equity / equity.cummax() - 1).min())


def sharpe(daily_ret: pd.Series) -> float:
    """夏普比率（無風險利率當 0）：每承擔一單位波動換到多少報酬。"""
    std = daily_ret.std()
    return float(daily_ret.mean() / std * np.sqrt(TRADING_DAYS)) if std > 0 else float("nan")


def summary(daily_ret: pd.Series) -> dict:
    return {
        "1 元最後變成": float((1 + daily_ret).prod()),
        "年化報酬": cagr(daily_ret),
        "最大回撤": max_drawdown(daily_ret),
        "夏普比率": sharpe(daily_ret),
    }
