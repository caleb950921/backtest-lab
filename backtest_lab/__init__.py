"""回測實驗室：一套從零開始寫的台股回測工具。

四層架構，每層只做一件事：
    data      資料層：下載、快取、整理每日價格
    strategy  策略層：根據價格決定每天要持有還是空手
    engine    回測引擎：照部位模擬交易，扣掉手續費和證交稅
    metrics   績效報告：年化報酬、最大回撤、夏普比率
"""

from .data import load_close
from .strategy import sma_cross
from .engine import run_backtest, TW_STOCK_COST, TW_ETF_COST, Cost
from .metrics import summary

__all__ = ["load_close", "sma_cross", "run_backtest", "summary",
           "Cost", "TW_STOCK_COST", "TW_ETF_COST"]
