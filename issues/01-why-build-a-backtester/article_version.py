"""文章裡那段「十幾行」的版本，一字不改放在這裡。

run.py 會拿它跟 backtest_lab 套件的結果比對，確認兩邊算出來一樣。
"""

import pandas as pd


def backtest_sma(close, fast=20, slow=60, fee=0.001425, tax=0.003):
    df = pd.DataFrame({"close": close})
    df["fast"] = df["close"].rolling(fast).mean()
    df["slow"] = df["close"].rolling(slow).mean()

    # 今天收盤才知道訊號，明天才能進場：shift(1) 避免偷看未來
    df["signal"] = (df["fast"] > df["slow"]).astype(int)
    df["position"] = df["signal"].shift(1).fillna(0)

    df["ret"] = df["close"].pct_change().fillna(0)
    trade = df["position"].diff().fillna(df["position"])
    cost = trade.clip(lower=0) * fee + (-trade).clip(lower=0) * (fee + tax)

    df["strategy_ret"] = df["position"] * df["ret"] - cost
    df["equity"] = (1 + df["strategy_ret"]).cumprod()
    df["buy_hold"] = (1 + df["ret"]).cumprod()
    return df
