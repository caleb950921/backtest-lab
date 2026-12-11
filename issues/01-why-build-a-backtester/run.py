"""回測實驗室 #1：重現文章裡的數字和三張圖。

執行方式（在 repo 根目錄）：
    python issues/01-why-build-a-backtester/run.py

會做四件事：
1. 下載 0050 還原收盤價（2015/01/05 至 2026/12/09）
2. 20/60 均線策略 vs 買進持有，印出績效表，畫資金曲線
3. 5/20 均線「隔天進場」vs「當天進場（偷看未來）」的對照實驗
4. 200 段隨機股價上的同一個對照實驗
圖會存到這個資料夾的 output/。
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # 讓這支程式找得到 backtest_lab
sys.path.insert(0, str(HERE))

from backtest_lab import (TW_ETF_COST, TW_STOCK_COST, load_close, run_backtest,  # noqa: E402
                          sma_cross, summary)
from backtest_lab.metrics import cagr  # noqa: E402
from backtest_lab.plotting import setup_chinese_font  # noqa: E402

from article_version import backtest_sma  # noqa: E402

TICKER = "0050.TW"
START, END = "2015-01-01", "2026-12-10"  # END 不含當天，所以資料到 2026/12/09
OUT = HERE / "output"

# 隨機股價實驗的設定
N_PATHS = 200          # 幾段隨機股價
N_DAYS = 252 * 10      # 每段 10 年
DAILY_VOL = 0.012      # 每天漲跌的標準差 1.2%，跟 0050 的實際波動差不多
SEED = 42              # 固定亂數種子，每次跑結果都一樣


def fmt(s: dict) -> dict:
    return {"1 元最後變成": f"{s['1 元最後變成']:.2f}", "年化報酬": f"{s['年化報酬']:.1%}",
            "最大回撤": f"{s['最大回撤']:.1%}", "夏普比率": f"{s['夏普比率']:.2f}"}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    setup_chinese_font()
    import matplotlib.pyplot as plt

    close = load_close(TICKER, START, END)
    period = f"{close.index[0]:%Y/%m/%d} 至 {close.index[-1]:%Y/%m/%d}"
    print(f"資料：{TICKER} 還原收盤價，{period}，共 {len(close)} 個交易日\n")

    # ---------- 1. 20/60 均線 vs 買進持有 ----------
    bt = run_backtest(close, sma_cross(close, 20, 60), cost=TW_ETF_COST, lag=1)
    table = pd.DataFrame({"均線策略": fmt(summary(bt["strategy_ret"])),
                          "買進持有": fmt(summary(bt["ret"]))})
    print("【20/60 均線策略 vs 買進持有】（手續費 0.1425%、ETF 證交稅 0.1%）")
    print(table.to_string(), "\n")

    # 文章裡的十幾行版本應該算出一模一樣的結果
    art = backtest_sma(close, fast=20, slow=60, tax=TW_ETF_COST.tax)
    assert np.allclose(art["equity"], bt["equity"]), "文章版本和套件版本結果不一致"

    # 圖一：最近兩年的買賣點
    recent = bt.loc[bt.index >= bt.index[-1] - pd.DateOffset(years=2)].copy()
    recent["ma20"] = close.rolling(20).mean()
    recent["ma60"] = close.rolling(60).mean()
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(recent.index, recent["close"], color="#444444", lw=1.2, label="0050 收盤價")
    ax.plot(recent.index, recent["ma20"], color="#e08a00", lw=1.2, label="20 日均線")
    ax.plot(recent.index, recent["ma60"], color="#7b4fb0", lw=1.2, label="60 日均線")
    buys = recent[recent["trade"] > 0]
    sells = recent[recent["trade"] < 0]
    ax.scatter(buys.index, buys["close"], marker="^", s=90, color="#1a9850", zorder=5, label="買進")
    ax.scatter(sells.index, sells["close"], marker="v", s=90, color="#d73027", zorder=5, label="賣出")
    ax.set_title("0050 均線交叉策略：最近兩年的買賣點")
    ax.legend(frameon=False, ncol=5, loc="upper left")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "01_trades_0050.png", dpi=150)
    plt.close(fig)

    # 圖二：資金曲線
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(bt.index, bt["buy_hold"], color="#999999", lw=1.6, label="買進持有")
    ax.plot(bt.index, bt["equity"], color="#2166ac", lw=1.6, label="20/60 均線策略")
    ax.set_title("1 元投入 0050：均線策略 vs 買進持有")
    ax.set_ylabel("資金（元）")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(alpha=0.25)
    fig.text(0.01, 0.01, f"資料：0050 還原收盤價，{period}；已扣手續費 0.1425% 與證交稅 0.1%",
             fontsize=9, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "02_equity_0050.png", dpi=150)
    plt.close(fig)

    # ---------- 2. 偷看未來：隔天進場 vs 當天進場 ----------
    sig520 = sma_cross(close, 5, 20)
    honest = run_backtest(close, sig520, cost=TW_ETF_COST, lag=1)
    cheat = run_backtest(close, sig520, cost=TW_ETF_COST, lag=0)
    look = pd.DataFrame({
        "1 元最後變成": [f"{honest['equity'].iloc[-1]:.2f}", f"{cheat['equity'].iloc[-1]:.2f}"],
        "年化報酬": [f"{cagr(honest['strategy_ret']):.1%}", f"{cagr(cheat['strategy_ret']):.1%}"],
    }, index=["隔天進場（正確寫法）", "當天進場（偷看未來）"])
    print("【5/20 均線：只差一天進場】")
    print(look.to_string(), "\n")

    # 圖三
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(cheat.index, cheat["equity"], color="#d73027", lw=1.6, label="當天進場（偷看未來）")
    ax.plot(honest.index, honest["equity"], color="#2166ac", lw=1.6, label="隔天進場（正確寫法）")
    ax.set_title("同一個策略、同一段 0050 股價，只差「哪天進場」")
    ax.set_ylabel("資金（元）")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(alpha=0.25)
    fig.text(0.01, 0.01, f"5 日 / 20 日均線交叉；資料：0050 還原收盤價，{period}",
             fontsize=9, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "03_lookahead_0050.png", dpi=150)
    plt.close(fig)

    # ---------- 3. 隨機股價上的同一個實驗 ----------
    rng = np.random.default_rng(SEED)
    results = {1: [], 0: []}
    for _ in range(N_PATHS):
        prices = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, DAILY_VOL, N_DAYS))))
        sig = sma_cross(prices, 5, 20)
        for lag in (1, 0):
            r = run_backtest(prices, sig, cost=TW_STOCK_COST, lag=lag)["strategy_ret"]
            results[lag].append(cagr(r))
    rand = pd.DataFrame({
        "平均年化報酬": [f"{np.mean(results[1]):.1%}", f"{np.mean(results[0]):.1%}"],
        f"{N_PATHS} 段裡有賺錢的比例": [f"{np.mean(np.array(results[1]) > 0):.0%}",
                                    f"{np.mean(np.array(results[0]) > 0):.0%}"],
    }, index=["隔天進場（正確寫法）", "當天進場（偷看未來）"])
    print(f"【隨機股價實驗】{N_PATHS} 段、每段 10 年、每日波動 {DAILY_VOL:.1%}、亂數種子 {SEED}")
    print(rand.to_string(), "\n")

    print(f"三張圖已存到 {OUT}")


if __name__ == "__main__":
    main()
