"""資料層：下載並快取每日收盤價。

第 1 期只做最基本的事：用 yfinance 抓還原權值的收盤價（auto_adjust=True，
把配息、分割都調整進去），存一份 CSV 在 data/ 當快取。
處理缺漏值、自己算除權息，會在之後的期數補上。
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# repo 根目錄下的 data/，已列在 .gitignore，不會被 commit
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_close(ticker: str, start: str, end: str, refresh: bool = False) -> pd.Series:
    """回傳某檔股票 [start, end) 的還原收盤價（日資料）。

    ticker 用 Yahoo Finance 的代號，台股上市加 .TW，例如 0050.TW。
    end 是「不含」的日期，例如要含 2026/12/09 就傳 "2026-12-10"。
    第一次會下載並存到 data/，之後直接讀快取；refresh=True 會重新下載。
    """
    DATA_DIR.mkdir(exist_ok=True)
    cache = DATA_DIR / f"{ticker}_{start}_{end}.csv"

    if cache.exists() and not refresh:
        close = pd.read_csv(cache, index_col=0, parse_dates=True).iloc[:, 0]
    else:
        import yfinance as yf

        raw = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)
        if raw.empty:
            raise RuntimeError(f"下載不到 {ticker} 的資料，請檢查代號或網路連線")
        close = raw["Close"]
        if isinstance(close, pd.DataFrame):  # 新版 yfinance 會多一層欄位
            close = close.iloc[:, 0]
        close = close.dropna()
        close.to_frame("Close").to_csv(cache, index_label="Date")

    close.name = ticker
    close.index.name = "Date"
    return close.astype(float)
