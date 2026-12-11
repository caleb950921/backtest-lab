# 回測實驗室

一個念電子物理的大學生，用 Python 和 AI 從零開始寫一套台股回測系統，並把過程寫成方格子上的雙週連載。這個 repo 放的是每一期的完整程式碼，讀者可以自己跑一次，確認文章裡的數字是怎麼算出來的。

- 連載文章（方格子）：[第 1 期｜我為什麼要自己寫一套回測系統](https://vocus.cc/article/6b1bb93cfd89780001135ca1)
- 更新頻率：每兩週一期

## 為什麼要自己寫

網路上的回測工具按幾個鍵就能算出「十年賺幾倍」，但常常看不出來有沒有算手續費、有沒有不小心用到當時還不知道的資料。自己寫一次，每一行都看得到，才知道數字怎麼來的。

前半段連載會一步步把系統蓋起來；系統完成後，每期拿一個策略或一個常見說法來測。

## 系統架構

系統拆成四層，每一層只做一件事。之後換策略只要改策略層，其他三層不用動。

| 層 | 檔案 | 負責的事 |
| --- | --- | --- |
| 資料層 | `backtest_lab/data.py` | 下載並快取每日還原收盤價 |
| 策略層 | `backtest_lab/strategy.py` | 根據價格決定每天要持有還是空手 |
| 回測引擎 | `backtest_lab/engine.py` | 照部位模擬交易，扣掉手續費和證交稅 |
| 績效報告 | `backtest_lab/metrics.py` | 年化報酬、最大回撤、夏普比率 |

## 目錄

```
backtest-lab/
├── backtest_lab/          # 各期共用的回測套件，會隨連載慢慢長大
│   ├── data.py
│   ├── strategy.py
│   ├── engine.py
│   ├── metrics.py
│   └── plotting.py        # 畫圖時的中文字型設定
├── issues/                # 每一期一個資料夾
│   └── 01-why-build-a-backtester/
│       ├── README.md      # 這一期的重點和預期結果
│       ├── run.py         # 重現這一期的數字和圖
│       ├── article_version.py
│       └── figures/
├── requirements.txt
└── LICENSE
```

股價資料不放在 repo 裡，程式執行時會自動從 Yahoo Finance 下載，存在 `data/`（已加進 `.gitignore`）。

## 怎麼跑

需要 Python 3.10 以上。

```bash
git clone <這個 repo 的網址>
cd backtest-lab
python -m venv .venv
source .venv/bin/activate        # Windows 用 .venv\Scripts\activate
pip install -r requirements.txt
python issues/01-why-build-a-backtester/run.py
```

跑完會在終端機印出績效表，三張圖存在 `issues/01-why-build-a-backtester/output/`。

## 各期目錄

| 期數 | 主題 | 程式 |
| --- | --- | --- |
| #1 | [我為什麼要自己寫一套回測系統](https://vocus.cc/article/6b1bb93cfd89780001135ca1)：均線策略 vs 買進持有、偷看未來的陷阱 | [issues/01-why-build-a-backtester](issues/01-why-build-a-backtester) |
| #2 | 資料層、測試不同的均線天數（預告） | 即將推出 |

## 免責聲明

這個 repo 和連載記錄的是程式與方法，所有回測結果都是過去資料的模擬，不代表未來績效，也不構成任何投資建議。投資前請自行判斷風險。

## 授權

程式碼採用 [MIT License](LICENSE)，可以自由使用、修改和分享，保留授權聲明即可。連載文章的著作權屬於作者，不在這個授權範圍內。
