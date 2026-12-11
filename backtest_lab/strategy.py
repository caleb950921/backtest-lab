"""策略層：輸入價格，輸出每天「想不想持有」的訊號（1 = 持有，0 = 空手）。

注意：這裡回傳的是「收盤後才知道」的訊號。
要等到隔天才能照它交易，這件事交給回測引擎的 lag 參數處理。
"""

import pandas as pd


def sma_cross(close: pd.Series, fast: int = 20, slow: int = 60) -> pd.Series:
    """均線交叉：短均線在長均線之上就持有，否則空手。"""
    fast_ma = close.rolling(fast).mean()
    slow_ma = close.rolling(slow).mean()
    return (fast_ma > slow_ma).astype(int)
