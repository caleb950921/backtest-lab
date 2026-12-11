"""畫圖共用設定：讓 matplotlib 能顯示中文。"""

import matplotlib
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 依序嘗試各作業系統常見的中文字型，找到第一個能用的
_CJK_FONTS = [
    "Microsoft JhengHei",   # Windows
    "PingFang TC",          # macOS
    "Heiti TC",             # macOS 舊版
    "Noto Sans CJK TC",     # Linux
    "Noto Sans TC",
    "WenQuanYi Zen Hei",    # Linux
]


def setup_chinese_font() -> None:
    matplotlib.use("Agg")
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in _CJK_FONTS:
        if name in installed:
            plt.rcParams["font.sans-serif"] = [name] + plt.rcParams["font.sans-serif"]
            break
    plt.rcParams["axes.unicode_minus"] = False  # 負號用一般的 -，避免變成方框
