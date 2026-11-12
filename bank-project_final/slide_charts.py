# %% [markdown]
# # 簡報佐證圖
# 左：第 k 通電話的成交率（已撥到第 k 通的客戶中，在這一通成交的比例）。
# 右：同一年內比較手機與市話的成交率。
# 資料：bank-additional-full.csv；年份由月份回跳切分（資料依日期排序）。

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Polygon

plt.rcParams["font.sans-serif"] = [
    "Arial Unicode MS",
    "PingFang TC",
    "Heiti TC",
    "SimHei",
]
plt.rcParams["axes.unicode_minus"] = False

SURFACE = "#FAFAF7"  # 與簡報底色相同
TEXT_PRIMARY = "#22323F"
TEXT_SECONDARY = "#5B6B7B"
GRID = "#E3E6E8"
SERIES = ["#2a78d6", "#eb6834"]  # 已通過 dataviz validate_palette（light）
MAX_CALL = 8


def load_data(path="./bank-additional/bank-additional-full.csv"):
    data = pd.read_csv(path, sep=";")
    data["subscribed"] = data["y"].eq("yes")
    month_order = {m: i for i, m in enumerate(
        ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    )}
    month_index = data["month"].map(month_order).to_numpy()
    data["year"] = 2008 + np.concatenate([[0], np.cumsum(np.diff(month_index) < 0)])
    return data


def rounded_bar(ax, pos, length, thickness, color, horizontal=False, radius_px=4):
    """畫一根長條：資料端 4px 圓角、基線端直角。圓角半徑換算成兩軸各自的資料單位，避免變形。"""
    box = ax.get_window_extent()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    px_x, px_y = box.width / (x1 - x0), box.height / (y1 - y0)
    rx, ry = radius_px / px_x, radius_px / px_y
    arc = np.linspace(0, np.pi / 2, 12)
    if horizontal:
        top, bottom = pos + thickness / 2, pos - thickness / 2
        r_len, r_th = min(rx, length / 2), min(ry, thickness / 2)
        points = [(0, bottom), (length - r_len, bottom)]
        points += [(length - r_len + r_len * np.sin(a), bottom + r_th - r_th * np.cos(a)) for a in arc]
        points += [(length - r_len + r_len * np.cos(a), top - r_th + r_th * np.sin(a)) for a in arc]
        points += [(0, top)]
    else:
        left, right = pos - thickness / 2, pos + thickness / 2
        r_th, r_len = min(rx, thickness / 2), min(ry, length / 2)
        points = [(left, 0), (left, length - r_len)]
        points += [(left + r_th - r_th * np.cos(a), length - r_len + r_len * np.sin(a)) for a in arc]
        points += [(right - r_th + r_th * np.sin(a), length - r_len + r_len * np.cos(a)) for a in arc]
        points += [(right, 0)]
    ax.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor="none"))


def style_axis(ax, title, vmax, step, horizontal=False):
    ax.set_facecolor(SURFACE)
    value_axis = ax.xaxis if horizontal else ax.yaxis
    (ax.set_xlim if horizontal else ax.set_ylim)(0, vmax)
    (ax.set_xticks if horizontal else ax.set_yticks)(np.arange(0, vmax + 1e-9, step))
    value_axis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="x" if horizontal else "y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ["top", "right", "bottom", "left"]:
        ax.spines[side].set_visible(False)
    baseline = ax.spines["left" if horizontal else "bottom"]
    baseline.set_visible(True)
    baseline.set_color("#B8C0C8")
    ax.tick_params(colors=TEXT_SECONDARY, labelsize=15, length=0)
    ax.set_title(title, loc="left", fontsize=18, color=TEXT_PRIMARY, pad=14)


# %%
data = load_data()
fig, (left, right) = plt.subplots(1, 2, figsize=(11.2, 4.0), gridspec_kw={"wspace": 0.3})
fig.patch.set_facecolor(SURFACE)

# 左圖：第 k 通的成交率
calls = np.arange(1, MAX_CALL + 1)
rates = np.array([
    ((data.campaign == k) & data.subscribed).sum() / (data.campaign >= k).sum() * 100
    for k in calls
])
style_axis(left, "第 k 通電話的成交率", 7, 2)
left.set_xlim(0.4, MAX_CALL + 0.6)
left.set_xticks(calls, [str(k) for k in calls], fontsize=14)
left.set_xlabel("第幾通", fontsize=15, color=TEXT_SECONDARY, labelpad=8)
left.axvline(3.5, color="#B8C0C8", linewidth=1)
left.text(3.62, 6.9, "上限 3 通", fontsize=14, color=TEXT_SECONDARY, va="top")
for k, rate in zip(calls, rates):
    rounded_bar(left, k, rate, 0.42, SERIES[0])
    left.text(k, rate + 0.15, f"{rate:.1f}%", ha="center", va="bottom", fontsize=14, color=TEXT_PRIMARY)

# 右圖：同年比較手機與市話（橫條，數值標在條尾，避免標籤互相重疊）
years = [2008, 2009, 2010]
channels = [("cellular", "手機"), ("telephone", "市話")]
channel_rates = data.pivot_table(index="year", columns="contact", values="subscribed") * 100
style_axis(right, "同一年內：手機與市話的成交率", 70, 20, horizontal=True)
right.set_ylim(len(years) - 0.4, -0.75)
thickness, gap = 0.26, 0.03
for i, (channel, label) in enumerate(channels):
    offset = (i - 0.5) * (thickness + gap)
    for j, year in enumerate(years):
        rate = channel_rates.loc[year, channel]
        rounded_bar(right, j + offset, rate, thickness, SERIES[i], horizontal=True)
        right.text(rate + 1, j + offset, f"{rate:.1f}%", ha="left", va="center", fontsize=14, color=TEXT_PRIMARY)
    right.barh([0], [0], color=SERIES[i], label=label)  # 只給圖例用
right.set_yticks(range(len(years)), [f"{y} 年" for y in years], fontsize=14)
right.legend(loc="upper right", frameon=False, fontsize=14, labelcolor=TEXT_PRIMARY, handlelength=1.0)

fig.savefig("chart_calls_channel.png", dpi=200, bbox_inches="tight", facecolor=SURFACE)
plt.close(fig)
